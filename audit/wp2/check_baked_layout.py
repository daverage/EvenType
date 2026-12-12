"""Verify effective positioning matches for baked and selected Inter alternates."""
import argparse
from pathlib import Path

from verify import layout, stems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ttf", type=Path)
    args = parser.parse_args()
    for stem in stems():
        font = args.ttf / f"{stem}.ttf"
        features = {"ss02": True, "cv05": True}
        for text in ("lo", "ol", "la", "Il", "I\u0304\u0323", "l\u0308", "o\u0301"):
            default = layout(font, text)
            alternate = layout(font, text, features)
            assert [g[1:] for g in default] == [g[1:] for g in alternate], (stem, text, default, alternate)
        print(f"{stem}: baked and feature-selected pair/mark positions agree")


if __name__ == "__main__":
    main()
