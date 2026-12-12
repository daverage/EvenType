# EvenType 1.2.0 publication checklist

**Prepared locally. Publication approval remains pending.** The owner accepted trademark clearance and research-data security. RC2 is frozen at `8e850b6d`. The 1.2.0 font payload changes only the project repository URL in name IDs 0 and 11, plus checksums and container encoding. The metadata target is `daverage/EvenType`; the remote is still `daverage/EasyType`.

| Before release | Status |
| --- | --- |
| Trademark clearance | Closed by owner decision |
| Research data security | Closed by owner decision. Public artefacts use an allowlist and the historical research record is preserved. |
| Typography freeze and rendering parity | RC2 frozen. Publication metadata is isolated and tested. |
| Native Windows and macOS sign-off | Pending. [Native protocol](native-validation.md) |
| Publication authority | Pending. Approval must cover the remote rename, repository update, GitHub release, npm publish and website deployment. Sending the Google draft requires explicit contact approval. |
| Google Fonts acceptance | Independent of public distribution. The WP7 case, shaping, routing and validator-link findings remain open. [Draft for issue 9995](google-fonts-update.md) |

## Exact sequence after approval

1. Verify the approved release manifests and run the native installation protocol. Record both results. Verify GitHub repository administration and npm publication rights and that version 1.2.0 is available. Resolve access issues before changing public coordinates.
2. Snapshot repository settings, default branch protection, Pages or deployment configuration, and existing hosting routes. Save the current remote settings. In GitHub repository settings, rename `daverage/EasyType` to `daverage/EvenType`. Keep the old slug unclaimed so automatic redirects continue to work. Verify the new URL, old URL redirect and default branch access.
3. Update the authorised publication checkout's origin to `https://github.com/daverage/EvenType.git`. Push the reviewed publication branch and integrate it through the repository's approved release process. Update any integrations that pin the old repository slug. Create `v1.2.0` at the approved publication commit.
4. Create the GitHub release with the final release notes. Attach the desktop ZIP, web ZIP, checksum manifest and WP7 validation ZIP. Verify the download URLs and checksums from a clean unauthenticated client.
5. Publish the already verified `eventype-fonts-1.2.0.tgz` to npm after checking the registry account and intended tag. Install the exact version in a clean temporary project and verify the package identity, stylesheet, licence and both font formats.
6. Deploy the static website to the proposed `/eventype/` prefix. Verify it before enabling the three legacy landing redirects. Keep old EasyType CSS, fonts and download URLs in place. [Website cutover](website.md)
7. With explicit approval to contact Google, verify the public attachments and post the reviewed update in [issue 9995](https://github.com/google/fonts/issues/9995). Ask for guidance on the remaining mandatory corrections. Keep submission readiness separate from the public release outcome.

Stop at a failed check before proceeding to the next public action. Restore the previous website routing if the cutover fails. Correct immutable npm artefacts through a subsequent version if needed. Leave historical research revisions and archives intact.
