# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 25/12/2026 -- MAP-VillageGnome : greybox tunnel / village / Mines + niveau 25 -- VALIDE PIE (lieux et ascenseurs)

#### Greybox L_C2_Region (Outils/greybox_village.py) -- VALIDE PIE
- Arene du Gardien ouverte -> tunnel -> village troglodyte (F5, maisons, forge / arc) -> sortie ouest scellee (Boss_Jewel)
- Mines en 3 etages (-12 / -24 / -36 m) ; salle d'entree = descente + porte R1 (depuis l'etage B) + grand monte-charge (24 m)
- Ascenseur qui descend -> salle du Jewel (-58 m, Jewel Eater x3 sans BP, Fountain_C2_Jewel corrompue) ; pas de fontaine dans les Mines
- Montagne SM_Montagne_C2 regeneree au-dessus des interieurs ; navigation verifiee de l'arene a la salle du Jewel
- Retours Nico traites : rien a ciel ouvert ; raccourcis de meme niveau sans interet ; monte-charge dans la salle d'entree
- Retouche a la main sur la carte apres la derniere reconstruction de navigation : murs au bord du grand monte-charge

#### BP_Shortcut_Lift -- VALIDE PIE
- Bug resolu : heros a travers la plateforme -- cause : acteur sans tick, MoveComponentTo applique apres le mouvement du heros ; fix : Event Tick (2 cm d'ecart max sur les 4 ascenseurs)
- Bug resolu : grand monte-charge bloque -- cause : sol et plafond de la salle d'entree dans le puits ; fix : monte-charge hors de l'emprise
- Invites Monter / Descendre selon le sens reel du trajet

#### Niveau 25 (acte 1) -- NON TESTE
- BP_ProgressionComponent : plafond 25 ; DT_HeroLevel : lignes 11-25 (~54 000 Essence au total)

#### Design
- Plan des cartes de l'acte 1 (Docs/Architecture/Continent_Sud_Plan.md) ; decisions : magie acte 1 reservee a la Pretresse, garcon loup forgeron de fortune, PNJ accompagnateurs mis de cote

#### Dettes restantes
- Alerte VSM non-Nanite ; passage de niveau 11+ a verifier ; materiaux / habillage ; Gardien et Jewel sans BP

#### Etat final
Tout C2 existe en blocs sur L_C2_Region, parcours et ascenseurs valides par Nico.

### Greybox (Outils/greybox_village.py)
- L_C2_Region : fond de l'arene du Gardien ouvert, tunnel, village (F5, maisons, emplacements forge / arc / Gnome), Mines (boucle, F4, coffre provisoire, monte-charge, porte a sens unique, taupes / blobs / loups)
- Montagne SM_Montagne_C2 regeneree (cuvette du village) ; fusion_c2.py non relancee, retouches a la main conservees
- Chemins de navigation verifies de l'arene jusqu'a F4 et aux stations du monte-charge
- Bugs resolus : montagne supprimee en memoire par le filtre d'ouverture (carte non enregistree) -> filtre restreint ; navigation verrouillee apres chargement -> voir Regles_BP ; centre de l'arene hors zone de navigation -> boite elargie
- L_C2_Region (version precedente) validee en jeu par Nico comme suffisante

#### Reprise : tout en souterrain + niveau 25
- Village troglodyte, ascenseur et salle du Jewel (Jewel Eater x3, sans BP), sortie ouest scellee ; montagne recouvrant tout l'interieur ; navigation verifiee jusqu'a la salle du Jewel
- BP_ProgressionComponent : plafond 25 ; DT_HeroLevel : lignes 11-25 ; compile OK, PIE non teste
- Plan des cartes de l'acte 1 : Docs/Architecture/Continent_Sud_Plan.md

#### Mines refaites (retour Nico : raccourcis sans interet, tout au meme niveau)
- 3 etages + salle du Jewel dessous ; porte a mi-parcours et grand monte-charge de 36 m vers le village ; fontaine des Mines retiree
- Navigation verifiee de bout en bout, PIE non teste ; invites du grand monte-charge inversees (acteur en bas)

- Retour Nico : grand monte-charge deplace dans la salle d'entree (plus de 2e entree au village) ; fontaine Fountain_C2_Jewel (RequiredBossID Boss_Jewel) ; navigation verifiee, PIE non teste

- Bug resolu : heros a travers les ascenseurs -- cause 1 : acteur BP_Shortcut_Lift sans tick (fix : Event Tick) ; cause 2 : sol/plafond de la salle d'entree en travers du puits du grand monte-charge (fix : monte-charge hors de la salle) ; invites Monter/Descendre selon le sens reel ; PIE scripte 4 ascenseurs, a valider par Nico

#### Dettes restantes
- Carte de test L_C2c_Greybox sans navigation ; materiaux / habillage

#### Etat final
Tout C2 existe en blocs sur L_C2_Region ; a parcourir en jeu.
