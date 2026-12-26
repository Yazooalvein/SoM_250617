#!/bin/bash
# Attend la fin de la generation puis passe toute la chaine Blender (creatures + 2 objets). Journal : night/c2_chain.log
cd "$(dirname "$0")/.."
until grep -q "=== FIN" night/night_c2.log; do sleep 60; done
C:/AI/ComfyUI/python_embeded/python.exe rigs/c2_setup.py
for N in FauveObsidienne Artificier DroneBraise Dardecendre Calebrasille Faucharde PiafPillard Cuirasablon Braisillon Grondver GobelinCendre; do
  echo "##### $N $(date)"; rm -f ../../Source/$N/$N.glb; bash rigs/c2_chain.sh $N 2>&1 | cut -c1-500
done
echo "##### Sabre"; bash prop_chain.sh Arme_SabreArtificier 1.1 3000 2>&1 | cut -c1-400
echo "##### Bombe"; bash prop_chain.sh Prop_BombeArtificier 0.3 1500 2>&1 | cut -c1-400
echo "=== CHAINE FINIE $(date)"
