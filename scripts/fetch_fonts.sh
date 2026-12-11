#!/usr/bin/env bash
# Downloads the site's fonts (Anton, Work Sans) from npm into site/assets/fonts.
# GitHub runs this automatically; run it yourself only to preview locally.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
(cd "$tmp" && npm pack --silent @fontsource/anton@5.3.1 @fontsource/work-sans@5.3.1 >/dev/null)
for f in "$tmp"/*.tgz; do tar xzf "$f" -C "$tmp" && mv "$tmp/package" "$tmp/$(basename "$f" .tgz)"; done
dest=site/assets/fonts
mkdir -p "$dest"
cp "$tmp"/fontsource-anton-*/files/anton-latin-400-normal.woff2 "$dest/"
for w in 400-normal 400-italic 500-normal 600-normal 700-normal; do
  cp "$tmp"/fontsource-work-sans-*/files/work-sans-latin-$w.woff2 "$dest/"
done
echo "Fonts ready in $dest"
