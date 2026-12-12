"""Verify the new below marks in each family and style."""
import argparse
from pathlib import Path
import unicodedata

from fontTools.ttLib import TTFont
import uharfbuzz as hb


def check(path, codes):
    font = hb.Font(hb.Face(path.read_bytes()))
    with TTFont(path) as tt:
        cmap, glyf = tt.getBestCmap(), tt["glyf"]
        for code, donor in codes:
            mark = cmap[code]
            assert tt["hmtx"][mark][0] == 0
            assert tt["GDEF"].table.GlyphClassDef.classDefs[mark] == 3
            coords, ends, _ = glyf[mark].getCoordinates(glyf)
            donor_coords, donor_ends, _ = glyf[cmap[donor]].getCoordinates(glyf)
            shift = max(y for _, y in coords) - max(y for _, y in donor_coords)
            assert ends == donor_ends
            assert list(coords) == [(x, y + shift) for x, y in donor_coords]
            for text in ("a", "A", "e", "o", "u", "ó"):
                buf = hb.Buffer()
                buf.add_str(text + chr(code))
                buf.guess_segment_properties()
                hb.shape(font, buf)
                mark_id = tt.getGlyphID(mark)
                composed = unicodedata.normalize("NFC", text + chr(code))
                if len(composed) == 1 and ord(composed) in cmap:
                    assert [info.codepoint for info in buf.glyph_infos] == [tt.getGlyphID(cmap[ord(composed)])]
                    continue
                base, accent = buf.glyph_positions
                assert buf.glyph_infos[-1].codepoint == mark_id
                assert accent.x_advance == accent.y_advance == 0
                assert accent.y_offset + glyf[mark].yMax < 0
                fallback = hb.Buffer()
                fallback.add_str(text + chr(code))
                fallback.guess_segment_properties()
                hb.shape(font, fallback, {"mark": False})
                assert accent.x_offset != fallback.glyph_positions[-1].x_offset
                assert base.x_advance == fallback.glyph_positions[0].x_advance


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", type=Path)
    parser.add_argument("--macron-only", action="store_true")
    args = parser.parse_args()
    codes = [(0x0331, 0x0304)]
    if not args.macron_only:
        codes.append((0x0330, 0x0303))
    paths = sorted(args.fonts.glob("*.ttf"))
    assert len(paths) == 12
    for path in paths:
        check(path, codes)
    print(f"{len(codes)} combining below marks pass in all twelve styles.")
