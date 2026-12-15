# EvenType 1.2.1

This maintenance release adds build validation for 80 orthographies across six Google Fonts glyphsets. All twelve desktop and twelve web font files pass. The downloadable font binaries are identical to v1.2.0.

The repository includes a proposed change to Google Fonts’ shared subset ranges to cover thirteen characters already present in EvenType. A local proof of the combined ranges passes all 80 orthographies. Google Fonts hosted delivery remains pending upstream review.

## EvenType 1.2.0

EvenType is the project brand. The installable families are **Even Type Sans**, **Even Type Focus** and **Even Type Steady**. The compact filenames and PostScript names, such as `EvenTypeSans-Regular`, remain stable from the release candidates. Each family has Regular, Italic, Bold and Bold Italic in TTF and WOFF2.

- Adds zero-advance combining macron and tilde below, removes 37 private-use aliases while retaining internal OpenType glyphs, and updates the submission routing declarations.
- Includes the verified WP4 Cyrillic EL with descender, Yoruba combining vertical line below and targeted mark-attachment corrections.
- Refines targeted glyph-pair kerning across all twelve styles and updates the website, specimen and glyph viewer.
- Keeps the logo, family design parameters and historical EasyType research labels.
- The desktop ZIP includes TTFs. The web ZIP includes WOFF2 files and WOFF2-only CSS. The npm package includes both font formats and its stylesheet. All packages include the licence and migration documentation. The specimen, glyph viewer, and submission metadata are in the source checkout.
- The release archives and local npm package contain no participant-level files or study endpoints.

See the [migration guide](migration.md) and [coverage policy](coverage-policy.md). EvenType builds on Inter 4.1 by Rasmus Andersson and the Inter Project Authors under the SIL Open Font License 1.1. The original Inter notice accompanies the EvenType licence. Google Fonts submission is tracked separately.
