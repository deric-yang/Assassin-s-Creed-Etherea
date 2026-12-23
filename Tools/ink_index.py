"""Keep the proof, ink and Unreal data together. No third-party modules."""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "Design/Survey/Registration.json"
ART = ROOT / "SourceAssets/Handscroll"
CAMERA = "Source/Bianjing/RiverSurvey.h"
BASIS = (CAMERA, "Source/Bianjing/RiverSpire.h", "Design/city.json",
         "Content/River/Maps/L_Bian.umap", "Content/River/Data/Precincts.json",
         "Content/River/Data/Lofts.json", "Source/Bianjing/RiverHarvestGear.cpp",
         "Source/Bianjing/RiverSpring.cpp", "Source/Bianjing/RiverSpringGear.cpp")
# Reimporting a tower mesh or the gorge keeps the same actor reference.
# The map package by itself would then miss a change in skyline.
def silhouettes():
    stems = ("Precinct", "Falls", "Cloisters", "CloudSpur", "Gorge", "Ridge",
             "TerraceWays", "CaveShell", "CupStream", "CupStudio", "Apricots",
             "HangingFern", "Scree", "TemplePine", "WildAzalea", "RockFern", "Trace")
    towers = tuple(base + part for base in ("Sutra", "Incense", "Tide", "Votive")
                   for part in ("Crown", "Ring"))
    return tuple(sorted(f.relative_to(ROOT).as_posix()
                        for f in (ROOT/"Content/River/Kit").glob("SM_*.uasset")
                        if f.stem[3:].startswith(stems + towers)))

BASIS += silhouettes()
PAINTS = ("City", "Clouds", "Locations", "SwordDance")
BLOB = tuple(f"Content/River/Scroll/T_{name}.uasset" for name in PAINTS)
SOURCE = tuple(f"SourceAssets/Handscroll/{name}.png" for name in (*PAINTS, "Survey"))
FILES = BASIS + SOURCE + BLOB + ("Design/Survey/City.txt",)
PINS = tuple(f"Source/Bianjing/River{unit}.cpp" for unit in ("Atlas", "Mist", "Pilgrims", "RoofIndex", "Scroll", "Verse", "Journal", "Reeds", "Traces"))
PINS += ("Source/Bianjing/RiverScroll.inl", "Content/River/Data/Parcels.json", "Content/River/Data/Reeds.json")


def sha(path):
    data = path.read_bytes()
    if path.suffix in (".h", ".cpp", ".inl", ".json", ".txt"):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def pin_revision():
    # Sites, their district membership and the number of accessible pages
    # change independently of the underlying geometry.
    source = (ROOT / "Source/Bianjing/RiverMode.h").read_text("utf-8")
    count = re.search(r"\bChartPages\s*=\s*(\d+)\s*;", source)
    if not count:
        raise ValueError("Cannot determine the number of chart entries")
    return dict(files={f: sha(ROOT / f) for f in PINS}, locations=int(count[1])-1)


def check_size(path, plate=False):
    with path.open("rb") as f:
        h = f.read(24)
    if not h.startswith(b"\x89PNG\r\n\x1a\n") or h[12:16] != b"IHDR":
        raise ValueError("Expected a PNG")
    w, h = struct.unpack(">II", h[16:24])
    if (plate and (w, h) != (3072, 1728)) or w < 1440 or abs(w/h-16/9) >= .018:
        raise ValueError(f"Unexpected plate size {w} x {h}")
    return [w, h]


def proof(name, kind):
    if not re.fullmatch("heronEaves" + kind + r"[a-zA-Z0-9_-]*", name):
        raise ValueError("Invalid in-game check name")
    folder = ROOT / "Saved/Checks" / name
    report = json.loads((folder/"report.json").read_text(encoding="utf-8-sig"))
    if report["case"] != name or not report["pass"] or report["resets"] or report["null_rhi"]:
        raise ValueError("A passing check with rendering enabled is required")
    return report, folder


def capture(name):
    r, d = proof(name, "Survey")
    if (r["projected"] != pin_revision()["locations"] + 9 or r.get("off_page") or
        r.get("gutter") or not 0 <= r["registration_px"] < 1):
        raise ValueError("Camera axes do not match the map")
    source = d / "Survey.png"
    return dict(probe=name, size=check_size(source, True), points=r["projected"],
                projection_error_px=r["registration_px"], capture=sha(source),
                basis={f: sha(ROOT/f) for f in BASIS})


