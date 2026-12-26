"""Check visible landmarks in logical ink pixels, independent of the UE camera proof."""
from pathlib import Path
import hashlib
import math
from map_fit import painter, check_registration

# Re-measure after repainting. Each tuple gives a named feature, the world
# sample in metres, the centre read on the painting and a tolerance in px.
SHEET = "a0197ceeee8608ad637b1b3baa371c1acd1f8084fef0ed605abf6a8040118a8f"
LANDMARKS = (
    ("kiln", (-63.1, -76.32, 0.2), (976, 398), 17),
    ("noodles", (-36.37, -70.95, 0.2), (1009, 458), 17),
    ("lion dance", (94.21, 142.34, 0), (534, 797), 17),
    ("dock steps", (53.95, 152.48, 0), (473, 728), 17),
    ("south watch", (57.5, 82, 8), (660, 635), 17),
    ("north watch", (57.5, -89, 8), (1095, 565), 17),
    ("southern tower", (105, 104, 0), (665, 789), 17),
    ("white tower", (-153, -9, 0), (778, 317), 17),
    ("scripture tower", (-163, -133, 25), (1098, 205), 17),
    ("crescent tower", (-37, -122, 0), (1139, 455), 17),
    ("academy", (-72, -128, 1), (1180, 386), 17),
    ("gate passage", (53, 0, 0), (905, 639), 17),
    ("rainbow bridge", (0, 0, 2.62), (840, 523), 17),
    ("lower crossing", (-4, -61, 1.3), (1006, 519), 17),
    ("oven lane", (-54, -85.8, 0.2), (1022, 423), 17),
    ("gate square", (71.25, 11.5, 0), (900, 666), 17),
    ("carriage road", (88, 12.6, 0), (901, 679), 17),
    ("net racks", (13, 145, -2.78), (492, 644), 17),
    ("left fork", (13, 157, -2.78), (456, 650), 17),
    ("quay", (26, 147, -2.78), (477, 679), 17),
    ("canal bridge", (51, 136, -2.78), (523, 714), 17),
    ("reed bank", (51, 160, -2.78), (450, 730), 17),
    ("temple court", (-112, -79, 0), (911, 352), 17),
    ("mask well", (-171.7, 3.72, -0.285), (677, 267), 10),
    ("gilded ring", (173.824, 31.65, 14.04), (908, 834), 10),
    ("upper gallery", (73.377, -134.6, 20.52), (1263, 606), 10),
    ("terrace stair", (88, -134.6, 7.56), (1295, 659), 10),
    ("river window", (6.903, -111.42, 3.803), (1173, 499), 10),
    ("north quay", (14, -150, 0), (1249, 490), 10),
    ("music room", (74.14, -152, 16.20), (1303, 611), 10),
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
