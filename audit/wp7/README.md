# WP7 final technical remediation

Baseline `db1477d7` on `release/wp6-package-audit`. The candidate retains Inter 4.1, the existing Even Type family names, 12 styles and the established outline, spacing, anchoring and x-height targets.

| Change | Independent verification |
| --- | --- |
| Subset routing | Six additional range declarations follow the actual inherited repertoire and the current Google Fonts profile. This cleared 517 of 523 routing messages on the unchanged Sans files. [Subset evidence](subsets.md) |
| Combining macron below U+0331 | Translated Inter's U+0304 outline below the baseline, retaining shape and stroke weight. Register it with zero advance, GDEF class 3, and the existing dot-below anchor class. |
| Combining tilde below U+0330 | The same construction uses Inter's U+0303 tilde. Reuse of the below-anchor class keeps established spacing and avoids global layout changes. The test retains NFC substitution when a precomposed character exists. |
| Private-use cleanup | Removed 37 explicitly identified Inter aliases from Unicode cmap tables. Comparing the isolated builds verifies byte-identical glyph data, hmtx, GSUB, GPOS and GDEF. Source glyphs include marks referenced in Inter's authored `ccmp.fea`; the glyphs and internal substitutions are retained. [Alias inventory](private-use.tsv) |
| Case mapping | Reviewed the 13 remaining pairs and their named glyphset membership. None is in GF Latin Core or Latin Kernel. Authentic construction still requires specialist outline work or orthographic verification. [Case review](case-review.md) |
| Attribution | Verified `INTER-OFL.txt` byte-for-byte against the checksummed Inter 4.1 ZIP. Added the full original licence to all distribution formats. Kept both copyright holders in the fonts and family package and ordered the downstream repository first in the copyright field. [Upstream licence hash](upstream-license.sha256) |

### Combining marks and routing

The scoped Sans diagnostics report 1,356 missing-sequence rows and 171 missing-mark rows at WP6. With U+0331 they report 1,012 and 96, and with U+0330 they report 622 and 52. The tilde step also reduced the reported attachment rows from 1,654 to 1,558. This measures structured diagnostic occurrences from the pinned profile. Some rows recur across styles and languages.

The full fonts can shape U+0331 and U+0330. The Google range data does not route either mark through the seven declared script ranges. Candidate sample text can therefore move from a missing glyph to an unavailable subset character. Straits Salish also reports U+0332, an unresolved character with no verified lower-line width and placement policy in this work package. The remaining U+030D, U+032F and other marks need reviewed donor placement, stack handling and orthography-specific tests. The local subset proof does not add custom ranges to Google's metadata.

### Repository check

Fontspector 1.9.3 commit `7ba937dd` reads the first URL from each copyright and from the first OFL line. In the description it splits raw HTML on whitespace and compares tokens containing `github.com/` directly with a schemeless URL. Its separate description check parses HTML and requires a Git hyperlink. WP7 preserves a correct hyperlink to the approved repository. The legacy parser's reading of that hyperlink remains a validation limitation. The exact upstream licence is shipped separately, and the catalogue copyright fields retain the two owners and the original Inter repository reference in the accepted notice format.

Carlito, which derives from Lato, illustrates a distinct downstream project source in the accepted catalogue metadata. Noto Sans JP's accepted OFL retains Adobe's upstream copyright and Source reserved name. Those examples support distinguishing the downstream repository from upstream licensing and authorship. [Fontspector repository check](https://github.com/fonttools/fontspector/blob/7ba937dd/profile-googlefonts/src/checks/googlefonts/metadata/consistent_repo_urls.rs) · [Description hyperlink check](https://github.com/fonttools/fontspector/blob/7ba937dd/profile-googlefonts/src/checks/googlefonts/description/git_url.rs) · [Google Fonts Guide](https://googlefonts.github.io/gf-guide/) · [Carlito metadata](https://github.com/google/fonts/blob/main/ofl/carlito/METADATA.pb) · [Noto Sans JP licence](https://github.com/google/fonts/blob/main/ofl/notosansjp/OFL.txt)

## Readiness

**Public distribution remains on hold.** The allowlisted archives exclude participant records and endpoints. WP5 confirmed historical exposure outside those packages. The owner must close and verify those paths and complete trademark clearance. Linux and browser checks cover the available platforms. Native Windows and macOS testing remains open. [Owner checklist](../../docs/wp7-owner-gates.md)

**Google Fonts submission remains on hold.** Case symmetry, mandatory language shaping, residual routing and sample-text errors, and the description parser disagreement remain. The accepted font and language scope is conservative. No endpoint, repository or submission was updated.

### Candidate QA and distribution

- Two clean builds at `SOURCE_DATE_EPOCH=1797033600` matched all 24 candidate hashes. The existing glyph outlines and horizontal metrics are unchanged. Encoded repertoire changes from 2,819 to 2,784 per style, removing 37 private-use aliases and adding U+0330 and U+0331.
- All 21 unit tests and 144 HarfBuzz and FreeType reference cases passed. TTF and decoded WOFF2 agree on the tested layout tables, metrics and rendering. All eight scoped language checks passed in all twelve styles, with separate checks for Yoruba below marks, Cyrillic stress and Latin tone positioning.
- All 84 local subset proofs matched their declared range intersections. Chromium 156 rendered examples in each of the seven script ranges without fallback and loaded the twelve full WOFF2s with matching whitespace behaviour. Linux Fontconfig matched the twelve spaced family/style pairs to their existing compact PostScript names.
- The desktop (TTF), web (WOFF2 and WOFF2-only CSS) and npm (both) archives passed inventory, document link and font hash checks. All three contain the original Inter licence file and the current EvenType licence. [Font hashes](fonts.sha256) · [Distribution hashes](distribution.sha256)
- The full Fontspector run reports 76 failure messages per family, down from 589. The four remaining check categories are case symmetry (52), language shaping (4 grouped reports), tofu (18 routing and one missing sample character) and repository consistency (1). The full Steady run encountered one transient non-JSON namecheck response. A targeted retry passed all four Steady name checks. [Expanded counts](final-root-causes.json)
- FontBakery 1.1.0 retained four case-mapping failures per family and reported no new errors. The comparison separates that historical profile from Fontspector 1.9.3 with Google Fonts profile 1.10.4. The complete validation bundle contains the raw machine reports, grouped rows, isolated-phase diagnostics and baseline reports. [Before-and-after comparison](validator-comparison.json)
