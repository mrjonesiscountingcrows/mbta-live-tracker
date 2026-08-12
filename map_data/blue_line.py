"""Hand-placed station coordinates for the Blue Line. All stations exactly 55px apart vertically."""
from map_data.lines import Line

TRUNK = [
    ("place-bomnl","Bowdoin",180,60),("place-gover","Government Center",180,115),
    ("place-state","State",180,170),("place-aqucl","Aquarium",180,225),
    ("place-mavbc","Maverick",180,280),("place-aport","Airport",180,335),
    ("place-wimnl","Wood Island",180,390),("place-orhte","Orient Heights",180,445),
    ("place-sdmnl","Suffolk Downs",180,500),("place-bmmnl","Beachmont",180,555),
    ("place-rbmnl","Revere Beach",180,610),("place-wondl","Wonderland",180,665),
]
BLUE = Line(route_id="Blue", color="#003da5", segments={"trunk":{"forks_from":None,"stations":TRUNK}})
