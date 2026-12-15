"""Check the supported Google Fonts glyphsets in the desktop and web builds."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTFont
from glyphsets import languages_per_glyphset, unicodes_per_glyphset
from shaperglot import Checker, Languages

GLYPHSETS = (
    "GF_Latin_Core",
    "GF_Latin_PriAfrican",
    "GF_Latin_Vietnamese",
    "GF_Greek_Core",
    "GF_Cyrillic_Core",
    "GF_Cyrillic_Plus",
)
FAMILIES = ("Sans", "Focus", "Steady")
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")


def check(fonts):
    languages = Languages()
    codes = sorted({code for group in GLYPHSETS for code in languages_per_glyphset(group)})
    repertoires = {group: set(unicodes_per_glyphset(group)) for group in GLYPHSETS}
    errors = []
    warnings = []
    with TemporaryDirectory() as temp:
        for family in FAMILIES:
            for style in STYLES:
                name = f"EvenType{family}-{style}"
                desktop = fonts / "ttf" / f"{name}.ttf"
                web = fonts / "web" / f"{name}.woff2"
                decoded = Path(temp) / f"{name}.ttf"
                with TTFont(web, recalcTimestamp=False) as font:
                    font.flavor = None
                    font.save(decoded)
                for path, label in ((desktop, desktop.name), (decoded, web.name)):
                    with TTFont(path) as font:
                        cmap = font.getBestCmap()
                    for group, repertoire in repertoires.items():
                        missing = repertoire - cmap.keys()
                        if missing:
                            points = ", ".join(f"U+{cp:04X}" for cp in sorted(missing))
                            errors.append(f"{label} · {group} · missing {points}")
                    checker = Checker(str(path))
                    for code in codes:
                        result = checker.check(languages[code])
                        for findings, destination in ((result.fails, errors), (result.warns, warnings)):
                            for finding in findings:
                                for problem in finding.problems:
                                    destination.append(f"{label} · {code} · {problem.message}")
                        if result.is_unknown:
                            errors.append(f"{label} · {code} · unknown result")
    for warning in warnings:
        print(f"WARN {warning}")
    for error in errors:
        print(f"FAIL {error}")
    print(f"{len(codes)} orthographies, {len(GLYPHSETS)} glyphsets, "
          f"{len(FAMILIES) * len(STYLES) * 2} font files, "
          f"{len(errors)} failures, {len(warnings)} warnings")
    return bool(errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", type=Path)
    raise SystemExit(check(parser.parse_args().fonts))
