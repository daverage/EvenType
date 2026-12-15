#!/usr/bin/env python3
"""
EvenType Font Builder
=====================
Builds:
  • fonts/ttf/*.ttf   — hinted, platform-safe TrueType
  • fonts/web/*.woff2 — compressed webfonts

Supports:
  Latin + Latin-Extended + Greek + Cyrillic

Base font: Inter v4.1 (rsms/inter), downloaded from GitHub releases.
Inter's ss02 and cv05 disambiguation alternates are baked into the
default glyph set before EvenType modifications are applied.

Requires:
  pip install fonttools requests
Native tools:
  brew install woff2 ttfautohint

Usage:
  python3 font.py                          # build all families
  python3 font.py --family "Even Type Sans" # one family only
  python3 font.py --dry-run               # validate, no output
  python3 font.py --no-hint               # skip ttfautohint
  python3 font.py --version
"""

from __future__ import annotations

import argparse
from array import array
import concurrent.futures
import datetime as dt
import enum
import fractions
import hashlib
from importlib.util import find_spec
import json
import logging
import os
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from collections.abc import Callable, Iterator
from copy import copy, deepcopy
from dataclasses import dataclass
from typing import Any

import requests

from repository_metadata import repository_url
from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildLookup, buildPairPosGlyphsSubtable, buildStatTable
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates, OVERLAP_COMPOUND, flagOverlapSimple
from fontTools.ttLib.tables.otBase import ValueRecord
from fontTools.ttLib.tables.otTables import Anchor, BaseRecord

# ─── Logging ──────────────────────────────────────────────────────────────────

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
log = logging.getLogger("eventype")

# ─── Paths ────────────────────────────────────────────────────────────────────

SCRIPT_DIR        = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT         = os.path.dirname(SCRIPT_DIR)
with open(os.path.join(SCRIPT_DIR, "kerning-adjustments.json"), encoding="utf-8") as kerning_file:
    KERNING_ADJUSTMENTS: dict[str, dict[str, int]] = json.load(kerning_file)

BASECACHE         = os.path.join(REPO_ROOT, "base_fonts")
OUT_TTF           = os.path.join(REPO_ROOT, "fonts", "ttf")
OUT_WEB           = os.path.join(REPO_ROOT, "fonts", "web")
BUILD_REPORT_PATH = os.path.join(REPO_ROOT, "fonts", "build_report.json")

for _d in (BASECACHE, OUT_TTF, OUT_WEB):
    os.makedirs(_d, exist_ok=True)

# ─── Inter source ─────────────────────────────────────────────────────────────

INTER_RELEASE_URL = (
    "https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip"
)
INTER_ZIP_CACHE = os.path.join(BASECACHE, "Inter-4.1.zip")
BASES = {
    "Regular":    "Inter-Regular.ttf",
    "Italic":     "Inter-Italic.ttf",
    "Bold":       "Inter-Bold.ttf",
    "BoldItalic": "Inter-BoldItalic.ttf",
}

INTER_TTF_SHA256 = {
    "Regular": "40d692fce188e4471e2b3cba937be967878f631ad3ebbbdcd587687c7ebe0c82",
    "Italic": "bbc051dd204b5019a1aa0bc0ae2aa8a05ab13e7a3f979fa357631dc7feb6833a",
    "Bold": "288316099b1e0a47a4716d159098005eef7c0066921f34e3200393dbdb01947f",
    "BoldItalic": "948405a16cdc62701da5f4005ed068ca5f4d27061d98f7974ccfc37831d9581d",
}

# ─── Version ──────────────────────────────────────────────────────────────────

VERSION_DISPLAY = "1.1.0"
VERSION_DECIMAL = "1.100"
VERSION_STR     = f"EvenType v{VERSION_DISPLAY}"

# ─── Families ─────────────────────────────────────────────────────────────────

STYLE_WEIGHTS = {
    "Regular":    (400, "Regular"),
    "Italic":     (400, "Italic"),
    "Bold":       (700, "Bold"),
    "BoldItalic": (700, "Bold Italic"),
}

@dataclass
class FamilyConfig:
    anchor_strength: float
    xheight_factor:  float
    letter_spacing:  float
    word_spacing:    float
    micro_level:     float

FAMILIES: dict[str, FamilyConfig] = {
    "Even Type Sans": FamilyConfig(
        anchor_strength=0.25,
        xheight_factor=1.03,
        letter_spacing=1.06,
        word_spacing=1.12,
        micro_level=0.8,
    ),
    "Even Type Focus": FamilyConfig(
        anchor_strength=0.40,
        xheight_factor=1.06,
        letter_spacing=1.14,
        word_spacing=1.24,
        micro_level=1.0,
    ),
    "Even Type Steady": FamilyConfig(
        anchor_strength=0.55,
        xheight_factor=1.10,
        letter_spacing=1.22,
        word_spacing=1.32,
        micro_level=1.0,
    ),
}

# ─── Tuning parameters ────────────────────────────────────────────────────────

FONT_PARAMS: dict[str, Any] = {
    # Optical anchoring — fraction of glyph width treated as entry zone
    "entry_band": 0.18,

    # Platform metric safety floors (units)
    "win_ascent_min":  1084,
    "win_descent_min": 427,

    # Proportion guard — minimum ratios post x-height scaling
    "proportions": {
        "ascender_xheight_ratio":  1.2,
        "descender_xheight_ratio": 0.35,
    },

    # Stem disambiguation — shift the extreme terminus point outward.
    # No new points are added; the adjacent Bezier handles naturally
    # curve to create the shoulder. shoulder_width is UPM-relative.
    "stem_shift": {
        "enabled":                True,
        "shoulder_width":         0.04,  # q — stem tip is relatively open
        "shoulder_width_reduced": 0.03,  # b, p — bowl junction adds apparent mass
        "y_tolerance":            0.05,
    },

    # Per-glyph anchor strengths — lowercase
    "anchor_lc": {
        "a":0.28,"b":0.16,"c":0.34,"d":0.22,"e":0.32,"f":0.22,
        "g":0.26,"h":0.16,"i":0.16,"j":0.16,"k":0.18,"l":0.14,
        "m":0.20,"n":0.18,"o":0.32,"p":0.22,"q":0.22,"r":0.22,
        "s":0.24,"t":0.20,"u":0.22,"v":0.14,"w":0.16,"x":0.16,
        "y":0.16,"z":0.16,
    },
    # Per-glyph anchor strengths — uppercase
    "anchor_uc": {
        "A":0.08,"B":0.20,"C":0.22,"D":0.20,"E":0.22,"F":0.20,
        "G":0.22,"H":0.18,"I":0.00,"J":0.20,"K":0.20,"L":0.22,
        "M":0.20,"N":0.20,"O":0.22,"P":0.20,"Q":0.22,"R":0.20,
        "S":0.22,"T":0.22,"U":0.20,"V":0.16,"W":0.18,"X":0.16,
        "Y":0.16,"Z":0.14,
    },
    # Per-glyph advance-width micro-tuning (UPM-relative, signed)
    "micro_spacing_em": {
        "m":+0.010,"w":+0.009,"M":+0.012,"W":+0.012,
        "g":+0.008,"G":+0.010,"Q":+0.010,"8":+0.010,"0":+0.006,
        "n":+0.006,"h":+0.006,"u":+0.006,"r":+0.004,
        "p":+0.004,"q":+0.004,"o":-0.002,"O":-0.009,
        "i":-0.005,"l":-0.006,"I":-0.006,"1":-0.006,
        "|":-0.006,"t":-0.004,"f":-0.003,"j":-0.003,
        ":":-0.003,";":-0.003,
    },
}

# ─── Stem-shift disambiguation map ───────────────────────────────────────────

class StemPosition(enum.Enum):
    """Which extreme point to shift for stem disambiguation.

    top_left    = leftmost  point near y_max (b-type entry)
    top_right   = rightmost point near y_max
    bottom_left = leftmost  point near y_min (p-type descender)
    bottom_right= rightmost point near y_min (q-type descender)
    """
    top_left     = "top_left"
    top_right    = "top_right"
    bottom_left  = "bottom_left"
    bottom_right = "bottom_right"

# Declarative: codepoint → which extreme point to shift.
# Add codepoints here to extend to new scripts — no other code changes needed.

_TL = StemPosition.top_left
_TR = StemPosition.top_right
_BL = StemPosition.bottom_left
_BR = StemPosition.bottom_right

