# WP5 acceptance assessments

The unified branch starts from WP4B. Its four generator corrections are patch-identical to WP4A and the targeted suites agree, so a second merge would be redundant. The WP4A resolution register is represented by the expanded WP4B register. The original study documents, archived fonts, historical sites and logo remain byte-identical to the accepted base. The working tree omits the historical participant export. Original evidence remains in accepted historical revisions. [Integration evidence](integration.txt)

## A. Public EvenType release

The candidate uses the EvenType project brand and the installable families **Even Type Sans**, **Even Type Focus** and **Even Type Steady**. Compact filenames, PostScript names, npm identity and the repository address are stable. All 24 font binaries reproduce byte-for-byte from two builds. The 21 unit tests and 144 HarfBuzz and FreeType cases pass. Linux Fontconfig resolves every family and style, and the TTF and WOFF2 tables and renders agree. [Candidate hashes](fonts.sha256) · [Distribution hashes](distribution.sha256)

| Finding | Classification | Disposition |
| --- | --- | --- |
| Trademark clearance | Public release blocker | Public catalog checks found no exact collision. Official trademark-search results remain unavailable or unverified. [Naming assessment](../../docs/naming-availability.md) |
| Historic participant data on public services | Public release blocker | HTTP header-only checks returned 200 for the tracked raw export on the public default branch and for the historical hosted results path. Neither check retrieved participant rows. The candidate tree and archives exclude that export, but the release owner must restrict public access to the historical data and verify the deployed research endpoints and Git history. Preserve original evidence privately. |
| Windows and macOS installation | Non-blocking improvement | Native environments were unavailable. Linux installation and style linking passed, and all named styles passed OpenType checks. |
| Specialist character and shaping gaps | Documented upstream limitation | Disclose the scoped coverage policy. Available outlines are authentic and the shipped fallback behaviour is preserved. |

The public release is **on hold** pending trademark and privacy resolution. The archives are built from an allowlist and contain no JSONL participant exports, PHP endpoints or historical site files. The historical public locations were left untouched.

## B. Google Fonts submission

The approved spaced family names resolve the former CamelCase issue. The staged package has the required date, menu and Latin subset fields, a source link and the Google Fonts OFL template with both copyright holders preserved.

| Finding | Classification | Disposition |
| --- | --- | --- |
| Case symmetry | Google Fonts submission blocker | FontBakery 1.1.0 reports the ten inherited counterparts. None is in the minimum Latin Core repertoire. Fontspector also reports U+A7DC, U+A7CB and U+A7DD, the newer case counterparts of U+019B, U+0264 and U+0277. The accepted matrix provides no verified new construction for the ten. |
| Language shaping and subset tofu | Google Fonts submission blocker | The Latin draft remains scoped. Fontspector infers wider subsets from cmap percentages, and its sample-text check consequently flags uncovered text. A proposed submission subset list must be validated with its actual repertoire and shaping, including remaining mandatory attachments. |
| Width of private-use marks | Google Fonts submission blocker | Fontspector flags encoded private-use Inter combining forms as zero-width bases. Preserve their zero advances. Their semantics and a valid acceptance path need upstream or package-level review. |
| Repository URL consistency | Google Fonts submission blocker | Fontspector interprets upstream Inter repository links in the copyright or licence as conflicting with the declared project repository. Preserve both verified attributions pending a packaging policy that accepts them. |
| Advisory metadata and outline warnings | Non-blocking improvement | The pinned validator evidence retains individual findings. Treat warnings that affect a chosen submission orthography as part of that language's verification. |

The candidate is **not ready for Google Fonts submission**. The remaining blocks concern the exact staged files and are tracked separately from public release readiness. [Coverage policy](../../docs/coverage-policy.md)

## Validators

FontBakery 1.1.0 uses the offline Google Fonts profile for historical comparisons with WP4. Fontspector 1.9.3, pinned at upstream commit `7ba937dd` with Google Fonts profile crate 1.10.4, runs the complete Google Fonts profile on each staged family with its packaged metadata and OFL. It runs the language-shaping and sample-text checks and uses newer Unicode case data. Its severity summary counts individual messages, including hundreds of tofu diagnostics. FontBakery's comparison counts check results, so totals are not directly comparable. [Pinned Fontspector checksum](fontspector-download.sha256)

## Reproducing the validation

Build from clean inputs twice with `SOURCE_DATE_EPOCH=1797033600` and compare against the candidate SHA-256 manifest. Use the pinned dependencies in `requirements.txt`, ttfautohint 1.8.4 and woff2 1.0.2. Run `audit/wp4/verify_release.py` with the matching WP4A EasyType TTFs and the WP5 fonts directory to keep the rename comparison tied to the accepted 144 cases. Run both modes of `audit/wp4/verify_attachment.py` and `audit/wp4/verify_coverage.py` for the targeted character corrections.

Chromium 156 verified the homepage, all twelve specimen faces, the font-size control, the glyph viewer and all whitespace cases. The glyph viewer now uses the TTF cmap alongside its WOFF2 display face. This prevents the viewer's former fallback ranges from advertising unencoded glyphs.

```sh
python "Generator Tools/stage_submission.py" /tmp/eventype-stage
FONTSPECTOR_BIN=/path/to/fontspector bash "Generator Tools/check-fontspector.sh" /tmp/eventype-stage /tmp/eventype-fontspector
python "Generator Tools/package_candidate.py" /tmp/eventype-dist
npm pack --ignore-scripts --pack-destination /tmp/eventype-dist
```

The staged report date denotes candidate preparation. It must be reviewed alongside the source revision before any public submission.

The full FontBakery runs returned four failures per family, solely for case mapping, compared with eight in WP4. All twelve targeted family-name checks passed. Fontspector returned six failing check types per family with no fatal results or errors. [Validator comparison](validator-comparison.txt)
