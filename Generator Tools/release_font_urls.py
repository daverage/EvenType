"""Prepare URL-only release binaries from the frozen RC2 font trees."""
import argparse
import hashlib
from pathlib import Path
import subprocess

from fontTools.ttLib import TTFont

from repository_metadata import repository_url


def prepare(source, destination, manifest, previous_url, compressor):
    expected = {entry: digest for digest, entry in
                (line.split(maxsplit=1) for line in manifest.read_text().splitlines())}
    if len(expected) != 24:
        raise ValueError("Expected 24 frozen fonts")
    for path, digest in expected.items():
        if hashlib.sha256((source / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Frozen input mismatch: {path}")
    for name in sorted(source.joinpath("fonts/ttf").glob("EvenType*.ttf")):
        target = destination / "fonts/ttf" / name.name
        target.parent.mkdir(parents=True, exist_ok=True)
        with TTFont(name, recalcBBoxes=False, recalcTimestamp=False) as font:
            changed = set()
            for record in font["name"].names:
                if record.nameID in {0, 11} and previous_url in record.toUnicode():
                    record.string = record.toUnicode().replace(previous_url, repository_url()).encode(record.getEncoding())
                    changed.add(record.nameID)
            if changed != {0, 11}:
                raise ValueError(f"Expected project URLs in name IDs 0 and 11: {name}")
            font.save(target)
        with TTFont(name) as old, TTFont(target) as new:
            if set(old.reader.keys()) != set(new.reader.keys()):
                raise ValueError(f"Table inventory changed: {target}")
            for tag in old.reader.keys():
                if tag not in {"name", "head"} and old.reader[tag] != new.reader[tag]:
                    raise ValueError(f"Unexpected table change: {target} {tag}")
            head = slice(8, 12)
            if old.reader["head"][:head.start] + old.reader["head"][head.stop:] != (
                    new.reader["head"][:head.start] + new.reader["head"][head.stop:]):
                raise ValueError(f"Unexpected head change: {target}")
        subprocess.run([compressor, str(target)], check=True, capture_output=True)
        web = destination / "fonts/web" / target.with_suffix(".woff2").name
        web.parent.mkdir(parents=True, exist_ok=True)
        target.with_suffix(".woff2").replace(web)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--previous-url", required=True)
    parser.add_argument("--compressor", default="woff2_compress")
    args = parser.parse_args()
    prepare(args.source, args.destination, args.manifest, args.previous_url, args.compressor)
