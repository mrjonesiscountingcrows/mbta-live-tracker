"""
Generic representation of a subway line's schematic map data.

A Line is a tree of "segments". Each segment has:
  - stations: an ordered list of (stop_id, name, x, y), always stored in
    the same forward order you'd see in direction_id 0 (outbound).
  - forks_from: the stop_id (belonging to some other segment) where this
    segment branches off, or None if this is the root segment.

A segment can fork from either the FIRST or LAST station of its parent's
own station list -- Red/Orange/Blue only ever use the "last station"
case (a branch hanging off the end of the trunk), but Green also forks
from the front of its trunk (Medford/Tufts and Union Square branches
both merge into the trunk at Lechmere). The code below handles both.
"""

import math


class Line:
    def __init__(self, route_id: str, color: str, segments: dict, left_label_segments=None, branch_options=None):
        self.route_id = route_id
        self.color = color
        self.segments = segments  # name -> {"forks_from": stop_id|None, "stations": [...]}
        self.left_label_segments = left_label_segments or set()

        # Optional list of (key, label, segment_names_or_None) for lines
        # with enough branches that showing them all at once gets crowded
        # (Green). segment_names=None means "show everything" (the "All"
        # option); otherwise it's the set of segment names to include when
        # that option is selected. Empty list means no selector is shown.
        self.branch_options = branch_options or []

        self.all_stations = {}
        self.segment_of_stop = {}
        for seg_name, seg in segments.items():
            for stop_id, name, x, y in seg["stations"]:
                self.all_stations[stop_id] = (name, x, y)
                self.segment_of_stop[stop_id] = seg_name

    def segments_for_branch(self, branch_key: str) -> dict:
        """Return the subset of self.segments to display for a given
        branch_options key, or all segments if the key isn't found /
        maps to None (the 'show everything' option)."""
        for key, _label, seg_names in self.branch_options:
            if key == branch_key:
                if seg_names is None:
                    return self.segments
                return {name: seg for name, seg in self.segments.items() if name in seg_names}
        return self.segments

    def is_left_label(self, stop_id: str) -> bool:
        return self.segment_of_stop.get(stop_id) in self.left_label_segments

    def _full_chain(self, seg_name: str, visited=None) -> list[str]:
        """
        The full ordered stop_id list you'd get walking from this segment
        all the way out to its ultimate root, in correct forward
        (direction_id 0) order -- used for interpolation and for finding
        "the station before this one."
        """
        if visited is None:
            visited = set()
        visited.add(seg_name)

        seg = self.segments[seg_name]
        own_ids = [s[0] for s in seg["stations"]]
        fork_stop = seg["forks_from"]
        if fork_stop is None:
            return own_ids

        parent_name = self.segment_of_stop[fork_stop]
        if parent_name in visited:
            return own_ids  # cycle guard; shouldn't happen with real data
        parent_chain = self._full_chain(parent_name, visited)

        parent_own_ids = [s[0] for s in self.segments[parent_name]["stations"]]
        if fork_stop == parent_own_ids[0]:
            # This segment precedes its parent (e.g. Medford/Tufts branch
            # feeding into the trunk's front at Lechmere).
            return own_ids + parent_chain
        else:
            # Normal case: this segment extends after its parent's end.
            return parent_chain + own_ids

    def ordered_line_for_stop(self, stop_id: str) -> list[str]:
        seg_name = self.segment_of_stop.get(stop_id)
        if seg_name is None:
            return []
        return self._full_chain(seg_name)

    def segment_draw_points(self, seg_name: str):
        """
        (x, y) points for drawing this segment's polyline on the map,
        anchored to its fork point in the correct visual order (handles
        both 'forks from the end' and 'forks from the front' cases).
        """
        seg = self.segments[seg_name]
        own_coords = [(s[2], s[3]) for s in seg["stations"]]
        fork_stop = seg["forks_from"]
        if fork_stop is None:
            return own_coords

        parent_name = self.segment_of_stop[fork_stop]
        parent_own_ids = [s[0] for s in self.segments[parent_name]["stations"]]
        _, fx, fy = self.all_stations[fork_stop]

        if fork_stop == parent_own_ids[0]:
            return own_coords + [(fx, fy)]
        else:
            return [(fx, fy)] + own_coords

    def interpolate(self, current_stop_id: str, direction_id: int, status: str):
        """Same logic as before: exact / 80% / 50% position, plus heading angle."""
        if current_stop_id not in self.all_stations:
            return None

        _, cx, cy = self.all_stations[current_stop_id]
        line = self.ordered_line_for_stop(current_stop_id)
        idx = line.index(current_stop_id)

        prev_idx = idx - 1 if direction_id == 0 else idx + 1
        next_idx = idx + 1 if direction_id == 0 else idx - 1

        def coords_at(i):
            if 0 <= i < len(line):
                return self.all_stations[line[i]][1:]
            return None

        if status == "STOPPED_AT":
            x, y = cx, cy
            heading_to = coords_at(next_idx)
            if heading_to:
                dx, dy = heading_to[0] - cx, heading_to[1] - cy
            else:
                came_from = coords_at(prev_idx)
                dx, dy = (cx - came_from[0], cy - came_from[1]) if came_from else (1, 0)
        else:
            came_from = coords_at(prev_idx)
            if came_from is None:
                x, y, dx, dy = cx, cy, 1, 0
            else:
                px, py = came_from
                fraction = 0.8 if status == "INCOMING_AT" else 0.5
                x = px + (cx - px) * fraction
                y = py + (cy - py) * fraction
                dx, dy = cx - px, cy - py

        angle = math.degrees(math.atan2(dy, dx))
        return x, y, angle
