# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 26/12/2026 -- MAP-Acte1 : versions organiques + monde continu -- VERIF SCRIPT ; test en jeu a faire

#### Cartes
- Acte 1 complet en blocs habilles puis refait en versions organiques : C2a, C2b, C3, C4a, desert reduit (C4bR), port reduit (C5) sous Content/Maps/Test
- Monde unique `/Game/Maps/L_Monde_Acte1` + `Monde_Acte1/SL_*` (Outils/continent.py) : un seul terrain, cote decoupee, volcan soude aux Monts, ascenseur interieur puis alcove sur les cendres
- Retours Nico : C3 organique approuve ; bordures, volcan, sortie de montagne, tailles desert / port -> traites dans le monde continu (non revus en jeu)

#### Bugs resolus
- 22 points d'apparition de C3 dupliques dans C4a / C4b / C5 : le script extrayait aussi les appels de mobs ; fix : extraire la fonction seule, acteurs retires
- Tranchees en travers du continent : relief de fond avec une marche de 8 m ; fix : fond lisse, transition continue a l'ouest

#### Dettes restantes
- Souterrains (tunnel, village, Mines) a refaire en organique -> MAP-VillageGnome
- Biomes en bandes, textures repetitives, lumiere unique -> jalon design ; streaming par region + sauvegarde -> SYS
- Test en jeu : ascenseur de l'alcove, navigation ennemie, fluidite

#### Etat final
Monde de l'acte 1 assemble, passages a pied verifies par script ; session de test plus tard.

----

