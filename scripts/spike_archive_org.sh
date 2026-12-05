#!/usr/bin/env bash
# W-0004 spike: fetch raw archive.org responses for one show, politely.
# Writes responses to $OUT (default build/spike_archive_org). No parsing here.
set -uo pipefail

OUT="${OUT:-build/spike_archive_org}"
DATE="${DATE:-1977-05-08}"
DELAY="${DELAY:-1.5}"
UA="Dead-Catalogue-spike/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"
mkdir -p "$OUT/metadata"

get() { # url outfile
  curl -sS -A "$UA" -o "$2" -w "%{http_code} $1\n" "$1" | tee -a "$OUT/requests.log" || echo "FAILED $1" | tee -a "$OUT/requests.log"
  sleep "$DELAY"
}

get "https://archive.org/robots.txt" "$OUT/robots.txt"

QUERY="collection%3AGratefulDead+AND+date%3A${DATE}"
get "https://archive.org/advancedsearch.php?q=${QUERY}&fl%5B%5D=identifier&fl%5B%5D=title&fl%5B%5D=source&fl%5B%5D=date&fl%5B%5D=avg_rating&fl%5B%5D=downloads&rows=100&sort%5B%5D=identifier+asc&output=json" "$OUT/search.json"

python3 - "$OUT/search.json" > "$OUT/identifiers.txt" <<'PY'
import json, sys
for d in json.load(open(sys.argv[1]))["response"]["docs"]:
    print(d["identifier"])
PY

while read -r id; do
  [ -n "$id" ] && get "https://archive.org/metadata/${id}" "$OUT/metadata/${id}.json"
done < "$OUT/identifiers.txt"

echo "identifiers: $(wc -l < "$OUT/identifiers.txt")"
