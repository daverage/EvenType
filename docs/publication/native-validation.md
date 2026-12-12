# Native installation sign-off

Verify the **1.2.0 desktop ZIP** from the WP8 publication bundle. The [release font manifest](../../audit/wp8/release-fonts.sha256) records the final bytes. Before installation, extract the archive and verify the twelve TTF hashes. On macOS run `shasum -a 256 fonts/ttf/*.ttf`. On Windows PowerShell run `Get-ChildItem .\fonts\ttf\*.ttf | Get-FileHash -Algorithm SHA256` and match each filename and digest.

Use a clean user profile or VM snapshot. Record the operating system build, application version, archive hash, result for each family and style, and any duplicate or fallback warning.

## macOS

1. In Font Book, choose **File → Add Fonts to Current User** and select all twelve TTFs. Use **Validate Selection** and save the results.
2. Confirm three families named **Even Type Sans**, **Even Type Focus**, and **Even Type Steady**, with Regular, Italic, Bold, and Bold Italic under each.
3. In Pages or TextEdit, choose each Regular face, then apply bold, italic, and both through the app's normal style controls. Confirm those choices resolve to the installed faces. Export a PDF for inspection.
4. Check a fresh document after closing and reopening the application to distinguish installation from an application font cache.

## Windows

1. Select the twelve extracted TTFs and choose **Install** for the test user. Open **Settings → Personalization → Fonts** and confirm the three families and their four faces.
2. In Word or another font-aware desktop editor, choose each family in Regular. Apply bold, italic and both from the style controls. Export a PDF. Close and reopen the application and repeat in a fresh document.
3. Inspect the PDF's font list. Subset prefixes such as `ABCDEF+` can appear. Compare the remaining names to `EvenTypeSans-Regular`, `EvenTypeSans-Italic`, `EvenTypeSans-Bold`, and `EvenTypeSans-BoldItalic`, with the equivalent Focus and Steady prefixes.

## Shared specimen and result

Use these lines in each style.

```text
Even Type · The quick brown fox jumps over the lazy dog.
Árvíztűrő tükörfúrógép · Tiếng Việt · Ελληνικά · Українська
a̱ a̰ · Ԯ ԯ · a̩ · 1234567890
```

Check stable baselines, distinct italic and bold faces, centred combining marks on these samples, and consistent serif-free glyphs. Native account installation, name display, style linking, PDF output and the test artefacts make up the sign-off. Native tests are pending.
