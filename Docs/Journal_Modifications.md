# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 21/12/2026 -- ART-Nuit : props C2, armes, 3 mobs + boss, sols (generation locale, import UE, 2 cartes de test) -- A VALIDER EN JEU PAR NICO

#### Generation de nuit (ComfyUI Qwen-Image-Edit + TRELLIS.2 + juge Ollama) -- OK
- 41 specs (`Art/Pipeline/auto/night/make_specs.py`, runner reprenable `run_night.sh`) : 32 props C2, 6 armes (epee bronze 1M, epee 2M, fouet, arc, javelot abime, hache 2M), mobs Chobin Hood et Lullabud, boss Jewel Eater. 40/41 jugees OK (Dalle gravee "a regarder"). Refs mobs = les 3 captures du 21/12.
- Garde-fous : `auto_gen.py` juge les objets (`kind` != creature : plus de comptage de pattes) ; le script a ete tue une fois par manque de memoire Windows -> relance (reprise par done.flag).

#### Chaine statique props / armes -- OK
- `prop_chain.sh Nom H tris [res] [minv]` : glb -> nettoyage high/low -> UV -> bake 1024 -> materiau -> `SM_<Nom>.fbx` + T_BC/N/ORM ; `batch_static.py` : 37/37 OK ; import UE `ue/import_static.py` (props -> /Game/Art/Props, armes -> /Game/Art/Weapons, MI sous M_Master_PBR).
- Fleche projectile separee : `SM_Arme_Fleche` (22 polys, 0,56 m, `Source/Arme_Fleche/`).

