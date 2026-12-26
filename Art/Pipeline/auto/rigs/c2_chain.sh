#!/bin/bash
# usage: c2_chain.sh Nom : maillage TRELLIS -> nettoyage, UV, bake, materiau, rig, clips, QA, export FBX
cd "$(dirname "$0")/.."
N=$1
read H T <<< "$(C:/AI/ComfyUI/python_embeded/python.exe -c "import json;s=json.load(open('specs/c2_$N.json'));print(s['height_m'],s['tris'])")"
bash mob_prep.sh $N $H $T 60
bash bake.sh $N
bash rest.sh $N
bash export.sh $N
