"""Export the registered survey and its actual in-game discovery sequence.

Double-click the HTML in Distribution/Films. No local server or third-party
modules. The chart run is a developer recording and stays out of Git.
"""
import argparse
import base64
import json
import re
from pathlib import Path

from ink_index import ART, ROOT, check_size, proof, registered_art, verify

# Indexed by page, not by the order in which the player visits.
SITES = {
    5: "东水门", 13: "望火楼", 24: "月轮塔", 25: "听潮塔", 26: "栖云塔",
    27: "含章塔", 28: "观澜阁", 29: "听风脊", 48: "望禾台", 49: "候潮台", 68: "绮霞台", 69: "丰乐楼",
}


def indices(unit, name):
    source = (ROOT / f"Source/Bianjing/River{unit}.cpp").read_text("utf-8")
    match = re.search(r"\b" + name + r"\[\]\s*=\s*\{([\d, ]+)\}", source)
    if not match:
        raise ValueError("Check discovery order in " + unit)
    return [int(i) for i in match[1].split(",")]


def image(path):
    check_size(path)
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def discoveries(chart):
    report, folder = proof(chart["probe"], "ChartHUD")
    order = indices("EavesCheck", "Places")
    pages = indices("Mist", "Outlooks")
    if sorted(order) != list(range(len(pages))) or set(pages) != set(SITES):
        raise ValueError("Review the viewpoint names for the current layout")
    values = [report[f"covered{i+1}"] for i in range(len(order))]
    labels = ["初入"] + [SITES[pages[i]] for i in order]
    if values != chart["covered"] or report["pages"] != chart["revealed"]:
        raise ValueError("The recording differs from the registered discoveries")
    return [dict(site=name, fog=f"{fraction:.1%}", src=image(folder / f"Atlas{i}.png"))
            for i, (name, fraction) in enumerate(zip(labels, [1.] + values))]


def export(base_only):
    verify()
    data = registered_art()
    frames = [] if base_only else discoveries(data["chart"])
    page = Path(__file__).with_suffix(".html").read_text("utf-8")
    # Only fixed captions and local PNGs. Do not include paths or logs.
    values = dict(view=frames, survey=image(ART/"Survey.png"), ink=image(ART/"City.png"))
    if page.count("/* ATLAS */") != 1:
        raise ValueError("Invalid template")
    page = page.replace("/* ATLAS */", json.dumps(values, ensure_ascii=False).replace("</", "<\\/"))
    target = ROOT / "Distribution/Films" / ("InkStudy.html" if base_only else "BianAtlas.html")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding="utf-8")
    print(f"{target.name}: 2 plates and {len(frames)} recorded pages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-only", action="store_true", help="Compare the two plates in a fresh checkout")
    export(parser.parse_args().base_only)
