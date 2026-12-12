# EasyType reader study recorded on 9 November 2025

## Historical aggregate results

The original analysis recorded **55 reading trials, with 11 trials per font**. The project owner supplied the reported mean words per minute (WPM) for this historical record. The underlying 55-trial export and the number of unique participants remain unverified.

| Font in the original analysis | Reading trials | Reported mean WPM |
| --- | ---: | ---: |
| EasyType Focus | 11 | 90.6 |
| Open Sans | 11 | 90.1 |
| Open Dyslexic | 11 | 83.2 |
| EasyType | 11 | 82.3 |
| EasyType Dyslexic (subsequently Steady) | 11 | 76.0 |

EasyType Focus and Open Sans were numerically close, at 90.6 and 90.1 WPM. EasyType Dyslexic had the lowest reported WPM in this set. These are descriptive figures. The supplied results include no uncertainty estimates or participant-level pairing, and they do not establish statistical significance, a comfort or comprehension advantage, or clinical efficacy.

## The study implementation preserved in Git

The repository snapshot committed on 9 November 2025 contains five short passages of 54–64 whitespace-delimited words, each with two factual questions. The test independently shuffled the five font conditions and the five passages, then paired them by position. It included Open Sans and Open Dyslexic as controls. This randomisation could vary order and pairings across sessions. The source does not establish that the realised assignments were counterbalanced. [Test page](https://github.com/daverage/EasyType/blob/5973eec52c9da2575aa18964dc3ff191ba2cbda1/test/index.html) · [Passages](https://github.com/daverage/EasyType/blob/5973eec52c9da2575aa18964dc3ff191ba2cbda1/test/data/passages.json)

The test recorded two-question accuracy and ratings of reading ease, visual comfort, and mental effort. It calculated trial WPM from passage length and elapsed time between showing the trial and advancing to the next one. Advancement had a seven-second minimum and required both answers and all three ratings. The elapsed time could therefore include answering and rating time, and the test also tracked time from first question interaction. The archived dashboard grouped trials by font and calculated means and sample standard deviations. The original export, analysis filters, and completeness of the trial sets remain unverified. [Test page](https://github.com/daverage/EasyType/blob/5973eec52c9da2575aa18964dc3ff191ba2cbda1/test/index.html) · [Analysis dashboard](https://github.com/daverage/EasyType/blob/5973eec52c9da2575aa18964dc3ff191ba2cbda1/test/analysis.html)

The same-day test source maps the historical **EasyType** condition to the Sans Regular webfont and uses the historical **EasyType Dyslexic** name. Its generator targets Noto Sans. The following SHA-256 values identify the Regular WOFF2 files referenced in that checkout. They are candidate study assets. Deployment records would be needed to establish the bytes served during individual sessions. The two controls were requested from external services without a fixed binary checksum in the page. Font fallback during a trial is also unverified. [Historical generator](https://github.com/daverage/EasyType/blob/5973eec52c9da2575aa18964dc3ff191ba2cbda1/font.py) · [Historical webfonts](https://github.com/daverage/EasyType/tree/5973eec52c9da2575aa18964dc3ff191ba2cbda1/fonts/web)

| Historical condition | Referenced webfont | SHA-256 at `5973eec5` |
| --- | --- | --- |
| EasyType | `EasyTypeSans-Regular.woff2` | `b49c082643b2cca5f7e1d3a2e6ec143b39e822ec063113a5449ee0bdedc5b6b8` |
| EasyType Focus | `EasyTypeFocus-Regular.woff2` | `c78a0467ec193b28f85b313bc759781d446b2a4bb8668b21c7f03ad2b6e25fe3` |
| EasyType Dyslexic | `EasyTypeDyslexic-Regular.woff2` | `f49acc628bd9f46626a5248d65a6b45e73ed29d5d62186d78dfa239cd5645fba` |

## Recoverable participant data

The tracked `results.jsonl` added at `23a098b5` contains **15 recoverable trial records, three per font label**, including EasyType Steady under its later name. No `feedback.jsonl` was located in the checked workspace paths or local Git history. The relationship between any smaller recovered dataset and the 55 historical trials is unknown, including participant overlap. Keep each recovery dataset separate from the historical aggregates and report its provenance and counts independently. This document includes only counts from the recoverable file. [WP1 study provenance](../wp1/README.md#study-and-submission-provenance)

## Technical validation of current EasyType

WP1 evaluated the Inter 4.1-based builds through font generation, OpenType shaping, raster comparisons, and FontBakery. Those checks concern font behaviour and build quality. Direct reader outcomes for the current Inter-based implementation remain unverified. [WP1 technical baseline](../wp1/README.md)

## Design rationale and future EvenType reader validation

EasyType began as a personal design experiment to make sustained reading feel less tiring. The original brief used subtle entry-stroke cues to help the reader keep their place, a larger x-height to make lowercase letters easier to see, and tuned letter and word spacing to reduce crowding and support reading rhythm. Sans used a neutral rhythm and mild anchoring. Focus emphasised spacing. Dyslexic, later Steady, combined stronger cues, taller lowercase letters, and open counters. These were design intentions. [Original design brief](https://github.com/daverage/EasyType/blob/5973eec52c9da2575aa18964dc3ff191ba2cbda1/readme.md)

For EvenType, keep a neutral reference and a Focus-like spacing variant in the first reader comparison. The near-equal historical WPM for Focus and Open Sans gives a reason to compare both with the proposed build while measuring comfort, effort, and comprehension alongside speed. Include a stronger-cue variant as a separate comparison. The slower historical WPM for Dyslexic leaves open whether readers found it more comfortable or comprehended more, and whether any difference came from anchoring, x-height, spacing, or another feature. Vary these features individually when the aim is to identify which one matters.

In a new study, record the exact EvenType and control font binaries and verify each loads before timing. Counterbalance passages and font order, capture reading time separately from answers and ratings, and decide the outcomes and exclusions in advance. Record unique participants and completed trials separately and report uncertainty for within-reader comparisons. Treat the results as evidence about the versions tested and the readers who took part.
