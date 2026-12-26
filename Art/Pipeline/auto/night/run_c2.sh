#!/bin/bash
# Nuit cendre / sable : concepts + modeles 3D. Relancer saute les assets qui ont deja un maillage.
cd "$(dirname "$0")/.."
PY="C:/AI/ComfyUI/python_embeded/python.exe"
L=night/night_c2.log
echo "=== DEBUT $(date)" >> $L
for PASSE in 1 2; do
  for N in FauveObsidienne Artificier DroneBraise Dardecendre Calebrasille Faucharde PiafPillard Cuirasablon Braisillon Grondver GobelinCendre Arme_SabreArtificier Prop_BombeArtificier; do
    S=../../Source/$N/auto/state.json
    grep -q '"glb"' "$S" 2>/dev/null && continue
    STAGE=all
    # concepts deja faits : on passe directement aux vues et au maillage
    if grep -q '"file"' "$S" 2>/dev/null; then
      $PY auto_gen.py specs/c2_$N.json --stage views >> $L 2>&1; STAGE=mesh
    fi
    $PY auto_gen.py specs/c2_$N.json --stage $STAGE --concept-rounds 2 --cands 3 --mesh-tries 2 >> $L 2>&1
    echo "$N passe $PASSE fini $(date)" >> $L
    $PY night/planche_c2.py >> $L 2>&1
  done
done
echo "=== FIN $(date)" >> $L
