"""Build allowlisted, repeatable desktop and web font archives."""
from argparse import ArgumentParser
from datetime import datetime, timezone
import json
import os
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def package(destination):
    version = json.loads((ROOT / "package.json").read_text())["version"]
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH", "1797033600"))
    stamp = datetime.fromtimestamp(epoch, timezone.utc).timetuple()[:6]
    docs = ["LICENSE", "INTER-OFL.txt", "docs/migration.md", "docs/release-notes.md", "docs/coverage-policy.md"]
    destination.mkdir(parents=True, exist_ok=True)
    for label, formats, extra in (("desktop", ("ttf",), ()),
                                   ("web", ("web",), ())):
        files = [ROOT / name for name in (*docs, *extra)]
        for fmt in formats:
            ext = "woff2" if fmt == "web" else "ttf"
            expected = [
                ROOT / "fonts" / fmt / f"EvenType{family}-{style}.{ext}"
                for family in ("Sans", "Focus", "Steady")
                for style in ("Regular", "Italic", "Bold", "BoldItalic")
            ]
            files.extend(expected)
        contents = [(file.relative_to(ROOT).as_posix(), file.read_bytes()) for file in files]
        if label == "web":
            css = (ROOT / "css/eventype.css").read_text(encoding="utf-8")
            css, removed = re.subn(
                r",\n[ \t]*url\('\.\./fonts/ttf/[^']+\.ttf'\) format\('truetype'\);",
                ";",
                css,
            )
            if removed != len(expected) or "../fonts/ttf/" in css:
                raise ValueError("Expected one removable TTF fallback for each webfont")
            contents.append(("css/eventype.css", css.encode("utf-8")))
        target = destination / f"EvenType-{version}-{label}.zip"
        with ZipFile(target, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
            for name, data in sorted(contents):
                info = ZipInfo(name, stamp)
                info.compress_type = ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    package(parser.parse_args().destination)
