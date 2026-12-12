"""Check candidate outputs against Inter and the accepted WP1 regression fixture."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import unicodedata

from fontTools.ttLib import TTFont
import uharfbuzz as hb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wp1"))
from regression import capture, differences, stems  # noqa: E402


def layout(path, text, features=None):
    font = hb.Font(hb.Face(path.read_bytes()))
    run = hb.Buffer()
    run.add_str(text)
    run.guess_segment_properties()
    hb.shape(font, run, features)
    return [(font.glyph_to_string(info.codepoint), pos.x_advance, pos.x_offset, pos.y_offset)
            for info, pos in zip(run.glyph_infos, run.glyph_positions, strict=True)]


def review_shapes(stage, upstream, exact_cmap, shared_private, double_acute):
    source_sets = []
    for path in sorted(upstream.glob("Inter-*.ttf")):
        with TTFont(path) as font:
            source_sets.append(set(font.getBestCmap()))
    common = set.intersection(*source_sets)
    for stem in stems():
        style = stem.split("-")[1]
        path = stage / "fonts/ttf" / f"{stem}.ttf"
        source_path = upstream / f"Inter-{style}.ttf"
        with TTFont(path) as font, TTFont(source_path) as source:
            advances = font["hmtx"].metrics
            incorrectly_spaced = [
                name for name, (width, _) in source["hmtx"].metrics.items()
                if width == 0 and advances[name][0] != 0
            ]
            assert not incorrectly_spaced, (stem, incorrectly_spaced)
            source_classes = source["GDEF"].table.GlyphClassDef.classDefs
            if double_acute:
                source_classes = {**source_classes, "uni030B": 3}
            assert font["GDEF"].table.GlyphClassDef.classDefs == source_classes, stem
            cmap, source_cmap = font.getBestCmap(), source.getBestCmap()
            if exact_cmap or shared_private or double_acute:
                expected = dict(source_cmap)
                if shared_private:
                    expected = {
                        code: name for code, name in expected.items()
                        if code in common or unicodedata.category(chr(code)) != "Co"
                    }
                if double_acute:
                    expected[0x030B] = "uni030B"
                    assert advances["uni030B"][0] == 0, stem
                assert cmap == expected, stem
            assert advances[cmap[0xA0]] == advances[cmap[0x20]], stem
            assert 0xAD not in cmap, stem
        for text in ("x\u0323\u0301", "x\u0301", "α\u0308\u0301", "б\u0301"):
            old = layout(source_path, text)
            new = layout(path, text)
            assert [g[0] for g in new] == [g[0] for g in old], (stem, text, old, new)
            for upstream_glyph, candidate_glyph in zip(old, new, strict=True):
                if upstream_glyph[1] == 0:
                    assert candidate_glyph[1] == 0, (stem, text, new)
        print(f"{stem} cmap_additions={len(cmap.keys() - source_cmap.keys())} "
              f"cmap_removals={len(source_cmap.keys() - cmap.keys())} "
              f"stacked_marks={layout(path, 'x' + chr(0x323) + chr(0x301))}")


def review_regression(stage, fixture, previous):
    baseline = json.loads(fixture.read_text(encoding="utf-8"))
    candidate = capture(stage / "fonts/ttf", "ttf")
    assert baseline["engines"] == candidate["engines"]
    changes = list(differences(baseline, candidate))
    counts = Counter((case, shaping, bool(raster)) for _, case, shaping, raster in changes)
    print(f"Against WP1: {len(changes)}/144 changed font/case pairs")
    for (case, shaping, raster), count in sorted(counts.items()):
        print(f"  {case}: {count} styles, shaping={shaping}, raster={raster}")
    if previous:
        prior = capture(previous / "fonts/ttf", "ttf")
        incremental = list(differences(prior, candidate))
        print(f"Against {previous.name}: {len(incremental)}/144 changed font/case pairs")
        for font, case, shaping, raster in incremental:
            print(f"  {font} {case} shaping={shaping} raster={','.join(raster)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("upstream", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--exact-cmap", action="store_true")
    parser.add_argument("--shared-private", action="store_true")
    parser.add_argument("--double-acute", action="store_true")
    args = parser.parse_args()
    review_shapes(args.stage, args.upstream, args.exact_cmap, args.shared_private, args.double_acute)
    review_regression(args.stage, Path(__file__).parents[1] / "wp1/evidence/committed-regression.json",
                      args.previous)


if __name__ == "__main__":
    main()
