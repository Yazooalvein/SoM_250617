#!/usr/bin/env bash
# Pixal3D 4 vues, au premier plan, serveur arrete ensuite : bash pixal.sh <prefixe_argile> <prefixe_couleur> <nom>
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; C="$ICI/../../../Pipeline/ComfyUI"; PY=/c/AI/ComfyUI/python_embeded/python.exe; IN=/c/AI/ComfyUI/ComfyUI/input
for p in front:000 left:090 back:180 right:270; do
  cp "${1}_${p#*:}.png" "$IN/px_${p%:*}.png"; cp "${2}_couleur_${p#*:}.png" "$IN/pxc_${p%:*}.png"
done
"$PY" -u "$C/run_prompt.py" "$C/SoM_Pixal3D_couleur_api.json" --start-server --set "372.filename_prefix=3d/$3" | grep -E "duree_s|sortie|REJET|REFUS|error|arrete"
