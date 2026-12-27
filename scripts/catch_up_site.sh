#!/usr/bin/env bash
# Start the Pages workflow when the site shows a different branch than the `live` label asks for
# (W-0153, ADR-0033). Pages writes what it published to data/published.txt.
set -euo pipefail

site="https://${GITHUB_REPOSITORY_OWNER}.github.io/${GITHUB_REPOSITORY#*/}"
wanted=$(gh api "repos/$GITHUB_REPOSITORY/pulls?state=open&per_page=100" |
  python3 -m src.live_ref "$GITHUB_REPOSITORY" "$(git rev-parse HEAD)" | sed -n 's/^what=//p')
shown=$(curl -fsS --retry 3 "$site/data/published.txt")

echo "Wanted: $wanted. Shown: $shown."
if [ "$wanted" != "$shown" ]; then
  gh workflow run pages.yml --ref main --repo "$GITHUB_REPOSITORY"
fi
