# Remaining case relationships

The WP6 full-list Fontspector report gives 13 unique Unicode pairs, with 52 occurrences per family. The font already encodes the left-hand character in each row. The counterpart on the right is absent. The pinned glyphsets 1.1.0 inventory places none of these counterparts in GF Latin Core or Latin Kernel. Google Fonts case symmetry remains a separate validation requirement.

| Existing → missing | Google Fonts named repertoire | Construction assessment |
| --- | --- | --- |
| U+023A → U+2C65 | Latin Beyond | Lowercase a and the capital stroke are plausible donor material. The intersection and stroke placement require reviewed lowercase drawing. Central Mazahua additionally needs verified below marks. |
| U+023E → U+2C66 | Latin Beyond | A lowercase t needs fitted stroke and crossbar geometry. The capital's stroke is a reference. |
| U+0265 → U+A78D | Latin African | A rotated H loses the lowercase turned h's asymmetry. Liberian Dan needs an authentic capital with tone and stack placement. |
| U+0266 → U+A7AA | Latin African | H and existing hook forms are donor material. The joint and clearance need cap-specific review. |
| U+026A → U+A7AE | Latin African | The small-cap motif can inform the design. A scaled small cap or an alias to promoted serifed I would require proof of orthographic distinction and matching tilde positioning. |
| U+026C → U+A7AD | No named repertoire in the pinned data | The belt and uppercase L need a fitted joint and spacing for authentic use. |
| U+029D → U+A7B2 | Latin African | The lowercase is a crossed-tail composite with a dot. The undotted capital needs a fitted tail, cap proportions and attachment tests. |
| U+0376 → U+0377 | Greek Archaic | The capital's source component cannot establish the historical lowercase form. Use epigraphic evidence. |
| U+03FA → U+03FB | Greek Archaic | A lowercase m is insufficient as a historical san design. Use epigraphic evidence. |
| U+2132 → U+214E | No named repertoire in the pinned data | Rotating Inter f directly leaves ascender-height proportions. A turned lowercase form requires a fitted outline. |
| U+019B → U+A7DC | No named repertoire in the pinned data | The lowercase lambda stroke and cap Greek lambda offer references. The Latin capital needs independently fitted placement and orthographic review. |
| U+0264 → U+A7CB | Latin African | The lowercase rams horn is a design reference. Goo and Dan require the cap outline and its accented forms, including placement on the capital. |
| U+0277 → U+A7DD | No named repertoire in the pinned data | The closed omega's form and counter require a reviewed Latin capital. Greek capital Ω does not supply a verified counterpart. |

Retain these limitations until the authentic designs and any associated attachment cases are verified. No case outline was introduced in WP7. [WP3 case matrix](../../research/character-coverage.md) · [Unicode Latin Extended-D](https://www.unicode.org/charts/PDF/UA720.pdf) · [Google Fonts glyphsets](https://github.com/googlefonts/glyphsets)

The official Unicode 17.0.0 database confirms twelve of the pairs in both directions. U+0277 → U+A7DD is present in the Unicode development data and absent from the published 17.0.0 data. The pinned Fontspector result therefore includes one draft mapping. [Codepoint-by-codepoint verification](unicode-case-verification.txt) · [Published Unicode 17 data](https://www.unicode.org/Public/17.0.0/ucd/UnicodeData.txt) · [Unicode development data](https://github.com/unicode-org/unicodetools/blob/main/unicodetools/data/ucd/dev/UnicodeData.txt)
