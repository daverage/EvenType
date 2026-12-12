"""Inventory Google Fonts repertoire gaps and check representative orthographies."""
import argparse
import json
from pathlib import Path
import unicodedata

from fontTools.ttLib import TTFont
import gfsubsets
from glyphsets import get_glyphsets_fulfilled, languages_per_glyphset
from shaperglot import Checker, Languages


WEB_SUBSETS = ("latin", "latin-ext", "cyrillic", "cyrillic-ext", "greek", "greek-ext", "vietnamese")
ORTHOGRAPHIES = ("en_Latn", "hu_Latn", "hr_Latn", "bs_Latn", "sr_Latn", "sr_Cyrl",
                 "el_Grek", "ru_Cyrl", "uk_Cyrl", "bg_Cyrl", "vi_Latn", "yo_Latn",
                 "cv_Cyrl", "gov_Latn")


def describe(codes):
    return [f"U+{code:04X} {unicodedata.name(chr(code), '<unassigned or control>')}"
            for code in sorted(codes)]


def glyphset_inventory(ttfont):
    result = {}
    tested = set()
    for name, data in get_glyphsets_fulfilled(ttfont).items():
        selected = data["percentage"] > 0.8  # FontBakery language-check heuristic
        result[name] = {"fraction": data["percentage"], "missing": describe(data["missing"]),
                        "used_for_language_check": selected}
        if selected:
            tested.update(languages_per_glyphset(name))
    return result, sorted(tested)


def measures(font_path, languages):
    with TTFont(font_path) as font:
        cmap = set(font.getBestCmap())
        glyphsets, selected_languages = glyphset_inventory(font)
        web = {}
        for name in WEB_SUBSETS:
            # CodepointsInSubset may update its shared set when expanding subset
            # dependencies. Use the unique ranges here for comparable snapshots.
            points = set(gfsubsets.CodepointsInSubset(name, unique_glyphs=True))
            web[name] = {"total": len(points), "present": len(points & cmap),
                         "missing": describe(points - cmap)}

    checker = Checker(str(font_path))
    orthographies = {}
    for code in ORTHOGRAPHIES:
        language = languages[code]
        report = checker.check(language)
        orthographies[code] = {
            "name": language["name"],
            "fail": sorted({item.message for item in report.fails}),
            "warn": sorted({item.message for item in report.warns}),
        }
    return {"glyphsets": glyphsets, "web_subset_unique_ranges": web,
            "fontbakery_languages": selected_languages, "orthographies": orthographies}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+")
    args = parser.parse_args()
    languages = Languages()
    result = {path.name: measures(path, languages) for path in args.paths}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
