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
         "Source/Bianjing/RiverSpring.cpp", "Source/Bianjing/RiverSpringGear.cpp",
         "Source/Bianjing/RiverForkLines.inl", "Content/River/Data/Littoral.json",
         "Content/River/Data/Bailey.json")
# Reimporting a tower mesh or the gorge keeps the same actor reference.
# The map package by itself would then miss a change in skyline.
def silhouettes():
    stems = ("Precinct", "Falls", "Cloisters", "CloudSpur", "Gorge", "Ridge",
             "WesternEscarpment", "EasternEscarpment", "TerraceWays", "CaveShell", "CupStream", "CupStudio", "Apricots",
             "HangingFern", "Headwaters", "OrchardRidge", "Cypress", "SpringGrove",
             "CourtShrine", "Sunward", "CloudHall", "Scree", "TemplePine", "WildAzalea", "RockFern", "Trace",
             "Fork", "Mane", "Ferry", "Punt", "Quay", "GullCanopy", "SailBridges",
             "FishMarket", "FishNet", "WeaverGallery", "TideInn", "RushWorkshop",
             "ScribesCover", "BookCover", "BambooInn", "WheatKitchen", "Dispensary",
             "ReedWest", "ReedEast", "ReedMiddle", "OilNorth", "OilSouth", "Shop1_",
             "Shop2_", "BrewCourt", "MealCourt", "FeltCourt", "InkCourt", "KilnCourt",
             "FlaxCourt", "SilkOven", "ElmNoodles", "BellEnd", "BeaconEnd", "WillowCrown", "PeonyCrown", "Gate", "DyeRoof", "SnowRoof")
    towers = tuple(base + part for base in ("Sutra", "Incense", "Tide", "Votive")
                   for part in ("Crown", "Ring"))
    return tuple(sorted(f.relative_to(ROOT).as_posix()
                        for f in (ROOT/"Content/River/Kit").glob("SM_*.uasset")
                        if f.stem[3:].startswith(stems + towers)))

# The independent cell ledger is part of the city. Include fitted casts
# as well as roof kits so the next survey cannot omit the newer streets.
def streets():
    ledger = "Content/River/Data/Quarters.txt"
    placements = {ledger, "Source/Bianjing/RiverReturnLots.inl"}
    for raw in (ROOT / ledger).read_text("ascii").splitlines():
        row = raw.split()
        if not row or row[0] not in ("bay", "bud") or row[-2] == "1":
            continue
        key = row[1]
        folder = f"Foundry/{key}" if float(row[11]) > 0 else "Kit"
        placements.add(f"Content/River/{folder}/SM_{key}.uasset")
    return tuple(sorted(placements))

BASIS = tuple(dict.fromkeys(BASIS + silhouettes() + streets()))
PAINTS = ("City", "Clouds", "Locations", "SwordDance")
BLOB = tuple(f"Content/River/Scroll/T_{name}.uasset" for name in PAINTS)
SOURCE = tuple(f"SourceAssets/Handscroll/{name}.png" for name in (*PAINTS, "Survey"))
FILES = BASIS + SOURCE + BLOB + ("Design/Survey/City.txt",)
PINS = tuple(f"Source/Bianjing/River{unit}.cpp" for unit in ("Atlas", "Mist", "Pilgrims", "RoofIndex", "Scroll", "Verse", "Journal", "Reeds", "Traces"))
PINS += ("Source/Bianjing/RiverInk.inl", "Source/Bianjing/RiverInkRegister.inl", "Source/Bianjing/RiverRoofIndex.inl",
         "Source/Bianjing/RiverScroll.inl", "Content/River/Data/Parcels.json", "Content/River/Data/Reeds.json")
PINS += ("Source/Bianjing/RiverAtlas.h", "Source/Bianjing/RiverLotusRow.inl",
         "Source/Bianjing/RiverDoorway.h", "Source/Bianjing/RiverDoorway.cpp",
         "Source/Bianjing/RiverTradeDoors.inl", "Content/River/Scroll/T_TwoLeaves.uasset",
         "Design/Survey/FoldedPlan.png", "Design/Survey/TwoLeaves.json",
         "SourceAssets/Handscroll/TwoLeaves.png", "Tools/folded_survey.py")

PINS += ("Design/Survey/FourHalls.json","Design/Survey/FourHalls.png",
         "Design/Survey/FourHallsAsBuilt.png","Tools/fengle_survey.py",
         "SourceAssets/Handscroll/FourHalls.png","Content/River/Scroll/T_FourHalls.uasset")


