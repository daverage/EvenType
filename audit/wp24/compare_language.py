"""Compare full FontBakery language diagnostics by sequence and error kind."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import re


ATTACHMENT = re.compile(r"Shaper didn't attach .*?when shaping the text '([^'\n]*)'")
REASONS = {
    "base characters are missing": "missing-base inventory messages",
    "mark characters are missing": "missing-mark inventory messages",
    "auxiliary characters are missing": "missing-auxiliary inventory messages",
}


def reports(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        report = json.load(stream)
    return {
        check["filename"]: {
            log["status"]: log["message"]["message"]
            for log in check["logs"]
            if log["status"] in {"FAIL", "WARN"} and isinstance(log["message"], dict)
        }
        for section in report["sections"]
        for check in section["checks"]
    }


def compare(candidate, reference, upstream):
    extra = Counter()
    resolved = Counter()
    per_style = {}
    for filename, diagnostics in sorted(candidate.items()):
        old = reference[filename]
        inherited = upstream[f"Inter-{filename.split('-', 1)[1]}"]
        per_style[filename] = {}
        for status in ("FAIL", "WARN"):
            message = diagnostics.get(status, "")
            changes = sorted(set(ATTACHMENT.findall(message)) - set(ATTACHMENT.findall(old.get(status, ""))))
            repairs = sorted(set(ATTACHMENT.findall(old.get(status, ""))) - set(ATTACHMENT.findall(message)))
            extra.update(changes)
            resolved.update(repairs)
            reason_counts = {}
            for phrase, label in REASONS.items():
                reason_counts[label] = [record.get(status, "").count(phrase)
                                        for record in (inherited, old, diagnostics)]
            per_style[filename][status] = {
                "attachment_sequences_fixed_since_wp2": repairs,
                "attachment_sequences_added_since_wp2": changes,
                "messages_in_inter_wp2_candidate_order": reason_counts,
            }
    return {"per_style": per_style, "attachment_fixes_by_style_count": dict(resolved),
            "attachment_additions_by_style_count": dict(extra)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("upstream", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(reports(args.candidate), reports(args.reference), reports(args.upstream)),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
