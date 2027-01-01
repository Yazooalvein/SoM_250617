#!/usr/bin/env bash
# Greffe du Colosse (depuis la racine du projet) : bash Art/Source/Colosse/greffe.sh <dossier_sortie>
P="$(cygpath -m "$PWD")"; F="$P/Art/Source/Colosse/fiche"; mkdir -p "$1"
MENTON=0.126 TETE_H=0.19 TETE_DESSUS=0.0148 COUPE_TETE=0.160 COUPE_CORPS=0.126 FICHE_BRUT=1 FICHE_SANS_RETOUCHE=1 FICHE_COL=1 "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P "$P/Art/Pipeline/Blender/fiche_greffe.py" -- "$F/14_corps.glb" "$F/14_tete.glb" "$1" 2>&1 | grep -E "TRIS|COL|Traceback|Error|line "