STEM_SHIFT_MAP: dict[int, StemPosition] = {
    0x0062: _TL,  # b  Latin
    0x0064: _TR,  # d  Latin
    0x0431: _TL,  # б  Cyrillic be
    0x0411: _TL,  # Б  Cyrillic Be
    0x03B2: _TL,  # β  Greek beta
    0x00FE: _TL,  # þ  Latin thorn
    0x044C: _TL,  # ь  Cyrillic soft sign
    0x044A: _TL,  # ъ  Cyrillic hard sign
    0x042A: _TL,  # Ъ  Cyrillic Hard Sign
    0x042C: _TL,  # Ь  Cyrillic Soft Sign
    0x0070: _BL,  # p  Latin
    0x0440: _BL,  # р  Cyrillic er
    0x0420: _BL,  # Р  Cyrillic Er
    0x03C1: _BL,  # ρ  Greek rho
    0x0071: _BR,  # q  Latin
    # These share identical stem geometry with their base forms
    0x0253: _TL,  # ɓ  Latin small b with hook (IPA/African)
    0x0180: _TL,  # ƀ  Latin small b with stroke
    0x018C: _TL,  # ƌ  Latin small d with topbar (mirror of b-form)
    0x01A5: _BL,  # ƥ  Latin small p with hook
    0x02A0: _BR,  # ʠ  Latin small q with hook
    0x0036: _TR,  # 6  top curves right, distinguishes from 9
    0x0039: _BL,  # 9  bottom curves left, distinguishes from 6
}

# ─── Greek + Cyrillic → Latin anchor analogues ────────────────────────────────

ANCHOR_BASE_MAP: dict[str, str] = {
    "Α":"A","Β":"B","Γ":"C","Δ":"A","Ε":"E","Ζ":"Z","Η":"H","Θ":"O",
    "Ι":"I","Κ":"K","Λ":"A","Μ":"M","Ν":"N","Ξ":"E","Ο":"O","Π":"H",
    "Ρ":"P","Σ":"S","Τ":"T","Υ":"Y","Φ":"F","Χ":"X","Ψ":"Y","Ω":"O",
    "α":"a","β":"b","γ":"c","δ":"a","ε":"e","ζ":"z","η":"h","θ":"o",
    "ι":"i","κ":"k","λ":"a","μ":"m","ν":"n","ξ":"e","ο":"o","π":"h",
    "ρ":"p","σ":"s","τ":"t","υ":"u","φ":"f","χ":"x","ψ":"y","ω":"o",
    "А":"A","В":"B","С":"C","Е":"E","Н":"H","К":"K","М":"M","О":"O",
    "Р":"P","Т":"T","У":"Y","Х":"X",
    "а":"a","в":"b","е":"e","к":"k","м":"m","н":"n","о":"o",
    "р":"p","с":"c","т":"t","у":"y","х":"x",
}

# ─── Runtime state ────────────────────────────────────────────────────────────

FAMILY_METRICS: dict[str, dict[str, dict[str, int]]] = {}

# ─── Inter download ───────────────────────────────────────────────────────────

def _inter_zip_is_valid() -> bool:
    """Return True only if the cached zip exists and is a valid ZIP file."""
    if not os.path.exists(INTER_ZIP_CACHE):
        return False
    try:
        with zipfile.ZipFile(INTER_ZIP_CACHE) as zf:
            bad = zf.testzip()
            if bad:
                log.warning("Cached Inter zip is corrupt (first bad file: %s)", bad)
                return False
        return True
    except zipfile.BadZipFile:
        log.warning("Cached Inter zip is not a valid ZIP file")
        return False


def download_inter_zip() -> str:
    """Download Inter v4.1 release zip to BASECACHE if not already present and valid."""
    if _inter_zip_is_valid():
        log.info("✓ Found cached Inter zip")
        return INTER_ZIP_CACHE

    if os.path.exists(INTER_ZIP_CACHE):
        log.warning("Removing corrupt/partial Inter zip cache")
        os.remove(INTER_ZIP_CACHE)

    log.info("Downloading Inter v4.1…")
    tmp = INTER_ZIP_CACHE + ".part"
    try:
        r = requests.get(INTER_RELEASE_URL, stream=True)
        r.raise_for_status()
        with open(tmp, "wb") as fh:
            for chunk in r.iter_content(chunk_size=8192):
                fh.write(chunk)
        # Validate before promoting to final path
        if not zipfile.is_zipfile(tmp):
            raise RuntimeError("Downloaded file is not a valid ZIP")
        os.replace(tmp, INTER_ZIP_CACHE)
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    log.info("✓ Downloaded → %s", INTER_ZIP_CACHE)
    return INTER_ZIP_CACHE


def extract_base(style_filename: str) -> str:
    """Extract one static Inter TTF from the release zip."""
    dest = os.path.join(BASECACHE, style_filename)
    if os.path.exists(dest):
        log.info("✓ Found %s", style_filename)
        return dest
    with zipfile.ZipFile(download_inter_zip()) as zf:
        match = next(
            (e for e in zf.namelist()
             if e.endswith(f"/{style_filename}") or e == style_filename),
            None,
        )
        if match is None:
            available = [e for e in zf.namelist() if e.endswith(".ttf")]
            raise FileNotFoundError(
                f"{style_filename} not found in Inter zip. "
                f"Available TTFs: {available}"
            )
        with zf.open(match) as src, open(dest, "wb") as out:
            out.write(src.read())
    log.info("✓ Extracted %s", style_filename)
    return dest

# ─── Low-level helpers ────────────────────────────────────────────────────────

def get_base_letter(ch: str) -> str:
    """Strip diacritics and return the base Latin letter."""
    for c in unicodedata.normalize("NFD", ch):
        if c.isalpha():
            return c
    return ch


def set_coords(
    glyph: Any,
    coords: list[tuple[int, int]],
    end_pts: list[int],
    flags: list[int],
) -> None:
    """Write coordinate data back to a glyph in place."""
    if len(coords) != len(flags):
        flags = list(flags) + [flags[-1]] * abs(len(coords) - len(flags))
    glyph.coordinates      = GlyphCoordinates(coords)
    glyph.endPtsOfContours = end_pts
    glyph.flags            = flags


def ensure_program(glyph: Any) -> None:
    """Attach an empty hinting program if the attribute is absent."""
    from fontTools.ttLib.tables.ttProgram import Program
    if not hasattr(glyph, "program") or glyph.program is None:
        glyph.program = Program()

# ─── GSUB disambiguation baking ──────────────────────────────────────────────

def verify_inter_gsub(tt: TTFont) -> None:
    """Confirm the base font is Inter and has expected GSUB features."""
    gsub = tt.get("GSUB")
    if not gsub or not gsub.table.FeatureList:
        raise RuntimeError(
            "No GSUB table — this does not appear to be Inter."
        )
    found = {fr.FeatureTag for fr in gsub.table.FeatureList.FeatureRecord}
    for tag in ("ss02", "cv05"):
        if tag in found:
            log.info("✓ GSUB '%s' present", tag)
        else:
            log.warning("GSUB '%s' absent — baking will skip it", tag)
    if "ss02" not in found:
        raise RuntimeError(
            f"ss02 missing. Inter v4.0+ required. Found: {sorted(found)}"
        )


def bake_disambiguation_defaults(
    tt: TTFont,
    feature_tags: frozenset[str] = frozenset({"ss02", "cv05"}),
) -> dict[str, str]:
    """Copy Inter's disambiguation alternates into the default glyph slots.

    Inter's ss02 set has professionally drawn alternates for I (with serifs),
    l (with foot curve), slashed zero, and other confusable glyphs. cv05
    provides a distinct lowercase l. Baking them into the defaults means
    every reader gets the benefit without needing CSS font-feature-settings.
    """
    gsub = tt.get("GSUB")
    if not gsub:
        log.warning("No GSUB — skipping disambiguation baking")
        return {}
    table = gsub.table
    if not table.FeatureList or not table.LookupList:
        return {}

    target_lookups: set[int] = set()
    for fr in table.FeatureList.FeatureRecord:
        if fr.FeatureTag in feature_tags:
            target_lookups.update(fr.Feature.LookupListIndex)

    substitutions: dict[str, str] = {}
    for idx in sorted(target_lookups):
        for sub in table.LookupList.Lookup[idx].SubTable:
            if hasattr(sub, "mapping"):
                substitutions.update(sub.mapping)

    if not substitutions:
        log.warning("No SingleSubst mappings found in target GSUB lookups")
        return {}

    glyf  = tt["glyf"]
    hmtx  = tt["hmtx"].metrics
    baked = {}
    skipped = 0

    for default_name, alt_name in substitutions.items():
        if default_name not in glyf or alt_name not in glyf:
            skipped += 1
            continue
        alt     = glyf[alt_name]
        default = glyf[default_name]
        default.numberOfContours = alt.numberOfContours
        if alt.numberOfContours >= 0:
            coords, end_pts, flags = alt.getCoordinates(glyf)
            default.coordinates      = GlyphCoordinates(coords)
            default.endPtsOfContours = list(end_pts)
            default.flags            = list(flags)
            if hasattr(default, "components"):
                default.components = []
            default.program = (
                alt.program
                if hasattr(alt, "program") and alt.program is not None
                else __import__(
                    "fontTools.ttLib.tables.ttProgram", fromlist=["Program"]
                ).Program()
            )
        elif alt.isComposite():
            default.components = list(alt.components)
            for attr in ("coordinates", "endPtsOfContours", "flags"):
                if hasattr(default, attr):
                    delattr(default, attr)
            if hasattr(alt, "program") and alt.program is not None:
                default.program = alt.program
            elif hasattr(default, "program"):
                del default.program

        if alt_name in hmtx and default_name in hmtx:
            hmtx[default_name] = hmtx[alt_name]

        log.info("  ✓ Baked: %s ← %s", default_name, alt_name)
        baked[default_name] = alt_name

    log.info("✓ GSUB baking: %d promoted, %d skipped", len(baked), skipped)
    copy_baked_layout(tt, baked)
    return baked

