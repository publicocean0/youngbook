#!/bin/sh
# Copia i font liberi equivalenti dal progetto FreeGEOS e prepara quello dei simboli.
# Richiede: git, python3 con reportlab e fonttools, e i font URW base35 (Debian/Ubuntu: fonts-urw-base35).
set -e
cd "$(dirname "$0")"
mkdir -p fonts
[ -d pcgeos ] || GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/bluewaysw/pcgeos pcgeos
for f in c059 nrom nsans nmono; do cp pcgeos/FontData/Ttf/$f*.ttf fonts/; done
cp pcgeos/FontData/Ttf/cooper.ttf pcgeos/FontData/Ttf/franklin.ttf pcgeos/FontData/Ttf/z003.ttf fonts/
python3 simboli.py
