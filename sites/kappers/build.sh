#!/bin/sh
# Vercel-build voor kappers.flowsmid.nl: haalt de vastgepinde bestanden van de kapperspagina op.
set -e
C=${COMMIT:-094edb9f313f1b1830fa9a08705850b8ac1a8b6d}
B=https://cdn.jsdelivr.net/gh/vanassendelfta-hub/flowsmid-media@$C/sites/kappers
mkdir -p out/assets out/img
curl -fsSL $B/index.html -o out/index.html
for f in favicon.svg flowsmid-logo-horizontaal-kleur-donkere-achtergrond.svg flowsmid-logo-horizontaal-kleur.svg flowsmid-woordmerk-kleur-donkere-achtergrond.svg; do
  curl -fsSL "$B/assets/$f" -o out/assets/$f
done
for f in dinero oceanbarber cutbydjo barberholics chakri dailyserved ghaznny ghimbarber kapperdemo; do
  curl -fsSL "$B/img/$f.jpg" -o out/img/$f.jpg
done
ls -la out out/assets out/img
