#!/usr/bin/env bash
set -euo pipefail

last_tag="$(git describe --tags --abbrev=0 2>/dev/null || true)"

if [[ -n "$last_tag" ]]; then
  git log --oneline "${last_tag}..HEAD"
else
  git log --oneline
fi