#### Mobs : nettoyage + rig + animations + import UE -- OK (BP / ABP non faits)
- Chobin Hood (1 m, 9000 tris, 7 clips dont Attack_Shoot, evenement `fleche_tir` f25) ; Lullabud (0,9 m, 4 clips, `morsure_impact` f25, `impact_sol`) ; Jewel Eater (1,6 m, 14000 tris, 6 clips, `griffe_impact` f27 ; Walk/Run non juges visuellement).
- Nouveau canal `gonfle` (echelle uniforme d'os) dans `Art/Pipeline/Blender/anim_build.py` : la tete du Lullabud grossit a l'attaque.
- Chobin Hood : la fleche etait cuite dans le mesh -> `t02b_retirer_fleche.py` (ajustement RANSAC de la hampe, suppression dans high ET low) puis projectile separe.
- Assets : `/Game/Art/Mobs/{ChobinHood,Lullabud,JewelEater}/`.

#### Cartes de test -- A VALIDER EN JEU
- `L_Test_Bestiaire` : zones 7 (Chobin Hood), 8 (Lullabud), 9 (Jewel Eater) ajoutees sans rien detruire (`ue/mk_level_add.py`).
- `L_Test_Props_C2` (/Game/Maps/Test/) : 32 props en 4 rangees avec etiquettes, collision complexe, PlayerStart (-700,-300,100) (`ue/mk_level_props.py`) ; sol herbe, chemin de terre, place pavee, zone d'herbe fleurie.

#### Sols C2 -- OK (rendu vu en editeur)
- 4 textures seamless (Qwen vue de dessus + raccord des bords par fondu 2 passes, `night/ground_gen.py`) : Herbe, HerbeFleurie, TerreChemin, Pierre ; `/Game/Art/Ground/` : `M_Ground_Tile` (UV alignees sur le monde, parametres TileSize / Tint / Roughness) + `MI_Ground_*` (`ue/mk_ground.py`).
- Landscape a couches et chemins en spline : non faits (decision Nico : pas pour l'instant).

#### Bugs resolus
- Pilier brise et Arbre vivant B "casses" : mesh TRELLIS a faces fines / retournees, Blender les affiche des 2 cotes, UE cachait l'envers -> materiau en double face (`two_sided` sur la MI).
- Arbre vivant A (feuillage en eclats sombres, non reparable par normales radiales ni double face) : regenere avec un prompt "houppier rond lisse" (ancienne version dans `Art/Source/Prop_ArbreVivantA_old/`) ; `canopy_normals.py` reste comme outil.
- execute_python : `exec(src)` donne un SyntaxError -> lire en utf-8-sig, remplacer CRLF par LF et passer par `exec(compile(src, nom, "exec"), g)`.

#### Dettes restantes
- Defauts connus : Dalle gravee 2,2 m (H applique a un objet plat), RocheMousse / RocheMoyenne trop grosses et plates, BuissonB 13k tris, museau en bec du Jewel Eater, flammes Brasero / TorchePied = carte noire (-> effet Niagara), ArbreVivantB pale ; sol herbe vif et un peu repetitif, bords nets sans transition.
- Mobs sans BP / ABP / AnimNotify (fleche_tir, morsure_impact, griffe_impact, impact_sol) -> ENEMY-Mountain, ENEMY-Boss2 ; fouet et arc (jalon dedie) a decider.

#### Etat final
Props, armes (importees, non placees), 3 mobs animes et 4 sols sont dans le projet et visibles sur deux cartes de test ; rien n'est branche cote gameplay.

### 21/12/2026 -- SYS-EssenceDrop (Essence lachee a la mort persistee) + correctif respawn a la fontaine -- PIE AUTO OK, VALIDE EN JEU (Nico, 21/12/2026)

#### Persistance du drop d'Essence -- VALIDE EN JEU
- BP_WorldStateComponent : PendingEssenceAmount (int64), PendingEssenceMap (Name), PendingEssenceLocation (Vector) ; SetEssenceDrop(Amount, MapName, DropLocation) = seul point d'ecriture (remplace TOUJOURS le drop precedent, meme a 0) ; ClearEssenceDrop ; SaveData / LoadData vers BP_SaveGame_SoM.DroppedEssenceAmount / DroppedEssenceMap (champ Name CREE) / DroppedEssenceLocation (champs Amount et Location existaient, jamais ecrits).
- BP_SoM_GameMode : GetEssenceDropSpot(HeroLocation) -> DropSpot (line trace vers le bas sur 50 m, canal Visibility ; pas de sol -> LastFountainTransform) ; RespawnPendingEssenceDrop (detruit les BP_EssenceDrop existants puis recree celui de la carte courante si montant > 0) appelee par OnHeroDied et en fin d'ApplyLoadedSave (Continue).
- BP_SoM_PlayerController.OnHeroDied : plus de SpawnActor direct ; SetEssenceDrop(Essence, GetCurrentLevelName, spot + 100 en Z), Essence a 0, RespawnPendingEssenceDrop ; l'AutoSave de RespawnAtLastFountain persiste le tout.
- BP_EssenceDrop : a la recuperation, WorldState.ClearEssenceDrop + GameMode.AutoSave + destruction ; 3 PrintString de debug retires.
- Mort dans l'arene d'un boss : le drop reste a l'endroit de la mort (decision Nico : comme Dark Souls, pas de repli a l'entree ; l'arene n'a ni porte ni verrou).

#### Bug trouve par Nico et corrige : heros bloque apres le respawn a la fontaine
- Symptome : a la 2e mort le heros reapparait et ne bouge plus. Cause : RespawnAtLastFountain et ApplyLoadedSave posaient le heros a l'ORIGINE de l'acteur fontaine, au niveau du sol (z = 0 sur L_C2a_VillageExit) -> capsule a moitie enfoncee. Code d'avant le jalon, revele par la nouvelle carte. Sans save (respawn au PlayerStart, z = 92) le bug n'apparait pas.
- Fix : position de la fontaine + demi-hauteur de la capsule + 5 (valable quel que soit le z de la fontaine : F2 est a z = 400).

#### Tests PIE auto (L_C2a_VillageExit)
- Mort via OnHeroDied : drop de 750 a l'endroit de la mort, Essence heros 0, WorldState rempli (carte L_C2a_VillageExit). 2e mort ailleurs (40) : UN seul drop, de 40, au nouvel endroit. SaveData -> LoadData sur un SaveGame en memoire : drop recree au meme endroit. Recuperation : Essence 40, WorldState vide, aucun drop.
- Mort par le vrai chemin (BPI_TakeDamage.ReceiveDamage) avec fontaine activee : avant le fix heros a z = 0 et immobile (IA_Move sans effet) ; apres le fix z = 92, il avance apres chaque mort.
- Pieges de test : ActivateFountain et les AutoSave ecrasent Saved/SaveGames/Slot_1.sav -> copie avant, restauration apres (sha256 identique) ; un ApplyInput lance pendant un execute_python long fausse la mesure.

#### Dettes restantes
- Changement de carte : CurrentSaveGame vit dans le GameMode (perdu au changement de niveau) -> SYS-FountainTravel doit recharger la save a l'entree de carte puis appeler RespawnPendingEssenceDrop.
- Une mort avec 0 Essence remplace quand meme le drop (comme Dark Souls) ; mort dans le vide (repli sur la fontaine) non testee en jeu.

#### Etat final
SYS-EssenceDrop complet : l'Essence lachee survit a la mort suivante (remplacee), a la sortie du jeu et au Continue ; le respawn a la fontaine ne bloque plus le heros.

### 20/12/2026 -- MAP-VillageExit (greybox C2a) + SYS-ShortcutLadder -- PIE AUTO OK, A VALIDER EN JEU PAR NICO

#### Schema de Nico (schema_c2a.png) -> niveau /Game/Maps/L_C2a_VillageExit
- Le schema de Nico remplace les plans papier de Zones_C2a_Plans.md (une seule map, 2 fontaines, pas d'arene) : F1 = depart (equivalent sortie du village), F2 = sortie en haut a gauche (deviendra la F1 de la zone Mantis : fontaine qui s'ecroule avec le heros et la Pretresse). Hache 1H : dans le couloir de la Mante, pas ici. Mini-boss facultatif = ennemi dedie a creer (ENEMY-), placeholder = spawn Sporgnon niv 4.
- Boucle autour d'un massif : F1 -> sud (salle Lapyn) -> couloir bas -> salle sud-est -> flanc est (rampe 17 deg, +4 m) -> mob / mini-boss -> couloir nord -> pack de mobs -> F2. Raccourci 1 (porte, Shortcut_C2a_Z1_Barre) : couloir F1 -> flanc est, s'ouvre cote est. Raccourci 2 (echelle, Shortcut_C2a_Z2_Echelle) : falaise de 4 m entre F1 et le couloir nord, s'ouvre cote haut. Aucun ne s'ouvre depuis F1.
- Mobs (19 BP_EnemySpawnPoint) : Lapyn au sud (niv 1-2), Sporgnon au milieu (niv 2), Dardelle + moins de Lapyn en hauteur (niv 3), pack Sporgnon/Dardelle devant F2.
- Geometrie generee par script Python (echelle 9 cm/pixel du schema, couloirs 6,5 m, salles 20-36 m, murs de 4 m x 19 m) : 98 sols/rampes/salles + 369 murs, dossiers Greybox/* ; acteurs de jeu dans Gameplay/*. IDs : Fountain_C2a_Depart, Fountain_C2a_Fosse (provisoire).

#### SYS-ShortcutLadder
- BP_Shortcut_Base : + OpenedOffset (Vector) et OpenedRotation (Rotator), appliques dans PlayOpen et ApplyOpenedInstant (defauts nuls : la porte est inchangee). BP_Shortcut_Ladder (enfant) : plan 6,2 x 4 m replie contre la falaise (pose dans UserConstructionScript), se deplie en rampe de 40 deg ; OpenedOffset (-238, 0, -350), OpenedRotation pitch 40. Evenements par defaut du Blueprint (BeginPlay, Tick, overlap) supprimes de l'enfant : ils masquaient ceux de la base. Fiche : Docs/Blueprints/BP_Shortcut.md.

#### Tests PIE auto (niveau L_C2a_VillageExit)
- Heros a F1, 19 ennemis crees. Porte : cote ouest reste fermee, cote est s'ouvre (Z 150 -> 470). Echelle : cote bas reste fermee, cote haut s'ouvre (plan -238/-200, pitch 40).
- Bug trouve et corrige : modifier le DoorMesh du BP enfant via SubobjectDataSubsystem a ecrit dans le template de la BASE (la porte a pris la pose de l'echelle) ; base restauree (0,0,150 ; scale 0.2/3/3), pose de l'echelle deplacee dans son UserConstructionScript.
- Retour de Nico (20/12/2026) : tout ok sauf l'echelle non praticable une fois depliee -> cause : PlayOpen / ApplyOpenedInstant coupaient la collision (logique de la porte) ; ajout de BP_Shortcut_Base.bKeepCollisionWhenOpen (vrai sur l'echelle). Murs abaisses (4 m x 19 m -> sol local + 2,5 m puis + 1 m (2e retour de Nico : voir au-dessus sans pouvoir sauter par-dessus, saut ~25 cm), 379 blocs, hauteur adaptee au niveau du sol) pour voir ou on va.
- 3e retour : le heros sautait par-dessus les murs de 1 m : saut reel = impulsion (~25 cm) + JumpMaxHoldTime 0.4 s (touche maintenue) = environ 1,6 m. Solution : murs visibles de 1 m + 379 barrieres INVISIBLES (cachees en jeu, collision, ~5,5 m) dans Greybox/BarrieresInvisibles ; a corriger dans Level_Design_DS.md (hauteur de saut reelle).
- Save des raccourcis (question de Nico) : trou trouve : OpenedShortcutIDs n'etait ecrit que par la prochaine save de fontaine, et la MORT passe par ApplyLoadedSave (relecture de la save) -> un raccourci ouvert puis mort etait referme. Correctif : BP_SoM_GameMode.SaveWorldState (nouveau, point d'entree unique de la save "monde" : WorldState.SaveData dans la save courante + WriteSave ; PV, objets et respawn inchanges ; sans save courante rien) appele par BP_Shortcut_Base.Interact a l'ouverture. Les raccourcis magiques v2 devront l'appeler aussi.
- DECISION DE NICO (20/12/2026) : coller a Dark Souls : tout changement durable est sauvegarde tout de suite et la mort n'annule rien (sauf ennemis normaux ; Essence lachee au sol). Audit : la mort rechargeait la save de la fontaine (annulait armes, raccourcis, boss) et l'Essence lachee etait aussi restauree par la save (doublon). Fait : GameMode.AutoSave (remplace SaveWorldState, supprime) et GameMode.RespawnAtLastFountain (mort : fontaine, statuts purges, OnWorldReset, AutoSave, SANS rechargement) ; PC.OnHeroDied appelle RespawnAtLastFountain au lieu de ApplyLoadedSave ; ApplyLoadedSave (lancement / Continue) remet PV, endurance, mana au max ; AutoSave branche sur BP_Shortcut_Base.Interact, BP_Enemy_Boss_Base.KillMeNow, BP_WeaponPickup.Interact. Detail et dettes : Decisions.md (Persistance du monde facon Dark Souls). Test PIE auto : mort -> retour a la derniere fontaine, 1 BP_EssenceDrop, porte reste ouverte, liste de raccourcis intacte dans la save ; NON teste : AutoSave via boss et ramassage d'arme (compiles), ni Continue apres AutoSave (PV max).
- LIMITE NOTEE (Nico, 20/12/2026) : l'Essence lachee a la mort (BP_EssenceDrop) n'est PAS conservee si on quitte le jeu ou change de carte avant de la reprendre ; mecanique principale -> dette prioritaire SYS-EssenceDrop (Dettes.md).
- Idee de Nico : systeme de minimap pour se reperer (jalon HUD- a planifier, voir Dettes).
- NON teste : marche reelle sur la rampe de l'echelle, camera dans les couloirs, enchainement complet F1 -> F2, lisibilite du schema (vue vers F2 depuis F1 : a ajouter).

