#!/usr/bin/env bash
# Images d'une ou plusieurs pieces (4 vues) depuis la planche sans plumes : bash pieces.sh <piece>...
# Demarre ComfyUI, edite, arrete le serveur (au premier plan).
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; F="$ICI/fiche"
declare -A Q=(
 [pantalon]="only the baggy olive green harem trousers, without pockets or buttons, tied at the shins, with one single golden leaf ornament above each ankle cuff"
 [tunique]="only the sleeveless dark teal wrap tunic with its brown leather chest straps and golden diagonal sash"
 [jupe]="only the lower half of the outfit below the chest, exactly as drawn: the open coat skirt made of long olive green cloth panels with curled scalloped golden borders, the golden hip flaps, the narrow red embroidered loincloth in the middle, and the thick white braided rope belt with its hanging tassel"
 [bottes]="only the two boots with their blue shin guards, green wraps and golden knee bands"
 [brassards]="only the arm bracers, wrist wraps and fingerless gloves of both arms"
 [epauliere]="only the single large golden shoulder armor plate"
)
(cd /c/AI/ComfyUI && exec ./python_embeded/python.exe -s ComfyUI/main.py --windows-standalone-build --disable-auto-launch --listen 127.0.0.1 --port 8188 > /c/AI/comfyui_colosse.log 2>&1) &
trap 'powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='"'"'python.exe'"'"'\" | Where-Object CommandLine -like '"'"'*ComfyUI*main.py*--port 8188*'"'"' | ForEach-Object { Stop-Process -Id \$_.ProcessId -Confirm:\$false }"' EXIT
for i in $(seq 90); do curl -s -m 2 http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 2; done
for p in "$@"; do
  for v in front:05_face back:05_dos; do
    bash "$F/edit.sh" "$F/${v#*:}.png" "$ICI/pieces/${p}_${v%:*}.png" "Extract ${Q[$p]}. Erase the character's body, head, skin, hair and every other piece of clothing. Keep the kept item at exactly the same position, size, viewpoint and drawing style, as an empty garment floating on a plain white background."
  done
done
"/c/AI/ComfyUI/python_embeded/python.exe" -I -c "
import sys,glob
from PIL import Image
d,ps=sys.argv[1],sys.argv[2:]
c=Image.new('RGB',(800,400*len(ps)),'white')
for j,p in enumerate(ps):
    for i,v in enumerate(("front","back")): c.paste(Image.open(f'{d}/{p}_{v}.png').convert('RGB').resize((400,400)),(i*400,j*400))
c.save(f'{d}/planche_{ps[0]}.png')
" "$(cygpath -m "$ICI")/pieces" "$@"
