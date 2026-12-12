"""Expand full-list Fontspector failures without treating messages as defects."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

ATTACH = re.compile(r"Shaper didn't attach (.+?) to (.+?) when shaping the text '(.*)'$")
CODEPOINT = re.compile(r"U\+[0-9A-F]{4,6}\b")
LANGUAGE = re.compile(r"\*\s+(\S+)\s+\((.*)\)")
ZERO_WIDTH = re.compile(r"^\* (.+) \(Some\((\d+)\)\)$", re.M)


def points(text):
    return [f"U+{ord(char):04X}" for char in text]


def shaping(message):
    """Parse the current profile's table, including continuation language rows."""
    blocks = []
    for line in message.splitlines():
        if not line.startswith("|"):
            continue
        left, _, right = line[1:-1].rpartition("|")
        issue, language = left.strip(), right.strip()
        if issue == "Mandatory orthography codepoints:":
            blocks.append(([], []))
        if not blocks:
            continue
        languages, issues = blocks[-1]
        if language:
            match = LANGUAGE.fullmatch(language)
            if not match:
                raise ValueError(f"Unexpected language cell: {language}")
            languages.append({"id": match[1], "name": match[2]})
        if issue and issue != "Mandatory orthography codepoints:":
            issues.append(issue)
    if not blocks:
        raise ValueError("No shaping rows parsed")
    for languages, issues in blocks:
        if not languages or not issues:
            raise ValueError(f"Incomplete shaping block: {languages}, {issues}")
        for issue in issues:
            match = ATTACH.fullmatch(issue)
            if match:
                yield {"cause": "mark_attachment", "languages": languages, "mark_glyph": match[1],
                       "base_glyph": match[2], "text": match[3], "codepoints": points(match[3])}
            elif issue.startswith("The following ") and ": " in issue:
                prefix, missing = issue.split(": ", 1)
                cause = "missing_required_mark" if "mark characters" in prefix else "missing_required_sequence"
                for sequence in missing.split(", "):
                    yield {"cause": cause, "languages": languages, "text": sequence,
                           "codepoints": points(sequence)}
            else:
                raise ValueError(f"Unexpected shaping diagnostic: {issue}")


def expand(check_id, result):
    message = result["message"]
    if check_id == "googlefonts/glyphsets/shape_languages":
        yield from shaping(message)
    elif check_id == "base_has_width":
        found = ZERO_WIDTH.findall(message)
        if not found or re.search(r"and \d+ others", message):
            raise ValueError("Use Fontspector --full-lists for zero-width diagnostics")
        for glyph, cp in found:
            yield {"cause": "zero_width_private_use_mark", "glyph": glyph, "codepoints": [f"U+{int(cp):04X}"]}
    elif check_id == "case_mapping":
        problem = result["metadata"][0]["GlyphProblem"]
        yield {"cause": "missing_case_pair", "glyph": problem["glyph_name"],
               "codepoints": [problem["actual"]], "expected_codepoints": CODEPOINT.findall(problem["expected"])}
    elif check_id == "googlefonts/tofu":
        headline = message.splitlines()[0]
        language = re.search(r"for language (.*?), but although", headline)
        cause = "sample_outside_declared_subset"
        if result["code"] == "bad-sample-text":
            language = re.search(r"support for the (.*?) language because", headline)
            cause = "sample_character_missing_from_font"
        cps = CODEPOINT.findall(message)
        if not language or not cps:
            raise ValueError(f"Incomplete tofu diagnostic: {headline}")
        yield {"cause": cause, "sample": headline, "languages": [{"name": language[1]}],
               "codepoints": cps}
    elif check_id == "googlefonts/metadata/consistent_repo_urls":
        yield {"cause": "project_and_upstream_repository_urls", "detail": message}
    else:
        raise ValueError(f"Unclassified failure: {check_id}")


def analyze(report, family):
    for target, sections in report["results"].items():
        source = Path(target).name
        style = Path(source).stem.rsplit("-", 1)[-1] if source.endswith(".ttf") else None
        for checks in sections.values():
            for check in checks:
                for index, result in enumerate(check["subresults"]):
                    if result["severity"] != "FAIL":
                        continue
                    key = {"family": family, "style": style, "source": source,
                           "check": check["check_id"], "subresult_index": index}
                    yield key, list(expand(check["check_id"], result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diagnostics", type=Path)
    args = parser.parse_args()
    summary = {}
    with (args.diagnostics / "failures.jsonl").open("w", encoding="utf-8") as output:
        for family in ("sans", "focus", "steady"):
            report = json.loads((args.diagnostics / f"{family}.json").read_text(encoding="utf-8"))
            messages, occurrences = Counter(), Counter()
            for key, expanded in analyze(report, family):
                messages[key["check"]] += 1
                for row in expanded:
                    occurrences[row["cause"]] += 1
                    output.write(json.dumps(key | row, ensure_ascii=False) + "\n")
            if messages.total() != report["summary"]["FAIL"]:
                raise ValueError(f"Failure message count mismatch for {family}")
            summary[family] = {"failure_messages_by_check": messages, "expanded_occurrences_by_cause": occurrences}
    (args.diagnostics / "root-causes.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
