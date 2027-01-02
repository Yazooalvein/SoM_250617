# Traits nets du visage (02/01/2027, Hero_v0_24)

Le visage genere n'a que 0,38 texel/mm : yeux, sourcils, cicatrice et bouche sont flous. Correctif : effacer ces traits
de la texture (copie) et poser de fines pieces projetees sur le maillage, avec une palette de couleurs (second materiau).

1. `visage.py` (Blender sans fenetre) : efface, construit les traits, rendus avant / apres. Traits dessines en pixels
   d'un gros plan de face orthographique (0,2 mm / pixel). Toutes les couches partagent la meme surface lissee.
2. `tenue4.py` : joint les traits au mesh (os `head`), exporte le FBX en cm.
3. `import_ue.py` puis `fix_orm.py` (Python UE) : import, MI corps + MI traits (ORM mat).

Les noms "Tenue4" dans ces scripts = `Hero_v0_24` (renomme apres import). Chemins de travail `C:/AI/Blender/Hero_corps/` a adapter.
