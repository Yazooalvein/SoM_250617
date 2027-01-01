#!/usr/bin/env bash
# Couleur des 4 vues puis Pixal3D : bash gen3d.sh <prefixe_argile> <nom> "<consigne couleur>"
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; C="$ICI/../../../Pipeline/ComfyUI"; PY=/c/AI/ComfyUI/python_embeded/python.exe; IN=/c/AI/ComfyUI/ComfyUI/input
for p in front:000 left:090 back:180 right:270; do
  v=${p%:*}; az=${p#*:}
  bash "$ICI/edit.sh" "${1}_${az}.png" "${2}_couleur_${az}.png" "$3 Keep exactly the same shape, pose, viewpoint and framing. Plain white background."
  cp "${1}_${az}.png" "$IN/px_$v.png"; cp "${2}_couleur_${az}.png" "$IN/pxc_$v.png"
done
"$PY" -u "$C/run_prompt.py" "$C/SoM_Pixal3D_couleur_api.json" --set "372.filename_prefix=3d/colosse_$(basename "$2")" | grep -E "duree_s|sortie|REJET|error" 