def copy_baked_layout(tt: TTFont, baked: dict[str, str]) -> None:
    """Use the promoted outlines' existing mark anchors and pair positioning."""
    if "GPOS" not in tt or not baked:
        return
    gpos = tt["GPOS"].table
    if not gpos.LookupList:
        return
    aliases = {}
    for default, alternate in baked.items():
        aliases.setdefault(alternate, []).append(default)

    def replacements(glyph):
        unchanged = [] if glyph in baked else [glyph]
        return unchanged + aliases.get(glyph, [])

    def ordered(names):
        return sorted(names, key=tt.getGlyphID)

    for lookup in gpos.LookupList.Lookup:
        for subtable in lookup.SubTable:
            lookup_type = lookup.LookupType
            if lookup_type == 9:
                lookup_type, subtable = subtable.ExtensionLookupType, subtable.ExtSubTable
            if lookup_type == 4:
                records = {
                    replacement: deepcopy(record)
                    for name, record in zip(subtable.BaseCoverage.glyphs, subtable.BaseArray.BaseRecord, strict=True)
                    for replacement in replacements(name)
                }
                coverage = ordered(records)
                subtable.BaseCoverage.glyphs = coverage
                subtable.BaseArray.BaseRecord = [records[name] for name in coverage]
                subtable.BaseArray.BaseCount = len(coverage)
            elif lookup_type == 2 and subtable.Format == 2:
                subtable.Coverage.glyphs = ordered({
                    replacement for name in subtable.Coverage.glyphs for replacement in replacements(name)
                })
                for classes in (subtable.ClassDef1, subtable.ClassDef2):
                    classes.classDefs = {
                        replacement: value
                        for name, value in classes.classDefs.items()
                        for replacement in replacements(name)
                    }
            elif lookup_type == 2 and subtable.Format == 1:
                pair_sets = {}
                for name, pair_set in zip(subtable.Coverage.glyphs, subtable.PairSet, strict=True):
                    pairs = {}
                    for record in pair_set.PairValueRecord:
                        for second in replacements(record.SecondGlyph):
                            pair = copy(record)
                            pair.SecondGlyph = second
                            pairs[second] = pair
                    if not pairs:
                        continue
                    new_set = copy(pair_set)
                    new_set.PairValueRecord = [pairs[second] for second in ordered(pairs)]
                    new_set.PairValueCount = len(pairs)
                    for first in replacements(name):
                        pair_sets[first] = new_set
                coverage = ordered(pair_sets)
                subtable.Coverage.glyphs = coverage
                subtable.PairSet = [pair_sets[name] for name in coverage]
                subtable.PairSetCount = len(coverage)


def transform_targets(
    tt: TTFont, alternates: dict[str, str] | None = None
) -> Iterator[tuple[str, str]]:
    """Carry the base character's role to alternates without a public encoding."""
    cmap = tt.getBestCmap() or {}
    encoded = {name for code, name in cmap.items() if unicodedata.category(chr(code)) != "Co"}
    for code, name in cmap.items():
        char = chr(code)
        yield char, name
        alternate = alternates.get(name) if alternates else None
        if alternate and alternate not in encoded:
            yield char, alternate


# ─── Optical entry anchoring ──────────────────────────────────────────────────

def apply_optical_anchor(
    tt: TTFont, entry_band: float, global_strength: float, alternates: dict[str, str] | None = None
) -> None:
    """Shift entry-side glyph points leftward to create fixation anchors.

    Covers Latin, Latin-Extended, Greek, and Cyrillic. Each glyph is
    given a tapered leftward shift across the entry_band fraction of its
    width, scaled by the per-character strength from FONT_PARAMS.
    """
    glyf     = tt["glyf"]
    affected = set()

    for ch, gname in transform_targets(tt, alternates):
        if not (
            ("\u0000" <= ch <= "\u024F")
            or ("\u1E00" <= ch <= "\u1EFF")
            or ("\u0370" <= ch <= "\u03FF")
            or ("\u0400" <= ch <= "\u04FF")
        ):
            continue
        base     = ANCHOR_BASE_MAP.get(ch, get_base_letter(ch))
        strength = (
            FONT_PARAMS["anchor_lc"].get(base)
            or FONT_PARAMS["anchor_uc"].get(base)
        )
        if not strength or gname in affected:
            continue
        g = glyf[gname]
        if g.numberOfContours <= 0:
            continue
        coords, end_pts, flags = g.getCoordinates(glyf)
        if not coords:
            continue

        s     = strength * global_strength
        xs    = [x for x, _ in coords]
        x_min = min(xs)
        width = max(1, max(xs) - x_min)
        new_coords = [
            (
                int(x - s * (1.0 - (x - x_min) / width / entry_band) * width)
                if (x - x_min) / width <= entry_band
                else x,
                y,
            )
            for x, y in coords
        ]
        set_coords(g, new_coords, list(end_pts), list(flags))
        affected.add(gname)

    log.info("✓ Anchoring: %d glyphs (strength=%.2f)", len(affected), global_strength)

# ─── X-height scaling ─────────────────────────────────────────────────────────

def move_mark_base_anchors(tt: TTFont, bases: set[str], scale_y: Callable[[int], int]) -> None:
    """Apply the lowercase Y transform to the base side of Inter mark attachments."""
    if "GPOS" not in tt:
        return
    lookups = tt["GPOS"].table.LookupList
    if not lookups:
        return
    for lookup in lookups.Lookup:
        for subtable in lookup.SubTable:
            lookup_type = lookup.LookupType
            if lookup_type == 9:
                lookup_type, subtable = subtable.ExtensionLookupType, subtable.ExtSubTable
            if lookup_type != 4:
                continue
            for name, base in zip(subtable.BaseCoverage.glyphs, subtable.BaseArray.BaseRecord, strict=True):
                if name not in bases:
                    continue
                for index, anchor in enumerate(base.BaseAnchor):
                    if anchor is not None and scale_y(anchor.YCoordinate) != anchor.YCoordinate:
                        moved = copy(anchor)
                        moved.YCoordinate = scale_y(anchor.YCoordinate)
                        base.BaseAnchor[index] = moved


def move_composite_accents(
    tt: TTFont, targets: dict[str, str], base_tops: dict[str, tuple[int, int]]
) -> None:
    """Keep existing gaps for above-base accents in lowercase composites."""
    glyf = tt["glyf"]
    for name, char in targets.items():
        if not char.islower() or not any(unicodedata.combining(c) for c in unicodedata.normalize("NFD", char)):
            continue
        glyph = glyf[name]
        if not glyph.isComposite():
            continue
        first, *accents = glyph.components
        if first.glyphName not in base_tops or hasattr(first, "transform") or not hasattr(first, "y"):
            continue
        old_top, new_top = base_tops[first.glyphName]
        if old_top == new_top:
            continue
        for index, accent in enumerate(accents, start=1):
            if not hasattr(accent, "y") or hasattr(accent, "transform"):
                continue
            coords, _, _ = glyf[accent.glyphName].getCoordinates(glyf)
            if coords and min(y for _, y in coords) + accent.y > old_top + first.y:
                moved = copy(accent)
                moved.y += new_top - old_top
                glyph.components[index] = moved


def raise_xheight(tt: TTFont, factor: float, alternates: dict[str, str] | None = None) -> None:
    """Scale only the x-height zone; translate ascenders by the same delta.

    Naive y*factor scaling would also enlarge ascenders, compressing the
    ascender/x-height ratio. This function scales y in (0, xheight_y]
    and shifts y > xheight_y by the absolute delta, keeping ascender
    height constant while genuinely raising the x-height.
    """
    if abs(factor - 1.0) < 1e-3:
        return
    os2       = tt["OS/2"]
    xheight_y = int(getattr(os2, "sxHeight", 0))
    if xheight_y <= 0:
        raise ValueError("OS/2.sxHeight must be positive before raise_xheight")
    new_xh  = int(round(xheight_y * factor))
    delta_y = new_xh - xheight_y
    glyf    = tt["glyf"]

    def scale_y(y: int) -> int:
        if y > xheight_y:
            return y + delta_y
        if y > 0:
            return int(round(y * factor))
        return y

    targets = {}
    for char, name in transform_targets(tt, alternates):
        if char.islower():
            targets.setdefault(name, char)

    base_tops = {}
    for name in targets:
        glyph = glyf[name]
        if glyph.numberOfContours <= 0:
            continue
        coords, ends, flags = glyph.getCoordinates(glyf)
        if not coords:
            continue
        updated = [(x, scale_y(y)) for x, y in coords]
        base_tops[name] = (max(y for _, y in coords), max(y for _, y in updated))
        set_coords(glyph, updated, ends, flags)

    move_composite_accents(tt, targets, base_tops)
    move_mark_base_anchors(tt, set(base_tops), scale_y)

    os2.sxHeight = new_xh
    log.info("✓ x-height ×%.2f (ascenders translated, not scaled)", factor)


