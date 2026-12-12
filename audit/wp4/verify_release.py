"""Compare a renamed build with its equivalent EasyType build."""
import argparse
from pathlib import Path
import sys

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wp1"))
from regression import snapshot

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("reference", type=Path)
parser.add_argument("candidate", type=Path)
args = parser.parse_args()
files = sorted((args.candidate / "ttf").glob("EvenType*.ttf"))
assert len(files) == 12
ids = set()
for path in files:
    family, style = path.stem.split("-")
    full_family = "Even Type " + family.removeprefix("EvenType")
    style_label = "Bold Italic" if style == "BoldItalic" else style
    web = args.candidate / "web" / path.with_suffix(".woff2").name
    reference = args.reference / path.name.replace("EvenType", "EasyType")
    with TTFont(path) as ttf, TTFont(web) as woff, TTFont(reference) as old:
        name = ttf["name"]
        assert name.getDebugName(1) == full_family
        assert name.getDebugName(2) == style_label
        assert name.getDebugName(4) == f"{full_family} {style_label}"
        assert name.getDebugName(6) == path.stem
        ids.add(name.getDebugName(3))
        for tag in ("name", "hmtx", "GPOS", "GSUB", "GDEF", "OS/2"):
            assert ttf.reader[tag] == woff.reader[tag], (path, tag)
        for tag in set(old.reader.keys()) - {"head", "name"}:
            assert old.reader[tag] == ttf.reader[tag], (path, tag)
    assert snapshot(reference) == snapshot(path) == snapshot(web), path
assert len(ids) == 12
print("All 12 family/style identities are distinct and all 144 regression cases match.")
