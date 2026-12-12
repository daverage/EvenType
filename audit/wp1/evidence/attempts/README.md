# Earlier validation runs

- The unpinned installation initially resolved to FontBakery 0.12.10. Its committed Sans run finished with exit 1. The Focus and Steady attempts timed out with exit 124. These files are named `committed-{family}`.
- The first FontBakery 1.1.0 runs for committed fonts, rebuilt fonts and archived package inputs used a 240-second timeout per family and exited 124. The partial package logs remain next to the targeted package reports. A trace of the longer run identified the TTX subprocess and several expensive outline checks.
- The attempt that isolated the profile from its TTX round trip was superseded by the longer full-profile jobs. The single-style language diagnostic was superseded by the same check on all 12 rebuilds and four upstream inputs.

- The duplicate Steady run stopped after the equivalent parallel run completed.