def validate_proportions(tt: TTFont, family: str, style: str) -> None:
    """Halt the build if x-height scaling has broken ascender/descender ratios."""
    os2  = tt["OS/2"]
    xh   = int(os2.sxHeight)
    asc  = int(os2.sTypoAscender)
    desc = abs(int(os2.sTypoDescender))
    p    = FONT_PARAMS["proportions"]
    if asc < xh * p["ascender_xheight_ratio"]:
        raise ValueError(
            f"Proportion fail [{family} {style}]: asc={asc} xh={xh}"
        )
    if desc < xh * p["descender_xheight_ratio"]:
        raise ValueError(
            f"Proportion fail [{family} {style}]: desc={desc} xh={xh}"
        )
    log.info(
        "✓ Proportions OK [%s %s]: asc=%d xh=%d desc=%d",
        family, style, asc, xh, desc,
    )

# ─── Stem-shift disambiguation ────────────────────────────────────────────────

def apply_stem_shift_disambiguation(tt: TTFont) -> None:
    """Shift the extreme terminus point of specific stems outward.

    For each codepoint in STEM_SHIFT_MAP, finds the extreme point of the
    relevant stem (top-left for b-type, bottom-left/right for p/q-type)
    and moves it laterally. No new points are added. The adjacent Bezier
    control points remain in place, so the curve naturally bends to create
    a diagonal shoulder — exactly as a type designer would widen a stem
    terminal in a font editor.

    b and p (top_left, bottom_left) use a reduced shift because the bowl
    junction already adds optical mass to the stem side. q (bottom_right)
    uses the full shift since its descender tip is more visually isolated.

    This is the simplest possible approach: move one point, let the math
    do the rest. Robust across weights and hinting passes.
    """
    cfg = FONT_PARAMS["stem_shift"]
    if not cfg["enabled"]:
        return

    from fontTools.ttLib.tables.ttProgram import Program

    cmap           = tt.getBestCmap() or {}
    glyf           = tt["glyf"]
    upm            = tt["head"].unitsPerEm
    shift_full     = int(upm * cfg["shoulder_width"])
    shift_reduced  = int(upm * cfg["shoulder_width_reduced"])
    tol            = int(upm * cfg["y_tolerance"])
    applied        = 0

    for codepoint, position in STEM_SHIFT_MAP.items():
        glyph_name = cmap.get(codepoint)
        if not glyph_name:
            log.warning("StemShift: U+%04X not in cmap — skipped", codepoint)
            continue

        glyph = glyf.get(glyph_name)
        if glyph is None or not hasattr(glyph, "getCoordinates"):
            continue
        if glyph.numberOfContours <= 0:
            continue

        coords, end_pts, flags = glyph.getCoordinates(glyf)
        coords = list(coords)
        ys     = [y for _, y in coords]

        # Find the cluster of points near the extreme y
        extreme = max(ys) if position in (StemPosition.top_left, StemPosition.top_right) else min(ys)
        cluster = [
            (i, x, y) for i, (x, y) in enumerate(coords)
            if abs(y - extreme) <= tol
        ]
        if not cluster:
            log.warning("StemShift: no cluster found for U+%04X", codepoint)
            continue

        # b/p (bowl-side stems) get a reduced shift to compensate for the
        # optical mass the bowl junction adds. q gets the full shift.
        s = shift_reduced if position in (StemPosition.top_left, StemPosition.bottom_left) else shift_full

        if position in (StemPosition.top_left, StemPosition.bottom_left):
            ti, sx, sy = min(cluster, key=lambda t: t[1])
            coords[ti] = (sx - s, sy)
        else:
            ti, sx, sy = max(cluster, key=lambda t: t[1])
            coords[ti] = (sx + s, sy)

        glyph.coordinates = GlyphCoordinates(coords)
        glyph.program     = Program()

        log.info(
            "  ✓ StemShift [%s] U+%04X (%s) pt%d (%d,%d) → (%d,%d)  shift=%d",
            position.value, codepoint, chr(codepoint),
            ti, sx, sy, coords[ti][0], coords[ti][1], s,
        )
        applied += 1

    log.info(
        "✓ Stem-shift disambiguation: %d/%d glyphs  "
        "(full=%d units, reduced=%d units)",
        applied, len(STEM_SHIFT_MAP), shift_full, shift_reduced,
    )

# ─── Spacing ──────────────────────────────────────────────────────────────────

def apply_comfort_spacing(
    tt: TTFont, letter_factor: float, word_factor: float
) -> None:
    """Scale advance widths; space glyph uses a separate word factor."""
    hmtx = tt["hmtx"].metrics
    for gname, (adv, lsb) in list(hmtx.items()):
        if adv == 0:
            continue
        factor = word_factor if gname == "space" else letter_factor
        hmtx[gname] = (max(1, int(round(adv * factor))), lsb)
    log.info("✓ Spacing: letters×%.2f words×%.2f", letter_factor, word_factor)


def apply_micro_spacing(tt: TTFont, level: float, alternates: dict[str, str] | None = None) -> None:
    """Apply per-character advance-width fine-tuning from FONT_PARAMS."""
    if level <= 0:
        return
    upm   = tt["head"].unitsPerEm
    hmtx  = tt["hmtx"].metrics
    table = FONT_PARAMS["micro_spacing_em"]
    affected = set()
    for ch, gname in transform_targets(tt, alternates):
        key = table.get(ch) or table.get(get_base_letter(ch))
        if not key or gname not in hmtx or gname in affected:
            continue
        adv, lsb = hmtx[gname]
        if adv == 0:
            continue
        hmtx[gname] = (max(1, adv + int(round(key * level * upm))), lsb)
        affected.add(gname)
    log.info("✓ Micro-spacing: %d glyphs", len(affected))

def apply_pair_kerning(tt: TTFont, adjustments: dict[str, int]) -> None:
    """Append pair-specific X advance adjustments to the existing kerning."""
    layout = tt["GPOS"].table
    kern_features = [
        record.Feature for record in layout.FeatureList.FeatureRecord
        if record.FeatureTag == "kern"
    ]
    if not kern_features:
        raise ValueError("Pair adjustments require an existing GPOS kern feature")

    cmap = tt.getBestCmap()
    pairs = {}
    for characters, delta in adjustments.items():
        left, right = map(ord, characters)
        value = ValueRecord()
        value.XAdvance = delta
        pairs[cmap[left], cmap[right]] = (value, None)

    subtable = buildPairPosGlyphsSubtable(pairs, tt.getReverseGlyphMap())
    lookups = layout.LookupList.Lookup
    lookup_index = len(lookups)
    lookups.append(buildLookup([subtable]))
    layout.LookupList.LookupCount = len(lookups)
    for feature in kern_features:
        feature.LookupListIndex.append(lookup_index)
        feature.LookupCount = len(feature.LookupListIndex)


# ─── Naming ───────────────────────────────────────────────────────────────────

def set_naming(
    tt: TTFont, family: str, style_key: str, style_label: str, weight: int
) -> None:
    """Write Google Fonts-compatible name records and OS/2 style flags."""
    nm           = tt["name"]
    ps_name      = f"{family.replace(' ', '')}-{style_key}"
    menu_family  = family

    name_records = {
        0: (f"Copyright 2025 Andrzej Marczewski ({repository_url()}); "
            "Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter)"),
        1: menu_family,
        2: style_label,
        3: f"{VERSION_DECIMAL};{ps_name}",
        4: f"{menu_family} {style_label}",
        5: f"Version {VERSION_DECIMAL}",
        6: ps_name,
        8: "Andrzej Marczewski",
        9: "Andrzej Marczewski and The Inter Project Authors",
        11: repository_url(),
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
            "This license is available with a FAQ at: https://openfontlicense.org",
        14: "https://openfontlicense.org",
    }
    for name_id in (*name_records, 7, 12, 16, 17, 21, 22):
        nm.removeNames(nameID=name_id)
    for name_id, value in name_records.items():
        nm.setName(value, name_id, 3, 1, 0x409)

    bold = weight == 700
    italic = "Italic" in style_key
    if "OS/2" in tt:
        os2 = tt["OS/2"]
        os2.usWeightClass = weight
        sel = (
            (1 << 6 if "Regular" in style_label else 0)
            | (1 << 5 if bold else 0)
            | (1 << 0 if italic else 0)
        )
        os2.fsSelection &= ~((1 << 0) | (1 << 5) | (1 << 6))
        os2.fsSelection |= sel | (1 << 7)

    if "head" in tt:
        tt["head"].fontRevision = float(fractions.Fraction(VERSION_DECIMAL))
        tt["head"].macStyle = (tt["head"].macStyle & ~3) | int(bold) | (int(italic) << 1)

    weight_value = {"name": "Bold" if bold else "Regular", "value": weight, "flags": 0 if bold else 2}
    ital_value = {"name": "Italic", "value": 1} if italic else {
        "name": "Regular", "value": 0, "linkedValue": 1, "flags": 2
    }
    buildStatTable(tt, [
        {"tag": "wght", "name": "Weight", "values": [weight_value]},
        {"tag": "ital", "name": "Italic", "values": [ital_value]},
    ], elidedFallbackName="Regular", macNames=False)

    log.info("✓ Naming: %s", ps_name)