def stamp(name, reference):
    report, d = proof(name, "ChartHUD")
    fields = sorted(k for k in report if re.fullmatch("covered[0-9]+", k))
    values = [report["covered" + str(i+1)] for i in range(len(fields))]
    if (len(fields) != 10 or values[-1] != 0 or not report["hidden_turns"] or
        any(b >= a for a, b in zip([1.] + values, values))):
        raise ValueError("Missing sequential district discoveries")
    if reference["basis"] != {f: sha(ROOT/f) for f in BASIS}:
        raise ValueError("Re-survey the changed world before accepting this painting")
    pins = pin_revision()
    if (report["pages"] != pins["locations"] or report.get("wrong_region") or
        report.get("checked_hints") != pins["locations"] * (len(fields)+1) or
        report.get("wrong_outskirts") or report.get("covered")):
        raise ValueError("Check site count, marker visibility and district assignments")
    roof = json.loads((ROOT/"Content/River/Data/Lofts.json").read_text("utf-8"))
    paths = len(roof["walks"]) + len(roof["pits"])
    if (report.get("roof_routes") != paths or report.get("trace_checks") != paths * (len(fields)+1) or
        report.get("hidden_roads", 0) < paths):
        raise ValueError("Missing roof discovery check")
    body = dict(version=4, plate=reference, pins=pins, paint_size=check_size(ART/"City.png"),
                chart=dict(probe=name, revealed=report["pages"], covered=values,
                           hidden_turns=report["hidden_turns"], checked_hints=report["checked_hints"],
                           roof_paths=paths,
                           roof_checks=report["trace_checks"]),
                files={f: sha(ROOT/f) for f in FILES})
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_bytes((json.dumps(body, indent=2, ensure_ascii=False)+"\n").encode())


def registered_art():
    record = json.loads(MANIFEST.read_text("utf-8"))
    before = record["files"]
    stale = [f for f in FILES if not (ROOT/f).is_file() or sha(ROOT/f) != before.get(f)]
    stale += sorted(set(before).difference(FILES))
    if stale:
        raise SystemExit("Map inputs changed: " + ", ".join(stale) +
                         ". Follow Docs/Handscroll.md before the next world release.")
    return record


def verify():
    record = registered_art()
    if record.get("pins") != pin_revision():
        raise SystemExit("Map index changed. Review the layout, rebuild and run Tools/survey.ps1 -RefreshPins.")
    print("Map survey, site index, source paintings and imported textures match the recorded revision.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    how = parser.add_mutually_exclusive_group()
    how.add_argument("--capture")
    how.add_argument("--prepare", type=Path)
    how.add_argument("--accepted")
    how.add_argument("--refresh-pins")
    args = parser.parse_args()
    note = ROOT/"QA/SurveyStamp.json"
    if args.capture:
        ref = capture(args.capture)
        note.write_bytes(json.dumps(ref, indent=2).encode())
        print("Survey", ref["size"], "anchors", ref["points"], "max px", ref["projection_error_px"])
    elif args.prepare:
        import shutil
        ref = json.loads(note.read_text("utf-8"))
        if ref != capture(ref["probe"]):
            raise SystemExit("The survey changed. Run Tools/survey.ps1 -Capture.")
        city = ART/"City.png"
        painting = args.prepare.resolve(strict=True)
        check_size(painting)
        if sha(painting) == ref["capture"]:
            raise SystemExit("Choose the ink painting, not the raw 3D survey.")
        if MANIFEST.exists():
            old = json.loads(MANIFEST.read_text("utf-8"))
            if old["plate"]["basis"] != ref["basis"] and sha(painting) == old["files"]["SourceAssets/Handscroll/City.png"]:
                raise SystemExit("Update the painting to reflect the new layout.")
        if painting != city.resolve():
            shutil.copyfile(painting, city)
        shutil.copyfile(ROOT/"Saved/Checks"/ref["probe"]/"Survey.png", ART/"Survey.png")
    elif args.refresh_pins:
        # A clean checkout has the signed-off plate but no local QA folder.
        # Do not allow a new chart pass to approve changes to the actual art.
        record = registered_art()
        stamp(args.refresh_pins, record["plate"])
        verify()
    elif args.accepted:
        ref = json.loads(note.read_text("utf-8"))
        if ref != capture(ref["probe"]) or ref["capture"] != sha(ART/"Survey.png"):
            raise SystemExit("The capture changed since registration.")
        stamp(args.accepted, ref)
        verify()
    else:
        verify()
