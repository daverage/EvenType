# EvenType technical remediation

[WP2.4 follow-up](../wp24/README.md) records the later Inter compatibility and language investigation. This file describes the accepted WP2 reference.

The visual reference is the 12-style EasyType set at `23a098b5`, accepted in audit commit `78fe258e`. The remediation branch is `remediation/wp2-eventype`. Naming work uses the existing EasyType family names. The approved EvenType names, logo and design identity are recorded for the later rebrand. [Work-package register and decision log](../wp1/register.md)

## Defect-resolution register

The change counts compare each corrected stage with the preceding stage using the same 144-case WP1 HarfBuzz and FreeType fixtures. Each stage rebuilt 12 hinted TTFs and 12 WOFF2s. The final branch has 20 passing unit tests. Stage logs include the changed cases and render modes and the relevant FontBakery results.

| Scope | Verified defect and correction | Incremental evidence |
| --- | --- | --- |
| WP2.1 — Advances and GDEF | The spacing stages made zero-width glyphs positive, and the cleanup demoted valid class-3 marks. Both spacing stages retain zero advances and the generator keeps Inter’s classes. In `x + U+0323 + U+0301`, both marks now contribute zero advance after HarfBuzz shaping. | 12/144 changes, all in stacking. Inter registers U+0323 as a mark even though its raw advance is positive. [Regression](evidence/01-mark-regression.txt) |
| WP2.1 — Case coverage | Removed 49 mappings per style that copied an available case to represent a missing case. A previously cloned codepoint now follows the usual fallback path. | 0/144 changes. All source and output cmap mappings matched at this stage. [Regression](evidence/02-cmap-regression.txt) |
| WP2.2 — Baked bearings | Copy both the advance and sidebearing of the promoted outline. The regression test reproduces the old mismatch before checking the fix. | 18/144 changes in glyph masks, local to reading and italic ligature samples. HarfBuzz positioning was unchanged at this stage. [Regression](evidence/03-bearing-regression.txt) |
| WP2.2 — Composite expansion | Replace custom affine composition with fontTools coordinate expansion against the complete component graph. A nested, point-attached synthetic glyph tests transform order. | 0/144 changes. The existing corpus does not show the corrected nested affine case, which has its own unit test. [Regression](evidence/04-composite-regression.txt) |
| WP2.2 — Alternate geometry | Give each promoted alternate the corresponding encoded character’s geometry. Process each applicable glyph once, including Inter’s shared iota encoding. | 24/144 changes in feature-enabled and Greek samples. Baked and selected lowercase `l` have identical outline coordinates in all styles. [Regression](evidence/05-alternate-regression.txt) |
| WP2.2 — Accent placement | Move mark-to-base anchors through the lowercase Y transform and preserve the clearance of above-base components in lowercase accents. | 60/144 changes in accented, Greek, Cyrillic and stacking cases. Inter’s individual clearances for `x` and `a` plus acute are restored in all styles. The sampled AV, To, Wa and Yo kerning values are unchanged. [Regression](evidence/06-regression.txt) · [Positioning measurements](evidence/06-attachment.txt) |
| WP2.2 — Hinting | Strip original point and global programs before saving or autohinting. The old no-hint path retained 98 instruction bytes on a transformed `a`. | 0/144 changes in normally hinted builds. No-hint outputs were checked in all four Sans styles. [Regression](evidence/07-regression.txt) · [No-hint check](evidence/07-nohint.txt) |
| WP2.2 — Stem geometry | Checked the stem operation for new contour topology and overlap area changes with Skia PathOps. | 228 font/glyph observations with no flagged topology changes. The design rule remains in use. The check does not establish the optical quality of every edited point. [Contour probe](evidence/stem-contours.txt) |
| WP2.3 — Family metrics | Use clipping-safe Windows metrics across each full family and share the Regular underline thickness. Apply family Windows bounds after hinting. | 0/144 changes. An earlier trial changed inputs to the hinter and was rejected when it changed hinted rasters. The final approach retains those inputs. [Targeted FontBakery](evidence/08-fontbakery.txt) |
| WP2.3 — Style and legal metadata | Fix unique IDs and style linkage, write compatible static weight and italic STAT values, and retain Inter and derivative copyright notices in the current OFL distribution. | 0/144 changes. [Style links](evidence/09-style-links.txt) · [Targeted FontBakery](evidence/09-fontbakery.txt) · [Final OFL checks](evidence/final-license.txt) |
| WP2.3 — Menu name follow-up | The first complete validation found CamelCase menu names and a line break in the copyright record. Keep the original “Easy Type” menu names and write both copyright notices on one line. | 0/144 changes. Only the `name` and checksum/timestamp-bearing `head` tables differ from the preceding build. [Table identity](evidence/13-table-identity.txt) · [Targeted FontBakery](evidence/13-fontbakery.txt) |
| WP2.3 — Coverage across styles | Remove only divergent Private Use Area cmap entries, 37 per upright style and one per italic style. Preserve their outlines and OpenType feature paths. | 0/144 changes. Direct input of those private codes now falls back. Public encoded Inter glyphs are retained. Style coverage passes. [Coverage evidence](evidence/10-regression.txt) |
| WP2.2 follow-up — Baked positioning | Feature testing demonstrated that a promoted `l` and a selected `l` kerned differently before `o`. The promoted `I` family also retained narrow-default mark anchors. Carry over the alternate’s existing pair positioning, mark-to-base anchors and matching microspacing. | 30/144 changes in alternates, ligatures and reading samples. Targeted default and feature-enabled runs now agree on glyph advances and mark positions. [Before](evidence/11-before.txt) · [After](evidence/11-layout.txt) |
| WP2.3 — Required combining double acute | Inter already draws the double acute as U+02DD and uses it in precomposed Hungarian letters. Add U+030B using that same outline, zero advance, and Inter’s existing above-base and stacking attachment classes. | 12/144 changes, all in stacking. Test non-composing `x`, mark-to-mark stacking and canonical equivalence for `ő` and `ű`. Latin core coverage passes. [Targeted shaping](evidence/12-double-acute.txt) · [Targeted FontBakery](evidence/12-fontbakery.txt) |