def sha(path):
    data = path.read_bytes()
    if path.suffix in (".h", ".cpp", ".inl", ".json", ".txt"):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def pin_revision():
    # Sites, their district membership and the number of accessible pages
    # change independently of the underlying geometry.
    folded = json.loads((ROOT/"Design/Survey/TwoLeaves.json").read_bytes())
    if (folded["painting"] != sha(ART / "TwoLeaves.png") or
        folded["drawing"] != sha(ROOT / "Design/Survey/FoldedPlan.png")):
        raise ValueError("Check the undercroft/third floor plan and corresponding art")
    house = json.loads((ROOT/"Design/Survey/FourHalls.json").read_bytes())
    if (house["painting"] != sha(ART / "FourHalls.png") or
        house["survey"] != sha(ROOT / "Design/Survey/FourHalls.png") or
        house["installed"] != sha(ROOT / "Design/Survey/FourHallsAsBuilt.png") or
        house["pages"] != [76,77,78,79]):
        raise ValueError("Review all four plans for the upper rooms")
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
    if not r.get("street_batches") or not r.get("street_objects"):
        raise ValueError("The survey camera must include streamed streets")
    source = d / "Survey.png"
    return dict(probe=name, size=check_size(source, True), points=r["projected"],
                batches=r["street_batches"], placements=r["street_objects"],
                projection_error_px=r["registration_px"], capture=sha(source),
                basis={f: sha(ROOT/f) for f in BASIS})


