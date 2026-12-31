#!/usr/bin/env bash
# avec_comfy.sh <commande...> : demarre ComfyUI, lance la commande, arrete le serveur (au premier plan, rien ne reste en memoire)
cd /c/AI/ComfyUI || exit 1
./python_embeded/python.exe -s ComfyUI/main.py --windows-standalone-build --disable-auto-launch --listen 127.0.0.1 --port 8188 > /c/AI/Blender/Nuit_3112/comfy.log 2>&1 &
P=$!
trap 'kill $P 2>/dev/null; wait $P 2>/dev/null' EXIT
for i in $(seq 90); do curl -s -m 2 http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 2; done
cd /c/AI/Blender/Nuit_3112 && "$@"
