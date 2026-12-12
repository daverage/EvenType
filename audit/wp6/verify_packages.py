"""Check archive inventories, packaged links and accepted font bytes."""
import argparse
import hashlib
from pathlib import Path
from posixpath import dirname, join, normpath
import re
import tarfile
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]


def verify_links(files):
    for name, content in files.items():
        if not name.endswith((".md", ".css")):
            continue
        text = content.decode()
        links = re.findall(r"\]\(([^)]+)\)", text) if name.endswith(".md") else re.findall(r"url\('([^']+)'\)", text)
        for link in links:
            target = urlsplit(link)
            if target.scheme or not target.path:
                continue
            resolved = normpath(join(dirname(name), unquote(target.path)))
            assert resolved in files, (name, link)


def verify(directory, manifest):
    hashes = {}
    for line in manifest.read_text().splitlines():
        digest, path = line.split()
        hashes[path] = digest
    package = next(directory.glob("eventype-fonts-*.tgz"))
    with tarfile.open(package) as archive:
        npm = {m.name.removeprefix("package/"): archive.extractfile(m).read()
               for m in archive.getmembers() if m.isfile()}
    bundles = [("npm", npm, (12, 12))]
    for kind, counts in (("desktop", (12, 0)), ("web", (0, 12))):
        with ZipFile(next(directory.glob(f"EvenType-*-{kind}.zip"))) as archive:
            bundles.append((kind, {name: archive.read(name) for name in archive.namelist()}, counts))
    for name, files, counts in bundles:
        assert tuple(sum(path.endswith(ext) for path in files) for ext in (".ttf", ".woff2")) == counts
        assert not any(path.endswith((".jsonl", ".php")) for path in files)
        verify_links(files)
        for path, data in files.items():
            if path.startswith("fonts/"):
                assert hashlib.sha256(data).hexdigest() == hashes[path]
                assert npm[path] == data
        if name == "web":
            css = files["css/eventype.css"].decode()
            assert "truetype" not in css and "Inter 4.1" in css
            assert len(re.findall(r"url\(", css)) == 12
            assert all(path == "css/eventype.css" or npm[path] == data for path, data in files.items())
        elif name == "desktop":
            assert all(npm[path] == data for path, data in files.items())
        print(f"{name}: {counts[0]} TTF, {counts[1]} WOFF2, checked package links and approved font hashes.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--hashes", type=Path, default=ROOT / "audit/wp5/fonts.sha256")
    args = parser.parse_args()
    verify(args.directory, args.hashes)
