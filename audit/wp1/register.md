# Work-package register and decision log

Baseline revision `23a098b5a08ff47a6b77abb78354b82bcc34a847` on `audit/wp1-baseline`.

| Package | State | Evidence or gate |
| --- | --- | --- |
| WP1 Baseline | Audit and implementation plan complete. Validation outcomes and limitations are in the audit. | [WP1 audit](README.md), [evidence](evidence/), [implementation plan](implementation-plan.md) |
| WP2 Technical remediation | Implementation and validation complete on `remediation/wp2-eventype` | The 14 original profile failures per family are resolved. The final report records inherited Inter failures and language limitations. [Defect-resolution register](../wp2/README.md) |
| WP2.4 Upstream compatibility and language coverage | Implemented and verified on `remediation/wp2.4-upstream` | [Upstream investigation and defect outcomes](../wp24/README.md) |
| WP3.1 Final character coverage investigation | Coverage matrix and individual issue inventory complete on `research/wp3-coverage`. Candidate unchanged. | [Case counterparts and language findings](../../research/character-coverage.md) · [Remaining submission blockers](../../research/submission-blockers.md) |
| WP3.2 Research consolidation | Historical and recovered evidence documented. The full historical export and April two-trial rows remain unavailable. | [Research directory](../../research/) · [9 November 2025 results](../../research/historical-aggregate-2025-11-09.md) · [Reader-study provenance and future testing](../../research/reader-studies.md) |
| WP3.3 Research claims audit | Active README revised. Historical site and package preserved. | [Findings and proposed wording](../../research/claims-audit.md) |
| WP4A Character remediation | Implemented on `remediation/wp4a-coverage` | [Coverage resolution and remaining work](../wp4/README.md) |
| WP4B EvenType release candidate | Built on `release/wp4b-eventype` | [Release blockers](../../docs/release-blockers.md). Release acceptance is pending. |
| WP5 Integrated release candidate | Accepted | [Integrated release and validator baseline](../wp5/README.md) |
| WP6 Package and diagnostic audit | Accepted | [Package split and grouped diagnostics](../wp6/README.md) |
| WP7 Final technical remediation | Accepted RC2 on `remediation/wp7-final` | [Validation and release gates](../wp7/README.md) |
| WP8 Final publication preparation | Local release payload prepared. Native validation and publication approval pending. | [Publication checklist](../../docs/publication/checklist.md) |

| Date | Decision | Reason and review point |
| --- | --- | --- |
| 2026-12-12 | Use `fonts/ttf/` and current `fonts/web/` as the reference. Keep `fontsv1/` and `GoogleFonts/` as historical evidence. | Current outputs match the unchanged generator semantically. Older packaging contains multiple conflicting copies. Revisit which copy was served for a study only with deployment evidence. |
| 2026-12-12 | Run two clean builds in detached worktrees, enabling ttfautohint and native WOFF2 compression. | This preserves the tracked binaries and catches successful exits with stale outputs. Tool versions are recorded for replication. |
| 2026-12-12 | Use per-family Google Fonts profiles and keep historical error and failure counts separate. | All three families share a project. The combined report's family-name failure does not establish a within-family mismatch. |
| 2026-12-12 | Capture both hinted and unhinted FreeType output, and test archived V1 as a negative control. | The regression fixture can detect changes to geometry and to instructions. Its known defects remain part of the recorded starting point. |
| 2026-12-12 | Preserve the configured family x-height, spacing, and anchoring values through remediation planning. | Metrics or coordinate corrections may produce local differences. Review those differences against the fixture and obtain approval for design-parameter changes. |
| 2026-12-12 | Record the existence of the tracked study results without including participant records in audit artifacts. | A research report requires chronology, deployment matching, and an aggregate reporting plan in WP3. |
| 2026-12-12 | Record the original 55-trial summary separately from smaller recoveries and current font validation. | Participant overlap is unknown. Use the historical figures to frame EvenType reader-study comparisons. |
| 2026-12-12 | Rename the project to EvenType with EvenType Sans, EvenType Focus and EvenType Steady. Retain the existing logo and design identity. | Implement the rebrand after technical remediation so reference and candidate fonts remain directly comparable. |
| 2026-12-12 | Retain Inter’s intentional zero advances and authentic case coverage in the remediated builds. | The remaining FontBakery failures match untouched Inter inputs. The rebrand and submission remain separate work. |
| 2026-12-12 | Keep Inter 4.1 and its zero-advance enclosing glyphs. Use verified Inter forms for U+01C4 and its authored positioning for Cyrillic stress. | The 144 reference cases agree. The unresolved rare case forms and release subset claims remain open pending a design and coverage decision. |
| 2026-12-12 | Keep the 55 historical trials, single 15-trial recovery and April 2026 two-trial record separate. | The April Git backup duplicates the 15 November records after a label change. The separate April trial rows, unique readers and overlap remain unknown. Report aggregates only. |
| 2026-12-12 | Preserve the WP2.4 candidate and current coverage declarations in WP3. | U+052E has a credible Inter component route that needs optical and orthographic verification. The remaining 11 forms and mandatory language gaps are explicit submission blockers. Adopt any future coverage list with a release decision. |
| 2026-12-12 | Revise the current README to distinguish design intent, reader observations and technical checks. Retain historical copies and the approved future EvenType name. | Public website and submission wording can be updated with the authoritative release. Candidate binaries continue to use EasyType. |
| 2026-12-12 | Branch WP4A and WP4B from `de2802ad`. Apply accepted candidate corrections as separate commits in the renamed candidate branch. | [Coverage and validation](../wp4/README.md) |
| 2026-12-12 | Use EvenType names for active candidate assets and retain historical EasyType artefacts and study labels. Stage Latin submission metadata pending scope and acceptance. | [Migration](../../docs/migration.md) · [Release blockers](../../docs/release-blockers.md) |
| 2026-12-12 | Use Even Type Sans, Even Type Focus and Even Type Steady as installable family names. Preserve the EvenType project brand and compact identifiers. | [WP5 acceptance assessments](../wp5/README.md) |
| 2026-12-12 | Separate web range declarations from language support claims. Preserve Inter 4.1, original font design, and the exact upstream OFL. | [WP7 defect resolution](../wp7/README.md) |
| 2026-12-12 | Close trademark clearance and research data security by project-owner acceptance. Freeze RC2 at `8e850b6d`. | WP8 publication binaries carry only the staged project repository URL change, with RC2 rendering preserved. [WP8 evidence](../wp8/README.md) |
