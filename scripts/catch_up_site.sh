#!/usr/bin/env bash
# Start the Pages workflow when the site does not show what the `live` label asks for (W-0153,
# ADR-0033). Pages writes what it published to data/published.txt; a missing file counts as different.
set -euo pipefail

site="https://${GITHUB_REPOSITORY_OWNER}.github.io/${GITHUB_REPOSITORY#*/}"
wanted=$(gh api "repos/$GITHUB_REPOSITORY/pulls?state=open&per_page=100" |
  python3 -m src.live_ref "$GITHUB_REPOSITORY" "$(git rev-parse HEAD)" | sed -n 's/^what=//p')
shown=$(curl -fsS --retry 3 "$site/data/published.txt") || shown=""

echo "Wanted: $wanted. Shown: $shown."
if [ "$wanted" != "$shown" ]; then
  gh workflow run pages.yml --ref main --repo "$GITHUB_REPOSITORY"
fi
