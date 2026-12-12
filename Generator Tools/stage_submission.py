"""Stage the three local EvenType families for validation."""
import argparse
from pathlib import Path
import shutil

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")


def stage(destination):
    if destination.exists():
        raise ValueError(f"Staging destination already exists: {destination}")
    artifacts = []
    for family in ("Sans", "Focus", "Steady"):
        package = f"eventype{family.lower()}"
        files = [ROOT / "ofl" / package / name
                 for name in ("OFL.txt", "METADATA.pb", "DESCRIPTION.en_us.html")]
        for style in STYLES:
            name = f"EvenType{family}-{style}"
            font_path = ROOT / "fonts" / "ttf" / f"{name}.ttf"
            with TTFont(font_path) as font:
                if font["name"].getDebugName(6) != name:
                    raise ValueError(f"Wrong PostScript name in {font_path}")
            files.append(font_path)
        artifacts.extend((source, package) for source in files)
    for source, package in artifacts:
        target = destination / "ofl" / package / source.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    stage(parser.parse_args().destination)