# ─── Metric utilities ─────────────────────────────────────────────────────────

def ensure_win_metrics(tt: TTFont) -> None:
    """Clamp Windows ascent/descent to safe minimums."""
    head = tt["head"]
    os2  = tt["OS/2"]
    os2.usWinAscent  = max(os2.usWinAscent,  head.yMax,
                           FONT_PARAMS["win_ascent_min"])
    os2.usWinDescent = max(os2.usWinDescent, abs(head.yMin),
                           FONT_PARAMS["win_descent_min"])


def recompute_xavg(tt: TTFont) -> None:
    """Recalculate OS/2.xAvgCharWidth from current advance widths."""
    vals = [adv for adv, _ in tt["hmtx"].metrics.values() if adv > 0]
    if vals:
        tt["OS/2"].xAvgCharWidth = int(round(sum(vals) / len(vals)))


def post_hint_fixup(font_path: str, hinted: bool) -> None:
    """Apply final metric fixups after hinting."""
    tt = TTFont(font_path)
    ensure_win_metrics(tt)
    recompute_xavg(tt)
    if hinted:
        tt["head"].flags |= 1 << 3  # force ppem to integer
    tt.save(font_path)

# ─── Glyph utilities ──────────────────────────────────────────────────────────

def remove_soft_hyphen(tt: TTFont) -> None:
    """Delete the soft-hyphen (U+00AD) cmap entry."""
    cmap = tt.getBestCmap()
    if cmap and 0x00AD in cmap:
        log.info("✓ Removing soft-hyphen (glyph: %s)", cmap[0x00AD])
        for table in tt["cmap"].tables:
            if table.isUnicode() and 0x00AD in table.cmap:
                del table.cmap[0x00AD]


def ensure_minus_glyph(tt: TTFont) -> None:
    """Clone a hyphen to U+2212 (MINUS SIGN) when absent."""
    cmap = tt.getBestCmap() or {}
    if 0x2212 in cmap:
        return
    order    = list(tt.getGlyphOrder())
    src_name = next(
        (c for c in ("minus", "uni2212", "hyphen", "uni2010") if c in order),
        None,
    )
    if not src_name:
        return
    glyf = tt["glyf"]
    src  = glyf[src_name]
    new  = src.__class__()
    new.numberOfContours = src.numberOfContours
    if src.numberOfContours >= 0:
        coords, end_pts, flags = src.getCoordinates(glyf)
        new.coordinates      = GlyphCoordinates(coords)
        new.endPtsOfContours = list(end_pts)
        new.flags            = list(flags)
        ensure_program(new)
        if hasattr(src, "program") and src.program is not None:
            new.program = src.program
    else:
        new.components = list(src.components)
    glyf["uni2212"] = new
    order.append("uni2212")
    tt.setGlyphOrder(order)
    if src_name in tt["hmtx"].metrics:
        tt["hmtx"].metrics["uni2212"] = tt["hmtx"].metrics[src_name]
    for table in tt["cmap"].tables:
        if table.isUnicode():
            table.cmap[0x2212] = "uni2212"


def sync_space_nbspace(tt: TTFont) -> None:
    """Keep non-breaking space width in sync with regular space."""
    hmtx = tt["hmtx"].metrics
    if "space" not in hmtx:
        return
    adv, lsb = hmtx["space"]
    for name in ("nbspace", "nonbreakingspace", "uni00A0"):
        if name in hmtx:
            hmtx[name] = (adv, lsb)


def add_double_acute(tt: TTFont) -> None:
    """Encode the combining form of Inter's existing spacing double acute."""
    cmap = tt.getBestCmap()
    if 0x030B in cmap:
        return
    spacing = cmap[0x02DD]
    acute = cmap[0x0301]
    name = "uni030B"
    glyf = tt["glyf"]
    if name in glyf:
        raise ValueError(f"Unexpected unencoded glyph {name} in Inter")
    order = list(tt.getGlyphOrder())
    glyf[name] = deepcopy(glyf[spacing])
    tt.setGlyphOrder([*order, name])
    hmtx = tt["hmtx"]
    hmtx[name] = (0, hmtx[spacing][1])
    for table in tt["cmap"].tables:
        if table.isUnicode() and table.format != 14:
            table.cmap[0x030B] = name

    gdef = tt["GDEF"].table
    gdef.GlyphClassDef.classDefs[name] = gdef.GlyphClassDef.classDefs[acute]
    for coverage in gdef.MarkGlyphSetsDef.Coverage:
        if acute in coverage.glyphs:
            coverage.glyphs.append(name)

    def centre(glyph_name: str) -> float:
        glyph = glyf[glyph_name]
        points, _, _ = glyph.getCoordinates(glyf)
        x_values = [x for x, _ in points]
        return (min(x_values) + max(x_values)) / 2

    offset = otRound(centre(spacing) - centre(acute))

    def shift_anchor(anchor):
        moved = copy(anchor)
        moved.XCoordinate += offset
        return moved

    # Follow the existing acute's base and stacking attachment classes.
    for lookup in tt["GPOS"].table.LookupList.Lookup:
        for subtable in lookup.SubTable:
            if lookup.LookupType == 4:
                add_mark_attachment(subtable.MarkCoverage, subtable.MarkArray, acute, name, shift_anchor)
            elif lookup.LookupType == 6:
                add_mark_attachment(subtable.Mark1Coverage, subtable.Mark1Array, acute, name, shift_anchor)
                if acute in subtable.Mark2Coverage.glyphs:
                    index = subtable.Mark2Coverage.glyphs.index(acute)
                    array = subtable.Mark2Array
                    record = copy(array.Mark2Record[index])
                    record.Mark2Anchor = [shift_anchor(a) if a is not None else None for a in record.Mark2Anchor]
                    array.Mark2Record.append(record)
                    array.Mark2Count = len(array.Mark2Record)
                    subtable.Mark2Coverage.glyphs.append(name)


def add_mark_attachment(coverage, array, source: str, target: str, shift_anchor) -> None:
    if source in coverage.glyphs:
        record = copy(array.MarkRecord[coverage.glyphs.index(source)])
        record.MarkAnchor = shift_anchor(record.MarkAnchor)
        array.MarkRecord.append(record)
        array.MarkCount = len(array.MarkRecord)
        coverage.glyphs.append(target)


def add_capital_dz_with_caron(tt: TTFont) -> None:
    """Build U+01C4 from the two letters in its Unicode compatibility decomposition."""
    cmap = tt.getBestCmap()
    code = 0x01C4
    if code in cmap:
        return

    # Derive layout from the already transformed D and Z with caron. Their
    # Inter pair has no kern adjustment in any of the four static styles.
    glyf, metrics = tt["glyf"], tt["hmtx"]
    coordinates = GlyphCoordinates()
    contours = []
    flags = array("B")
    advance = 0
    for char in unicodedata.normalize("NFKC", chr(code)):
        base = cmap[ord(char)]
        points, ends, base_flags = glyf[base].getCoordinates(glyf)
        width, bearing = metrics[base]
        offset = advance + bearing - min(x for x, _ in points)
        contours.extend(end + len(coordinates) for end in ends)
        coordinates.extend((x + offset, y) for x, y in points)
        flags.extend(base_flags)
        advance += width
    # The combined outline starts on D. Component-local overlap flags should
    # not carry over to later contours in an OpenType simple glyph.
    for index in range(1, len(flags)):
        flags[index] &= ~flagOverlapSimple

    glyph = Glyph()
    glyph.numberOfContours = len(contours)
    set_coords(glyph, coordinates, contours, flags)
    ensure_program(glyph)
    name = "uni01C4"
    order = list(tt.getGlyphOrder())
    glyf[name] = glyph
    tt.setGlyphOrder([*order, name])
    metrics[name] = (advance, min(x for x, _ in coordinates))
    tt["GDEF"].table.GlyphClassDef.classDefs[name] = 1
    for table in tt["cmap"].tables:
        if table.isUnicode() and table.format != 14:
            table.cmap[code] = name


