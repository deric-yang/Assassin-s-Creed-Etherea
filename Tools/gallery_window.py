"""Sight from the visitor drum. Run from the project root with Python 3.

Sample eight sequences at the source frequency. Check a strip on both
landing pads, the leading mask and both uprights of the south bay. This
is a geometry test. Look at rendered frames as well, especially the grip,
the camera transition, and the separation between the lions.
"""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
CPP = ROOT / "Source/Bianjing"


def triple(code, label):
    numbers = re.search(r"\b" + label + r"\(([-\d., ]+)\)", code)
    if not numbers:
        raise ValueError("Review camera expression " + label)
    return tuple(map(float, numbers[1].split(',')))


def view():
    # Only the settled eye. Read its position from the game.
    src = (CPP / "RiverAnswer.cpp").read_text("utf-8")
    stage = (CPP / "RiverParade.cpp").read_text("utf-8")
    stance = triple(stage, "Stance")
    eye = triple(src.split("Eye=Stance+")[1], "FVector")
    references = {
        "Tools/bian_mane.py": ("v*1.5,0.,.249*v*v-.247", "Z*(.255+.041*(j%3==0))+Y*.099"),
        "Tools/ferry_dress.py": ("134.08,157.92", "y,6.84),0.,(1.37,1.2,1.42)"),
        "Tools/forks.py": ("158.13,92.47,112.85",),
        "Tools/bian_littoral.py": ("height+.168),.071,.071,.094",),
        "Source/Bianjing/RiverParade.cpp": ("56.,92.,145.,200.,236.,193.,146.,101.,62.",
                                         "9840.+161.*X,14664.", "0.,-132.,0."),
    }
    for name, rules in references.items():
        source = (ROOT / name).read_text("utf-8")
        if not all(rule in source for rule in rules):
            raise ValueError("Review the sightline dimensions in " + name)
    return tuple(a+b for a, b in zip(stance, eye))


def poses():
    frames = json.loads((ROOT / "Content/River/Data/Sun.json").read_text("utf-8"))["frames"]
    if len(frames) != 691:
        raise ValueError("Check the source rate and outgoing pose")
    heights = [56, 92, 145, 200, 236, 193, 146, 101, 62]
    for start in range(0, 16, 2):
        places = [8-abs(j-8) for j in range(start, start+3)]
        for frame, row in enumerate(frames):
            t = frame / 60
            a = max(0., min(1., (t-5.)/.5))
            b = max(0., min(1., (t-8.667)/.433))

            def blend(values):
                i, j, k = [values[n] for n in places]
                return i+(j-i)*a+(k-j)*b

            # Include the moving centre between pads. Both performers traverse
            # exactly this line, with the rear one time-shifted by 79 ms.
            u = 9840.+161.*blend(range(9))
            h = blend(heights)+.3
            yield u, h, (u+row[0], 14664.+row[1], h+row[2])


def check(eye):
    # Two fixed brackets, the rail and the lowest possible flag tip.
    # See bian_mane.ribbons / bian_littoral.railing and ferry_dress.
    x, y, z = eye
    spacing = 2038./13.
    front = 15813.-8.
    cord = 15792.+11.88
    tip = 684.-142.*(.247+.296)
    posts = [9247.+i*spacing for i in range(14)]
    rail_min = side_min = flag_min = 1.e9
    count = 0
    for u, h, head in poses():
        count += 1
        # A 70 cm strip on the near part of the tread at each end of
        # the costume. Bound each interval, including the raised caps.
        for q in (14664.+27., 14532.+33.):
            frac = (y-front)/(y-q)
            lo = x+(u-35.-x)*frac
            hi = x+(u+35.-x)*frac
            cap = any(lo-14. < v < hi+14. for v in posts)
            height = 520.2 if cap else 497.2
            rail_min = min(rail_min, z+(h-z)*frac-height)
        # Flag clearance test uses the bottom of the longest
        # tassel across the whole span instead of gaps between flags.
        hx, hy, hz = head
        flag_min = min(flag_min, tip-(z+(hz+33.-z)*(y-cord)/(y-hy)))
        for px, py in ((u, 14691.), (hx, hy)):
            frac = (y-15811.6)/(y-py)
            left = x+(px-35.-x)*frac
            right = x+(px+35.-x)*frac
            side_min = min(side_min, left-10466.4, 10853.6-right)
    print("eye", eye, "samples", count)
    print("rail %.2f cm, posts %.2f cm, flags %.2f cm" % (rail_min, side_min, flag_min))
    if min(rail_min, side_min, flag_min) <= 0.:
        raise SystemExit("Review the drum position from both ends of the performance")


if __name__ == "__main__":
    check(view())
