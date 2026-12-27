#!/bin/sh
# Netlify runs this on every publish. It replaces the web address written in
# the pages (the "domain" in build/site.json) with the site's live address.
set -eu
cd "$(dirname "$0")/.."
from=$(sed -n 's/.*"domain": *"\([^"]*\)".*/\1/p' build/site.json)
to=${URL:-}
if [ -z "$to" ] || [ -z "$from" ]; then
  echo "No address to change, leaving pages as they are."
  exit 0
fi
find site -type f \( -name '*.html' -o -name '*.xml' -o -name 'robots.txt' \) \
  -exec sed -i "s#$from#$to#g" {} +
echo "Site address set to $to"