def add_capital_el_with_descender(tt: TTFont) -> None:
    """Fit the lowercase EL descender to the existing uppercase EL."""
    cmap = tt.getBestCmap()
    code = 0x052E
    if code in cmap:
        return

    glyf, metrics = tt["glyf"], tt["hmtx"]
    capital, small, small_descender = (cmap[cp] for cp in (0x041B, 0x043B, 0x052F))
    cap_points, cap_ends, cap_flags = glyf[capital].getCoordinates(glyf)
    small_points, small_ends, _ = glyf[small].getCoordinates(glyf)
    source_points, source_ends, source_flags = glyf[small_descender].getCoordinates(glyf)
    count = len(small_points)
    # Inter's lowercase composite is EL followed by its Cyrillic tick component.
    # Verify that relationship after the common transformations and flattening.
    if source_points[:count] != list(small_points) or source_ends[:len(small_ends)] != list(small_ends):
        raise ValueError("Inter lowercase EL with descender no longer starts with lowercase EL")

    # Transfer the tick's horizontal relationship to the right foot at the
    # baseline. The outer bounding box is unsuitable for slanted EL.
    shift = (max(x for x, y in cap_points if y == 0)
             - max(x for x, y in small_points if y == 0))
    coordinates = GlyphCoordinates(cap_points)
    coordinates.extend((x + shift, y) for x, y in source_points[count:])
    ends = [*cap_ends, *(end - count + len(cap_points) for end in source_ends[len(small_ends):])]
    flags = array("B", (*cap_flags, *source_flags[count:]))
    flags[0] |= flagOverlapSimple

    glyph = Glyph()
    glyph.numberOfContours = len(ends)
    set_coords(glyph, coordinates, ends, flags)
    ensure_program(glyph)
    name = "uni052E"
    order = list(tt.getGlyphOrder())
    glyf[name] = glyph
    tt.setGlyphOrder([*order, name])
    advance_delta = metrics[small_descender][0] - metrics[small][0]
    metrics[name] = (metrics[capital][0] + advance_delta, min(x for x, _ in coordinates))
    tt["GDEF"].table.GlyphClassDef.classDefs[name] = 1
    for table in tt["cmap"].tables:
        if table.isUnicode() and table.format != 14:
            table.cmap[code] = name


