"""Compare the twelve full-font builds and their WOFF2 exports with WP6."""
import argparse
from pathlib import Path
import sys

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wp1"))
from regression import snapshot

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("before", type=Path)
parser.add_argument("after", type=Path)
args = parser.parse_args()
paths = sorted(args.before.glob("*.ttf"))
assert len(paths) == 12
for path in paths:
    current = args.after / "ttf" / path.name
    web = args.after / "web" / path.with_suffix(".woff2").name
    assert snapshot(path) == snapshot(current) == snapshot(web), path
    with TTFont(path) as old, TTFont(current) as ttf, TTFont(web) as woff2:
        before, after = old.getBestCmap(), ttf.getBestCmap()
        assert after == woff2.getBestCmap()
        assert after.keys() - before.keys() == {0x0330, 0x0331}
        removed = before.keys() - after.keys()
        assert len(removed) == 37 and all(0xE000 <= cp <= 0xF8FF for cp in removed)
        assert all(before[cp] == after[cp] for cp in before.keys() & after.keys())
        old_glyf, new_glyf = old["glyf"], ttf["glyf"]
        for glyph in old.getGlyphOrder():
            assert old["hmtx"][glyph] == ttf["hmtx"][glyph]
            assert old_glyf[glyph].getCoordinates(old_glyf) == new_glyf[glyph].getCoordinates(new_glyf)
        for tag in ("GPOS", "GSUB", "GDEF", "hmtx", "name"):
            assert ttf.reader[tag] == woff2.reader[tag], (path, tag)
print("144 WP6 shaping and hinted/unhinted raster cases match in TTF and WOFF2.")
