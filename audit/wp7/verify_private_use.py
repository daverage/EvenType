"""Show that only PUA mappings change in the isolated cleanup build."""
import argparse
import csv
from pathlib import Path

from fontTools.ttLib import TTFont

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("before", type=Path)
parser.add_argument("after", type=Path)
args = parser.parse_args()
with Path(__file__).with_name("private-use.tsv").open() as file:
    aliases = {int(row["codepoint"][2:], 16): row["glyph"] for row in csv.DictReader(file, delimiter="\t")}
paths = sorted(args.before.glob("*.ttf"))
assert len(paths) == 12
for path in paths:
    with TTFont(path) as before, TTFont(args.after / path.name) as after:
        cmap = before.getBestCmap()
        assert all(cmap[cp] == name for cp, name in aliases.items()), path
        assert after.getBestCmap() == {cp: name for cp, name in cmap.items() if cp not in aliases}
        assert before.getGlyphOrder() == after.getGlyphOrder()
        for tag in ("GSUB", "GPOS", "GDEF", "glyf", "hmtx"):
            assert before.reader[tag] == after.reader[tag], (path.name, tag)
print(f"Removed {len(aliases)} PUA aliases from each style. Outlines, metrics and layout tables are unchanged.")
