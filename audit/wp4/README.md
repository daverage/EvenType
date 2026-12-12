# WP4 coverage and release validation

| Correction | Evidence and effect |
| --- | --- |
| U+052E | Reused capital EL and the matching lowercase Cyrillic tick. Aligned the tick to the right foot at the baseline, retained Inter's weight and −320 unit descender and transferred the lowercase advance increment. Reviewed the twelve style proofs and verified outline, width, bearings, shaping and raster at 12–48 ppem. [Metrics](a01-targeted.txt) |
| Cyrillic above marks | Added missing anchors on Ю, ъ and я. The targeted Russian, Ukrainian and Bulgarian warnings cleared and Khanty breve placement passed. Khanty still lacks U+1C89 and U+1C8A. Itelmen's mandatory EL gap cleared in the examined orthography. Both retain auxiliary gaps. |
| Latin tone marks | Positioned accents on Ʌ, ɤ, ʋ and Ʋ using their transformed upper contours. Goo still requires U+A7CB and Dan retains other unsupported sequences. |
| U+0329 | Fitted Inter's low vertical line to the below-mark attachment class with zero advance, preserving slant and weight. The examined Yoruba orthography passes in all twelve styles. |

The ten remaining pairs follow the [WP3 matrix](../../research/character-coverage.md). The lowercase A and T with stroke need separately fitted strokes and intersections. The turned H, H with hook, L with belt and crossed-tail J need cap drawing and orthographic review. Capital small capital I needs optical distinction from the existing serifed I. Pamphylian digamma and san need epigraphic references. A rotated Inter f has ascender-height proportions and needs an independently fitted turned lowercase form. These remain upstream exceptions or follow-up drawings. The submission draft claims the Latin subset and retains the full candidate cmap. Existing anchors, advances and visual targets were kept except for the documented corrections.

The WP4A builds passed the 144 reference cases and matched decoded WOFF2. WP4B tests compare the renamed files against the matching WP4A build. Builds use pinned Python dependencies, checksummed Inter inputs, ttfautohint 1.8.4 and woff2 1.0.2. Candidate builds used `SOURCE_DATE_EPOCH=1797033600`.

## Candidate checks

- All 21 unit tests passed. All 144 HarfBuzz and FreeType cases matched the equivalent EasyType coverage build, and matched between EvenType TTF and WOFF2. The rename left all raw OpenType tables used in the comparison byte-identical apart from `head` and `name`.
- Chromium repeated the non-breaking space, narrow non-breaking space and soft hyphen checks for all twelve faces. In an isolated Linux Fontconfig installation, each family and style resolved to the expected PostScript name. Windows and macOS installation remain unverified.
- Targeted FontBakery runs confirmed 12 passing minimum repertoire checks. Case mapping still fails once per style, with ten missing forms per result, down from eleven in WP3. [Candidate hashes](rc.sha256) · [Language diagnostics](language-comparison.txt)
- A second clean build at the same epoch reproduced all 24 candidate hashes. The local npm pack dry run included the 24 fonts, stylesheet, licence, README and migration guide.
- The full offline FontBakery comparison records the remaining case-mapping failures and the newly flagged CamelCase family names. The language corpus comparison found 104 resolved diagnostics per style with zero new diagnostics. [FontBakery comparison](fontbakery-comparison.txt) · [Language comparison](language-comparison.txt)
