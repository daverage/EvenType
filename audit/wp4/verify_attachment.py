"""Verify the Cyrillic and Latin above-mark positioning changes."""
import argparse
from pathlib import Path

from fontTools.ttLib import TTFont
import uharfbuzz as hb

CYRILLIC = (("я", "\u0301", "ru"), ("я", "\u0301", "uk"), ("я", "\u0300", "bg"),
            ("ъ", "\u0300", "bg"), ("Ю", "\u0306", "kca"), ("я", "\u0306", "kca"))
LATIN = tuple((base, mark, language)
              for bases, marks, language in (("ɅɤƲʋ", "\u0300\u0301\u0302", "gov"),
                                             ("Ʌɤ", "\u030b", "dnj"))
              for base in bases for mark in marks)


def shape(font, text, language, features):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    buffer.language = language
    hb.shape(font, buffer, features)
    return buffer.glyph_infos, buffer.glyph_positions


def verify(path, sequences, reference=None):
    font = hb.Font(hb.Face(path.read_bytes()))
    old = hb.Font(hb.Face(reference.read_bytes())) if reference else None
    with TTFont(path) as tt:
        cmap, glyf = tt.getBestCmap(), tt["glyf"]
        for base, mark, language in sequences:
            infos, positions = shape(font, base + mark, language, {})
            disabled, disabled_positions = shape(font, base + mark, language, {"mark": False})
            assert len(infos) == len(disabled) == 2
            assert infos[1].codepoint == tt.getGlyphID(cmap[ord(mark)])
            assert positions[1].x_advance == disabled_positions[1].x_advance == 0
            assert positions[0].x_advance == disabled_positions[0].x_advance
            assert positions[1].y_offset != disabled_positions[1].y_offset
            if old:
                _, old_positions = shape(old, base + mark, language, {})
                assert old_positions[0].x_advance == positions[0].x_advance
                assert old_positions[1].y_offset != positions[1].y_offset
            assert positions[1].y_offset + glyf[cmap[ord(mark)]].yMin > glyf[cmap[ord(base)]].yMax


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--latin", action="store_true")
    args = parser.parse_args()
    files = sorted(args.fonts.glob("*.ttf"))
    assert len(files) == 12
    sequences = LATIN if args.latin else CYRILLIC
    for font in files:
        verify(font, sequences, args.reference / font.name if args.reference else None)
    print(f"{len(sequences)} above-mark sequences pass in all twelve styles.")
