# Language support policy

EvenType prioritises Google Fonts Latin Core, Latin Primary African, Latin Vietnamese, Greek Core, Cyrillic Core and Cyrillic Plus. Together these cover 80 orthographies in the pinned Google Fonts glyphset data, including French, Polish, Turkish, Yoruba, Vietnamese, Modern Greek, Russian and Ukrainian. The build checks complete glyphset coverage and Shaperglot support across the twelve desktop TTFs and their twelve full WOFF2 counterparts.

The Google Fonts staging metadata declares Latin, Latin Extended, Greek, Greek Extended, Cyrillic, Cyrillic Extended and Vietnamese delivery ranges. The union of those ranges in `gfsubsets` 2025.11.4 omits thirteen codepoints used by the priority glyphsets. In a local subset proof, these omissions trigger missing-mark reports for common orthographies, including circumflex and cedilla in French, breve and comma below in Romanian, and horn in Vietnamese. The full downloadable TTFs and WOFF2s include those marks. Google Fonts review should confirm how its hosted subsets would deliver them. [Subset routing proof](../audit/wp7/subset_proof.py)

Polytonic and Ancient Greek, historical Cyrillic, IPA and other specialist repertoires have separate repertoire or shaping gaps. The strict Google Fonts profile continues to report issues beyond the priority glyphsets. See the [language inventory](../research/character-coverage.md#individual-language-and-attachment-findings) for sequence-level evidence.

The ten WP3/WP4 case counterparts are outside the Google Fonts minimum Latin Core repertoire. Their encoded counterparts still trigger the independent case-symmetry rule.

| Missing codepoints | Disposition |
| --- | --- |
| U+2C65, U+2C66 | Genuine lowercase forms need reviewed stroke placement, intersections and bearings. Existing capital strokes supply design material. |
| U+A78D, U+A7AA, U+A7AE, U+A7AD, U+A7B2 | Continue to require authenticated cap geometry and case-specific optical or orthographic review. U+A7AE especially needs clear differentiation from the existing serifed capital I. |
| U+0377, U+03FB | Specialist Greek forms need epigraphic and typographic references. |
| U+214E | A direct rotation of Inter f has the wrong lowercase proportions. |

No additional outlines were justified by the accepted matrix. The current Fontspector Unicode data also finds newer case relationships that FontBakery 1.1.0 does not report. These are tracked as submission blockers without changing the established public coverage claims.
