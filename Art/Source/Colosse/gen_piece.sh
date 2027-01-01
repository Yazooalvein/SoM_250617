#!/usr/bin/env bash
# Profils (LoRA angles) puis Pixal3D pour des pieces : bash gen_piece.sh <piece>...   (au premier plan)
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; C="$ICI/../../Pipeline/ComfyUI"; PY=/c/AI/ComfyUI/python_embeded/python.exe; IN=/c/AI/ComfyUI/ComfyUI/input; P="$ICI/pieces"
stop() { powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object CommandLine -like '*ComfyUI*main.py*--port 8188*' | ForEach-Object { Stop-Process -Id \$_.ProcessId -Confirm:\$false }"; }
trap stop EXIT
for p in "$@"; do
  (cd /c/AI/ComfyUI && exec ./python_embeded/python.exe -s ComfyUI/main.py --windows-standalone-build --disable-auto-launch --listen 127.0.0.1 --port 8188 > /c/AI/comfyui_colosse.log 2>&1) &
  for i in $(seq 90); do curl -s -m 2 http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 2; done
  cp "$P/${p}_front.png" "$IN/piece_ref.png"
  # sorties "right side view" / "left side view" du LoRA = entrees left / right de Pixal3D
  for v in "left:right side view" "right:left side view"; do
    [ -f "$P/${p}_${v%:*}.png" ] && [ "$P/${p}_${v%:*}.png" -nt "$P/${p}_front.png" ] && continue
    res=$("$PY" -u "$C/run_prompt.py" "$C/SoM_QwenAngles_api.json" --image piece_ref.png --prefix "piece_${p}_${v%:*}" --seed 11 --set "9.prompt=<sks> ${v#*:} eye-level shot wide shot" 2>&1) || { echo "$res" | tail -n 5; exit 1; }
    cp "$(echo "$res" | sed -n 's/^sortie 16 //p' | tr -d '\r' | tr '\\' '/')" "$P/${p}_${v%:*}.png"
  done
  for v in front left back right; do cp "$P/${p}_$v.png" "$IN/px_$v.png"; done
  out=$("$PY" -u "$C/run_prompt.py" "$C/SoM_Pixal3D_multivue_api.json" --set "372.filename_prefix=3d/colosse_$p" 2>&1) || { echo "$out" | tail -n 5; exit 1; }
  glb=$(echo "$out" | sed -n 's/^sortie 372 //p' | tr -d '\r' | tr '\\' '/'); cp "$glb" "$P/$p.glb"; echo "$p ok"
  stop; sleep 4
done
