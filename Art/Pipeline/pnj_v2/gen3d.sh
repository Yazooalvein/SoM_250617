#!/usr/bin/env bash
# gen3d.sh <dossier> <nom_court> : Pixal3D depuis v_{front,left,back,right}.png
W="$1"; N="$2"; R="C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Pipeline/ComfyUI"; IN=C:/AI/ComfyUI/ComfyUI/input; PY=/c/AI/ComfyUI/python_embeded/python.exe
for k in front left back right; do cp $W/v_$k.png $IN/px_$k.png; cp $W/v_$k.png $IN/pxc_$k.png; done
curl -s -X POST -H "Content-Type: application/json" -d '{"unload_models":true,"free_memory":true}' http://127.0.0.1:8188/free >/dev/null; sleep 3
r=$($PY -u "$R/run_prompt.py" "$R/SoM_Pixal3D_couleur_api.json" --set "372.filename_prefix=3d/${N}_corps" 2>&1) || { echo "$r" | tail -8; exit 1; }
echo "$r" | grep duree; o=$(echo "$r" | grep '^sortie' | head -1 | sed 's/^sortie [0-9]* //' | tr -d '\r' | tr '\\' '/'); cp "$o" $W/corps.glb; echo GEN_OK
