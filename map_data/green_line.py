"""Hand-placed station coordinates for the Green Line. All stations exactly 55px apart vertically."""
from map_data.lines import Line

MEDFORD_BRANCH = [
    ("place-mdftf","Medford/Tufts",140,60),("place-balsq","Ball Square",140,115),
    ("place-mgngl","Magoun Square",140,170),("place-gilmn","Gilman Square",140,225),
    ("place-esomr","East Somerville",140,280),
]
UNION_BRANCH = [("place-unsqu","Union Square",220,280)]
CENTRAL_TRUNK = [
    ("place-lech","Lechmere",180,335),("place-spmnl","Science Park/West End",180,390),
    ("place-north","North Station",180,445),("place-haecl","Haymarket",180,500),
    ("place-gover","Government Center",180,555),("place-pktrm","Park Street",180,610),
    ("place-boyls","Boylston",180,665),("place-armnl","Arlington",180,720),
    ("place-coecl","Copley",180,775),
]
E_BRANCH = [
    ("place-prmnl","Prudential",80,830),("place-symcl","Symphony",80,885),
    ("place-nuniv","Northeastern University",80,940),("place-mfa","Museum of Fine Arts",80,995),
    ("place-lngmd","Longwood Medical Area",80,1050),("place-brmnl","Brigham Circle",80,1105),
    ("place-fenwd","Fenwood Road",80,1160),("place-mispk","Mission Park",80,1215),
    ("place-rvrwy","Riverway",80,1270),("place-bckhl","Back of the Hill",80,1325),
    ("place-hsmnl","Heath Street",80,1380),
]
BCD_TRUNK = [
    ("place-hymnl","Hynes Convention Center",180,830),
    ("place-kencl","Kenmore",180,885),
]
B_BRANCH = [
    ("place-bland","Blandford Street",60,940),("place-buest","Boston University East",60,995),
    ("place-bucen","Boston University Central",60,1050),("place-amory","Amory Street",60,1105),
    ("place-babck","Babcock Street",60,1160),("place-brico","Packard's Corner",60,1215),
    ("place-harvd","Harvard Avenue",60,1270),("place-grigg","Griggs Street",60,1325),
    ("place-alsgr","Allston Street",60,1380),("place-wrnst","Warren Street",60,1435),
    ("place-wascm","Washington Street",60,1490),("place-sthld","Sutherland Road",60,1545),
    ("place-chswk","Chiswick Road",60,1600),("place-chill","Chestnut Hill Avenue",60,1655),
    ("place-sougr","South Street",60,1710),("place-lake","Boston College",60,1765),
]
C_BRANCH = [
    ("place-smary","Saint Mary's Street",180,940),("place-hwsst","Hawes Street",180,995),
    ("place-kntst","Kent Street",180,1050),("place-stpul","Saint Paul Street",180,1085),
    ("place-cool","Coolidge Corner",180,1140),("place-sumav","Summit Avenue",180,1195),
    ("place-bndhl","Brandon Hall",180,1250),("place-fbkst","Fairbanks Street",180,1305),
    ("place-bcnwa","Washington Square",180,1360),("place-tapst","Tappan Street",180,1415),
    ("place-denrd","Dean Road",180,1470),("place-engav","Englewood Avenue",180,1525),
    ("place-clmnl","Cleveland Circle",180,1580),
]
D_BRANCH = [
    ("place-fenwy","Fenway",300,940),("place-longw","Longwood",300,995),
    ("place-bvmnl","Brookline Village",300,1050),("place-brkhl","Brookline Hills",300,1105),
    ("place-bcnfd","Beaconsfield",300,1160),("place-rsmnl","Reservoir",300,1215),
    ("place-chhil","Chestnut Hill",300,1270),("place-newto","Newton Centre",300,1325),
    ("place-newtn","Newton Highlands",300,1380),("place-eliot","Eliot",300,1435),
    ("place-waban","Waban",300,1490),("place-woodl","Woodland",300,1545),
    ("place-river","Riverside",300,1600),
]
GREEN = Line(
    route_id="Green", color="#00843d",
    segments={
        "central_trunk":{"forks_from":None,"stations":CENTRAL_TRUNK},
        "medford_branch":{"forks_from":"place-lech","stations":MEDFORD_BRANCH},
        "union_branch":{"forks_from":"place-lech","stations":UNION_BRANCH},
        "e_branch":{"forks_from":"place-coecl","stations":E_BRANCH},
        "bcd_trunk":{"forks_from":"place-coecl","stations":BCD_TRUNK},
        "b_branch":{"forks_from":"place-kencl","stations":B_BRANCH},
        "c_branch":{"forks_from":"place-kencl","stations":C_BRANCH},
        "d_branch":{"forks_from":"place-kencl","stations":D_BRANCH},
    },
    left_label_segments={"b_branch","e_branch"},
    branch_options=[
        ("b","B — Boston College",{"central_trunk","medford_branch","union_branch","bcd_trunk","b_branch"}),
        ("c","C — Cleveland Circle",{"central_trunk","medford_branch","union_branch","bcd_trunk","c_branch"}),
        ("d","D — Riverside",{"central_trunk","medford_branch","union_branch","bcd_trunk","d_branch"}),
        ("e","E — Heath Street",{"central_trunk","medford_branch","union_branch","e_branch"}),
    ],
)
