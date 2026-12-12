"""Verify the new combining form retains Inter's double-acute outline and attaches."""
import argparse
from pathlib import Path

from fontTools.ttLib import TTFont

from verify import layout, stems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ttf", type=Path)
    args = parser.parse_args()
    for stem in stems():
        path = args.ttf / f"{stem}.ttf"
        with TTFont(path) as font:
            cmap = font.getBestCmap()
            glyphs = font["glyf"]
            name = cmap[0x030B]
            assert name != cmap[0x02DD]
            assert glyphs[name].getCoordinates(glyphs) == glyphs[cmap[0x02DD]].getCoordinates(glyphs)
            assert font["hmtx"][name][0] == 0 and font["hmtx"][cmap[0x02DD]][0] > 0
        assert layout(path, "o\u030b") == layout(path, "ő"), stem
        assert layout(path, "u\u030b") == layout(path, "ű"), stem
        attached = layout(path, "x\u030b")
        unattached = layout(path, "x\u030b", {"mark": False})
        assert attached[1][0:2] == (name, 0) and attached[1][2] != unattached[1][2], stem
        stacked = layout(path, "x\u0301\u030b")
        no_stack = layout(path, "x\u0301\u030b", {"mkmk": False})
        assert stacked[-1][1] == 0 and stacked[-1][3] > no_stack[-1][3], stem
        print(f"{stem} attached={attached[1]} stacked={stacked[-1]}")


if __name__ == "__main__":
    main()
