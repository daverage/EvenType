"""Check mark clearance, canonical composition, and representative kerning."""
import argparse
from pathlib import Path

from fontTools.ttLib import TTFont
import uharfbuzz as hb

from verify import layout, stems


def clearance(path, text):
    font = hb.Font(hb.Face(path.read_bytes()))
    base, mark = layout(path, text)
    base_bounds = font.get_glyph_extents(font.get_nominal_glyph(ord(text[0])))
    mark_bounds = font.get_glyph_extents(font.get_nominal_glyph(ord(text[1])))
    return mark_bounds.y_bearing + mark_bounds.height + mark[3] - base_bounds.y_bearing - base[3]


def accent_gap(path):
    with TTFont(path) as font:
        glyf = font["glyf"]
        plain = glyf["a"].getCoordinates(glyf)[0]
        accent = glyf["aacute"].getCoordinates(glyf)[0][len(plain):]
        return min(y for _, y in accent) - max(y for _, y in plain)


def kern(path, text):
    enabled = layout(path, text)
    disabled = layout(path, text, {"kern": False})
    return sum(glyph[1] for glyph in enabled) - sum(glyph[1] for glyph in disabled)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ttf", type=Path)
    parser.add_argument("upstream", type=Path)
    args = parser.parse_args()
    for stem in stems():
        source = args.upstream / f"Inter-{stem.split('-')[1]}.ttf"
        font = args.ttf / f"{stem}.ttf"
        source_gap = clearance(source, "x\u0301")
        gap = clearance(font, "x\u0301")
        assert gap == source_gap, (stem, source_gap, gap)
        assert accent_gap(font) == accent_gap(source), stem
        assert layout(font, "a\u0301") == layout(font, "á"), stem
        pairs = ("AV", "To", "Wa", "Yo")
        values = [kern(font, text) for text in pairs]
        assert values == [kern(source, text) for text in pairs], (stem, values)
        print(f"{stem} x/acute gap={gap} a/acute gap={accent_gap(font)} kerning={dict(zip(pairs, values))}")


if __name__ == "__main__":
    main()
