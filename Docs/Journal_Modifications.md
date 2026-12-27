# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 27/12/2026 -- Niveaux 25 et equilibrage de l'Essence acte 1 -- PIE AUTO OK ; a tester par Nico

#### Montee de niveau
- Bug resolu : plus de texte des gains a partir du niveau 10 -> cause : GetNextLevelGains limite a `HeroLevel < 10` -> fix : `< 25`
- PIE auto : niveaux 1 a 25 (53 686 Essence), refus au 25, 48 points repartis, stats identiques apres SaveData / LoadData ; sauvegarde restauree

#### Essence et niveaux ennemis -- NON TESTE en jeu
- Constat : un passage complet sans forge ne menait qu'au niveau 17, face a un Artificier 23
- Essence x1.7 a partir du niveau 9 (Gardien et apres) ; GrandLapyn et Mante inchanges (Outils/tables_mobs.py, 20 tables)
- C3 : 14-17 -> 12-14 ; C4b : 20-22 -> 17-19 ; drones de l'Artificier 22 -> 19 ; Fauve 19 -> 17 ; Artificier 23 -> 20 (scripts de placement et de boss a jour)
- Calcul (tout tuer une fois) : niveau 20 devant l'Artificier, 22 apres ; un 2e passage de C4b = 22 devant, 24 apres

#### Etat final
Commite et pousse a la demande de Nico ; rythme et difficulte a juger en jeu.

### 27/12/2026 -- MAP-Acte1 : salle de la Mante et sortie vers C2b en organique -- VALIDE (Nico, "ca me semble bien pour maintenant")

#### Carte
- Outils/organique_mante.py : nouveau sous-niveau SL_C2a_Mante (caverne de quartz 45 x 45 m, boyau de ~150 m de z -30 a +6) ; blocs de l'ancienne arene retires de SL_C2a, gameplay inchange
- Outils/sortie_mante.py (retour Nico : "c'est un tas") : massif en terrasses (22 m) remplace par une butte arrondie, bouche entre deux avancees rocheuses (SM_Cont_5_3 et 6_3), vide du terrain comble
- Outils/habillage_sortie_mante.py : blocs encastres autour de l'arche, arbres / buissons sur la butte, murs invisibles au pied
- Outils/reposer_props.py : decors en l'air reposes sur toute la carte (~170) et ~40 retires (plus de sol)
- Verifie : porte -> fontaine F1_C2b navigable (153 m), sol partout, aucun jour a la bouche ; non verifie : PIE, combat, aspect en jeu
- Sauvegarde avant : D:/Sauvegardes_SoM/Monde_Acte1_avant_mante_2026-12-27

#### Dettes restantes
- Falaises et terrasses autour de la bouche : textures etirees, plateaux anguleux (avec les pentes de la sortie de montagne)

### 27/12/2026 -- MAP-Acte1 : souterrains organiques dans le monde -- VERIF SCRIPT ; test en jeu a faire

#### Souterrains (tunnel, village gnome, Mines, Jewel) -- PIE AUTO PARTIEL
- Plan redessine (Architecture/Souterrains_v2_Plan.svg), grotte generee par Geometry Script (plugin active) ; Outils/organique_souterrain.py + _decor.py (CIBLE 'test' ou 'monde')
- Remplace le greybox de SL_C2_Souterrain ; raccords arene du Gardien et ascenseur des cendres ; relief releve (Outils/releve_souterrain.py)
- Porte de sortie ouest non scellee (Jewel sans BP)

#### Sortie de la montagne -- accepte par Nico "pour le moment"
- Montagne refermee, seule la bouche de l'alcove reste (Outils/sortie_montagne.py : ne pas relancer sur une dalle deja taillee)
- Bug resolu : editeur plante (NumUVs > 0) -> GeometryScript : poser un canal UV avant copy_mesh_to_static_mesh

#### C4a reduit au belvedere -- VERIF SCRIPT ; "ca me semble bien" (Nico)
- C4a = halte (fontaine F_C4a, visible) + belvedere (Boss_Fauve) ; 12 ennemis et raccourci C4a_R1 retires ; sous-niveau SL_C4a_Belvedere
- C4b, C5 et vallees decales de 314 m au sud ; dalles de relief n >= 1024 refaites ; Outils/reduction_c4a.py (usage unique), continent.py mis a jour
- Bug resolu : dalles devenues jouables sans collision (ancien reglage de dalle lointaine garde)
- Gotcha : save_map n'ecrase pas une carte existante ; apres git checkout d'une carte, l'editeur peut garder l'ancienne en memoire

#### Dettes restantes
- Voir Dettes.md, section Acte 1

#### Etat final
Parcours C3 -> belvedere -> C4b -> C5 navigable (script) ; commite. Suite : salle de la Mante + chemin vers C2b en organique.