def stamp(name, reference):
    report, d = proof(name, "ChartHUD")
    fields = sorted(k for k in report if re.fullmatch("covered[0-9]+", k))
    values = [report["covered" + str(i+1)] for i in range(len(fields))]
    if (len(fields) != 12 or values[-1] != 0 or not report["hidden_turns"] or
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


def posed_survey(previous, ref):
    """Keep a painting after a cast turn, but never after a footprint change."""
    prior = json.loads(MANIFEST.read_text("utf-8"))
    cast = "Source/Bianjing/RiverSpring.cpp"
    if sha(previous) != prior["plate"]["basis"][cast]:
        raise ValueError("Need the exact previous Spring source for comparison")
    changed = {k for k in FILES if sha(ROOT/k) != prior["files"].get(k)}
    if set(prior["files"]) != set(FILES) or changed != {cast}:
        raise ValueError("The earlier survey must agree in every other respect")
    # Only a literal yaw of a person may change. World coordinates, yaw of
    # buildings, occupations, scales, path lengths and headings stay locked.
    yaw = re.compile(r'(?m)^([ \t]*(?:Face=)?Guest\(TEXT\("\w+"\),TEXT\("\w+"\),'
                     r'[+-]?[\d.]+,[+-]?[\d.]+,)[+-]?\d+(?:\.\d*)?(?=,)')
    def placed(path):
        return yaw.subn(r"\1<facing>", path.read_text("utf-8"))
    if placed(previous) != placed(ROOT/cast):
        raise ValueError("More than a facing angle changed. Redraw from the new survey.")
    if (ref != capture(ref["probe"]) or ref["probe"] == prior["plate"]["probe"] or
            ref["size"] != prior["plate"]["size"] or ref["points"] != prior["plate"]["points"]):
        raise ValueError("Run a new survey using the same camera and control points")
    return ref


def paving_survey(receipt, ref):
    """A material-only change to the ferry paving, recorded by punt_stone.py."""
    prior = json.loads(MANIFEST.read_text("utf-8"))
    log = json.loads(receipt.read_text("utf-8"))
    level = "Content/River/Maps/L_Bian.umap"
    changed = {k for k in FILES if sha(ROOT/k) != prior["files"].get(k)}
    if set(prior["files"]) != set(FILES) or changed != {level} or prior["pins"] != pin_revision():
        raise ValueError("Only the existing map package may differ after dressing")
    base = prior["plate"]
    if (log["level"] != level or log["piece"] != "/Game/River/Kit/SM_PuntWalk" or
            log["probe"] != base["probe"] or base["basis"][level] != log["before"] or
            ref["basis"][level] != log["after"] or log["old"].count("M_Grey") != 1 or
            log["new"] != ["M_PilgrimStone" if x == "M_Grey" else x for x in log["old"]]):
        raise ValueError("Expected the editor record of one change of paving material")
    if (ref != capture(ref["probe"]) or ref["probe"] == base["probe"] or
            ref["size"] != base["size"] or ref["points"] != base["points"]):
        raise ValueError("Recapture and compare the new paving before updating the proof")
    return ref


def gallery_survey(receipt, ref):
    """Preserve an approved painting for a measured repair under the same eaves."""
    from landing_fit import check, joinery_signature
    prior = json.loads(MANIFEST.read_text("utf-8"))
    record = json.loads(receipt.read_text("utf-8"))
    part = "Content/River/Kit/SM_ManeGallery.uasset"
    old = prior["plate"]
    if (set(prior["files"]) != set(FILES) or prior["pins"] != pin_revision() or
            {k for k in FILES if sha(ROOT/k) != prior["files"][k]} != {part}):
        raise ValueError("Only the two landings in the existing gallery can differ")
    if (ref != capture(ref["probe"]) or ref["probe"] == old["probe"] or
            ref["size"] != old["size"] or ref["points"] != old["points"]):
        raise ValueError("Recapture and inspect the court from the same survey camera")
    if record["piece"] != part or sha(ROOT/"Design/layout.json") != record["layout"]:
        raise ValueError("Unexpected gallery or collision layout")
    for plate, mark in ((old, record["prior"]), (ref, record["dressed"])):
        if plate["probe"] != mark["probe"] or plate["basis"][part] != mark["asset"]:
            raise ValueError("Gallery receipt and measured survey differ")
    imported = json.loads((ROOT/"QA/kit_import.json").read_text("utf-8"))["ManeGallery"]
    if (imported["source"] != "SourceAssets/Architecture/SM_ManeGallery.glb" or
            imported["sha256"] != record["dressed"]["source"] or
            sha(ROOT/imported["source"]) != imported["sha256"] or
            list(joinery_signature()) != record["outside"]):
        raise ValueError("Check the source mesh and the unchanged roof and exterior")
    check()
    return ref


def well_survey(receipt, ref):
    """Check the one measured repair at the well, never a new footprint."""
    from quarter_plan import Ward
    from pale_yards import waylights
    from shadow_lane import lend
    ledger = "Content/River/Data/Quarters.txt"
    approved = ROOT / "Design/Survey/TwelfthStudy/Well.json"
    if receipt.resolve(strict=True) != approved.resolve(strict=True):
        raise ValueError("Use the reviewed receipt for the twelfth survey")
    record = json.loads(approved.read_text("utf-8"))
    old = json.loads(MANIFEST.read_text("utf-8"))
    base = old["plate"]
    key = "SourceAssets/Handscroll/Survey.png"
    if (sha(MANIFEST) != record["registration"] or old["pins"] != pin_revision() or
            base["capture"] != sha(approved.parent/"Survey.png") or
            base["capture"] != old["files"][key] or base["probe"] == ref["probe"] or
            ref != capture(ref["probe"]) or
            any(ref[k] != base[k] for k in ("size", "points", "projection_error_px"))):
        raise ValueError("Need the previous city, controls and the matching new overhead")
    for plate, stage in ((base, "prior"), (ref, "repaired")):
        if any(plate[k] != record[stage][k] for k in ("probe", "batches", "placements", "capture")):
            raise ValueError("Survey and approved well study differ")
    if not set(old["files"]) <= set(FILES):
        raise ValueError("Old survey keys missing")
    # Both the previous bytes and the newly reviewed bytes are fixed.
    # No blanket exemption for revised casts, materials or the terrain.
    diff = {}
    for k in FILES:
        new, was = sha(ROOT/k), old["files"].get(k)
        if new != was:
            diff[k] = [was, new]
    if diff != record["delta"]:
        raise ValueError("The survey contains other changes")
    # Reconstruct the previous ledger exactly. This includes all movement
    # surfaces, rooms, streets and the complete silhouette of the city.
    text = (ROOT/ledger).read_text("ascii")
    for layer, draw, prior in ((1, waylights, []), (2, lend, record["previous_gate"])):
        w = Ward()
        w.enter(layer)
        draw(w)
        for line in w.rows:
            if not line.startswith("#") and line.split()[-2] != str(layer):
                raise ValueError("Wrong layer at the stair")
        now = "".join(line+"\n" for line in w.rows)
        if text.count(now) != 1:
            raise ValueError("Unexpected fittings in the workshop or entry")
        text = text.replace(now, "".join(line+"\n" for line in prior))
    if hashlib.sha256(text.encode("ascii")).hexdigest() != base["basis"][ledger]:
        raise ValueError("Check the rest of the streets before updating the survey")
    return ref


def house_changes(previous,current):
    from collections import Counter
    from math import isfinite
    before=Counter(previous.read_text("ascii").splitlines())
    after=Counter(current.read_text("ascii").splitlines())
    counts={}
    for key,group in (("removed",before-after),("added",after-before)):
        by_kind=Counter()
        for line,amount in group.items():
            fields=line.split()
            if len(fields)<5 or fields[0] not in ("bay","box","lamp"):
                raise ValueError("Repaint a change outside the fittings of the five halls")
            x,y,z=map(float,fields[2:5])
            if not (61<=x<=115 and -160<=y<=-109 and 7.55<=z<24.84 and
                    all(map(isfinite,(x,y,z)))):
                raise ValueError("A changed placement extends beyond the approved interior")
            by_kind[fields[0]]+=amount
        counts[key]=dict(sorted(by_kind.items()))
    return counts


def halls_survey(receipt,ref):
    """Register the four plans with the current city after an indoor refit."""
    from fengle_survey import verify as verify_plans
    approved=ROOT/"Design/Survey/TwelfthStudy/Halls.json"
    if receipt.resolve(strict=True)!=approved.resolve(strict=True):
        raise ValueError("Use the reviewed overhead comparison and room plans")
    record=json.loads(approved.read_bytes())
    prior=json.loads(MANIFEST.read_bytes())
    before=prior["plate"]
    ledger="Content/River/Data/Quarters.txt"
    draft=approved.parent/"BeforeHalls.txt"
    image=approved.parent/"BeforeHalls.png"
    if (record["registration"]!=sha(MANIFEST) or before["capture"]!=sha(image) or
        sha(image)!=sha(ART/"Survey.png") or before["basis"][ledger]!=sha(draft) or
        ref!=capture(ref["probe"]) or before["probe"]==ref["probe"] or
        ref["capture"]!=record["reviewed"] or before["size"]!=ref["size"] or
        ref["points"]!=before["points"]+3 or prior["pins"]["locations"]!=76 or
        pin_revision()["locations"]!=79 or ref["projection_error_px"]>=1.):
        raise ValueError("Check both captures, three added addresses and the hall ledger")
    delta=house_changes(draft,ROOT/ledger)
    if delta!=record["counts"] or verify_plans()!=record["plans"]:
        raise ValueError("Recheck the guest rooms and the surveyed approaches")
    a,b=before["basis"],ref["basis"]
    if set(a)-set(b) or sorted(k for k in a if a[k]!=b[k])!=record["revised"]:
        raise ValueError("A previous street, building or camera changed")
    # New static pieces have to appear in the approved room placements.
    new=set(b)-set(a)
    for line in (ROOT/ledger).read_text("ascii").splitlines():
        if not line.startswith(("bay ","bud ")):continue
        row=line.split()
        sub="Foundry/"+row[1] if float(row[11])>0 else "Kit"
        asset=f"Content/River/{sub}/SM_{row[1]}.uasset"
        if asset in new:
            x,y,z=map(float,row[2:5])
            if not (61<=x<=115 and -160<=y<=-109 and 7.55<=z<24.84):
                raise ValueError("An interior fitting is also in a different district")
    if {k:b[k] for k in sorted(new)}!=record["added_assets"] or any(
        b[k]!=value for k,value in record["updated_assets"].items()):
        raise ValueError("The reviewed interior mesh set changed")
    if any(prior["files"][s]!=sha(ROOT/s) for s in (*SOURCE,*BLOB)):
        raise ValueError("Changed exterior painting or survey")
    return ref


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
    from map_fit import check_registration
    check_registration()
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
    minor = parser.add_mutually_exclusive_group()
    minor.add_argument("--prior-paving", type=Path,
                       help="After a new survey and visual review, check the editor paving receipt")
    minor.add_argument("--prior-cast", type=Path,
                        help="After a fresh survey and visual check, verify that only cast yaw changed")
    minor.add_argument("--prior-gallery", type=Path,
                       help="Verify the two landing joints against the previous exterior and a fresh survey")
    minor.add_argument("--prior-well", type=Path,
                       help="Check the measured twelfth-survey repair against the previous city")
    minor.add_argument("--prior-halls",type=Path,
                       help="Check the new indoor plans against the earlier rooftop survey")
    args = parser.parse_args()
    receipt = args.prior_cast or args.prior_paving or args.prior_gallery or args.prior_well or args.prior_halls
    if receipt and not args.refresh_pins:
        parser.error("A prior survey check requires --refresh-pins")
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
        if receipt:
            check = (halls_survey if args.prior_halls else
                     well_survey if args.prior_well else
                     posed_survey if args.prior_cast else
                     paving_survey if args.prior_paving else gallery_survey)
            ref = check(receipt, json.loads(note.read_text("utf-8")))
            # Keep the last artwork and replace only its orthographic proof.
            proof_img = ART/"Survey.png"
            original = proof_img.read_bytes()
            try:
                proof_img.write_bytes((ROOT/"Saved/Checks"/ref["probe"]/"Survey.png").read_bytes())
                stamp(args.refresh_pins, ref)
            except BaseException:
                proof_img.write_bytes(original)
                raise
        else:
            stamp(args.refresh_pins, registered_art()["plate"])
        verify()
    elif args.accepted:
        ref = json.loads(note.read_text("utf-8"))
        if ref != capture(ref["probe"]) or ref["capture"] != sha(ART/"Survey.png"):
            raise SystemExit("The capture changed since registration.")
        stamp(args.accepted, ref)
        verify()
    else:
        verify()
