#!/usr/bin/env bash
# Pixal3D depuis v_{front,left,back,right}.png (planche de Nico), au premier plan
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; C="$ICI/../../../Pipeline/ComfyUI"; PY=/c/AI/ComfyUI/python_embeded/python.exe; IN=/c/AI/ComfyUI/ComfyUI/input
for k in front left back right; do cp "$ICI/v_$k.png" "$IN/px_$k.png"; cp "$ICI/v_$k.png" "$IN/pxc_$k.png"; done
"$PY" -u "$C/run_prompt.py" "$C/SoM_Pixal3D_couleur_api.json" --start-server --set "372.filename_prefix=3d/loup_corps" > "$ICI/gen.log" 2>&1 || { tail -n 8 "$ICI/gen.log"; exit 1; }
grep -E "duree_s|^sortie 372" "$ICI/gen.log"
cp "$(sed -n 's/^sortie 372 //p' "$ICI/gen.log" | tr -d '\r' | tr '\\' '/')" "$ICI/corps.glb"
