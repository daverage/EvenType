# WP2.4 upstream compatibility and language coverage

The accepted reference is `d0d1f2e7`. This work uses Inter 4.1 and the same twelve EasyType-named styles, anchoring, x-height, spacing targets, and saved WP2 visual fixture. The EvenType rebrand remains deferred. [WP2 reference](../wp2/README.md) · [Decision log](../wp1/register.md)

## Failure register

At WP2, each of Sans, Focus and Steady had the following eight failures. Each row applies independently to Regular, Italic, Bold and Bold Italic. [Accepted reports](../wp2/evidence)

| Exact check ID and message code | Instances per family | Evidence and disposition |
| --- | ---: | --- |
| `base_has_width` · `zero-width-bases` | 4 | Every affected font reports `uni0488` U+0488 COMBINING CYRILLIC HUNDRED THOUSANDS SIGN and `uni0489` U+0489 COMBINING CYRILLIC MILLIONS SIGN. Both are Unicode enclosing marks, category `Me`. Inter’s outlines intentionally use zero advance and span back across the preceding glyph. The validator omits `Me` from its Unicode exemptions and relied on GDEF, where neither glyph was marked. The correction sets GDEF class 3 and retains both widths. [Targeted results](evidence/01-fontbakery.txt) |
| `case_mapping` · `missing-case-counterparts` | 4 | FontBakery checks Unicode single-character case swaps. All 12 missing counterparts listed below were reproduced in all four pristine Inter inputs. U+01C4 is now constructed from the existing transformed uppercase letters in its Unicode compatibility decomposition. The remaining 11 still lack verified designs suitable for this branch. [Inter results](../wp2/evidence/upstream-case-mapping.fontbakery.log) |

The enclosing-mark class alone altered kerning in 16 sampled default runs per style. For example, in `А + U+0488 + Т` it shortened A’s advance by 174 design units in Sans Regular. Adding both marks to Inter’s existing GDEF filtering sets preserves their pre-existing role as boundaries in pair positioning. The correction retained the outline, width, bearings and sampled positions under default features, disabled kerning, and explicit fraction substitution. [Regression](evidence/01-regression.txt)

| Existing codepoint | Missing counterpart at WP2 | Appropriate form and disposition |
| --- | --- | --- |
| U+01C6 LATIN SMALL LETTER DZ WITH CARON | U+01C4 | Capital D followed by capital Z with caron. Implemented using the exact Inter-derived outlines and advance of `DŽ`. |
| U+023A LATIN CAPITAL LETTER A WITH STROKE | U+2C65 | Lowercase a with stroke. Needs a lowercase form, its own stroke placement and spacing. |
| U+023E LATIN CAPITAL LETTER T WITH DIAGONAL STROKE | U+2C66 | Lowercase t with diagonal stroke. Needs a lowercase form and stroke placement. |
| U+0265 LATIN SMALL LETTER TURNED H | U+A78D | Capital turned H. Needs the phonetic capital form and its own metrics. |
| U+0266 LATIN SMALL LETTER H WITH HOOK | U+A7AA | Capital H with hook. Needs a capital H form with a distinct hook. |
| U+026A LATIN LETTER SMALL CAPITAL I | U+A7AE | Full capital paired with the IPA small-cap I. Needs the distinct capital form and vertical proportions. |
| U+026C LATIN SMALL LETTER L WITH BELT | U+A7AD | Capital L with belt. Needs the full-size capital outline and belt placement. |
| U+029D LATIN SMALL LETTER J WITH CROSSED-TAIL | U+A7B2 | Capital J with crossed-tail. Needs capital proportions and its own crossed-tail geometry. |
| U+0376 GREEK CAPITAL LETTER PAMPHYLIAN DIGAMMA | U+0377 | Small Pamphylian digamma. Needs the historical Greek lowercase form. |
| U+03FA GREEK CAPITAL LETTER SAN | U+03FB | Small san. Needs the historical Greek lowercase form. |
| U+052F CYRILLIC SMALL LETTER EL WITH DESCENDER | U+052E | Capital el with descender. Needs a Cyrillic capital el and matching descender construction. |
| U+2132 TURNED CAPITAL F | U+214E | Turned small f. Needs the turned lowercase design and its own placement and spacing. |

