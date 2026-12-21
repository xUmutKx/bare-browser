#!/usr/bin/env bash
# Bare.
#
# Print the two args.gn lines that turn a normal Bare build into a side-by-side
# test build with its own package name, so it installs next to the real Bare
# and gets its own empty profile.
#
# Usage:
#   tools/variant-args.sh arm64 [suffix]      # default suffix: test
#
# Append the output to out/<dir>/args.gn, then gn gen and build as usual.
set -euo pipefail
ABI="${1:-}"; [ -n "$ABI" ] || { echo "usage: $0 arm|arm64 [suffix]" >&2; exit 1; }
SUFFIX="${2:-test}"
[[ "$SUFFIX" =~ ^[a-z][a-z0-9]*$ ]] || { echo "suffix must be lowercase letters/digits" >&2; exit 1; }
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 "$ROOT/tools/version.py" gn "$ABI"
echo "chrome_public_manifest_package = \"org.barebrowser.$SUFFIX\""
