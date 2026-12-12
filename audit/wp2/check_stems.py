"""Compare contour topology immediately before and after stem disambiguation."""
import argparse
from pathlib import Path
import sys

from fontTools.ttLib import TTFont
import pathops

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Generator Tools"))
import font as generator  # noqa: E402


def contour_profile(font, name):
    path = pathops.Path()
    glyf = font["glyf"]
    glyf[name].draw(path.getPen(), glyf)
    simple = pathops.simplify(path)
    return (len(list(path.contours)), len(list(simple.contours)), abs(path.area - simple.area))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    args = parser.parse_args()
    generator.log.disabled = True
    total = 0
    for family, config in generator.FAMILIES.items():
        for source in sorted(args.upstream.glob("Inter-*.ttf")):
            with TTFont(source) as font:
                alternatives = generator.bake_disambiguation_defaults(font)
                generator.apply_optical_anchor(font, generator.FONT_PARAMS["entry_band"],
                                               config.anchor_strength, alternatives)
                cmap = font.getBestCmap()
                names = {
                    cmap[code] for code in generator.STEM_SHIFT_MAP
                    if code in cmap and font["glyf"][cmap[code]].numberOfContours > 0
                }
                before = {name: contour_profile(font, name) for name in sorted(names)}
                generator.apply_stem_shift_disambiguation(font)
                for name, old in before.items():
                    new = contour_profile(font, name)
                    if old[:2] != new[:2] or (old[2] < 1 <= new[2]):
                        print(f"{family} {source.stem} {name}: {old} -> {new}")
                    total += 1
    print(f"Compared {total} font/glyph pairs")


if __name__ == "__main__":
    main()
