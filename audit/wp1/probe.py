"""Trace baseline behavior using Inter, the unchanged generator and its outputs."""
import argparse
from collections import Counter
import importlib.util
import json
import logging
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unicodedata
from unittest.mock import patch

from fontTools.misc.transform import Transform
from fontTools.ttLib import TTFont
import uharfbuzz as hb

from compare import outlines, program
from regression import FAMILIES, STYLES, sfnt_bytes


def read_generator(path):
    spec = importlib.util.spec_from_file_location("easytype_baseline", path)
    generator = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = generator
    spec.loader.exec_module(generator)
    generator.log.setLevel(logging.ERROR)
    return generator


def spacing(font):
    cmap = font.getBestCmap()
    return {
        f"U+{code:04X}": [cmap.get(code), font["hmtx"][cmap[code]][0] if code in cmap else None]
        for code in (0x20, 0xA0, 0xAD, 0x301, 0x323, 0x200B, 0x200D, 0x202F, 0x2060)
    }


def layout(path, text, features):
    font = hb.Font(hb.Face(sfnt_bytes(path)))
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, features)
    return [[font.glyph_to_string(info.codepoint), pos.x_advance, pos.x_offset, pos.y_offset]
            for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)]


def mark_clearance(path):
    font = hb.Font(hb.Face(sfnt_bytes(path)))
    base, mark = layout(path, "x\u0301", {})
    base_box = font.get_glyph_extents(font.get_nominal_glyph(ord("x")))
    mark_box = font.get_glyph_extents(font.get_nominal_glyph(0x301))
    return mark_box.y_bearing + mark_box.height + mark[3] - base_box.y_bearing - base[3]


def font_findings(source, built, source_path, built_path):
    old = source["hmtx"].metrics
    new = built["hmtx"].metrics
    old_classes = source["GDEF"].table.GlyphClassDef.classDefs
    new_classes = built["GDEF"].table.GlyphClassDef.classDefs
    source_cmap = source.getBestCmap()
    built_cmap = built.getBestCmap()
    clone_sources = {}
    for code in source_cmap:
        for case in (chr(code).upper(), chr(code).lower()):
            if len(case) == 1 and ord(case) not in source_cmap:
                clone_sources.setdefault(ord(case), code)
    added = {}
    for code in sorted(built_cmap.keys() - source_cmap.keys()):
        origin = clone_sources.get(code)
        added[f"U+{code:04X}"] = {
            "name": unicodedata.name(chr(code), "?"),
            "casing_source": f"U+{origin:04X}" if origin is not None else None,
            "same_outline": origin is not None
            and outlines(built, built_cmap[code]) == outlines(built, built_cmap[origin]),
        }
    return {
        "zero_to_positive": sum(advance == 0 and new[name][0] > 0 for name, (advance, _) in old.items()),
        "gdef_3_to_1": sum(cls == 3 and new_classes.get(name) == 1 for name, cls in old_classes.items()),
        "source_and_built_spacing": [spacing(source), spacing(built)],
        "acute_gdef": [old_classes.get(source_cmap[0x301]), new_classes.get(built_cmap[0x301])],
        "added_codepoints": added,
        "gpos_binary_equal": source.reader["GPOS"] == built.reader["GPOS"],
        "acute_clearance_above_x": [mark_clearance(source_path), mark_clearance(built_path)],
        "layouts": {
            label: [layout(source_path, string, features), layout(built_path, string, features)]
            for label, string, features in (("kern", "AV", {}), ("no_kern", "AV", {"kern": False}),
                                            ("mark", "x\u0301", {}), ("no_mark", "x\u0301", {"mark": False}),
                                            ("stack", "x\u0323\u0301", {}),
                                            ("nfc", "Ǻ", {}), ("nfd", "A\u030a\u0301", {}))
        },
        "built_name": built["name"].getDebugName(1),
        "built_typographic_subfamily": built["name"].getDebugName(17),
        "windows_metrics": [built["OS/2"].usWinAscent, built["OS/2"].usWinDescent],
        "underline_thickness": built["post"].underlineThickness,
    }


