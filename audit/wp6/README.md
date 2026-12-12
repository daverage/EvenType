# WP6 package and diagnostics audit

The source baseline is WP5 `025847fe`. The package changes preserve the accepted binaries, names, metrics and outlines. A clean build with the central URL configuration matched all 24 WP5 SHA-256 values. Linux Fontconfig selected all twelve expected faces. Chromium 156 loaded all twelve WOFF2 styles using only files extracted from the web ZIP. All 21 tests passed.

## Distribution

The desktop ZIP contains 12 TTFs. The web ZIP contains 12 WOFF2s and WOFF2-only CSS. The npm tarball includes both formats and retains TTF fallback in its stylesheet. Both stylesheets credit Inter 4.1. The packaged Markdown links resolve within each archive. Release notes describe the specimen, glyph viewer and submission materials as source-checkout assets. The web ZIP is about 2.2 MiB, down from about 5.6 MiB.

```sh
python "Generator Tools/package_candidate.py" /tmp/eventype-dist
npm pack --ignore-scripts --pack-destination /tmp/eventype-dist
python audit/wp6/verify_packages.py /tmp/eventype-dist
```

## Project repository URL

`package.json` → `repository.url` is the canonical project address. The generator derives name ID 11 from it. `repository_metadata.py --check` verifies the active issue URL, README and website links, and the Google Fonts description, project copyright link and source metadata. The project address remains `daverage/EasyType` pending an approved remote rename.

After a rename is separately approved and performed, update `repository.url` and run `python "Generator Tools/repository_metadata.py"`. Regenerate the binaries, update the source hash manifest and revalidate staged metadata, old links and the distribution. Inter's upstream attribution and archived EasyType records remain independent of the project URL. The current Fontspector consistency result includes the distinct Inter copyright URL and a description link displayed as HTML rather than as its normalized URL. Centralizing the actual project URL does not clear that check.

## Complete Fontspector evidence

Fontspector 1.9.3, Google Fonts profile 1.10.4, reran on the exact WP5 staged family files with `--full-lists`. The downloadable diagnostics bundle contains the unchanged full JSON by family, validator version, one JSON Lines file with expanded observations and a summary grouped by cause. Each expanded row identifies its check, raw source file and subresult index, family, and style where the check reports a font file. Family-level sample and metadata checks use a null style. Shaping rows include the associated language IDs, names, exact text and codepoints. Attachment rows also identify base and mark glyphs. The parser retains all reported languages when a table row applies to multiple orthographies.

| Check | Messages per family | Root cause and priority |
| --- | ---: | --- |
| `base_has_width` | 4 | 37 distinct private-use codepoints across the styles, with 87 glyph/style occurrences per family. Review classification and mapped aliases before changing anything. The zero advances belong to marks and should be preserved. |
| `case_mapping` | 52 | 13 pairs across four styles. The newer case data accounts for three additional pairs beyond FontBakery 1.1.0. Plan any authentic new outlines against approved orthographies and the existing matrix. |
| `shape_languages` | 4 | One aggregated failure per style reporting missing required sequences, required marks and unpositioned attachments. Prioritize the actual target orthographies. The complete expanded rows show 1,654 attachment occurrences per family. U+0331, U+0330 and U+030D are recurring missing marks. |
| `consistent_repo_urls` | 1 | Project-link formatting and multiple legitimate repository URLs require separate review. Preserve the Inter copyright. |
| `tofu` | 528 | 523 samples contain characters outside the declared Latin subset and five samples require U+0331, which is absent from the cmap. Resolve subset selection against representative text before adding declarations. The five sample cases are Amarakaeri, Mezquital Otomi, Secoya, Siona and Ticuna. |
| **Total** | **589** | Expanded observations can share a single cause across characters, orthographies, weights and families. |

The 523 subset-exclusion diagnostics are a packaging and coverage-policy problem first. The independent attachment and case checks still require glyph or layout work where the final support policy demands it. The five missing sample-text messages highlight one codepoint, U+0331, for design review. The published coverage policy still makes only the scoped Latin Core baseline claim.

## Privacy, compliance and platforms

The archive allowlist and checks exclude JSONL and PHP endpoints. WP5 documented reachable historical results outside the packages. That external exposure and trademark clearance are public blockers, and WP6 has no authorized hosting or GitHub history remediation path. The repository and packages remain unpublished from this branch. Windows and macOS were unavailable. The accepted WP5 rendering record remains applicable to the identical binary hashes. Linux and web-only packaging checks were rerun.

Reproduce the diagnostics with staged files and the pinned validator, passing `--full-lists` for each family to retain all glyph listings. Run `python audit/wp6/group_diagnostics.py OUTPUT_DIR` on the resulting `sans.json`, `focus.json` and `steady.json`. [Counts](root-causes.json) · [WP5 readiness and blockers](../wp5/README.md)
