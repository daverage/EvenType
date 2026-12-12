# Website deployment and legacy routes

The proposed canonical site is `https://www.marczewski.me.uk/eventype/`. Deploy the prepared static archive only after approval. The payload is an allowlist containing the landing page, specimen, glyph viewer, fonts, styles, logo, licence, migration and research pages, and desktop and web download archives. Serve WOFF2 as `font/woff2`, TTF as `font/ttf`, and HTML as UTF-8. The package uses relative URLs and can be staged beneath a private prefix.

| Existing route | Cutover behaviour |
| --- | --- |
| `/easytype/` and `/easytype/index.html` | Redirect to `/eventype/` with a temporary redirect during smoke tests. Make it permanent after verification. |
| `/easytype/demo.html` | Redirect to `/eventype/demo.html`. |
| Existing EasyType CSS, font files, and ZIP URLs | Keep serving the original bytes and existing relative paths. Legacy CSS keeps its old family names and URLs. |
| Historic study and participant endpoints | Retain the owner-approved access restrictions. Exclude these endpoints from the new payload and from redirect rules. |
| Historical archive links | Preserve access to approved historical fonts and aggregate documentation under their original names. |

Before cutover, snapshot the host configuration and static payload. Privately verify the new landing page, migration page, research aggregate, all twelve specimen faces, the glyph viewer, both download archives, and one existing EasyType CSS/font pair. Verify that redirects affect only the three exact old page paths and that directory indexing is disabled. Upload the new prefix before switching old pages. On failure, restore the old page routing and leave immutable font downloads available.
