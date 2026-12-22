# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 22/12/2026 -- ART-Fontaines : fontaine corrompue / sacree + transition d'activation -- VALIDE (Nico)

#### Assets
- `SM_Prop_FontaineCorrompue` / `SM_Prop_FontaineSacree` (images de Nico, Qwen + TRELLIS essai 100, 12 000 tris, 1,50 m), vasques alignees ; `SM_FontaineJets`, `SM_FontaineEclats` ; `M_Fontaine`, `M_FontaineEau`, `M_FontaineEclats` (/Game/Art/Props).
- Bug resolu : corrompue noire -> cause : normales du bake a l'envers (37 %, faces retournees du maillage TRELLIS) -> fix : normale plate + AO relevee (retouche hors `prop_chain.sh`).

#### En jeu -- BP_Fountain_Actor / BP_FountainComponent
- 1re activation : transition 2,5 s (4,5 s jugee trop lente, avance du temps x1,8 au Tick ; veines, front dore, eau, eclats, lumiere violette -> doree) ; rechargement : etat sacre direct (`ShowSacred`).
- Overlap ne change plus la lumiere (dette "remise a 500 bleu" resolue).
- PIE auto L_Boss1Test (interaction par script, save restauree ensuite) : transition complete, fontaine activee. Valide par Nico.

#### Dettes restantes
- Rechargement teste en jeu par Nico (la fontaine reste activee) ; liseret et lumiere discrets en plein jour ; eau stylisee -> Dettes.md

#### Etat final
Toutes les fontaines du jeu ont leur mesh et leur animation d'activation.

### 22/12/2026 -- SYS-WeaponXP : sauvegarde de l'XP + bouton "Charger la derniere sauvegarde" -- VALIDE EN JEU (Nico)

#### Test de Nico
- XP d'arme (anneau HUD + page Armes) : montee OK a l'oeil ; test de sauvegarde / rechargement confirme.

#### Correctif -- XP non ecrite apres un combat
- Bug resolu : un coup ne declenchait aucune sauvegarde (XP perdue en quittant) -> cause : GrantWeaponXP n'appelait pas AutoSave -> fix : timer "FlushSave" de 5 s (pose s'il n'est pas actif) -> GameMode.AutoSave (BP_WeaponProgressComponent).
- PIE auto : fichier .sav inchange juste apres la touche, reecrit 7 s apres.

#### Outil de test -- page Reglages du menu
- UI_Pg_Settings : bouton "Charger la derniere sauvegarde" -> GameMode.LoadGame + ApplyLoadedSave + fermeture du menu ("Aucune sauvegarde" sinon). En PIE direct la save n'est PAS chargee au lancement (seulement via Reprendre au menu principal).

#### Dettes restantes
- Charger avant tout repos en PIE direct : sinon la fontaine ecrase la save avec un etat vierge -> SYS-FountainTravel (chargement a l'entree de carte)
- Bouton a garder ou retirer du jeu final ; navigation manette non testee -> UI-GameMenu

#### Etat final
L'XP d'arme s'ecrit sur disque au plus 5 s apres une touche et se recharge depuis le menu.

### 22/12/2026 -- SYS-WeaponXP + SYS-ZoneLevel (lot SYS de C2a) -- COMPILE, PIE AUTO PARTIEL ; A VALIDER EN JEU PAR NICO

#### SYS-WeaponXP -- PIE AUTO OK (composant) ; coup reel et save NON TESTES
- Nouveau BP_WeaponProgressComponent (sur BP_SoM_HeroCharacter, BPI_Saveable) : WeaponProgress = Map<String WeaponID, FSoM_WeaponProgress{Level, XP}> ; GrantWeaponXP(WeaponID) = unique point d'entree ; GetWeaponXP / GetWeaponLevel ; dispatchers OnWeaponXPChanged / OnWeaponLevelReady ; SaveData / LoadData (champ WeaponProgress ajoute a BP_SaveGame_SoM, LoadData remplace l'etat).
- DT_WeaponXP (niveaux 1-9 : XPBar = 100 x niveau, GainPercent = 9 - niveau) et DT_WeaponXPMult (multiplicateur par arme, 1.0 pour Sword_01, 2HSword_01, Axe_01, Dagger_01) dans /Game/Systems/WeaponProgress/.
- BP_Weapon_Base.WeaponCollisionBox.OnComponentBeginOverlap : GrantWeaponXP(CurrentWeaponID) apres ReceiveDamage (cible qui encaisse seulement ; une fois par cible et par coup grace a TouchedActors).
- Regle : XP plafonnee a 100 % de la barre ; le niveau reste a 1 (la montee est la forge, C2b) ; CurrentWeaponLevel du ComboManager non migre.
- Test PIE auto sur L_C2a_VillageExit_Habille : 3 appels = 8 / 16 / 24 XP (8 % de la barre niveau 1), plafond 100 apres 40 appels, Axe_01 = 8.
- Piege : les appels MCP en parallele se bloquent entre eux (editeur en tache lente) : les enchainer dans un seul execute_python. Piege : AddStructVariable avec conteneur Map donne une cle String.

