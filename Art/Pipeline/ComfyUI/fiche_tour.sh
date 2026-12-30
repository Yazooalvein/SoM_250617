#!/usr/bin/env bash
# Tour a 8 azimuts d'une reference (standard fiche personnage, etapes 3 et 4).
# Usage : bash fiche_tour.sh <reference.png> <prefixe_sortie> [distance: "wide shot" (corps) | "close-up" (buste)]
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; PY=/c/AI/ComfyUI/python_embeded/python.exe
REF="$1"; OUT="$2"; DIST="${3:-wide shot}"
cp "$REF" /c/AI/ComfyUI/ComfyUI/input/fiche_ref.png
n=0
for vue in "front view" "front-right quarter view" "right side view" "back-right quarter view" "back view" "back-left quarter view" "left side view" "front-left quarter view"; do
  az=$(printf "%03d" $((n*45))); n=$((n+1))
  res=$("$PY" -u "$ICI/run_prompt.py" "$ICI/SoM_QwenAngles_api.json" --start-server --image fiche_ref.png --prefix "fiche_tour_$az" --seed 11 --min-free-vram 9000 --set "9.prompt=<sks> $vue eye-level shot $DIST" 2>&1) || { echo "$res" | tail -n 5; exit 1; }
  src=$(echo "$res" | sed -n 's/^sortie 16 //p' | tr -d '\r' | tr '\\' '/')
  cp "$src" "${OUT}_${az}.png"; echo "$az $vue ok"
done
"$PY" - "$OUT" <<'PY'
import sys
from PIL import Image
l = [Image.open(f"{sys.argv[1]}_{a:03d}.png") for a in range(0, 360, 45)]
w, h = l[0].size
c = Image.new("RGB", (w * 4, h * 2), "black")
for i, im in enumerate(l):
    c.paste(im, ((i % 4) * w, (i // 4) * h))
c.resize((w * 2, h)).save(sys.argv[1] + "_planche.png")
PY
