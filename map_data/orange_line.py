"""Hand-placed station coordinates for the Orange Line. All stations exactly 55px apart vertically."""
from map_data.lines import Line

TRUNK = [
    ("place-ogmnl","Oak Grove",180,60),("place-mlmnl","Malden Center",180,115),
    ("place-welln","Wellington",180,170),("place-astao","Assembly",180,225),
    ("place-sull","Sullivan Square",180,280),("place-ccmnl","Community College",180,335),
    ("place-north","North Station",180,390),("place-haecl","Haymarket",180,445),
    ("place-state","State",180,500),("place-dwnxg","Downtown Crossing",180,555),
    ("place-chncl","Chinatown",180,610),("place-tumnl","Tufts Medical Center",180,665),
    ("place-bbsta","Back Bay",180,720),("place-masta","Massachusetts Ave",180,775),
    ("place-rugg","Ruggles",180,830),("place-rcmnl","Roxbury Crossing",180,885),
    ("place-jaksn","Jackson Square",180,940),("place-sbmnl","Stony Brook",180,995),
    ("place-grnst","Green Street",180,1050),("place-forhl","Forest Hills",180,1105),
]
ORANGE = Line(route_id="Orange", color="#ed8b00", segments={"trunk":{"forks_from":None,"stations":TRUNK}})
