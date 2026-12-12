#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BINDIR="$ROOT/fonts/ttf"
REPORTS="${1:-$ROOT/validation}"
mkdir -p "$REPORTS"
status=0
for family in EvenTypeSans EvenTypeFocus EvenTypeSteady; do
  fontbakery check-googlefonts "$BINDIR/${family}-"*.ttf --skip-network --no-progress \
    --json "$REPORTS/${family}.offline.json" || status=1
done
for family in EvenTypeSans EvenTypeFocus EvenTypeSteady; do
  fontbakery check-googlefonts "$BINDIR/${family}-"*.ttf --no-progress \
    -c googlefonts/glyphsets/shape_languages --json "$REPORTS/${family}.language.json" || status=1
done
exit "$status"
