"""Capture and verify EasyType HarfBuzz shaping and FreeType grayscale masks."""
import argparse
import hashlib
import io
import json
from pathlib import Path

import freetype as ft
from fontTools.ttLib import TTFont
import uharfbuzz as hb

FAMILIES = ("Sans", "Focus", "Steady")
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")
SIZES = (12, 16, 24, 48)
CASES = {
    "reading": ("The quick brown fox jumps over the lazy dog. 1Il 0O bdpq", {}, "en"),
    "kerning": ("AVATAR To Wa Yo Ta VA", {}, "en"),
    "kerning_disabled": ("AVATAR To Wa Yo Ta VA", {"kern": False}, "en"),
    "ligatures": ("office affinity fluff difficult", {"liga": True}, "en"),
    "alternates": ("Il1 0O lľļłǀ ß", {"ss02": True, "cv05": True}, "en"),
    "accented_nfc": ("ÀÁÂ Å Éïñ üő ắệ Ǻ ṕ", {}, "vi"),
    "accented_nfd": ("A\u0300A\u0301A\u0302 A\u030a E\u0301i\u0308n\u0303 u\u0308o\u030b a\u0306\u0301e\u0323\u0302 A\u030a\u0301 p\u0301", {}, "vi"),
    "stacking": ("x\u0301 x\u0323\u0301 x\u0308\u0304 \u0301 x\u030b", {}, "en"),
    "greek": ("Άλφα Αύριο βρρ Ω ὦ ᾀ", {}, "el"),
    "cyrillic": ("Съешь ещё этих мягких булок. Й й Ь ъ ԝ", {}, "ru"),
    "spacing": ("A B A\u00a0B A\u202fB A\u200bB A\u200dB A\u2060B co\u00adoperate", {}, "en"),
    "punctuation": ("“1–2”—(4−3)=1; € £ $ № ©", {}, "en"),
}


def stems():
    return [f"EasyType{family}-{style}" for family in FAMILIES for style in STYLES]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sfnt_bytes(path):
    if path.suffix == ".ttf":
        return path.read_bytes()
    # FreeType builds vary in Brotli support. Decode the container before both engines.
    with TTFont(path, recalcBBoxes=False, recalcTimestamp=False) as font:
        font.flavor = None
        buffer = io.BytesIO()
        font.save(buffer)
        return buffer.getvalue()


def snapshot(path):
    data = sfnt_bytes(path)
    font = hb.Font(hb.Face(data))
    face = ft.Face(io.BytesIO(data))
    cases = {}
    for label, (string, features, language) in CASES.items():
        buffer = hb.Buffer()
        buffer.add_str(string)
        buffer.guess_segment_properties()
        buffer.language = language
        hb.shape(font, buffer, features)
        glyphs = [
            [info.codepoint, info.cluster, pos.x_advance, pos.y_advance, pos.x_offset, pos.y_offset]
            for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)
        ]
        renderings = {}
        for size in SIZES:
            face.set_pixel_sizes(0, size)
            for mode, flags in (("hinted", ft.FT_LOAD_RENDER),
                                ("unhinted", ft.FT_LOAD_RENDER | ft.FT_LOAD_NO_HINTING)):
                masks = []
                for glyph_id, *_ in glyphs:
                    face.load_glyph(glyph_id, flags)
                    slot = face.glyph
                    bitmap = slot.bitmap
                    masks.append([slot.bitmap_left, slot.bitmap_top, slot.advance.x, slot.advance.y,
                                  bitmap.width, bitmap.rows, bitmap.pitch, digest(bytes(bitmap.buffer))])
                renderings[f"{size}/{mode}"] = digest(json.dumps(masks).encode())
        cases[label] = {"glyphs": glyphs, "raster": renderings}
    return cases


def capture(directory, extension):
    return {
        "engines": {"harfbuzz": hb.version_string(), "freetype": list(ft.version())},
        "fonts": {name: snapshot(directory / f"{name}.{extension}") for name in stems()},
    }


def differences(reference, actual):
    if reference["fonts"].keys() != actual["fonts"].keys():
        raise ValueError("Baseline and actual font inventories differ")
    for font in reference["fonts"]:
        if reference["fonts"][font].keys() != actual["fonts"][font].keys():
            raise ValueError(f"Baseline and actual cases differ for {font}")
        for case, old in reference["fonts"][font].items():
            new = actual["fonts"][font][case]
            rasters = [key for key in sorted(old["raster"].keys() | new["raster"].keys())
                       if old["raster"].get(key) != new["raster"].get(key)]
            if old["glyphs"] != new["glyphs"] or rasters:
                yield font, case, old["glyphs"] != new["glyphs"], rasters


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--extension", choices=("ttf", "woff2"), default="ttf")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--record", type=Path)
    action.add_argument("--verify", type=Path)
    args = parser.parse_args()
    actual = capture(args.directory, args.extension)
    if args.record:
        # Store one compact line per font so the fixture remains diffable by style.
        font_lines = ",\n".join(
            "    " + json.dumps(name) + ": " + json.dumps(cases, separators=(",", ":"))
            for name, cases in actual["fonts"].items()
        )
        header = f'{{\n  "engines": {json.dumps(actual["engines"])},\n  "fonts": {{\n'
        args.record.write_text(header + font_lines + "\n  }\n}\n", encoding="utf-8")
        return 0
    expected = json.loads(args.verify.read_text(encoding="utf-8"))
    if expected["engines"] != actual["engines"]:
        parser.error(f'Engine mismatch (expected {expected["engines"]}, got {actual["engines"]})')
    changes = list(differences(expected, actual))
    for font, case, shaped, rasters in changes:
        print(f"{font} {case} shaping_changed={shaped} raster_changed={','.join(rasters)}")
    print(f"{len(changes)}/{len(stems()) * len(CASES)} font/case comparisons differ")
    return int(bool(changes))


if __name__ == "__main__":
    raise SystemExit(main())