def trace_stages(source, gen):
    cfg = gen.FAMILIES["EasyType Sans"]
    table = source["GSUB"].table
    indexes = {index for rec in table.FeatureList.FeatureRecord if rec.FeatureTag in {"ss02", "cv05"}
               for index in rec.Feature.LookupListIndex}
    substitutions = {}
    for index in sorted(indexes):
        for subtable in table.LookupList.Lookup[index].SubTable:
            substitutions.update(getattr(subtable, "mapping", {}))
    original_metrics = dict(source["hmtx"].metrics)
    gen.bake_disambiguation_defaults(source)
    mismatched_bearings = {
        name: {"alternate": alt, "original": original_metrics[name], "alternate_metrics": original_metrics[alt],
               "baked": source["hmtx"][name]}
        for name, alt in substitutions.items() if source["hmtx"][name][1] != original_metrics[alt][1]
    }
    glyphs = source["glyf"]
    cmap = source.getBestCmap()
    names = ["l", "a", "aacute", "acutecomb", "l.ss02"]
    names = [name for name in names if name in glyphs]
    before = {name: outlines(source, name) for name in names}
    aacute = glyphs["aacute"]
    component_offsets = [comp.getComponentInfo() for comp in aacute.components] if aacute.isComposite() else []
    glyph = glyphs["a"]
    a_hint = program(source, "a")
    gen.apply_optical_anchor(source, gen.FONT_PARAMS["entry_band"], cfg.anchor_strength)
    anchored = {name: outlines(source, name) for name in names}
    targets = {
        chr(code): outlines(source, cmap[code])
        for code in gen.STEM_SHIFT_MAP if code in cmap and glyphs[cmap[code]].numberOfContours > 0
    }
    gen.apply_stem_shift_disambiguation(source)
    moved_points = {}
    for char, (old_coords, _, old_flags) in targets.items():
        new_coords, _, _ = outlines(source, cmap[ord(char)])
        moved_points[char] = [
            {"index": index, "on_curve": bool(old_flags[index]), "before": old, "after": new}
            for index, (old, new) in enumerate(zip(old_coords, new_coords, strict=True)) if old != new
        ]
    gen.raise_xheight(source, cfg.xheight_factor)
    scaled = {name: outlines(source, name) for name in names}
    scale_changes = {name: [sum(x != y for x, y in zip(before[name][0], anchored[name][0])),
                            sum(x != y for x, y in zip(anchored[name][0], scaled[name][0]))]
                     for name in names}
    before_flatten = {name: outlines(source, name) for name in source.getGlyphOrder()
                      if glyphs[name].isComposite()}
    gen.flatten_composites(source)
    changed_flatten = [name for name, old in before_flatten.items() if old != outlines(source, name)]
    parent = Transform(1, .5, 0, 1, 12, 20)
    child = Transform(.5, 0, .25, 1.5, -8, 15)
    expected = parent.transform(child).transformPoint((30, 50))
    observed = Transform(*gen._compose_transforms(parent, child)).transformPoint((30, 50))
    return {
        "baked_substitution_count": len(substitutions),
        "mismatched_alternate_bearings": mismatched_bearings,
        "counts_changed_points_after_anchor_and_xheight": scale_changes,
        "aacute_original_component_transforms": component_offsets,
        "aacute_still_composite_after_anchor_and_xheight": bool(aacute.isComposite()),
        "transformed_a_kept_same_nonempty_program": bool(a_hint) and a_hint == program(source, "a"),
        "source_a_has_program_after_geometry": bool(glyph.program.getBytecode()),
        "stem_points": moved_points,
        "composites_before_final_flatten": len(before_flatten),
        "flatten_point_representation_changed": len(changed_flatten),
        "flatten_examples": changed_flatten[:12],
        "affine_reference_point_expected_actual": [expected, observed],
        "source_glyph_categories": Counter(unicodedata.category(chr(code)) for code in cmap),
    }


def unavailable_tools(gen):
    with TemporaryDirectory() as directory:
        source = Path(directory) / "font.ttf"
        source.touch()
        with patch.dict("os.environ", {"WOFF2_BIN": "/bin/false"}), patch.object(gen, "OUT_WEB", directory):
            result = gen.compress_to_woff2(str(source))
        with patch.object(gen.shutil, "which", return_value="/bin/false"):
            hinted = gen.auto_hint(str(source), str(source.with_name("hinted.ttf")))
        return {"failed_compress_return": result, "woff2_created": source.with_suffix(".woff2").exists(),
                "failed_hint_return": hinted, "hinted_ttf_created": source.with_name("hinted.ttf").exists()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    args = parser.parse_args()
    build = args.build.resolve()
    gen = read_generator(build / "Generator Tools/font.py")
    evidence = {}
    for style in STYLES:
        source_path = build / "base_fonts" / f"Inter-{style}.ttf"
        with TTFont(source_path) as source:
            for family in FAMILIES:
                built_path = build / "fonts/ttf" / f"EasyType{family}-{style}.ttf"
                with TTFont(built_path) as built:
                    evidence[built_path.stem] = font_findings(source, built, source_path, built_path)
    stages = {}
    for style in STYLES:
        with TTFont(build / "base_fonts" / f"Inter-{style}.ttf") as source:
            stages[style] = trace_stages(source, gen)
    print(json.dumps({"fonts": evidence, "stages": stages, "tool_failures": unavailable_tools(gen)},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
