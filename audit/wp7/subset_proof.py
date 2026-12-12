"""Make local WOFF2 proofs using the pinned Google Fonts range data."""
import argparse
from pathlib import Path
import re

from fontTools import subset
from fontTools.ttLib import TTFont
import gfsubsets

ROOT = Path(__file__).resolve().parents[2]


def declarations(family):
    metadata = (ROOT / "ofl" / ("eventype" + family.lower()) / "METADATA.pb").read_text()
    return [name for name in re.findall(r'^subsets: "([^"]+)"$', metadata, re.M) if name != "menu"]


def ranges(name):
    # Copy each range before building their union. The gfsubsets expansion
    # helper can update its shared tables when unique_glyphs is false.
    return set(gfsubsets.CodepointsInSubset(name, unique_glyphs=True))


def build(fonts, output):
    output.mkdir(parents=True, exist_ok=True)
    rules = []
    for path in sorted(fonts.glob("EvenType*.ttf")):
        family, style = path.stem.removeprefix("EvenType").split("-")
        for name in declarations(family):
            with TTFont(path, recalcTimestamp=False) as font:
                wanted = ranges(name) & font.getBestCmap().keys()
                options = subset.Options(glyph_names=True, layout_features=["*"])
                builder = subset.Subsetter(options=options)
                builder.populate(unicodes=wanted)
                builder.subset(font)
                assert set(font.getBestCmap()) == wanted, (path.name, name)
                filename = f"{path.stem}-{name}.woff2"
                font.flavor = "woff2"
                font.save(output / filename)
                weight = 700 if "Bold" in style else 400
                posture = "italic" if "Italic" in style else "normal"
                character_ranges = ",".join(f"U+{cp:04X}" for cp in sorted(wanted))
                rules.append(
                    f"@font-face {{font-family:'Even Type {family}';font-weight:{weight};"
                    f"font-style:{posture};src:url('{filename}');unicode-range:{character_ranges};}}"
                )
    (output / "subsets.css").write_text("\n".join(rules) + "\n")
    print(f"{len(rules)} WOFF2 proofs match the declared range intersections.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.fonts, args.output)
