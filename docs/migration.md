# Migrate from EasyType to EvenType

EvenType continues the EasyType project under three new family names. Keep the exact earlier files with any work that needs to reproduce a historical specimen or study.

| EasyType family | EvenType family | New filename prefix |
| --- | --- | --- |
| EasyType Sans | Even Type Sans | `EvenTypeSans-` |
| EasyType Focus | Even Type Focus | `EvenTypeFocus-` |
| EasyType Steady | Even Type Steady | `EvenTypeSteady-` |

Each family supplies Regular, Italic, Bold and Bold Italic. The filename suffixes and CSS weight and italic settings follow the earlier conventions. The installed name may previously have appeared as “Easy Type” with a space.

## Desktop

Install the twelve candidate TTFs from `fonts/ttf`. Both sets can coexist under their respective family names. Switch documents to EvenType through your application's font menu and review layout before re-exporting. Documents with embedded legacy fonts can continue to use those embedded files. Leave the older fonts installed while migrating documents that refer to them.

## Web and npm

1. Replace `css/easytype.css` with `css/eventype.css` and deploy the new files under `fonts/web/`. The web ZIP includes WOFF2 and a stylesheet for that format. The npm stylesheet also references `fonts/ttf/` as a fallback. Keep paths relative to the stylesheet.
2. Change CSS family names and any font preloads or direct URLs to their EvenType equivalents. Retain `400` and `700` weights and `normal` and `italic` styles.
3. For local testing, build or use the candidate bundle. For npm distribution the candidate package name is `eventype-fonts` and the stylesheet import is `eventype-fonts/css/eventype.css`. The package is pending publication.
4. Check any custom subsetting against the current coverage record. Refresh cached CSS and font asset URLs together.

The repository address still uses its historical name. The previous site, font packages and study labels are preserved for provenance. Consult the [coverage policy](coverage-policy.md) for character-level changes.
