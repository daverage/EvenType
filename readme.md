# EvenType Fonts

**Open-source typefaces for accessible reading.**

EvenType is a set of typefaces designed with readers with ADHD and dyslexia in mind. It explores how letter and word spacing, x-height and visual differences between similar characters can shape the reading experience.

I live with both ADHD and dyslexia, and EasyType started as a personal experiment to make long reading sessions less tiring.

---

## ✳️ Font Families

| Font | Description |
|------|--------------|
| **Even Type Sans** | Neutral rhythm and mild entry cues for everyday interfaces and long-form text. |
| **Even Type Focus** | Wider letter and word spacing. |
| **Even Type Steady** | Taller lowercase letters, stronger entry cues and open counters. |

Each family includes regular, italic, bold and bold italic styles in `.ttf` and `.woff2` formats. The current Inter-based builds include Latin, Greek and Cyrillic characters. Verified coverage varies by orthography and combining sequence. [Character coverage](docs/coverage-policy.md)

---

## 🧠 Why EvenType was built

The project grew from a personal brief to make sustained reading feel more comfortable. Its design uses several cues.

- **Entry anchoring** gives selected strokes a subtle optical shift. Whether the cues help readers keep their place remains a question for reader testing.
- **Raised x-height** increases the visible size of lowercase letters.
- **Comfort and micro spacing** adjust letter and word spacing and tune individual glyph spacing.
- **Stem disambiguation** introduces small visual differences between confusable forms such as `b/d` and `p/q`.
- **Character disambiguation** uses Inter alternates as default glyphs, including a curved-foot `l`, serifed capital `I` and slashed `0`.

## 🧩 Research and validation

Published work on crowding, print size and reading informed the design. A historical study compared earlier font versions. The current Inter-based fonts have build, shaping and rendering evidence. Direct reader outcomes for these builds remain unverified. The source checkout contains the research and validation records.

---

## ⚙️ Building the fonts

You can rebuild all styles locally using Python 3.

### Requirements

```bash
pip install -r requirements.txt
brew install woff2 ttfautohint    # macOS
```

### Build

```bash
python3 "Generator Tools/font.py"
```

This generates:

```
fonts/
 ├── ttf/
 │   ├── EvenTypeSans-Regular.ttf
 │   ├── EvenTypeSans-Bold.ttf
 │   ├── EvenTypeFocus-Regular.ttf
 │   ├── ...
 └── web/
     ├── EvenTypeSans-Regular.woff2
     └── ...
```

### CLI options

```bash
python3 "Generator Tools/font.py" --family "Even Type Steady"  # one family only
python3 "Generator Tools/font.py" --dry-run                   # validate without output
python3 "Generator Tools/font.py" --no-hint                   # skip ttfautohint
python3 "Generator Tools/font.py" --version
```

### What the build does

1. Downloads Inter v4.1 as the base font (cached after first run)
2. Bakes Inter's disambiguation alternates into the default glyph slots
3. Applies optical entry anchoring across Latin, Greek, and Cyrillic
4. Applies stem disambiguation to `b`, `p`, `q`, and their script equivalents
5. Raises x-height (zone-only - ascenders are translated, not scaled)
6. Applies comfort and micro spacing
7. Hints with `ttfautohint` and compresses to WOFF2
8. Writes a `fonts/build_report.json` with version, metrics, and glyph counts

---

## 🧱 Technical Notes

- **Base font:** Inter v4.1 (rsms/inter), downloaded automatically from GitHub releases. The build caches the zip after first download.
- **Disambiguation:** Inter's `ss02` and `cv05` OpenType alternates are promoted to default glyph positions at build time, so readers benefit without any CSS configuration.
- **X-height scaling:** Only the x-height zone is scaled. Ascenders are shifted by the same absolute delta rather than scaled, preserving the ascender-to-x-height ratio across all three families.
- **Stem disambiguation:** The extreme terminus point of each target stem is shifted laterally. No new points are inserted - the adjacent Bézier handles reshape the curve naturally.
- **Hinting:** `ttfautohint` is run with `--windows-compatibility` for cross-platform rendering. Modified glyphs have their hinting bytecode cleared so ttfautohint re-hints cleanly from the new outlines.
- **WOFF2:** Generated using `woff2_compress`. On Linux or Windows, set a custom binary path:
  ```bash
  export WOFF2_BIN=/usr/local/bin/woff2_compress
  ```
- **Build report:** Each successful build writes `fonts/build_report.json` with version, git commit, per-family glyph counts, and OS/2 metrics.
- **Build comparisons:** The generator verifies the four Inter input checksums and honours `SOURCE_DATE_EPOCH`. Use the pinned Python packages and the recorded native tools to reproduce the candidate binaries.

---

## 🌐 Web Embedding & Distribution

### Self-hosting

Copy `fonts/` and `css/eventype.css` from the release candidate. Load the stylesheet from your site.

```html
<link rel="stylesheet" href="/assets/fonts/eventype/css/eventype.css">
```

```css
body {
  font-family: 'Even Type Sans', system-ui, sans-serif;
  line-height: 1.6;
}
```

Use the specimen in the source checkout to compare family styles. See the [migration guide](docs/migration.md) for an existing EasyType installation. The npm package is `eventype-fonts`. Use the web ZIP for WOFF2-only self-hosting and the desktop ZIP for native TTF installation.

---

## 📦 Folder Structure

```
/fonts
  /ttf              → Desktop font files (.ttf)
  /web              → Webfonts (.woff2)
  build_report.json → Build metadata (generated)
/css
  eventype.css      → Web @font-face declarations
  styles.css        → Demo site styling
/assets             → Favicons and web app manifest
/Generator Tools
  font.py           → Font builder script
  build.sh          → Shell wrapper
/demo.html          → Local specimen preview
```

---

## 📄 Licence

**SIL Open Font Licence 1.1**

You may freely:
- Use the fonts for personal or commercial work
- Modify and redistribute them
- Embed them in software or websites

Attribution is appreciated:  
**© 2025 Andrzej Marczewski - EvenType Fonts**

---

## 💬 Learn More

- Website: [marczewski.me.uk/eventype](https://www.marczewski.me.uk/eventype/)
- Earlier site: [EasyType](https://www.marczewski.me.uk/easytype/)
- GitHub: [github.com/daverage/EvenType](https://github.com/daverage/EvenType)
- Creator: [Andrzej Marczewski](https://marczewski.me.uk)

---

*"Good design doesn't demand focus - it invites it."*

EvenType builds on Inter 4.1 by Rasmus Andersson and the Inter Project Authors. EvenType and Inter are distributed under the SIL Open Font License 1.1. [Inter 4.1 upstream notice](INTER-OFL.txt) · [EvenType licence](LICENSE)