U+01C4 advances by the sum of the existing D and Z-with-caron advances. The pair had zero kerning correction in every candidate style. The new glyph preserves the positions of the component contours, including the caron, and renders at 12, 16, 24 and 48 ppem with and without TrueType hinting. [Targeted regression](evidence/03-regression.txt) · [Unicode Latin Extended-B](https://www.unicode.org/charts/PDF/U0180.pdf)

## FontBakery comparison

The full offline Google Fonts profile ran per family with FontBakery 1.1.0. The separate language profile ran with its network condition enabled. The four remaining offline failures per family are the same `case_mapping` check, once per style, with eleven missing counterparts in each result. The four `base_has_width` failures per family cleared. [Sans](evidence/Sans-final.fontbakery.log) · [Focus](evidence/Focus-final.fontbakery.log) · [Steady](evidence/Steady-final.fontbakery.log)

| Checks per family | Accepted WP2 | WP2.4 |
| --- | ---: | ---: |
| Failures | 8 | 4 |
| Warnings | 47 | 47 |
| Errors | 0 | 0 |
| Passes | 378 | 382 |
| Skips | 435 | 435 |

## Upstream investigation

- The latest public release checked was Inter 4.1, published on 16 November 2024. Its tag resolves to `e3a3d4c57d5ecc01453a575621882a384c1995a3`. The public master checked was `353b61b9f4430d5f420d56605a6e7993e0941470`. Neither source master declares any of the 12 missing codepoints. No post-release commit changed the two enclosing-mark sources. The other post-release changes include an unrelated U+0490 outline fix and new alternates. The current build retains the audited Inter release. [Releases](https://github.com/rsms/inter/releases) · [Post-release comparison](https://github.com/rsms/inter/compare/v4.1...353b61b9f4430d5f420d56605a6e7993e0941470)
- The original sources for the enclosing marks specify width zero. History includes the general mark-anchor refactor and a later stroke adjustment. The source does not provide new GPOS attachment data for these two glyphs. [U+0488 source](https://github.com/rsms/inter/blob/353b61b9f4430d5f420d56605a6e7993e0941470/src/Inter-Roman.glyphspackage/glyphs/uni0488.glyph) · [U+0489 source](https://github.com/rsms/inter/blob/353b61b9f4430d5f420d56605a6e7993e0941470/src/Inter-Roman.glyphspackage/glyphs/uni0489.glyph) · [Mark refactor](https://github.com/rsms/inter/commit/aa522f1) · [Source inventory](evidence/upstream-source.txt)
- Inter issue #155 remains open. It documents outstanding IPA and complex diacritic attachment, the Cyrillic vowel stress problem and missing double-acute support. Issue searches for the enclosing codepoints and rare case forms did not surface a transferable patch. The original GPOS `cyrl` script selected only `kern` even though Inter had authored mark-to-base anchors. The correction selects Inter’s existing `mark` feature in Cyrillic. For seven tested stress forms it uses the matching Latin forms’ transformed anchor coordinates because the donor and target outlines and sidebearings agree. Each vowel retains its own advance. Other newly active Cyrillic placements use the existing Inter anchors. Greek and the routing of the mark-to-mark feature are outside this change. [Open attachment issue](https://github.com/rsms/inter/issues/155) · [Cyrillic stress example](https://github.com/rsms/inter/issues/155#issuecomment-872570202)

## Language coverage and attachment

FontBakery’s required repertoire check uses GF Latin Core for the un-packaged fonts here. All twelve candidates cover GF Latin Core, GF Latin Kernel, GF Cyrillic Core, GF Cyrillic Plus, GF Greek Core, GF Latin Vietnamese and GF Latin Primary African. These are cmap results. The separate language check tests 688 orthographies reached by the tool’s greater-than-80% glyphset heuristic. Its report combines failures from several glyphsets under one heading and includes attachment behavior. Repertoire figures alone cannot substantiate broad language claims. [Official glyphsets](https://github.com/googlefonts/glyphsets) · [Inventory script](coverage.py)

| Archived web subset name | Candidate unique codepoint range | Assessment for a future package |
| --- | ---: | --- |
| latin | 230/235 | Required Latin Core passes and English was verified. Keep normal Latin support. |
| latin-ext | 733/1144 | Croatian, Bosnian, Serbian Latin and Hungarian were checked. The extended inventory remains partial. |
| cyrillic | 105/106 | Cyrillic Core and Plus pass. Some Cyrillic orthographies still have optional attachment warnings. |
| cyrillic-ext | 155/350 | Reassess this declaration against a proposed language list and the actual package. Cyrillic Pro alone still lacks 13 codepoints. |
| greek | 108/139 | Modern Greek passes the sampled orthography. The web range also includes uncommon and historic characters. |
| greek-ext | 236/237 | The web range is nearly covered. Greek Plus still lacks U+0344 and U+0345, and extended positioning remains incomplete. |
| vietnamese | 113/115 | GF Latin Vietnamese and the sampled Vietnamese orthography pass. |

The archived package metadata was retained. In release work, retain declarations backed by the actual web subsets and tested orthographies. Check Greek and Cyrillic extended claims against the specific languages the package intends to support. Yoruba, broad African coverage and wide IPA attachment should remain outside verified claims. [Archived subset declarations](../../GoogleFonts/easytypesans/METADATA.pb) · [Exact repertoire and orthography inventory](evidence/final-coverage.json.gz)

HarfBuzz already composes `ι + U+0344` and `α + U+0345` to existing Greek precomposed forms. Non-composing sequences expose the missing iota subscript or upper mark anchors. Extending those cases would require validated mark shapes and placement rules across Greek bases and stacks. Yoruba remains blocked by missing U+0329 COMBINING VERTICAL LINE BELOW. Goo still includes missing U+A7CB and missing mark placement on some Latin bases. The final language profile still reports one failure per style. It removed 20 distinct previously reported Cyrillic attachment sequences in every style, including acute, grave and circumflex examples. The comparison found zero newly reported attachment sequences. Serbian Cyrillic moved to no failures or warnings in the focused suite. Russian and Ukrainian retain an auxiliary warning for acute on `я`, and Bulgarian retains warnings on some optional stressed forms. The reports retain the remaining strings and affected orthographies. [Language profile](evidence/language-final.fontbakery.log) · [Complete diagnostics](evidence/language-final.fontbakery.json.gz) · [Sequence comparison](evidence/language-comparison.json.gz)

For individual language, mark and case-pair dispositions, see the [WP3 coverage matrix](../../research/character-coverage.md). The follow-up preserves this candidate.

## Candidate regression

All twelve TTFs and twelve WOFF2s rebuilt, and all 20 existing unit tests passed. The two formats agree on glyph order, cmap, metrics, layout tables and the full 144-case HarfBuzz and FreeType comparison. The same 144 cases also match the accepted WP2 fixture. A complete glyph-by-glyph comparison confirmed that all existing outlines, advances, sidebearings and glyph hint programs agree with WP2. The new U+01C4 replaces fallback rendering only for its newly supported codepoint. Cyrillic marked sequences retain their base advances. Attachment positions are the intended change where Inter’s mark feature now runs. The enclosing glyphs keep their widths, outlines and tested positioning. Chromium still gives non-breaking spaces and discretionary soft hyphens the verified behavior in each webfont. [Targeted regression](evidence/03-regression.txt) · [Browser and format results](evidence/final-formats.txt) · [Glyph structure](evidence/font-structure.txt) · [Build hashes](evidence/final-fonts.sha256)

## Replication

Build in a disposable checkout using the accepted toolchain and the original Inter 4.1 ZIP. Use the resulting TTF and WOFF2 directories for the following checks. [WP1 toolchain](../wp1/README.md#reproducing-wp1)

```sh
python -m pytest tests/ -q
python audit/wp24/verify.py ../wp2-reference/fonts/ttf ../candidate/fonts --digraph --stress
python audit/wp1/browser_spacing.py ../candidate/fonts/web > browser-spacing.json
python audit/wp2/check_formats.py ../candidate/fonts browser-spacing.json
python audit/wp24/coverage.py ../candidate/base_fonts/Inter-*.ttf ../candidate/fonts/ttf/*.ttf
for family in Sans Focus Steady; do
    fontbakery check-googlefonts "../candidate/fonts/ttf/EasyType${family}-"*.ttf --skip-network --no-progress
done
fontbakery check-googlefonts ../candidate/fonts/ttf/*.ttf -F -c googlefonts/glyphsets/shape_languages --no-progress
```
