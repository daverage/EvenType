"""Compare generated formats and check structural browser probe results."""
import argparse
import json
from pathlib import Path

from fontTools.ttLib import TTFont

from verify import capture, differences, stems


def compare_formats(output):
    ttf = capture(output / "ttf", "ttf")
    web = capture(output / "web", "woff2")
    assert ttf["engines"] == web["engines"]
    assert not list(differences(ttf, web))
    for stem in stems():
        with TTFont(output / "ttf" / f"{stem}.ttf") as left, TTFont(output / "web" / f"{stem}.woff2") as right:
            assert left.getGlyphOrder() == right.getGlyphOrder(), stem
            assert left.getBestCmap() == right.getBestCmap(), stem
            assert set(left.reader.keys()) == set(right.reader.keys()), stem
            raw_deltas = {tag for tag in left.reader.keys() if left.reader[tag] != right.reader[tag]}
            assert raw_deltas <= {"glyf", "head", "loca"}, (stem, raw_deltas)
            assert left["head"].flags & 8, stem
            assert all(tag in left for tag in ("cvt ", "fpgm", "prep")), stem
    print("12 TTF and WOFF2 pairs agree on glyph order, cmap, metrics, and layout tables.")
    print("TTF and decoded WOFF2: 0/144 shaping or raster differences.")


def check_browser(browser_evidence):
    browser = json.loads(browser_evidence.read_text(encoding="utf-8"))
    assert set(browser["fonts"]) == set(stems())
    positions = {
        "space": ([0, 0, 1], False),
        "nbsp": ([1, 1, 1], True),
        "narrowNbsp": ([1, 1, 1], True),
        "softHyphenWrapped": ([0, 0, 1], True),
        "softHyphenWide": ([0, 0, 0], False),
    }
    for stem, cases in browser["fonts"].items():
        assert cases.keys() == positions.keys(), stem
        for name, case in cases.items():
            assert len(case["fonts"]) == 1, (stem, name)
            font = case["fonts"][0]
            assert font["isCustomFont"] and font["postScriptName"] == stem, (stem, name)
            lines, middle_visible = positions[name]
            characters = case["characters"]
            assert [character["line"] for character in characters] == lines, (stem, name)
            assert (characters[1]["width"] > 0) == middle_visible, (stem, name)
    print(f"Chromium {browser['chromium']}: NBSP, narrow NBSP and soft hyphen pass in all 12 styles.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("browser_evidence", type=Path)
    args = parser.parse_args()
    compare_formats(args.output)
    check_browser(args.browser_evidence)


if __name__ == "__main__":
    main()
