# visage.sh <dossier> <nom> <consigne>
R="C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Pipeline/ComfyUI"; PY=/c/AI/ComfyUI/python_embeded/python.exe
cp $1/visage_crop.png /c/AI/ComfyUI/ComfyUI/input/$2_visage.png
r=$($PY -u "$R/run_prompt.py" "$R/SoM_QwenEdit2511_GGUF_api.json" --image $2_visage.png --prefix $2_visage_hd --seed 5 --set "9.prompt=$3" 2>&1); o=$(echo "$r" | grep '^sortie' | head -1 | sed 's/^sortie [0-9]* //' | tr -d '\r' | tr '\\' '/'); cp "$o" $1/visage_hd.png || echo "$r" | tail -5
