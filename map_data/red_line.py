"""Hand-placed station coordinates for the Red Line. All stations exactly 55px apart vertically."""
from map_data.lines import Line

TRUNK = [
    ("place-alewf","Alewife",180,60),("place-davis","Davis",180,115),
    ("place-portr","Porter",180,170),("place-harsq","Harvard",180,225),
    ("place-cntsq","Central",180,280),("place-knncl","Kendall/MIT",180,335),
    ("place-chmnl","Charles/MGH",180,390),("place-pktrm","Park Street",180,445),
    ("place-dwnxg","Downtown Crossing",180,500),("place-sstat","South Station",180,555),
    ("place-brdwy","Broadway",180,610),("place-andrw","Andrew",180,665),
    ("place-jfk","JFK/UMass",180,720),
]
ASHMONT_BRANCH = [
    ("place-shmnl","Savin Hill",80,775),("place-fldcr","Fields Corner",80,830),
    ("place-smmnl","Shawmut",80,885),("place-asmnl","Ashmont",80,940),
]
BRAINTREE_BRANCH = [
    ("place-nqncy","North Quincy",280,775),("place-wlsta","Wollaston",280,830),
    ("place-qnctr","Quincy Center",280,885),("place-qamnl","Quincy Adams",280,940),
    ("place-brntn","Braintree",280,995),
]
RED = Line(
    route_id="Red", color="#da291c",
    segments={
        "trunk":{"forks_from":None,"stations":TRUNK},
        "ashmont":{"forks_from":"place-jfk","stations":ASHMONT_BRANCH},
        "braintree":{"forks_from":"place-jfk","stations":BRAINTREE_BRANCH},
    },
    left_label_segments={"ashmont"},
)
