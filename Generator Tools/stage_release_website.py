"""Stage the static EvenType publication payload from a strict allowlist."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ("apple-touch-icon.png", "favicon-96x96.png", "favicon.svg", "favicon.ico",
          "icon.png", "site.webmanifest", "web-app-manifest-192x192.png", "web-app-manifest-512x512.png")


def copy(source, output, name):
    path = output / name
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)


def stage(output, distribution, version):
    output.mkdir(parents=True, exist_ok=False)
    files = ["LICENSE", "INTER-OFL.txt", "demo.html", "Generator Tools/font_viewer.html",
             "css/eventype.css", "css/site-theme.css"]
    files.extend(f"assets/{asset}" for asset in ASSETS)
    for fmt, ext in (("ttf", "ttf"), ("web", "woff2")):
        files.extend(f"fonts/{fmt}/EvenType{family}-{style}.{ext}"
                     for family in ("Sans", "Focus", "Steady")
                     for style in ("Regular", "Italic", "Bold", "BoldItalic"))
    for name in files:
        copy(ROOT / name, output, name)
    for kind in ("desktop", "web"):
        name = f"EvenType-{version}-{kind}.zip"
        copy(distribution / name, output, f"downloads/{name}")
    for name in ("migration", "coverage-policy", "release-notes", "publication/research-summary"):
        source = ROOT / "docs" / f"{name}.md"
        destination = output / (f"docs/{name}.html" if "/" not in name else "research/index.html")
        destination.parent.mkdir(parents=True, exist_ok=True)
        markdown = re.sub(r'\]\(([^:/()]+)\.md\)', r'](\1.html)', source.read_text(encoding="utf-8"))
        subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "-s",
                        "--metadata", f"pagetitle=EvenType {source.stem.replace('-', ' ')}",
                        "-o", str(destination)], input=markdown, text=True, check=True)
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    index = index.replace("docs/migration.md", "docs/migration.html").replace("research/README.md", "research/index.html")
    links = (
        f'<p><a href="downloads/EvenType-{version}-desktop.zip">Desktop ZIP</a> · '
        f'<a href="downloads/EvenType-{version}-web.zip">Web ZIP</a> · '
        '<a href="docs/release-notes.html">Release notes</a></p>'
        '<p><a href="Generator%20Tools/font_viewer.html">Glyph viewer</a></p>'
    )
    anchor = '<p><a href="demo.html">'
    if index.count(anchor) != 1:
        raise ValueError("Expected one specimen link in the landing page")
    (output / "index.html").write_text(index.replace(anchor, links + anchor), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("distribution", type=Path)
    parser.add_argument("version")
    args = parser.parse_args()
    stage(args.output, args.distribution, args.version)
