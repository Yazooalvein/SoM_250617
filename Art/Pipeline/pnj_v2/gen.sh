#!/usr/bin/env bash
# gen.sh <dossier_travail> <nom_court>   (dossier contient v_front.png 1024 ; serveur ComfyUI allume)
set -e
W="$1"; N="$2"; R="C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Pipeline/ComfyUI"; IN=C:/AI/ComfyUI/ComfyUI/input; PY=/c/AI/ComfyUI/python_embeded/python.exe
cp $W/v_front.png $IN/${N}_face.png
sortie() { echo "$1" | grep '^sortie' | head -1 | sed 's/^sortie [0-9]* //' | tr -d '\r' | tr '\\' '/'; }
for v in "right:left side view" "back:back view" "left:right side view"; do k=${v%%:*}   # LoRA : gauche et droite inverses de Pixal3D
  r=$($PY -u "$R/run_prompt.py" "$R/SoM_QwenAngles_api.json" --image ${N}_face.png --prefix ${N}_v_$k --seed 11 --set "9.prompt=<sks> ${v#*:} eye-level shot wide shot" 2>&1) || { echo "$r" | tail -5; exit 1; }
  cp "$(sortie "$r")" $W/v_$k.png; done
for k in front left back right; do $PY -I C:/AI/Blender/Nuit_3112/detoure.py $W/v_$k.png $W/m_$k.png; cp $W/v_$k.png $IN/px_$k.png; cp $W/v_$k.png $IN/pxc_$k.png; done
$PY -I -c "
from PIL import Image
l=[Image.open('$W/v_%s.png'%n).convert('RGB').resize((600,600)) for n in ('front','left','back','right')]
c=Image.new('RGB',(2400,600),'white')
for i,im in enumerate(l): c.paste(im,(i*600,0))
c.save('$W/vues4.png')"
curl -s -X POST -H "Content-Type: application/json" -d '{"unload_models":true,"free_memory":true}' http://127.0.0.1:8188/free >/dev/null; sleep 3
r=$($PY -u "$R/run_prompt.py" "$R/SoM_Pixal3D_couleur_api.json" --set "372.filename_prefix=3d/${N}_corps" 2>&1) || { echo "$r" | tail -8; exit 1; }
echo "$r" | grep duree; cp "$(sortie "$r")" $W/corps.glb
curl -s -X POST -H "Content-Type: application/json" -d '{"unload_models":true,"free_memory":true}' http://127.0.0.1:8188/free >/dev/null
echo GEN_OK
