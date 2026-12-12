"""Check the new EL outline, metrics, encoding and raster in all styles."""
import argparse
import io
from pathlib import Path

from fontTools.ttLib import TTFont
import freetype as ft
import uharfbuzz as hb


def verify(path):
    data = path.read_bytes()
    with TTFont(io.BytesIO(data)) as font:
        cmap = font.getBestCmap()
        capital, small, small_descender, new = (cmap[cp] for cp in (0x041B, 0x043B, 0x052F, 0x052E))
        assert new != small_descender
        assert all(table.cmap.get(0x052E) == new for table in font["cmap"].tables
                   if table.format != 14 and table.isUnicode())
        assert font["GDEF"].table.GlyphClassDef.classDefs[new] == 1
        glyf, widths = font["glyf"], font["hmtx"]
        upper, upper_ends, _ = glyf[capital].getCoordinates(glyf)
        lower, lower_ends, _ = glyf[small].getCoordinates(glyf)
        lower_tick, lower_tick_ends, _ = glyf[small_descender].getCoordinates(glyf)
        new_points, new_ends, _ = glyf[new].getCoordinates(glyf)
        assert new_points[:len(upper)] == list(upper)
        assert new_ends[:len(upper_ends)] == upper_ends
        shift = max(x for x, y in upper if y == 0) - max(x for x, y in lower if y == 0)
        assert new_points[len(upper):] == [(x + shift, y) for x, y in lower_tick[len(lower):]]
        assert [end - len(upper) for end in new_ends[len(upper_ends):]] == [
            end - len(lower) for end in lower_tick_ends[len(lower_ends):]
        ]
        assert glyf[new].yMax == glyf[capital].yMax
        assert glyf[new].yMin == glyf[small_descender].yMin == -320
        advance, left = widths[new]
        assert advance == widths[capital][0] + widths[small_descender][0] - widths[small][0]
        assert left == glyf[new].xMin
        right = advance - glyf[new].xMax
        assert right > 0
        glyph_id = font.getGlyphID(new)

    shaper = hb.Font(hb.Face(data))
    for language in ("itl", "kca"):
        buffer = hb.Buffer()
        buffer.add_str("Ԯԯ")
        buffer.guess_segment_properties()
        buffer.language = language
        hb.shape(shaper, buffer)
        assert buffer.glyph_infos[0].codepoint == glyph_id
        assert buffer.glyph_infos[1].codepoint != glyph_id
        assert buffer.glyph_positions[0].x_advance == advance

    with TTFont(io.BytesIO(data)) as font:
        mark = font.getBestCmap()[0x0329]
        assert font["hmtx"][mark][0] == 0
        assert font["GDEF"].table.GlyphClassDef.classDefs[mark] == 3
        mark_id = font.getGlyphID(mark)
    for text in ("e", "É", "o", "ó", "s", "S"):
        buffer = hb.Buffer()
        buffer.add_str(text + "\u0329")
        buffer.guess_segment_properties()
        buffer.language = "yo"
        hb.shape(shaper, buffer)
        assert any(info.codepoint == mark_id and pos.x_advance == 0
                   for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True))

    face = ft.Face(io.BytesIO(data))
    for size in (12, 16, 24, 48):
        face.set_pixel_sizes(0, size)
        for hint in (0, ft.FT_LOAD_NO_HINTING):
            face.load_glyph(glyph_id, ft.FT_LOAD_RENDER | hint)
            assert any(face.glyph.bitmap.buffer)
            assert face.glyph.bitmap.rows > face.glyph.bitmap_top
    print(f"{path.stem}: advance {advance}, LSB {left}, RSB {right}, descender -320")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", type=Path)
    fonts = sorted(parser.parse_args().fonts.glob("*.ttf"))
    assert len(fonts) == 12
    for path in fonts:
        verify(path)
