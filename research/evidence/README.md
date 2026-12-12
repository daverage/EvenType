# WP3 evidence

The coverage probes used the SHA-256-verified WP2.4 candidate from `3ec9836a` and the four pristine Inter 4.1 source styles. The installed table data were FontBakery 1.1.0, glyphsets 1.1.0, gfsubsets 2025.11.4 and Shaperglot 1.2.2.

- [Case orthographies](case-orthographies.txt) records Google glyphset memberships, web ranges and Shaperglot base and auxiliary membership for each half of the 11 case pairs.
- [Inter component probe](inter-component-probe.txt) records source glyph composition, outline bounds and metrics in all four styles.
- [Language inventory](language-inventory.tsv.gz) expands each structured Shaperglot problem, splitting grouped missing strings into separate TSV rows. Issue text retains original sequences and codepoint order. A missing cmap entry records a repertoire dependency, which may also have a composed equivalent for specific strings.
- [April webfont hashes](april-font-assets.sha256) identify assets at two April Git commits. The notation after each hash is the Git revision and path. It identifies the committed asset, with no claim about deployment.

The language inventory's `candidate_only_styles` field means the same diagnostic row was absent when checking the matching pristine Inter style. It describes a diagnostic difference. A source font may report an earlier prerequisite failure on the same text. The Dan double-acute rows are an example.

Recreate the language inventory from accepted candidate TTFs and an extracted Inter 4.1 ZIP with the recorded dependencies and Unicode data available.

```sh
python research/evidence/language_inventory.py \
  audit/wp24/evidence/final-coverage.json.gz ../candidate/fonts/ttf ../candidate/base_fonts \
  | gzip -n -9 > language-inventory.tsv.gz
```

Search by orthography, for example.

```sh
zcat research/evidence/language-inventory.tsv.gz | awk -F '\t' 'NR==1 || $1=="gov_Latn"'
```

The directory contains no participant rows. The source hashes and aggregate verification are recorded in the [reader-study provenance](../reader-studies.md).

## Regression verification on the accepted files

- All 12 TTFs and 12 WOFF2s match the [accepted SHA-256 manifest](../../audit/wp24/evidence/final-fonts.sha256).
- All 20 repository unit tests pass.
- All 144 HarfBuzz and FreeType cases agree with accepted WP2 and across TTF and WOFF2. Contextual checks confirm U+0488 and U+0489 retain zero advance, U+01C4 matches its component letters and the seven verified Cyrillic stress forms retain positive clearance.
- Chromium 156.0.8078.79 reproduced the non-breaking space, narrow non-breaking space and discretionary soft-hyphen checks for all 12 webfonts.
- FontBakery 1.1.0 with the offline Google Fonts profile matches the accepted per-check statuses and failure details in all three families. Each family reported 382 passes, 47 warnings, 25 informational results, 435 skips and four failures, all `case_mapping`. The language inventory reruns the structured Shaperglot diagnostics separately. [Accepted validation reports](../../audit/wp24/README.md#fontbakery-comparison)
