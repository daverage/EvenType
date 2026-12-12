# WP8 final publication preparation

RC2 is frozen at `8e850b6d`. The [RC2 SHA-256 manifest](rc2-frozen-fonts.sha256) matches all twelve TTFs and twelve WOFF2s in the accepted worktree. The original desktop, web and npm archives are retained in the frozen distribution directory. Typography targets, family names, logo, font outlines and original Inter notices are preserved.

The 1.2.0 publication fonts were prepared from those frozen inputs. Only the downstream project URL changes in name IDs 0 and 11. The TTF table comparison permits checksum adjustment in `head` and verifies the other binary tables are identical. Regenerating WOFF2 from the updated TTFs preserves the glyph repertoire, metrics and layout. All 144 RC2 reference shaping and raster cases match both publication formats. Use the [publication font manifest](release-fonts.sha256) to identify the exact final faces.

`package.json` stages `https://github.com/daverage/EvenType.git` as the future repository. Its synchronization script updated issue links, website and README source links, downstream licence project URL, and Google Fonts repository and description metadata. The unmodified upstream Inter 4.1 licence remains packaged. No GitHub settings were changed.

The packaged inventories are 12 TTFs in desktop, 12 WOFF2s in web, and all 24 fonts in npm. Links and packaged hashes passed verification. The separate website archive passed a local check of 45 files, internal links, ZIP integrity and the no-PHP/no-JSONL allowlist. The source checkout's logo, historic font trees, archived sites and research files remain unchanged. [Distribution hashes](distribution.sha256)

**Decision record.** The owner accepted trademark clearance and research data security for WP8. These two gates are closed by owner acceptance. The earlier findings remain as historical audit records. macOS and Windows native sign-off is pending. The approved RC2 Fontspector evidence remains the technical submission baseline, including the four remaining check categories. The WP8 URL-only revision has rendering parity evidence. No new complete validator run was requested or relied on.

[Single publication checklist](../../docs/publication/checklist.md) · [Native protocol](../../docs/publication/native-validation.md) · [Website cutover](../../docs/publication/website.md) · [Google Fonts draft](../../docs/publication/google-fonts-update.md)
