#!/usr/bin/env bash
# Prepara la carpeta de trabajo: fuente, emojis de Apple y efectos de sonido.
# Uso: setup.sh <carpeta_trabajo> [codigos de emoji...]   (ej: 1f969 1f525 1f4a6)
set -e
D=${1:?carpeta}; shift; S=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$D/fonts" "$D/emoji"
[ -f "$D/fonts/Poppins-Black.ttf" ] || curl -sfL -o "$D/fonts/Poppins-Black.ttf" https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-Black.ttf
for c in "$@"; do [ -f "$D/emoji/$c.png" ] || curl -sfL -o "$D/emoji/$c.png" "https://raw.githubusercontent.com/iamcal/emoji-data/master/img-apple-160/$c.png" || echo "falta emoji $c"; done
(cd "$D" && python3 -I "$S/sfx.py" sfx)
pip install -q faster-whisper 2>/dev/null || true