## Final regression outcomes

96/144 font/case pairs differ from the accepted visual reference. The changes are in the accented, alternate, Cyrillic, Greek, ligature, reading and stacking samples, as accounted for by the incremental checks. The standalone kerning, kerning-disabled, punctuation and spacing samples have no differences. Current TTFs and decoded WOFF2s use identical shaping and raster results across all 144 cases. Chromium verified that ordinary space allows a break, U+00A0 and U+202F retain no-break behavior, and U+00AD renders only at a discretionary break across all 12 WOFF2s. [Final regression](evidence/13-regression.txt) · [Final regression fixture](evidence/final-regression.json) · [Format and browser checks](evidence/final-formats.txt) · [Output checksums](evidence/final-fonts.sha256)

## Before and after FontBakery

The full FontBakery 1.1.0 Google Fonts profile completed separately for each family with its network-dependent checks offline. The 14 WP1 failures per family in metrics, italic STAT, coverage and copyright are resolved. Eight failures per family are now visible from Inter’s original zero-width enclosing marks and missing case counterparts. The separate language check and 24 passing licence checks are recorded independently. [Sans WP1](../wp1/evidence/Sans-rebuilt-full.fontbakery.log) · [Focus WP1](../wp1/evidence/Focus-rebuilt-full.fontbakery.log) · [Steady WP1](../wp1/evidence/Steady-rebuilt-full.fontbakery.log) · [Sans WP2](evidence/Sans-final.fontbakery.log) · [Focus WP2](evidence/Focus-final.fontbakery.log) · [Steady WP2](evidence/Steady-final.fontbakery.log)

| Checks per family | WP1 | WP2 |
| --- | ---: | ---: |
| Failures | 14 | 8 |
| Warnings | 43 | 47 |
| Errors | 0 | 0 |
| Passes | 364 | 378 |
| Skips | 447 | 435 |

## Remaining inherited issues

- Inter v4.1 gives zero advance to U+0488 and U+0489, the Cyrillic enclosing hundred-thousands and millions signs, and leaves both outside its GDEF mark class. FontBakery’s `base_has_width` reports those same two glyphs in every Inter input and corrected style. WP1 masked the finding by assigning the two glyphs positive widths. The corrected build preserves their upstream zero widths. Inter also has mark-class and positive-width-mark warnings. The remediation keeps upstream GDEF classifications intact for these existing glyphs. [Inter diagnostics](evidence/upstream-zero-width.fontbakery.log) · [Corrected diagnostics](evidence/corrected-zero-width.fontbakery.log)
- Inter’s case-mapping failures are also visible again after removing the synthetic counterparts. Preserving authentic Unicode coverage leaves these source pairs incomplete. [Inter case-mapping check](evidence/upstream-case-mapping.fontbakery.log) · [Source and candidate comparison](evidence/upstream-case-mapping-delta.txt)
- The separate language-shaping check still finds unsupported orthographic characters and attachment behavior in all 12 styles. The same check fails all four Inter 4.1 inputs. Language claims require validation of the actual final subsets and supported orthographies. The new combining double acute also exposes five additional failing sequences in the language check. Four of their bases already lack ordinary acute attachment in Inter, and U+A7CB is absent from Inter. These results bound the new mark’s support. The final metadata follow-up left the tested shaping tables byte-identical. [Sequence comparison](evidence/upstream-language-delta.txt) [Inter language checks from WP1](../wp1/evidence/upstream-language.fontbakery.log) · [WP2 language checks](evidence/language-after.fontbakery.log)
- External name availability, package-level validation, CI failure enforcement and byte-for-byte build reproducibility remain release work. The WP1 binaries, archived fonts and reader-study results serve as retained evidence. [Implementation plan](../wp1/implementation-plan.md)

## Replication

Build in a disposable checkout with the WP1 toolchain and Inter input hashes. Keep the accepted WP1 fixtures in the audit checkout. The commands below assume a full candidate build in a sibling directory named `candidate`. [WP1 toolchain and hashes](../wp1/README.md#reproducing-wp1)

```sh
python -m pytest tests/ -q
python audit/wp2/verify.py ../candidate ../candidate/base_fonts --shared-private --double-acute
python audit/wp2/check_attachment.py ../candidate/fonts/ttf ../candidate/base_fonts
python audit/wp2/check_baked_layout.py ../candidate/fonts/ttf
python audit/wp2/check_double_acute.py ../candidate/fonts/ttf
python audit/wp1/browser_spacing.py ../candidate/fonts/web > browser-spacing.json
python audit/wp2/check_formats.py ../candidate/fonts browser-spacing.json
for family in Sans Focus Steady; do
    fontbakery check-googlefonts "../candidate/fonts/ttf/EasyType${family}-"*.ttf --skip-network --no-progress
done
fontbakery check-googlefonts ../candidate/fonts/ttf/*.ttf -c googlefonts/glyphsets/shape_languages --no-progress
```
