"""Verify publication fonts against the frozen RC2 rendering and name tables."""
import argparse
from pathlib import Path
import sys

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wp1"))
from regression import snapshot

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("rc2", type=Path)
parser.add_argument("release", type=Path)
args = parser.parse_args()
paths = sorted((args.rc2 / "ttf").glob("*.ttf"))
assert len(paths) == 12
for before in paths:
    old_woff = args.rc2 / "web" / before.with_suffix(".woff2").name
    after = args.release / "ttf" / before.name
    new_woff = args.release / "web" / old_woff.name
    assert snapshot(before) == snapshot(old_woff) == snapshot(after) == snapshot(new_woff), before.name
    for left, right in ((before, after), (old_woff, new_woff)):
        with TTFont(left) as old, TTFont(right) as new:
            def names(font):
                return {(r.nameID, r.platformID, r.platEncID, r.langID): r.toUnicode()
                        for r in font["name"].names}
            a, b = names(old), names(new)
            assert a.keys() == b.keys()
            assert {key[0] for key in a if a[key] != b[key]} == {0, 11}, right.name
            assert all(b[key] == value.replace("https://github.com/daverage/EasyType",
                                               "https://github.com/daverage/EvenType")
                       for key, value in a.items())
            assert old.getBestCmap() == new.getBestCmap()
            for tag in ("GPOS", "GSUB", "GDEF", "hmtx"):
                assert old.reader[tag] == new.reader[tag], (right.name, tag)
print("144 RC2 shaping and raster cases match in both formats. Only project URLs in name IDs 0 and 11 change.")
