UTC date: 2026-12-15
Branch: main, matches origin/main
HEAD: 0336a0455b6fd41bafcea76454f1c9630c73e0f5
Status: EvenType v1.2.1 built, pushed, tagged and published on GitHub.
Release: https://github.com/daverage/EvenType/releases/tag/v1.2.1
Goal: Validate common language scope and prepare correction for shared Google Fonts range omission.
Changes: Added common-language CI check, coverage documentation, proposed shared subset patch and v1.2.1 package metadata. Font binaries identical to v1.2.0.
Verification: 22 unit tests, clean native build, 80 orthographies across all 24 full font files, and 80 orthographies across 24 local subset proof files. GitHub build job and common language step passed. All five published GitHub asset digests match the local files.
CI: https://github.com/daverage/EvenType/actions/runs/49545001548
Routing: 13 priority characters absent from live Inter CSS. Patch is docs/publication/google-fonts-subset-ranges.patch. Verified combined ranges locally; browser/CDN delivery pending upstream review.
Google Fonts: Draft response for google/fonts#9995 supplied to owner. No external comment posted.
Local artifacts: dist/release-v1.2.1 and dist/google-fonts-routing. FTP and npm registry publication outside scope.
