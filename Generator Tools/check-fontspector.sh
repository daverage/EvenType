#!/usr/bin/env bash
set -euo pipefail

staged=${1:?Usage: check-fontspector.sh STAGED_PACKAGE REPORT_DIRECTORY}
reports=${2:?Provide a report directory}
validator=${FONTSPECTOR_BIN:-fontspector}
version=$("$validator" --version)
[[ $version == "fontspector 1.9.3"* ]] || { printf '%s\n' "$version" >&2; exit 2; }
mkdir -p "$reports"
status=0
for family in eventypesans eventypefocus eventypesteady; do
  "$validator" -J 2 -p googlefonts --timeout 12 --json "$reports/$family.json" \
    "$staged/ofl/$family/"* || status=1
done
exit "$status"