#### SYS-ZoneLevel -- applique sur L_C2a_VillageExit_Habille (carte sauvegardee)
- DT_ZoneLevels (/Game/Systems/Zones/, struct FSoM_ZoneLevelRow{MinLevel, MaxLevel}) : ZoneA 1-2, ZoneB 2-3, ZoneC 3-3.
- Script Outils/zone_level.py : EnemyLevel de chaque BP_EnemySpawnPoint = round(Min + t x (Max - Min)), t = distance au point d'entree de la zone / distance du spawn le plus lointain ; tag de zone pose sur chaque spawn ; mini-boss non touche (reste a 4). Relancable apres deplacement de spawns.
- Resultat : Lapyn 00-02 = 1, Lapyn 03 = 2 ; Lapyn 04 / 05 + Sporgnon 06 = 2, Sporgnon 07-09 = 3 ; zone C = 3.

#### HUD : essence deplacee, arme ronde + anneau d'XP a 10 segments -- COMPILE, PIE AUTO OK ; A VALIDER A L'OEIL PAR NICO
- UI_HUD_Main : Row_Essence (point lumineux Img_EssenceDot + TextBlock_Essence a sa droite) sous les icones d'etat, dans HUD_Main_VertBox ; a l'ancien emplacement (SizeBox_Weapon 64x64) : Overlay_Weapon = Image_XPRing (anneau) + Image_WeaponIcon (arme ronde).
- Materiaux UI /Game/UI/Materials : M_UI_XPRing10 (parametre Progress 0..1, 10 arcs separes, dore / gris) et M_UI_RoundIcon (parametre Icon, masque circulaire).
- RefreshWeaponWidget : icone = DT_Weapons.Icons de l'arme equipee (images deja utilisees par le radial) ; Progress = GetWeaponXP / XPBar du niveau ; appele au Construct, sur BP_WeaponProgressComponent.OnWeaponXPChanged et sur le nouveau dispatcher BP_ComboManagerComponent.OnWeaponChanged (fin de EquipWeapon).
- Test PIE auto : 5 appels a GrantWeaponXP = Progress 0.40 sur l'anneau, texture Sword_test_icon sur l'icone. Rendu visuel des materiaux non verifie.

#### Page Armes du menu + recalibrage de l'XP d'arme -- COMPILE, PIE AUTO OK ; A VALIDER EN JEU
- Retour de Nico : 3 mobs = 100 % d'XP epee -> DT_WeaponXP.GainPercent divise par ~16 (niveau 1 : 0,48 % de la barre par touche, ~210 touches ; niveau n : (9-n) x 0,06). Valeurs provisoires a regler au playtest.
- DT_GameMenuPages : Weapons FeatureRequired = None (page debloquee des le depart).
- UI_WeaponRow (nouveau, /Game/UI/GameMenu/Pages/) : icone ronde (M_UI_RoundIcon), nom, "Niv. / Puissance / Vitesse", barre d'XP + pourcentage, mention "Equipee". Setup(WeaponID).
- UI_Pg_Weapons : ScrollBox Box_Weapons ; Refresh = une ligne par arme de InventoryComponent.GetWeapons (armes disponibles a cet instant) ; rafraichie sur OnWeaponXPChanged et OnWeaponChanged.
- PIE auto : menu ouvert, 10 touches -> 1 ligne "Epee courte, Niv. 1, XP 4 %, Equipee".
- Non fait : detail des stats par arme, habillage (polices / couleurs a l'oeil), navigation manette dans la liste.

#### Dettes restantes
- Coup reel (arme sur Lapyn) et aller-retour sauvegarde / chargement de WeaponProgress a tester -> SYS-WeaponXP
- Nouvelle arme = nouvelle ligne dans DT_WeaponXPMult -> chaque jalon d'arme
- HeroLevel provisoire de BP_BlockComponent, table EssenceDrop par niveau (Economy_Drops 10.2) -> SYS-LevelUp / SYS-ZoneLevel
- Comportement des mobs aux nouveaux niveaux : non joue -> MAP-

#### Etat final
L'XP d'arme s'accumule et se sauvegarde ; les ennemis de la carte habillee ont des niveaux 1 a 3 par zone.
