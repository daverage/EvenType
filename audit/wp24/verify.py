"""Verify compatibility changes against accepted WP2 fonts."""
import argparse
import json
from pathlib import Path
import sys
import unicodedata

import freetype as ft
from fontTools.ttLib import TTFont
import uharfbuzz as hb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wp1"))
from regression import capture, differences, stems  # noqa: E402


def shape(font, text, features=None):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, features)
    return [
        (info.codepoint, info.cluster, pos.x_advance, pos.y_advance, pos.x_offset, pos.y_offset)
        for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)
    ]


def verify_enclosures(baseline, candidate, allow_stress=False):
    original = hb.Font(hb.Face(baseline.read_bytes()))
    corrected = hb.Font(hb.Face(candidate.read_bytes()))
    with TTFont(baseline) as before, TTFont(candidate) as after:
        for code in (0x0488, 0x0489):
            char = chr(code)
            name = before.getBestCmap()[code]
            assert after.getBestCmap()[code] == name
            assert unicodedata.category(char) == "Me"
            old_gdef = before["GDEF"].table
            new_gdef = after["GDEF"].table
            assert old_gdef.GlyphClassDef.classDefs.get(name, 0) == 0
            assert new_gdef.GlyphClassDef.classDefs[name] == 3
            assert before["hmtx"][name] == after["hmtx"][name]
            assert after["hmtx"][name][0] == 0
            for font in (before, after):
                glyf = font["glyf"]
                if font is before:
                    original_contours = glyf[name].getCoordinates(glyf)
                else:
                    assert glyf[name].getCoordinates(glyf) == original_contours
            assert all(name in coverage.glyphs for coverage in new_gdef.MarkGlyphSetsDef.Coverage)
            for prefix in ("", "А", "Та", "҂а", "А\u0485", "А\u0301", "1"):
                for suffix in ("", "Т", "Я", "А\u0485", "2/3"):
                    text = prefix + char + suffix
                    for features in ({}, {"kern": False}, {"frac": True}):
                        old = shape(original, text, features)
                        new = shape(corrected, text, features)
                        if allow_stress:
                            marks = {original.get_nominal_glyph(code) for code in (0x0301, 0x0485)}
                            old = [glyph[:4] if glyph[0] in marks else glyph for glyph in old]
                            new = [glyph[:4] if glyph[0] in marks else glyph for glyph in new]
                        assert old == new, (text, features)


def verify_digraph(baseline, candidate):
    code = 0x01C4
    original = hb.Font(hb.Face(baseline.read_bytes()))
    corrected = hb.Font(hb.Face(candidate.read_bytes()))
    assert original.get_nominal_glyph(code) is None
    source = shape(corrected, unicodedata.normalize("NFKD", chr(code)))
    assert len(source) == 2
    run = shape(corrected, chr(code))
    assert len(run) == 1 and run[0][0] == corrected.get_nominal_glyph(code)
    assert run[0][2] == sum(glyph[2] for glyph in source)
    with TTFont(candidate) as font:
        glyf = font["glyf"]
        expected = []
        origin = 0
        for glyph_id, _, advance, _, x_offset, y_offset in source:
            name = font.getGlyphName(glyph_id)
            points, _, _ = glyf[name].getCoordinates(glyf)
            left = font["hmtx"][name][1] - min(x for x, _ in points)
            expected.extend((x + origin + x_offset + left, y + y_offset) for x, y in points)
            origin += advance
        name = font.getBestCmap()[code]
        assert list(glyf[name].getCoordinates(glyf)[0]) == expected
    face = ft.Face(str(candidate))
    for ppem in (12, 16, 24, 48):
        face.set_pixel_sizes(0, ppem)
        for flags in (ft.FT_LOAD_RENDER, ft.FT_LOAD_RENDER | ft.FT_LOAD_NO_HINTING):
            face.load_char(chr(code), flags)
            assert any(face.glyph.bitmap.buffer)


def verify_stress(baseline, candidate):
    previous = hb.Font(hb.Face(baseline.read_bytes()))
    current = hb.Font(hb.Face(candidate.read_bytes()))
    with TTFont(candidate) as font:
        mark_name = font.getBestCmap()[0x0301]
        for cyrillic, latin in zip("аеоуАЕО", "aeoyAEO", strict=True):
            text = cyrillic + "\u0301"
            old = shape(previous, text)
            new = shape(current, text)
            assert len(old) == len(new) == 2
            assert old[0] == new[0]
            assert old[1][:4] == new[1][:4] and new[1][2] == 0
            assert old[1][4:] == (0, 0)
            assert new == shape(current, text, {"mark": True})
            assert new != shape(current, text, {"mark": False})

            # The attached mark uses the same coordinates as the Latin donor,
            # independent of the two letters' advance widths.
            cmap = font.getBestCmap()
            target, donor = (cmap[ord(char)] for char in (cyrillic, latin))
            glyf = font["glyf"]
            assert glyf[target].getCoordinates(glyf) == glyf[donor].getCoordinates(glyf)
            matches = []
            for lookup in font["GPOS"].table.LookupList.Lookup:
                if lookup.LookupType != 4:
                    continue
                for table in lookup.SubTable:
                    if mark_name not in table.MarkCoverage.glyphs:
                        continue
                    mark = table.MarkArray.MarkRecord[table.MarkCoverage.glyphs.index(mark_name)]
                    base_anchors = table.BaseArray.BaseRecord
                    coverage = table.BaseCoverage.glyphs
                    base = base_anchors[coverage.index(target)].BaseAnchor[mark.Class]
                    reference = base_anchors[coverage.index(donor)].BaseAnchor[mark.Class]
                    assert (base.XCoordinate, base.YCoordinate) == (reference.XCoordinate, reference.YCoordinate)
                    matches.append((base.XCoordinate - mark.MarkAnchor.XCoordinate - new[0][2],
                                    base.YCoordinate - mark.MarkAnchor.YCoordinate))
            assert new[1][4:] in matches
            base_bounds = current.get_glyph_extents(new[0][0])
            mark_bounds = current.get_glyph_extents(new[1][0])
            assert mark_bounds.y_bearing + mark_bounds.height + new[1][5] > base_bounds.y_bearing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("fonts", type=Path)
    parser.add_argument("--digraph", action="store_true")
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    for stem in stems():
        original = args.reference / f"{stem}.ttf"
        candidate = args.fonts / "ttf" / f"{stem}.ttf"
        verify_enclosures(original, candidate, args.stress)
        if args.digraph:
            verify_digraph(original, candidate)
        if args.stress:
            verify_stress(original, candidate)
        print(f"{stem}: zero advance, mark contours and 210 contextual shaping checks agree")
    fixture = Path(__file__).resolve().parents[1] / "wp2/evidence/final-regression.json"
    before = json.loads(fixture.read_text())
    after = capture(args.fonts / "ttf", "ttf")
    web = capture(args.fonts / "web", "woff2")
    assert before["engines"] == after["engines"] == web["engines"]
    changed = list(differences(before, after))
    assert not changed, changed
    assert not list(differences(after, web))
    print("144 HarfBuzz and FreeType cases match WP2 and the decoded WOFF2 candidate")
    if args.digraph:
        print("U+01C4 matches DŽ in outline geometry and advance, and renders at 12–48 ppem")
    if args.stress:
        print("All seven Cyrillic vowels use the matching donor's acute anchor with positive clearance")


if __name__ == "__main__":
    main()