def add_combining_vertical_line_below(tt: TTFont) -> None:
    """Use Inter's low vertical stroke with the existing below-mark anchors."""
    cmap = tt.getBestCmap()
    code = 0x0329
    if code in cmap:
        return
    low_line, dot = (cmap[cp] for cp in (0x02CC, 0x0323))
    glyf = tt["glyf"]
    points, ends, flags = glyf[low_line].getCoordinates(glyf)
    dot_points, _, _ = glyf[dot].getCoordinates(glyf)
    top = max(y for _, y in points)
    top_edge = [x for x, y in points if y == top]
    centre = otRound((min(top_edge) + max(top_edge)) / 2)
    y_shift = max(y for _, y in dot_points) - top
    # The outline remains zero-advance and keeps the slant and weight of
    # Inter's low vertical line. Align its upper edge with the dot's gap.
    coordinates = GlyphCoordinates((x, y + y_shift) for x, y in points)
    glyph = Glyph()
    glyph.numberOfContours = len(ends)
    set_coords(glyph, coordinates, ends, flags)
    ensure_program(glyph)

    name = "uni0329"
    order = list(tt.getGlyphOrder())
    glyf[name] = glyph
    tt.setGlyphOrder([*order, name])
    tt["hmtx"][name] = (0, min(x for x, _ in coordinates))
    gdef = tt["GDEF"].table
    gdef.GlyphClassDef.classDefs[name] = 3
    for coverage in gdef.MarkGlyphSetsDef.Coverage:
        if dot in coverage.glyphs:
            coverage.glyphs.append(name)
    for table in tt["cmap"].tables:
        if table.isUnicode() and table.format != 14:
            table.cmap[code] = name

    def anchor_line(anchor):
        moved = copy(anchor)
        moved.XCoordinate = centre
        return moved

    for lookup in tt["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType == 4:
            for table in lookup.SubTable:
                add_mark_attachment(table.MarkCoverage, table.MarkArray, dot, name, anchor_line)


def add_combining_mark_below(tt: TTFont, code: int, donor_code: int) -> None:
    """Place an Inter accent below the base using the existing below-mark class."""
    cmap = tt.getBestCmap()
    if code in cmap:
        return

    donor, dot = (cmap[point] for point in (donor_code, 0x0323))
    glyf = tt["glyf"]
    points, ends, flags = glyf[donor].getCoordinates(glyf)
    dot_points, _, _ = glyf[dot].getCoordinates(glyf)
    y_shift = max(y for _, y in dot_points) - max(y for _, y in points)
    coords = GlyphCoordinates((x, y + y_shift) for x, y in points)
    centre = otRound((min(x for x, _ in coords) + max(x for x, _ in coords)) / 2)
    glyph = Glyph()
    glyph.numberOfContours = len(ends)
    set_coords(glyph, coords, ends, flags)
    ensure_program(glyph)

    name = f"uni{code:04X}"
    order = list(tt.getGlyphOrder())
    glyf[name] = glyph
    tt.setGlyphOrder([*order, name])
    tt["hmtx"][name] = (0, min(x for x, _ in coords))
    gdef = tt["GDEF"].table
    gdef.GlyphClassDef.classDefs[name] = 3
    for coverage in gdef.MarkGlyphSetsDef.Coverage:
        if dot in coverage.glyphs:
            coverage.glyphs.append(name)
    for table in tt["cmap"].tables:
        if table.isUnicode() and table.format != 14:
            table.cmap[code] = name

    def align(anchor):
        moved = copy(anchor)
        moved.XCoordinate = centre
        return moved

    for lookup in tt["GPOS"].table.LookupList.Lookup:
        for table in lookup.SubTable:
            if lookup.LookupType == 4:
                add_mark_attachment(table.MarkCoverage, table.MarkArray, dot, name, align)
            elif lookup.LookupType == 6:
                add_mark_attachment(table.Mark1Coverage, table.Mark1Array, dot, name, align)


def add_above_mark_anchors(tt: TTFont, table, records, codepoints: tuple[int, ...]) -> None:
    """Fill selected missing above-mark anchors from their transformed outlines."""
    cmap, glyf = tt.getBestCmap(), tt["glyf"]
    acute_index = table.MarkCoverage.glyphs.index(cmap[0x0301])
    above_class = table.MarkArray.MarkRecord[acute_index].Class
    for codepoint in codepoints:
        name = cmap[codepoint]
        record = records.get(name)
        if record is None:
            record = BaseRecord()
            record.BaseAnchor = [None] * table.ClassCount
            records[name] = record
        if record.BaseAnchor[above_class] is not None:
            continue
        points, _, _ = glyf[name].getCoordinates(glyf)
        top = max(y for _, y in points)
        # Latin tone marks sit over the body. For asymmetric Cyrillic bases,
        # the top stroke or bowl supplies the placement instead.
        threshold = top - 0.25 * tt["OS/2"].sxHeight if codepoint in (0x0245, 0x0264, 0x028B, 0x01B2) else top
        crown = [x for x, y in points if y >= threshold]
        anchor = Anchor()
        anchor.Format = 1
        anchor.XCoordinate = otRound((min(crown) + max(crown)) / 2)
        anchor.YCoordinate = top
        record.BaseAnchor[above_class] = anchor


def extend_stress_and_tone_anchors(tt: TTFont) -> None:
    """Complete selected above-mark positions and route Cyrillic attachment."""
    cmap = tt.getBestCmap()
    glyf, metrics = tt["glyf"], tt["hmtx"]
    pairs = {}
    for cyrillic, latin in zip("аеоуАЕО", "aeoyAEO", strict=True):
        target, source = cmap[ord(cyrillic)], cmap[ord(latin)]
        target_points, target_ends, target_flags = glyf[target].getCoordinates(glyf)
        source_points, source_ends, source_flags = glyf[source].getCoordinates(glyf)
        if (metrics[target][1] == metrics[source][1] and target_points == source_points
                and target_ends == source_ends and list(target_flags) == list(source_flags)):
            pairs[target] = source

    gpos = tt["GPOS"].table
    acute = cmap[0x0301]
    for lookup in gpos.LookupList.Lookup:
        if lookup.LookupType != 4:
            continue
        for table in lookup.SubTable:
            if acute not in table.MarkCoverage.glyphs:
                continue
            records = dict(zip(table.BaseCoverage.glyphs, table.BaseArray.BaseRecord, strict=True))
            for target, source in pairs.items():
                if source in records:
                    records[target] = deepcopy(records[source])

            add_above_mark_anchors(
                tt, table, records,
                (0x042E, 0x044A, 0x044F, 0x0245, 0x0264, 0x028B, 0x01B2),
            )

            table.BaseCoverage.glyphs = sorted(records, key=tt.getGlyphID)
            table.BaseArray.BaseRecord = [records[name] for name in table.BaseCoverage.glyphs]
            table.BaseArray.BaseCount = len(records)

    # Inter defines the common mark lookups but its Cyrillic script selects
    # only kern. Reuse the existing feature, including its authored anchors.
    scripts = {record.ScriptTag: record.Script for record in gpos.ScriptList.ScriptRecord}
    latin = scripts["latn"].DefaultLangSys
    mark_features = {
        index for index in latin.FeatureIndex
        if gpos.FeatureList.FeatureRecord[index].FeatureTag == "mark"
    }
    cyrillic = scripts["cyrl"]
    for lang_sys in (cyrillic.DefaultLangSys, *(record.LangSys for record in cyrillic.LangSysRecord)):
        lang_sys.FeatureIndex = sorted(set(lang_sys.FeatureIndex) | mark_features)
        lang_sys.FeatureCount = len(lang_sys.FeatureIndex)


def classify_cyrillic_enclosing_marks(tt: TTFont) -> None:
    """Classify Inter's zero-advance enclosing marks without changing kerning."""
    gdef = tt["GDEF"].table
    cmap = tt.getBestCmap()
    marks = {cmap[code] for code in (0x0488, 0x0489)}
    for name in marks:
        if tt["hmtx"][name][0] != 0:
            raise ValueError(f"Expected zero advance for enclosing mark {name}")
        gdef.GlyphClassDef.classDefs[name] = 3

    # As unclassified glyphs, they previously passed Inter's mark filtering sets.
    # Preserve their role as pair-positioning boundaries and their existing offsets.
    for coverage in gdef.MarkGlyphSetsDef.Coverage:
        coverage.glyphs = sorted(set(coverage.glyphs) | marks, key=tt.getGlyphID)


def style_specific_private_use(bases: dict[str, str]) -> frozenset[int]:
    """Find Inter private-use aliases that differ between the four source styles."""
    encodings = []
    for path in bases.values():
        with TTFont(path) as tt:
            encodings.append({code for code in tt.getBestCmap() if unicodedata.category(chr(code)) == "Co"})
    return frozenset(set.union(*encodings) - set.intersection(*encodings))


# Inter exports these internal combining glyphs through private-use aliases.
# Keep their glyphs and OpenType lookups, and drop only the public aliases.
INTER_PRIVATE_MARK_ALIASES = frozenset({
    0xEEA7, 0xEEA8, 0xEEA9, 0xEEAA, 0xEEAD, 0xEEAE, 0xEEAF, 0xEEB0, 0xEEB1,
    0xEEB2, 0xEEB3, 0xEEB6, 0xEEB7, 0xEEB9, 0xEEBA, 0xEEBB, 0xEEBC, 0xEEBD,
    0xEEBE, 0xEEC0, 0xEEC1, 0xEEC2, 0xEEC4, 0xEEC5, 0xEEC6, 0xEEC7, 0xEEC8,
    0xEEC9, 0xEECA, 0xEED4, 0xEED5, 0xEED8, 0xEED9, 0xEEDA, 0xEEDB, 0xEEDC,
    0xEEDD,
})


def remove_private_aliases(tt: TTFont, codes: frozenset[int]) -> None:
    """Keep the underlying glyphs and OpenType feature substitutions."""
    for table in tt["cmap"].tables:
        if table.isUnicode() and table.format != 14:
            for code in codes:
                table.cmap.pop(code, None)


# ─── Composite flattening ─────────────────────────────────────────────────────

def flatten_composites(tt: TTFont) -> None:
    """Resolve every composite against the same component graph."""
    glyf = tt["glyf"]
    flattened = {}
    for name in tt.getGlyphOrder():
        composite = glyf[name]
        if not composite.isComposite():
            continue
        coords, ends, flags = composite.getCoordinates(glyf, round=otRound)
        simple = Glyph()
        simple.numberOfContours = len(ends)
        simple.coordinates = GlyphCoordinates(coords)
        simple.coordinates.toInt()
        simple.endPtsOfContours = list(ends)
        simple.flags = array("B", flags)
        if simple.flags and any(c.flags & OVERLAP_COMPOUND for c in composite.components):
            simple.flags[0] |= flagOverlapSimple
        # Composite instruction point numbers need not describe the new glyph.
        ensure_program(simple)
        flattened[name] = simple
    for name, simple in flattened.items():
        glyf[name] = simple

# ─── Vertical metrics snapshot ────────────────────────────────────────────────

def capture_metrics_snapshot(tt: TTFont) -> dict[str, dict[str, int]]:
    snap: dict[str, dict[str, int]] = {}
    if "hhea" in tt:
        h = tt["hhea"]
        snap["hhea"] = {
            "ascent": h.ascent, "descent": h.descent, "lineGap": h.lineGap
        }
    if "OS/2" in tt:
        o = tt["OS/2"]
        snap["OS/2"] = {
            "sTypoAscender":  o.sTypoAscender,
            "sTypoDescender": o.sTypoDescender,
            "sTypoLineGap":   o.sTypoLineGap,
            "usWinAscent":    o.usWinAscent,
            "usWinDescent":   o.usWinDescent,
        }
    return snap


def apply_metrics_snapshot(tt: TTFont, family: str) -> None:
    """Re-apply the Regular style's metrics to italic/bold variants."""
    snap = FAMILY_METRICS.get(family)
    if not snap:
        return
    if "hhea" in tt and "hhea" in snap:
        h = tt["hhea"]; d = snap["hhea"]
        h.ascent = d["ascent"]
        h.descent = d["descent"]
        h.lineGap = d["lineGap"]
    if "OS/2" in tt and "OS/2" in snap:
        o = tt["OS/2"]; d = snap["OS/2"]
        o.sTypoAscender  = d["sTypoAscender"]
        o.sTypoDescender = d["sTypoDescender"]
        o.sTypoLineGap   = d["sTypoLineGap"]
        o.usWinAscent    = d["usWinAscent"]
        o.usWinDescent   = d["usWinDescent"]

def finalize_family_metrics(regular_path: str, font_paths: list[str]) -> None:
    """Share clipping-safe Windows metrics and Regular underline thickness."""
    with TTFont(regular_path) as regular:
        underline_thickness = regular["post"].underlineThickness
    ascent = descent = 0
    for path in font_paths:
        with TTFont(path) as font:
            ascent = max(ascent, font["OS/2"].usWinAscent)
            descent = max(descent, font["OS/2"].usWinDescent)
    for path in font_paths:
        with TTFont(path, recalcTimestamp=False) as font:
            font["OS/2"].usWinAscent = ascent
            font["OS/2"].usWinDescent = descent
            font["post"].underlineThickness = underline_thickness
            font.save(path)


# ─── Hinting ──────────────────────────────────────────────────────────────────

def clear_stale_hints(tt: TTFont) -> None:
    """Remove the original point programs and device metrics before saving."""
    tt["glyf"].removeHinting()
    for tag in ("cvt ", "fpgm", "prep", "hdmx", "LTSH", "VDMX"):
        if tag in tt:
            del tt[tag]
    tt["head"].flags &= ~((1 << 2) | (1 << 3) | (1 << 4))


def auto_hint(in_path: str, out_path: str, enabled: bool = True) -> bool:
    """Run ttfautohint unless an unhinted build was requested."""
    if not enabled:
        log.info("→ Hinting skipped (--no-hint)")
        return False
    bin_path = shutil.which("ttfautohint")
    if bin_path:
        command = [bin_path]
    elif find_spec("ttfautohint") is not None:
        command = [sys.executable, "-m", "ttfautohint"]
    else:
        raise RuntimeError("ttfautohint not found. Install ttfautohint or ttfautohint-py, or explicitly use --no-hint.")
    result = subprocess.run(
        [*command, "--windows-compatibility", "--symbol", "--no-info",
         in_path, out_path],
        capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"ttfautohint failed: {result.stderr.strip()}")
    log.info("✓ Hinted → %s", os.path.basename(out_path))
    return True

# ─── WOFF2 compression ────────────────────────────────────────────────────────

def compress_to_woff2(ttf_path: str) -> None:
    """Compress a TTF to WOFF2, propagating compression failures."""
    woff2_bin = os.environ.get("WOFF2_BIN") or shutil.which("woff2_compress")
    if not woff2_bin:
        raise RuntimeError("woff2_compress not found")

    ttf_dir   = os.path.dirname(ttf_path)
    ttf_base  = os.path.basename(ttf_path)
    out_woff  = os.path.join(OUT_WEB, ttf_base.replace(".ttf", ".woff2"))
    generated = os.path.join(ttf_dir, ttf_base.replace(".ttf", ".woff2"))

    try:
        subprocess.run(
            [woff2_bin, ttf_base], cwd=ttf_dir, check=True, capture_output=True
        )
        shutil.move(generated, out_woff)
        log.info("✓ WOFF2: %s", os.path.basename(out_woff))
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr.decode() if isinstance(exc.stderr, bytes) else str(exc.stderr)
        raise RuntimeError(f"woff2_compress failed for {ttf_base}: {stderr}") from exc
    except FileNotFoundError as exc:
        raise RuntimeError(f"WOFF2 output not found for {ttf_base}") from exc

# ─── Core build ───────────────────────────────────────────────────────────────

def build_one(
    src_path: str, out_path: str,
    family: str, style_key: str, style_label: str, weight: int,
    cfg: FamilyConfig, hinting_enabled: bool = True,
    private_aliases: frozenset[int] = frozenset(),
) -> dict[str, Any]:
    """Build one font style. Returns metrics for the build report."""
    tt = TTFont(src_path)

    # 1. Bake Inter's built-in alternates (slashed zero, l-foot, I-serifs…)
    alternates = bake_disambiguation_defaults(tt)

    # 2. Optical entry anchoring (must run before stem-shift so the
    #    shifted point is not treated as the new leftmost anchor target)
    apply_optical_anchor(tt, FONT_PARAMS["entry_band"], cfg.anchor_strength, alternates)

    # 3. Stem-shift disambiguation — move one point per glyph, no insertion
    apply_stem_shift_disambiguation(tt)

    # 4. X-height scaling (zone-only; ascenders translated, not scaled)
    raise_xheight(tt, cfg.xheight_factor, alternates)

    # 5. Spacing
    apply_comfort_spacing(tt, cfg.letter_spacing, cfg.word_spacing)
    apply_micro_spacing(tt, cfg.micro_level, alternates)
    if family == "Even Type Steady":
        apply_pair_kerning(tt, {"wa": -(tt["head"].unitsPerEm // 16)})
    font_key = f"{family.replace(' ', '')}-{style_key}"
    apply_pair_kerning(tt, KERNING_ADJUSTMENTS[font_key])

    # 6. Metadata and space handling
    set_naming(tt, family, style_key, style_label, weight)
    ensure_minus_glyph(tt)
    add_double_acute(tt)
    classify_cyrillic_enclosing_marks(tt)
    remove_soft_hyphen(tt)
    sync_space_nbspace(tt)
    remove_private_aliases(tt, private_aliases | INTER_PRIVATE_MARK_ALIASES)

    # 7. Structural cleanup
    flatten_composites(tt)
    add_capital_dz_with_caron(tt)
    add_capital_el_with_descender(tt)
    add_combining_vertical_line_below(tt)
    add_combining_mark_below(tt, 0x0331, 0x0304)
    add_combining_mark_below(tt, 0x0330, 0x0303)
    extend_stress_and_tone_anchors(tt)

    # 8. Lock in family-wide vertical metrics (Regular style sets the snapshot)
    if FAMILY_METRICS.get(family):
        apply_metrics_snapshot(tt, family)

    # 9. Guard against proportion regressions
    validate_proportions(tt, family, style_label)

    # 10. Save → hint → post-fixup
    clear_stale_hints(tt)
    tmp = out_path.replace(".ttf", "-tmp.ttf")
    tt.save(tmp)
    hinted = auto_hint(tmp, out_path, enabled=hinting_enabled)
    if not hinted:
        shutil.move(tmp, out_path)
    else:
        os.remove(tmp)
    post_hint_fixup(out_path, hinted)
    log.info("→ %s", os.path.basename(out_path))

    # 11. Collect report metrics
    saved = TTFont(out_path)
    os2   = saved["OS/2"]
    return {
        "glyph_count": len(saved.getGlyphOrder()),
        "os2": {
            "xHeight":   int(os2.sxHeight),
            "ascender":  int(os2.sTypoAscender),
            "descender": int(os2.sTypoDescender),
        },
        "params": {
            "anchor_strength": cfg.anchor_strength,
            "xheight_factor":  cfg.xheight_factor,
            "letter_spacing":  cfg.letter_spacing,
            "word_spacing":    cfg.word_spacing,
        },
    }

# ─── CLI ──────────────────────────────────────────────────────────────────────

def resolve_family_filter(name: str | None) -> dict[str, FamilyConfig]:
    if not name:
        return FAMILIES
    wanted = name.casefold()
    for k, v in FAMILIES.items():
        if k.casefold() == wanted:
            return {k: v}
    raise ValueError(
        f"Unknown family '{name}'. Options: {list(FAMILIES)}"
    )


def get_git_commit() -> str:
    r = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    return r.stdout.strip() or "unknown"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build EvenType fonts.")
    p.add_argument("--dry-run",  action="store_true",
                   help="Validate without writing files.")
    p.add_argument("--family",
                   help='Build one family, e.g. --family "Even Type Steady".')
    p.add_argument("--no-hint", action="store_true",
                   help="Skip ttfautohint.")
    p.add_argument("--version", action="version", version=VERSION_STR)
    return p.parse_args()

# ─── Main ─────────────────────────────────────────────────────────────────────

def _build_family(
    family: str, cfg: FamilyConfig, bases: dict[str, str],
    hinting_enabled: bool, private_aliases: frozenset[int],
) -> tuple[str, dict[str, Any]]:
    """Build all 4 styles for one family and return (family_name, family_report).

    Regular is built first (to capture the metrics snapshot), then the
    remaining 3 styles are built in parallel.
    """
    log.info("=== Building %s ===", family)
    family_report: dict[str, Any] = {}

    # Regular must come first — its metrics snapshot is applied to other styles.
    reg_style, (reg_weight, reg_label) = "Regular", STYLE_WEIGHTS["Regular"]
    out_ttf_reg = os.path.join(OUT_TTF, f"{family.replace(' ', '')}-{reg_style}.ttf")
    family_report[reg_style] = build_one(
        bases[reg_style], out_ttf_reg, family, reg_style, reg_label, reg_weight,
        cfg, hinting_enabled=hinting_enabled, private_aliases=private_aliases,
    )
    FAMILY_METRICS[family] = capture_metrics_snapshot(TTFont(out_ttf_reg))

    # Remaining styles share no state — build in parallel.
    other_styles = [(s, w, l) for s, (w, l) in STYLE_WEIGHTS.items() if s != "Regular"]

    def _build_style(style: str, weight: int, style_label: str) -> tuple[str, dict[str, Any]]:
        out_ttf = os.path.join(OUT_TTF, f"{family.replace(' ', '')}-{style}.ttf")
        report  = build_one(
            bases[style], out_ttf, family, style, style_label, weight,
            cfg, hinting_enabled=hinting_enabled, private_aliases=private_aliases,
        )
        return style, report

    with concurrent.futures.ThreadPoolExecutor() as pool:
        futures = {pool.submit(_build_style, s, w, l): s for s, w, l in other_styles}
        for fut in concurrent.futures.as_completed(futures):
            style, style_report = fut.result()
            family_report[style] = style_report

        # Family bounds are only available after every hinted TTF is complete.
        font_paths = [
            os.path.join(OUT_TTF, f"{family.replace(' ', '')}-{style}.ttf")
            for style in STYLE_WEIGHTS
        ]
        finalize_family_metrics(out_ttf_reg, font_paths)
        list(pool.map(compress_to_woff2, font_paths))

    return family, family_report


def main() -> int:
    args     = parse_args()
    families = resolve_family_filter(args.family)
    bases    = {sty: extract_base(fname) for sty, fname in BASES.items()}

    for style, source in bases.items():
        with open(source, "rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != INTER_TTF_SHA256[style]:
                raise ValueError(f"Inter 4.1 checksum mismatch for {source}")

    private_aliases = style_specific_private_use(bases)
    verify_inter_gsub(TTFont(bases["Regular"]))

    source_epoch = os.environ.get("SOURCE_DATE_EPOCH")
    build_time = (dt.datetime.fromtimestamp(int(source_epoch), tz=dt.timezone.utc)
                  if source_epoch is not None else dt.datetime.now(dt.timezone.utc))
    report: dict[str, Any] = {
        "version":    VERSION_DISPLAY,
        "built_at":   build_time.isoformat(),
        "git_commit": get_git_commit(),
        "families":   {},
    }

    if args.dry_run:
        for family, cfg in families.items():
            log.info("=== Dry-run %s ===", family)
            for style, (_, style_label) in STYLE_WEIGHTS.items():
                tt = TTFont(bases[style])
                alternates = bake_disambiguation_defaults(tt)
                apply_optical_anchor(tt, FONT_PARAMS["entry_band"], cfg.anchor_strength, alternates)
                apply_stem_shift_disambiguation(tt)
                raise_xheight(tt, cfg.xheight_factor, alternates)
                validate_proportions(tt, family, style_label)
                log.info("  dry-run OK: %s %s", family, style_label)
        log.info("✓ Dry run complete")
        return 0

    # Build all families in parallel (each family builds Regular first, then
    # its remaining 3 styles in parallel, so the total work is fully pipelined).
    with concurrent.futures.ThreadPoolExecutor() as pool:
        futures = {
            pool.submit(_build_family, family, cfg, bases, not args.no_hint, private_aliases): family
            for family, cfg in families.items()
        }
        for fut in concurrent.futures.as_completed(futures):
            family, family_report = fut.result()
            report["families"][family] = family_report

    os.makedirs(os.path.dirname(BUILD_REPORT_PATH), exist_ok=True)
    with open(BUILD_REPORT_PATH, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, sort_keys=True)
        fh.write("\n")
    log.info("✓ Build report → %s", BUILD_REPORT_PATH)
    log.info(
        "✅ Done — version %s; families: %s",
        VERSION_DISPLAY, ", ".join(report["families"]),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
