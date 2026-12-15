"""Stage the static EvenType publication payload from a strict allowlist."""
import argparse
import hashlib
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
    theme = output / "css/site-theme.css"
    theme_version = hashlib.sha256(theme.read_bytes()).hexdigest()[:12]
    versioned_theme = f"css/site-theme-{theme_version}.css"
    theme.rename(output / versioned_theme)
    for name in ("demo.html", "Generator Tools/font_viewer.html"):
        page = output / name
        html = page.read_text(encoding="utf-8").replace("css/site-theme.css", versioned_theme)
        page.write_text(html, encoding="utf-8")
    for kind in ("desktop", "web"):
        name = f"EvenType-{version}-{kind}.zip"
        copy(distribution / name, output, f"downloads/{name}")
    for name in ("migration", "coverage-policy", "release-notes", "publication/research-summary"):
        source = ROOT / "docs" / f"{name}.md"
        destination = output / (f"docs/{name}.html" if "/" not in name else "research/index.html")
        destination.parent.mkdir(parents=True, exist_ok=True)
        markdown = re.sub(r'\]\(([^:/()]+)\.md\)', r'](\1.html)', source.read_text(encoding="utf-8"))
        article = subprocess.run(
            ["pandoc", "-f", "gfm", "-t", "html5"],
            input=markdown, text=True, check=True, capture_output=True,
        ).stdout
        title = source.stem.replace("-", " ").capitalize()
        destination.write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · EvenType</title>
<link rel="stylesheet" href="../css/eventype.css">
<link rel="stylesheet" href="../{versioned_theme}">
</head>
<body class="ey-shell">
<nav class="ey-nav" aria-label="Main navigation">
<a class="ey-brand" href="../index.html"><img src="../assets/icon.png" alt="" width="32" height="32">EvenType</a>
<a href="../demo.html">Specimen</a>
<a href="../Generator%20Tools/font_viewer.html">Glyphs</a>
<a href="../index.html#download">Download</a>
</nav>
<main class="ey-wrap ey-doc">
{article}</main>
</body>
</html>
""", encoding="utf-8")
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    index = index.replace("css/site-theme.css", versioned_theme)
    index = index.replace("docs/migration.md", "docs/migration.html").replace("research/README.md", "research/index.html")
    links = (
        f'<p class="ey-downloads"><a class="ey-btn" href="downloads/EvenType-{version}-desktop.zip" download>Desktop ZIP</a>'
        f'<a class="ey-btn" href="downloads/EvenType-{version}-web.zip" download>Web ZIP</a>'
        '<a href="docs/release-notes.html">Release notes</a></p>'
    )
    anchor = '<!-- Release downloads -->'
    if index.count(anchor) != 1:
        raise ValueError("Expected one release download marker in the landing page")
    (output / "index.html").write_text(index.replace(anchor, links), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("distribution", type=Path)
    parser.add_argument("version")
    args = parser.parse_args()
    stage(args.output, args.distribution, args.version)
