"""Keep active project URLs in sync with package.json's repository.url."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def repository_url():
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    return package["repository"]["url"].removesuffix(".git").rstrip("/")


def synchronize(check):
    url = repository_url()
    changes = []
    package_path = ROOT / "package.json"
    text = package_path.read_text(encoding="utf-8")
    updated, count = re.subn(r'("bugs"\s*:\s*\{\s*"url"\s*:\s*)"[^"]+"',
                             lambda m: m[1] + json.dumps(url + "/issues"), text)
    if count != 1:
        raise ValueError("Expected one bugs.url in package.json")
    changes.append((package_path, text, updated))
    patterns = {
        "readme.md": (r'^(- GitHub: )\[[^\]]+\]\(https://github\.com/[^)]+\)',
                      lambda m: m[1] + f"[{url.removeprefix('https://')}]({url})"),
        "index.html": (r'(<a href=")https://github\.com/[^"]+("\s*>View on GitHub</a\s*>)',
                       lambda m: m[1] + url + m[2]),
        "METADATA.pb": (r'(repository_url: )"[^"]+"', lambda m: m[1] + json.dumps(url)),
        "DESCRIPTION.en_us.html": (r'(<a href=")[^"]+(">GitHub</a>)', lambda m: m[1] + url + m[2]),
        "OFL.txt": (r'(Copyright 2025 Andrzej Marczewski \()[^\n)]+(\))',
                    lambda m: m[1] + url + m[2]),
    }
    paths = [ROOT / "LICENSE", ROOT / "readme.md", ROOT / "index.html", *sorted((ROOT / "ofl").glob("eventype*/*"))]
    for path in paths:
        pattern, replacement = patterns["OFL.txt" if path.name == "LICENSE" else path.name]
        text = path.read_text(encoding="utf-8")
        updated, count = re.subn(pattern, replacement, text, flags=re.MULTILINE)
        if count != 1:
            raise ValueError(f"Expected one project repository URL in {path}")
        if path.name == "METADATA.pb":
            updated, notices = re.subn(
                r'(copyright: "Copyright 2025 Andrzej Marczewski \()[^\n)]+(\))',
                lambda m: m[1] + url + m[2], updated,
            )
            if notices != 4:
                raise ValueError(f"Expected four project copyright URLs in {path}")
        changes.append((path, text, updated))
    drift = [path for path, text, updated in changes if text != updated]
    if check and drift:
        raise SystemExit("Repository URL mismatch: " + ", ".join(str(path.relative_to(ROOT)) for path in drift))
    for path, text, updated in changes:
        if text != updated:
            path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    synchronize(parser.parse_args().check)
