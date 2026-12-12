"""Compare complete font inventories, outline data, and OpenType tables."""
import argparse
import csv
import hashlib
from pathlib import Path
import sys

from fontTools.ttLib import TTFont

from regression import stems


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def outlines(font, name):
    glyphs = font["glyf"]
    coords, ends, flags = glyphs[name].getCoordinates(glyphs)
    return coords, list(ends), [flag & 1 for flag in flags]


def program(font, name):
    bytecode = getattr(font["glyf"][name], "program", None)
    return bytecode.getBytecode() if bytecode is not None else b""


def compare(left_path, right_path):
    with TTFont(left_path) as left, TTFont(right_path) as right:
        left_names = left.getGlyphOrder()
        right_names = right.getGlyphOrder()
        common = set(left_names) & set(right_names)
        left_map = left.getBestCmap()
        right_map = right.getBestCmap()
        changed_tables = [
            tag for tag in sorted(set(left.reader.keys()) | set(right.reader.keys()))
            if tag not in left.reader or tag not in right.reader or left.reader[tag] != right.reader[tag]
        ]
        return [
            sha256(left_path) == sha256(right_path),
            left_names == right_names,
            len(set(left_names) ^ set(right_names)),
            sum(left_map.get(code) != right_map.get(code) for code in left_map.keys() | right_map.keys()),
            sum(left["hmtx"][name] != right["hmtx"][name] for name in common),
            sum(outlines(left, name) != outlines(right, name) for name in common),
            sum(program(left, name) != program(right, name) for name in common),
            " ".join(changed_tables),
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    parser.add_argument("build", type=Path)
    args = parser.parse_args()
    root, build = args.repository, args.build
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["comparison", "font", "identical_file", "same_glyph_order", "inventory_difference",
                     "cmap_difference", "hmtx_difference", "outline_difference", "program_difference",
                     "raw_table_differences"])
    for name in stems():
        folder = name.split("-")[0].lower()
        ttf, web = f"{name}.ttf", f"{name}.woff2"
        committed = root / "fonts/ttf" / ttf
        pairs = {
            "committed-vs-rebuilt-ttf": (committed, build / "fonts/ttf" / ttf),
            "committed-ttf-vs-woff2": (committed, root / "fonts/web" / web),
            "rebuilt-ttf-vs-woff2": (build / "fonts/ttf" / ttf, build / "fonts/web" / web),
            "committed-vs-package-family": (committed, root / "GoogleFonts" / folder / ttf),
            "committed-vs-package-ttf": (committed, root / "GoogleFonts/fonts/ttf" / ttf),
            "package-ttf-vs-woff2": (root / "GoogleFonts/fonts/ttf" / ttf,
                                    root / "GoogleFonts/fonts/web" / web),
            "committed-vs-v1-ttf": (committed, root / "fontsv1/ttf" / ttf),
        }
        for label, (left, right) in pairs.items():
            writer.writerow([label, name, *compare(left, right)])


if __name__ == "__main__":
    main()
