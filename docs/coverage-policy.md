# Language support policy

Even Type ships the full, tested candidate cmap. The supported release baseline is the Google Fonts Latin Core repertoire, with English as the reference orthography. The staging metadata routes eligible glyphs through Latin, Latin Extended, Greek, Greek Extended, Cyrillic, Cyrillic Extended and Vietnamese ranges. These webfont ranges describe delivery, while the verified support policy remains scoped by orthography. A codepoint appearing in the cmap, a successful example in a specimen, and verified support for a whole orthography are distinct.

Additional orthographies have targeted shaping evidence, including Yoruba, Serbian Cyrillic, Russian, Ukrainian, Bulgarian, and Modern Greek. Treat these results as scoped technical evidence. Extended Latin, Cyrillic, Greek, and IPA subsets require a verified repertoire and representative attachment and stacking cases before any broader language claim. The source repository keeps the WP3 inventory and WP4 evidence under `research/` and `audit/`.

The ten WP3/WP4 case counterparts are outside the Google Fonts minimum Latin Core repertoire. Their encoded counterparts still trigger the independent case-symmetry rule.

| Missing codepoints | Disposition |
| --- | --- |
| U+2C65, U+2C66 | Genuine lowercase forms need reviewed stroke placement, intersections and bearings. Existing capital strokes supply design material. |
| U+A78D, U+A7AA, U+A7AE, U+A7AD, U+A7B2 | Continue to require authenticated cap geometry and case-specific optical or orthographic review. U+A7AE especially needs clear differentiation from the existing serifed capital I. |
| U+0377, U+03FB | Specialist Greek forms need epigraphic and typographic references. |
| U+214E | A direct rotation of Inter f has the wrong lowercase proportions. |

No additional outlines were justified by the accepted matrix. The current Fontspector Unicode data also finds newer case relationships that FontBakery 1.1.0 does not report. These are tracked as submission blockers without changing the established public coverage claims.
