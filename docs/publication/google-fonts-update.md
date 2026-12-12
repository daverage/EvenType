# Draft for google/fonts#9995

Post this text only after approval to contact Google and after confirming the release links work. The original issue remains the submission thread.

---

An update on the EasyType submission. The project is now branded **EvenType**, with the installable families **Even Type Sans**, **Even Type Focus**, and **Even Type Steady**, each in four static styles. The current fonts derive from Inter 4.1 by Rasmus Andersson and the Inter Project Authors and are distributed under the SIL Open Font License 1.1. The distribution includes the original Inter licence and notices. The earlier EasyType Noto-based fonts and reader-study records retain their original identities.

The 1.2.0 release candidate adds two combining marks, corrects targeted mark attachment from the preceding development phases, removes private-use cmap aliases while keeping the internal glyphs, and declares the verified script delivery ranges. All 144 HarfBuzz and FreeType reference cases match the prior baseline. The historical reader studies concern earlier EasyType versions. Direct reader validation of the Inter-based release remains open.

The WP7 reports use FontBakery 1.1.0 and Fontspector 1.9.3 with Google Fonts profile 1.10.4. Fontspector reports 76 failure messages per family across four categories. I'd appreciate guidance on which corrections are mandatory for this submission:

- **Case mapping.** FontBakery reports ten missing counterparts per style, all outside Latin Core. Fontspector reports thirteen, including U+0277 → U+A7DD from development Unicode data. Does Google Fonts require all published pairs for the proposed scope, and what is the policy on draft Unicode pairings?
- **Language shaping.** The profile reports unresolved mandatory attachment in some orthographies. Which languages and sequences should we prioritise for the declared web ranges and the verified support scope?
- **Subset routing and sample text.** Eighteen routing diagnostics remain per family, including encoded combining marks that fall outside the active subset ranges. One Straits Salish sample requires U+0332. Is there an accepted way to serve the marks through the standard ranges, and should that language's sample requirement be handled through font support or through the exemplar and sample data?
- **Repository links.** The family metadata and description point at the same downstream repository and preserve the upstream copyright. The current consistency check reads the valid GitHub hyperlink as a raw HTML token. Is there a preferred format that satisfies both description and repository-link checks?

[EvenType source](https://github.com/daverage/EvenType) · [EvenType 1.2.0 release](https://github.com/daverage/EvenType/releases/tag/v1.2.0) · [WP7 validation bundle](https://github.com/daverage/EvenType/releases/download/v1.2.0/EvenType-WP7-validation.zip)
