# Reader studies and provenance

## November 2025 method

The archived browser study presented five English passages of 54–64 whitespace-delimited words. It independently shuffled the fonts and passages and paired the two lists in order. Each trial used one font and one passage, with two factual comprehension questions and subjective ratings of ease, visual comfort and mental effort. Controls were Open Sans and Open Dyslexic Regular. The test required at least seven seconds, both answers and all three ratings before advancing. It calculated WPM from passage length and time between trial display and advance, which could include answering and rating time. The page also recorded time from first interaction with a question. The dashboard calculated descriptive means and sample standard deviations by font. Realised counterbalancing, recruitment and the analysis filters for the historical summary remain unverified. [Original archived method and sources](../audit/wp3/historical-reader-study-2025-11-09.md#the-study-implementation-preserved-in-git)

## Separate evidence records

### Historical 55-trial analysis

See the dedicated [9 November 2025 historical result](historical-aggregate-2025-11-09.md) for the project owner's figures. Unique participants and row provenance remain unknown.

### Recoverable 15 November trials

The original snapshot at `5973eec5` contains 15 records dated November 2025 across three distinct generated session identifiers. Session identifiers do not establish the number of unique people. The `2c2d0d07` April backup is row-for-row identical after normalising the label EasyType Steady to EasyType Dyslexic. The `23a098b5` restoration is byte-identical to the backup. These are versions of one recovery.

| Original font label | Saved trials | Mean saved WPM |
| --- | ---: | ---: |
| EasyType | 3 | 58.7 |
| EasyType Dyslexic | 3 | 27.3 |
| EasyType Focus | 3 | 55.7 |
| Open Dyslexic | 3 | 42.0 |
| Open Sans | 3 | 59.3 |

These arithmetic means use the stored integer WPM values without exclusions, rounded to one decimal. The original snapshot has SHA-256 `f80228bc98ef43d16d8d5184befe90776a7e8b358999d3e11fff3e55c2e5248d`. The label-updated copy has SHA-256 `0217f57e437f9e0b8473224745a534b78b6cc73792356067565ec012337d8b29`. The table contains aggregate data only. Trial-level timings, answers, ratings and participant attributes were excluded from these research documents.

### April 2026 two-trial record

The project owner reports two subsequent April 2026 trials. Their rows, font conditions, WPM, participant count and deployment provenance remain unavailable. Local workspace and reachable Git history contained the April copy of the 15 November trials and no distinct April results export or `feedback.jsonl`. The study server's private backups remain unexamined. Record April separately pending a privacy-preserving recovery. Participant overlap across these three evidence records is unknown.

## Font-version provenance

- The 9 November checkout `5973eec5` points to Noto Sans-derived EasyType Sans, Focus and Dyslexic Regular. The archived note preserves the SHA-256 of each referenced WOFF2. Open Sans came from Google Fonts CSS and Open Dyslexic from a CDN in the same-day test source. No immutable checksum for either served control was recorded. [Historical asset hashes](../audit/wp3/historical-reader-study-2025-11-09.md#the-study-implementation-preserved-in-git)
- The April snapshots `b21149ab` and `3a5004e9` give the two test copies the same relative `../fonts/web/` URLs. Those resolve inside each website folder, so identifying the served fonts requires the host's deployed asset mapping. The archived V1 folder preserves Noto-derived assets, and the root `fonts/` assets for the two April commits already differ. The comparison webpage maps its V1 and V2 examples to separate sets of files and supplies no trial-to-font manifest. [V1 test](../web%20v1/test/index.html) · [V2 test](../web%20v2/test/index.html) · [Comparison page](../web%20v2/compare-v1-v2.html) · [April checkout hashes](evidence/april-font-assets.sha256)
- The WP2.4 Inter 4.1 candidates are identified by their own TTF and WOFF2 hashes. The studies do not establish that these particular candidates were served. HarfBuzz, FreeType, Chromium and FontBakery validation concern implementation behaviour. [Current candidate hashes](../audit/wp24/evidence/final-fonts.sha256) · [Technical results](../audit/wp24/README.md#candidate-regression)

The font files in Git establish candidate asset identities. Exact bytes delivered to study browsers, successful font loads versus fallback, and any font-to-row assignment beyond condition labels remain unverified.

## Limits and data handling

The recovered counts are trial counts. Passage differences, font order and fallback are potential confounds, and the WPM measure can include question and rating time. The study does not isolate anchoring, spacing, x-height or disambiguation. The reported means provide descriptive context without a sufficient basis for significance, effect-size, therapeutic or subgroup claims.

Keep any further row-level recovery in a restricted workspace and report only aggregate summaries until consent, retention and re-identification risk have been reviewed. Existing Git history contains a results file with nicknames, session identifiers, condition labels and timestamps. The archived PHP read handlers return records from server-side result files and contain no access check of their own. Deployment access controls are unknown. Treat any review of deployed endpoints, repository access or history cleanup as a separately authorised privacy action. [Archived data handler](../web%20v2/test/getdata.php) · [Archived feedback handler](../web%20v2/test/getfeedback.php)

## Future EvenType reader testing

1. Compare stable EvenType Sans and Focus builds with Open Sans. Include Steady as a distinct comparison, and keep Open Dyslexic if continuity with the historical controls is a study goal. The historical figures motivate comparing Focus and Open Sans. They do not provide an effect size for study planning.
2. Pin and record font binaries and asset hashes, confirm fonts load before timing, and hold layout, device settings and text size stable. Record size and x-height matching choices.
3. Counterbalance passage assignment and font order across readers, time reading independently of questions and ratings, and predefine exclusions, sample size and primary outcomes.
4. Measure comprehension and reading time together, with comfort and effort as separate outcomes. Record participants and trials separately, and report within-reader differences and uncertainty.
5. Compare one feature at a time when testing a mechanism such as entry cues or spacing. Obtain appropriate consent and use a data retention plan before recruitment.

A separate [facilitated EvenType pilot](reading-pilot/README.md) implements a
four-condition comparison with a pinned Inter 4.1 control, independent reading
and comprehension measurements, and automatic submission to private server storage. Its results belong
to a new evidence record.
