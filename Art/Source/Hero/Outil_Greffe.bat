@echo off
rem Outil Greffe Heros : placer la tete dans le col, puis "Valider le placement" (onglet Greffe, panneau de droite de la vue 3D).
rem Le reglage est ecrit dans greffe_hero.json (a cote de ce fichier) ; Claude relance ensuite la chaine jusqu'a UE.
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" "C:\AI\Blender\Hero\SK_Hero_T06_outil_greffe.blend" --python "%~dp0t06_00_outil_greffe.py" -- "%~dp0greffe_hero.json"
