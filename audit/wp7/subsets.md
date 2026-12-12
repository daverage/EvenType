# Google Fonts subset routing

WP6 declared menu and Latin. The complete report attributed 523 messages per family to characters present in the candidate cmap but absent from the declared subsets. Google's Fontspector profile suggested Latin Extended, Greek, Greek Extended, Cyrillic, Cyrillic Extended and Vietnamese based on the inherited repertoire. These are webfont routing declarations. They carry no claim of full orthographic coverage.

On unchanged WP6 Sans fonts, adding those six declared ranges removed 517 of 523 subset-exclusion messages. The remaining six involve encoded combining characters outside the pinned ranges, including U+0302, U+0306, U+030C and U+1DC7. Five separate missing-sample messages require unencoded U+0331 at this stage. The subset declaration check passed. [Targeted report](subset-only.fontspector.json)

The local WOFF2 proof uses gfsubsets 2025.11.4 and fontTools to build each declared script range from the actual cmap while retaining layout closure. It is a local reproduction of range selection, with no claim of having deployed the candidate through Google's production CDN. The gallery of verified orthographies remains bounded by the [coverage policy](../../docs/coverage-policy.md).
