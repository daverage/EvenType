# Facilitated EvenType reading pilot

## PHP setup

Deploy the standalone pilot files to a dedicated directory on a PHP 7.4+
host. Enable HTTPS, PHP sessions, and the normal PHP handler for `study.php`.
Set `EVENTYPE_PILOT_DATA_DIR` in the PHP process environment to an absolute,
dedicated directory outside the web document root and writable by PHP.
Create that directory with private permissions before starting the study.
The PHP process writes `results.json` and its lock file there.

The standalone bundle includes a local copy of the shared stylesheet. When
running directly from the repository, keep the original directory layout:

```sh
mkdir -m 700 /tmp/eventype-pilot-data
EVENTYPE_PILOT_DATA_DIR=/tmp/eventype-pilot-data php -S 127.0.0.1:8000
```

Open `http://127.0.0.1:8000/research/reading-pilot/` in a desktop browser.
Localhost is a secure browser context for font verification. The public font
website bundle excludes the pilot. Keep its existing legacy study routes and
storage separate from this deployment.

## Design and facilitation

- The pilot compares Even Type Sans, Focus and Steady Regular with the upstream
  **Inter 4.1 Regular** control at the same CSS size (20 px), line height (1.6)
  and text area width (600 px). This compares whole fonts at matched nominal
  size. X-height and line breaks may differ by design. Inter is the upstream
  comparator for the current family and differs from the historical Open Sans
  control. The control file comes from `extras/ttf/Inter-Regular.ttf` in the
  [Inter 4.1 release archive](https://github.com/rsms/inter/releases/tag/v4.1).
  See the [upstream licence](../../INTER-OFL.txt).
- The server assigns slots automatically, using each slot once in a shuffled
  block of 16 starts. The four Williams orders balance condition position
  and immediate predecessor across a complete block. Four passage rotations
  per order balance passage–condition and passage–position pairs. The private
  result file includes incomplete assignments. Report realised balance and
  missing assignments after exclusions. A block is a scheduling unit, with
  sample size set separately.
- Use the same instructions for every reader. One practice trial introduces the
  workflow. It uses Inter and a separate passage. The server saves measurements from the four study trials.
  Condition names stay off the participant screen, but visual differences may
  be recognisable. Rotate answer positions, offer an “Unsure” response and give
  no correctness feedback. Review the short English passages and factual
  questions in a pilot for unintended ambiguity, ceiling effects and
  differences in difficulty before freezing a confirmatory protocol.
- The browser verifies the passage bank and all four font hashes before
  starting. Reading time uses a monotonic clock from the animation frame that
  reveals the passage to “Finished reading”. The passage is then removed
  before the two comprehension responses and the 1–5 comfort and mental effort
  ratings. Timing is browser-measured and includes the action to finish reading.
  Browser and device timing varies. See the
  [platform timing comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC8367876/).
- Explain consent, withdrawal, submission, and retention through the approved
  study procedure. The browser submits only after the four measured trials.
  A cookie maintains the assignment in one browser session. A failed save can
  be retried from the completion screen, and retrying a successful save does
  not duplicate the record. A browser session is distinct from a person.
  Keep the private result directory under access control.

## Outcomes and analysis

Record all usability and data-quality issues during the pilot. In `results.json`,
entries under `sessions` with a `trials` array are completed submissions. The
JSON includes the assignment and protocol, font and passage hashes, trial position, passage
ID, raw reading milliseconds, word count, response indices and correctness,
comfort and effort, viewport, and interruption flags. A response index of
`-1` means “Unsure”. The word count uses whitespace-delimited tokens.

Compute WPM as `words * 60000 / readingMs`. For pilot summaries, omit trials
flagged for blur, tab visibility or resize from timing estimates and report the
number and reason for exclusions. Show comprehension alongside reading time to
expose speed–accuracy trade-offs. Summarise comfort and effort separately. Inspect
within-reader contrasts with Inter, passage difficulty, and practice or order
effects. Keep participant counts distinct from trial counts.

Before recruiting for a confirmatory study, define the target population,
primary contrast, meaningful effect size, sample size, exclusion and missingness
rules, inference model and treatment of comprehension. Plan to account for
repeated observations within readers, passage differences and trial position.
Assess whether two questions per passage give enough measurement resolution in
the pilot. The current whole-font comparison does not isolate individual
typographic features or establish reading benefits for a clinical subgroup.
