"""Check visible landmarks in logical ink pixels, independent of the UE camera proof."""
from pathlib import Path
import hashlib
import math
from map_fit import painter, check_registration

# Re-measure after repainting. Each tuple gives a named feature, the world
# sample in metres, the centre read on the painting and a tolerance in px.
SHEET = "94cbcd9d2ed253dd9bf4a46fd9aa37bef5d9168371bfd926457c0a70d27cc4ad"
LANDMARKS = (
    ("kiln", (-63.1, -76.32, 0.2), (977, 403), 17),
    ("noodles", (-36.37, -70.95, 0.2), (1010, 458), 17),
    ("lion dance", (94.21, 142.34, 0), (530, 799), 17),
    ("dock steps", (53.95, 152.48, 0), (472, 724), 17),
    ("south watch", (57.5, 82, 8), (660, 625), 17),
    ("north watch", (57.5, -89, 8), (1106, 561), 17),
    ("southern tower", (105, 104, 0), (665, 790), 17),
    ("white tower", (-153, -9, 0), (771, 315), 17),
    ("scripture tower", (-163, -133, 25), (1091, 207), 17),
    ("crescent tower", (-37, -122, 0), (1136, 452), 17),
    ("academy", (-72, -128, 1), (1173, 377), 17),
    ("gate passage", (53, 0, 0), (906, 640), 17),
    ("rainbow bridge", (0, 0, 2.62), (842, 527), 17),
    ("lower crossing", (-4, -61, 1.3), (1004, 521), 17),
    ("oven lane", (-54, -85.8, 0.2), (1026, 418), 17),
    ("gate square", (71.25, 11.5, 0), (900, 665), 17),
    ("carriage road", (88, 12.6, 0), (904, 677), 17),
    ("net racks", (13, 145, -2.78), (493, 646), 17),
    ("left fork", (13, 157, -2.78), (457, 640), 17),
    ("quay", (26, 147, -2.78), (479, 679), 17),
    ("canal bridge", (51, 136, -2.78), (523, 712), 17),
    ("reed bank", (51, 160, -2.78), (454, 728), 17),
    ("temple court", (-112, -79, 0), (904, 338), 17),
    ("mask well", (-171.7, 3.72, -0.285), (719, 266), 10),
    ("gilded ring", (173.824, 31.65, 14.04), (908, 833), 10),
    ("upper gallery", (73.377, -134.6, 20.52), (1255, 584), 10),
    ("terrace stair", (88, -134.6, 7.56), (1275, 623), 10),
    ("river window", (6.903, -111.42, 3.803), (1171, 505), 10),
    ("north quay", (14, -150, 0), (1245, 503), 10),
)


def verify():
    path = Path(__file__).resolve().parents[1] / "SourceAssets/Handscroll/City.png"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHEET:
        raise ValueError("Match landmarks to the current ink painting before testing")
    check_registration()
    place = painter()
    distances = []
    misses = []
    for name, world, centre, radius in LANDMARKS:
        u, v = place(world)
        at = u*1672/3072, v*941/1728
        error = math.dist(centre, at)
        distances.append(error)
        if error > radius:
            misses.append(f"{name}: {error:.2f} > {radius}")
    if misses:
        raise ValueError("Check painted landmarks: " + ", ".join(misses))
    print(f"{len(distances)} measured features, mean {sum(distances)/len(distances):.2f}, "
          f"largest {max(distances):.2f} on 1672 x 941 ink")


if __name__ == "__main__":
    verify()
