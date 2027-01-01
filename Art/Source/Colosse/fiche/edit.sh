#!/usr/bin/env bash
# Edition Qwen d'une image : bash edit.sh <entree.png> <sortie.png> "<consigne>" [seed]
# (ComfyUI doit tourner sur 127.0.0.1:8188)
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; C="$ICI/../../../Pipeline/ComfyUI"; PY=/c/AI/ComfyUI/python_embeded/python.exe
nom="colosse_$(basename "$2" .png)"
cp "$1" "/c/AI/ComfyUI/ComfyUI/input/$nom.png"
res=$("$PY" -u "$C/run_prompt.py" "$C/SoM_QwenEdit2511_GGUF_api.json" --image "$nom.png" --prefix "$nom" --seed "${4:-11}" --set "9.prompt=$3" 2>&1) || { echo "$res" | tail -n 8; exit 1; }
src=$(echo "$res" | sed -n 's/^sortie 16 //p' | tr -d '\r' | tr '\\' '/')
cp "$src" "$2"; echo "$2 ok"
