# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 26/12/2026 (nuit) -- ENEMY-Acte1 : mobs, tables, boss -- PIE AUTO OK ; a tester par Nico

#### Placement -- PIE AUTO OK
- C3 / C4a / C4b : bouche-trous remplaces par les mobs cendre / sable (niveaux 14-17, 18-19, 20-22) ; Outils/placement_acte1.py
- 110 points d'apparition controles : tous ont leur ennemi au sol

#### Tables et butin -- PIE AUTO OK
- Bug resolu : InitStats donnait les stats du niveau 1 a tout ennemi au-dessus de sa table (test d'existence de ligne fait une seule fois) -> noms de lignes lus puis testes a chaque tour
- 22 tables DT_Prog_* niveaux 1-25, une par ennemi (Outils/tables_mobs.py) ; lignes deja jouees conservees
- DropID propre a chaque nouveau mob (consommables + fragment, pas de materiau de forge)

#### Boss -- PIE AUTO OK
- BP_Boss_Fauve (niv. 19, C4a, verrouille la fontaine F_C4a), BP_Boss_Artificier (niv. 23, C4b), BP_Boss_Gardien (niv. 9, C2b) : copies de la Mante, declencheur d'arene
- BP_GroundAOE : zone au sol annoncee (bombe facultative), reutilisable
- Fontaine qui reapparait a la mort du Fauve verifiee ; sauvegarde restauree apres les tests

#### Forge -- DONNEES POSEES, non jouees
- Deblocages par boss (Nico) : Gardien = niveau 2 epee / hache ; Jewel = niveau 2 epee 2M / javelot ; Fauve = niveau 2 fouet / arc ; Artificier = niveau 3 epee / hache
- 6 materiaux C3 / C4 ajoutes (drop 20 %), recettes a designer ; Outils/forge_acte1.py

#### Dettes restantes
- Voir Dettes.md, section ENEMY-Acte1

#### Etat final
Tout commite et pousse a la demande de Nico ; test en jeu a faire.

### 26/12/2026 (soir) -- ART bestiaire cendre / sable -- PIE AUTO OK ; placeholders acceptes (Nico)

#### Creatures
- 11 ennemis (BP_Enemy_*) : Braisillon, Calebrasille, Cuirasablon, Dardecendre, Faucharde, FauveObsidienne (boss), GobelinCendre, Grondver, PiafPillard, Artificier (boss), DroneBraise ; sabre et bombe
- Style Seiken vif et chibi ; Artificier en adulte humain ; assets dans Content/Art/Mobs ; carte de test Content/Maps/Test/L_Test_CendreSable
- Bug resolu : Faucharde en miettes (fourrure + pattes fines detruites par la decimation) -> corps lisse, 4 pattes epaisses, rig spider4
- Bug resolu : Piaf a trois becs (TRELLIS) -> casque releve, bec court, sans sac
- Bug resolu : objets avec visage / membres (style creature applique au sabre, a la bombe, au drone) -> consigne objet dediee

#### Dettes restantes
- Placeholders, non verifies en jeu : degats, reaction aux coups, mort, butin (voir Dettes.md)

#### Etat final
Les 11 apparaissent, approchent et attaquent au test automatique.

