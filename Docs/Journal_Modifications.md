# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 20/12/2026 -- SYS-Shortcuts (raccourcis de niveau : porte a barre v1) -- PIE AUTO OK, VALIDE EN JEU (Nico, 20/12/2026)

#### Etat du monde
- BP_WorldStateComponent : OpenedShortcutIDs (Array Name) ; MarkShortcutOpened (seul point d'ecriture) / IsShortcutOpened / GetOpenedShortcuts ; SaveData / LoadData branches sur BP_SaveGame_SoM.OpenedShortcuts (champ cree). Compile OK.

#### Acteurs
- /Game/Systems/World/BP_Shortcut_Base (BPI_Interactable ; InteractRange + DoorMesh ; ShortcutID, bOpenFromFront, OpenedHeight, OpenDuration, LockedMessage, bOpened, LastLockedMsgTime) et BP_Shortcut_Door (enfant, v1 identique). Fiche : Docs/Blueprints/BP_Shortcut.md.
- Cote d'ouverture par produit scalaire (heros - acteur) . forward ; mauvais cote -> UI_TutorialMessage « Cette porte est verrouillee de ce cote. » (1 fois / 2 s).

#### Tests PIE auto (niveau /Game/Maps/Test/L_ShortcutTest, cree ; GameMode BP_SoM_GameMode)
- Porte A (cote avant) : E ouvre, ID dans WorldState, mesh monte (Z 150 -> 470), collision coupee. Porte B (cote arriere) : reste fermee, message affiche.
- Nouvelle porte au meme ID -> naissance ouverte ; ID inconnu -> fermee (RefreshFromWorldState).
- Bug trouve et corrige : IA_Interact est Triggered a chaque tick -> le message s'empilait (21 widgets) ; garde de 2 s (LastLockedMsgTime).
- NON teste : cycle complet SaveData -> disque -> LoadGame (evite d'ecraser la save de Nico) ; la lecture BP est calquee sur les fontaines.

#### Dettes / suite
- Valide en jeu par Nico (20/12/2026) : ressenti, cote avant/arriere, message. Niveau de test eclaire (soleil + skylight + atmosphere Movable, ajoutes apres coup : le niveau neuf etait vide).
- Echelle et ascenseur : enfants de BP_Shortcut_Base (surcharge de PlayOpen) au greybox MAP-VillageExit ; art de la grille a remplacer (cube greybox).
- Reste a verifier a l'usage : cycle complet Continue (save disque) sur une vraie zone.

### 20/12/2026 -- MUS-Eval (ACE-Step 1.5 : evaluation basique de la generation musicale) -- OUTIL ADOPTE POUR MAQUETTES

#### ACE-Step 1.5 turbo via ComfyUI -- TESTE (ecoute par Nico)
- Checkpoint `ace_step_1.5_turbo_aio.safetensors` (9,34 Gio) dans `C:\AI\ComfyUI\ComfyUI\models\checkpoints\` ; script `Art/Pipeline/ComfyUI/ace_step_gen.py` (API ComfyUI, sans UI, arguments tags / seed / BPM / tonalite / duree / temperature).
- Perf RTX 3080 Ti 12 Go : 60 s d'audio en 6 a 15 s, sans depassement de VRAM (modele de texte ~4,7 Go puis modele audio ~4,6 Go). UE5.9 ferme pendant les tests.
- Pistes generees (hors repo, `C:\AI\ComfyUI\ComfyUI\output\audio\`) : theme de plaine C2a clair (Re majeur) puis 3 variantes sombres « monde ravage par la catastrophe de mana » (Re mineur, 96 BPM, toutes retenues pour des moments differents), theme de menu sombre original (La mineur, 76 BPM ; la graine 41 preferee).
- Verdict : style et melodie bons ; **mixage irregulier** (basses tantot au premier plan tantot inaudibles, trous, notes parfois inadaptees) -> maquettes / pistes de travail, pas de master final.
- Decision : themes originaux uniquement (le derive d'une melodie existante a ete refuse, meme hors produit final).
- Reglage utile : temperature 0,7 au lieu de 0,85 pour un arrangement moins chaotique ; percussions a demander explicitement dans le prompt (sinon trop discretes).

#### Dettes restantes
- Leitmotif sombre -> « paix retrouvee » : tester le template `audio_ace_step_1_m2m_editing` (melodie de reference) sinon ecrire le motif a la main (MIDI) -> jalon MUS-
- Mixage / boucles : montage et normalisation a la main ou outil externe avant integration ; formats et boucles UE (Sound Wave, MetaSounds) -> AUDIO-

#### Etat final
Chaine de generation musicale locale operationnelle (maquettes) ; pas d'integration UE ni de jalon MUS- ouvert.

### 20/12/2026 -- SYS-StatusEffects (Poison, Brulure, Hate ; composant branche heros + ennemis) + Kid Goblin -- COMPILE, PIE auto OK, a valider en jeu

#### SYS-StatusEffects -- VALIDE (test PIE automatique)
- Nouveaux assets `Content/Systems/StatusEffects/` : `FSoM_StatusEffect`, `DT_StatusEffect` (Poison / Burn / Haste, valeurs provisoires), `BP_StatusEffectComponent`, `BP_Test_StatusEffect` (banc d'essai isole).
- `ApplyEffect(EffectID, Power)` = point d'entree unique : duree = BaseDuration x (1 - tenacite), +1 stack (plafond MaxStacks), relance la duree, garde la plus forte Power (niveau du sort / de l'ennemi, decision Nico). Drain = TickDamage x stacks x Power x pas. `ClearEffects`, `HasAnyEffect`, dispatchers OnEffectApplied / OnEffectEnded.
- `DrainOwnerHealth` : ecriture directe des PV a chaque tick (pas de flash ni d'annulation d'action) ; tick mortel -> BPI_TakeDamage.ReceiveDamage pour declencher la mort normalement.
- Branchements : composant `StatusEffects` ajoute a BP_SoM_HeroCharacter (+ tag Unblockable) et a BP_Enemy_Base ; BP_SporeCloud.ApplyToTarget pose le Poison une fois par nuage (Power = 1 + 0,1 x (niveau du lanceur - 1), provisoire) ; BP_QuickUseComponent : Herbe (PurgeStatus) = ClearEffects, refusee sans effet actif ; GameMode.ApplyFountainEffects (repos / voyage) et ApplyLoadedSave (mort / chargement) purgent les effets.
- Tenacite ennemie normalisee en pourcentage (0-100) dans DT_Prog_* : 0,25 -> 25, 0,2 -> 20, boss 0,9 -> 90.
- Tests PIE : banc d'essai 12 ticks de 3,0 PV (puissance 1) puis 6,0 PV (puissance 2) ; heros : 100 -> 91 PV en 3 s, purge = drain arrete.
- Bugs resolus : parentheses non equilibrees du DSL (verifier le compte avant envoi) ; Map_Find retourne (valeur, bool) ; ReceiveTick sans DeltaSeconds (utiliser GetWorldDeltaSeconds).

#### Indices visuels des etats -- VALIDE (test PIE automatique)
- Teinte verte emissive (poison) via `M_Master_PBR` (StatusTint / StatusColor), icones d'etat dans le HUD (`T_StatusIcon_Poison/Burn/Haste`, `SetStatusIcons`), pastille "POISON" sous le nom de l'ennemi (`SetStatusPip`). Bug resolu : GetComponentByClass renvoyait le mesh vide des ennemis (CharacterMesh0) -> boucle sur tous les meshes.
- Pas encore : particules (NS_Status_Poison), pulsation de la teinte, icone des ennemis autres que le poison.

#### Kid Goblin -- IMPORTE UE (a juger par Nico)
- Boucle auto (concept 20/20, TRELLIS, mesh OK), rig 17 os, 8 clips (Idle, Walk, Run, Attack_Stab, Attack_Sweep, Taunt, Hit, Death), QA anim OK ; assets dans `Content/Art/Mobs/KidGoblin/`, zone 6 de `L_Test_Bestiaire` (45 acteurs, QA OK).
- Design : `Architecture/Design_Auto_20261220.md` (StatusEffects, WeaponXP, ANIM-Pass1-Tech, Shortcuts, FountainTravel), `Architecture/Zones_C2a_Plans.md` (boucles zones 1-3).

#### Dettes restantes
- Valeurs de degats / duree du Poison a calibrer (defense, niveau, magie) ; cast `BPI_StatusEffectable` a la place des casts du composant ; effets Burn / Haste non branches (pas de source) ; FX / icone HUD des etats
- Kid Goblin : pas de BP / ABP ennemi, mesh decentre (pivot), lance sans os, material a assigner a la main apres import_mob.py

#### Etat final
SYS-StatusEffects fonctionne de bout en bout (poison de spores, purge Herbe / repos / mort) ; reste la validation en jeu par Nico.
