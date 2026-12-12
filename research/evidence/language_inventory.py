"""Expand the accepted language-check scope into one row per problem and orthography."""
import argparse
import csv
import gzip
import json
from pathlib import Path
import sys

from fontTools.ttLib import TTFont
from shaperglot import Checker, Languages


def problems(path, codes, languages):
    checker = Checker(str(path))
    with TTFont(path) as font:
        repertoire = set(font.getBestCmap())

    for code in codes:
        result = checker.check(languages[code])
        for severity, checks in (("FAIL", result.fails), ("WARN", result.warns)):
            for check in checks:
                for problem in check.problems:
                    context = problem.context
                    if "glyphs" in context:
                        sequences = context["glyphs"]
                    elif "text" in context:
                        sequences = [context["text"]["text"]]
                    else:
                        sequences = [""]
                    for sequence in sequences:
                        points = {ord(char) for char in sequence}
                        missing = points - repertoire
                        yield (code, languages[code]["name"], severity, problem.code,
                               sequence, describe(map(ord, sequence)), describe(sorted(missing)),
                               context.get("base", ""), context.get("mark", ""),
                               problem.message if not sequence else "")


def describe(points):
    return " ".join(f"U+{point:04X}" for point in points)


def recommend(row):
    code, _, severity, kind, _, _, missing, *_ = row
    if severity == "FAIL":
        if missing or "missing" in kind:
            return "narrow", "Mandatory repertoire gap. Verify glyph design and all dependent sequences before claiming support."
        if kind == "orphaned-mark":
            return "correct", "Confirm the orthography and attach the encoded mark using a verified base/mark or mark/mark anchor."
        return "correct", "Reproduce mandatory shaping with the stated script and language before changing the font."
    if kind == "orphaned-mark" and code in {"ru_Cyrl", "uk_Cyrl", "bg_Cyrl"}:
        return "correct", "Verify stress positioning against the source anchors and renderer with the exact text."
    return "document upstream exception", "Auxiliary repertoire or shaping limitation. Keep it explicit and test if the release requires it."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coverage", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("upstream", type=Path)
    args = parser.parse_args()
    with gzip.open(args.coverage, "rt") as file:
        accepted = json.load(file)
    languages = Languages()
    profile_scope = next(iter(accepted.values()))["fontbakery_languages"]
    targeted = {"maz_Latn", "str_Latn", "dnj_Latn_LR", "dno_Latn", "mcn_Latn",
                "nmz_Latn", "pym_Latn", "kzc_Latn", "coo_Latn", "hur_Latn",
                "thp_Latn", "ikx_Latn", "itl_Cyrl", "kca_Cyrl", "grc_Grek"}
    scope = sorted(set(profile_scope) | targeted)
    candidates = sorted(args.candidate.glob("EasyType*.ttf"))
    if len(candidates) != 12 or len(profile_scope) != 688:
        parser.error("expected the 12 WP2.4 TTFs and 688 orthographies")
    if any(accepted[path.name]["fontbakery_languages"] != profile_scope for path in candidates):
        parser.error("candidate styles have different language scopes")

    upstream = {}
    for path in sorted(args.upstream.glob("Inter-*.ttf")):
        style = path.stem.split("-")[-1]
        upstream[style] = set(problems(path, scope, languages))

    records = {}
    for path in candidates:
        name, style = path.stem.split("-")
        source = upstream[style]
        for row in set(problems(path, scope, languages)):
            present, inherited = records.setdefault(row, ([], []))
            label = f"{name}-{style}"
            present.append(label)
            if row in source:
                inherited.append(label)

    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(("orthography", "language", "severity", "issue", "text",
                     "codepoints", "missing_cmap", "base_glyph", "mark_glyph", "detail",
                     "affected_styles", "candidate_only_styles", "scope", "recommendation", "basis"))
    for row, (present, inherited) in sorted(records.items()):
        candidate_only = sorted(set(present) - set(inherited))
        scope_name = "profile" if row[0] in profile_scope else "targeted"
        writer.writerow((*row, ",".join(present), ",".join(candidate_only), scope_name, *recommend(row)))


if __name__ == "__main__":
    main()
