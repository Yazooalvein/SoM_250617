# CLAUDE.md -- Shadow of Mana / Contexte IA

Ce fichier est lu par Claude au debut de chaque session pour retrouver le contexte du projet rapidement.
Il est lu aussi bien par Claude.ai (via GitHub MCP) que par l'agent UnrealClaude dans l'editeur UE5.7.

---

## Projet

- **Nom** : Shadow of Mana (SoM)
- **Genre** : ARPG Blueprint Only, inspire Secret of Mana + Dark Souls
- **Developpeur** : Nico (GitHub : Yazooalvein)
- **Repo** : https://github.com/Yazooalvein/SoM_250617
- **Moteur** : Unreal Engine 5.9 (migre depuis 5.7.4 le 15/12/2026 ; sauvegarde 5.7 : D:\Sauvegardes_SoM\SoM_250617_UE574_2026-12-15)

---

## Setup technique actuel Claude <> Projet

- **MCP officiel UE5.9** (depuis 15/12/2026) : serveur `unreal59` de Claude Code, http://127.0.0.1:8000/mcp, actif quand l'editeur est ouvert ; Python editeur active (PythonScriptPlugin)
- **UnrealClaude v1.4.5** (plugin dans Plugins/UnrealClaude/) -- DESACTIVE depuis la migration 5.9 (binaires 5.7 seulement) ; sections UnrealClaude ci-dessous a revoir
  - Authentification via `claude auth login` (compte Anthropic Pro -- pas d'API key separee)
  - MCP bridge Node.js port 3000 (auto-start au lancement editeur)
  - 28 outils MCP natifs : Blueprint, AnimBlueprint, Enhanced Input, Material, Actor, Level, Asset...
  - Panel : Tools -> Claude Assistant dans l'editeur UE5.7
- **GitHub MCP** : node.exe --use-system-ca + NODE_TLS_REJECT_UNAUTHORIZED=0
- **Claude** : plan Pro, memoire activee
- **Claude Code** (depuis 14/12/2026) : pilote seul le pipeline art 3D -- Blender 5.3.1 sans fenetre via blender-agent-skills 2.0.0, ComfyUI portable + TRELLIS.2 dans C:\AI\ComfyUI\. Voir Docs/Architecture/ART_Pipeline.md + ART_Pipeline_Session.md (suivi tenu par Claude Code)

---

## Convention de nommage des jalons

```
Cycles = milestones jouables (C1, C2, C3, C4)
Jalons = prefixe thematique + nom court

Prefixes :
  COMBAT-   : mecaniques de combat (armes, lock-on, combo, inputs, camera)
  MAGIC-    : systeme magie (sorts, deites, radial magie, arbre talents)
  SYS-      : systemes transversaux (save, corruption, essence, statuseffects)
  ENEMY-    : ennemis (base, types, boss, IA)
  MAP-      : niveaux et zones
  HUD-      : interface joueur
  ANIM-     : animations
  DESIGN-   : sessions de design pur (pas de code)
  ART-      : sessions art (modeles, textures)
  MUS-      : sessions musique
  SESSION-  : sessions de design narratif/lore
  NAR-      : systemes narratifs (dialogue, quete, compagnons)
  FORGE-    : systeme de forge et equipement
  AUDIO-    : son et musique en jeu
  UI-       : menus et interfaces hors HUD
  QA-       : tests et qualite
  BUILD-    : builds distribuables
```

---

## Workflow dual-agent

### Roles
**Claude.ai** : chef de projet, planification, decisions archi, mise a jour docs via GitHub MCP
**Agent UnrealClaude** : discovery/audit Blueprint uniquement (pas de modif/creation), logue dans Session_UnrealClaude.md

### Regles
1. Nico pushe toujours en premier, Claude.ai committe la doc ensuite
2. L'agent UE logue ses actions dans Docs/Session_UnrealClaude.md en temps reel
3. Claude.ai lit Session_UnrealClaude.md en debut de session

---

## Documentation du projet -- structure et maintenance

### Fichiers a lire en debut de session
- `CLAUDE.md` (ce fichier)
- `Docs/Journal_Modifications.md`

### Fichiers a maintenir apres chaque session

| Fichier | Quand le mettre a jour |
|---|---|
| `CLAUDE.md` | A chaque session |
| `Docs/Journal_Modifications.md` | A chaque session |
| `Docs/Roadmap_Gameplay.md` | Quand un jalon change |
| `Docs/Architecture/Decisions.md` | A chaque decision importante |
| `Docs/Architecture/Stats_Progression.md` | Quand les stats changent |
| `Docs/Architecture/Combat_StatusEffects.md` | Quand effets statut ou Corruption changent |
| `Docs/Architecture/Economy_Drops.md` | Quand economie ou drops changent |
| `Docs/Architecture/Weapons_Progression.md` | Quand progression armes change |
| `Docs/Architecture/SaveSystem.md` | Quand le systeme de save evolue |
| `Docs/Architecture/Input_Architecture.md` | Quand les inputs changent |
| `Docs/Architecture/RadialMenu_Architecture.md` | Quand le radial evolue |
| `Docs/Lore_ShadowOfMana.md` | Quand le lore ou le cast change |
| `Docs/Project_Architecture_Index.md` | Quand un nouveau fichier doc est cree |
| `Docs/Blueprints/INDEX.md` | Quand un snapshot BP est cree ou mis a jour |
| `Docs/Blueprints/[BP].md` | Apres chaque jalon modifiant ce Blueprint |

---

## Blueprint Snapshot Layer -- PROTOCOLE PERMANENT

### Pourquoi
Claude n'a pas acces aux fichiers binaires Blueprint. Sans snapshots textuels, il travaille
a l'aveugle et peut proposer une architecture incompatible avec l'existant.
Ce layer garantit que Claude a toujours une vision exacte de l'etat reel du projet.

### Structure
```
Docs/
  Blueprints/
    INDEX.md
    BP_AttributeSet_Base.md
    BP_SoM_HeroCharacter.md
    BP_SoM_PlayerController.md
    BP_ComboManagerComponent.md
    BP_MagicComponent.md
    BP_InventoryComponent.md
    BP_CorruptionComponent.md
    BP_EssenceDrop.md
    BP_EssenceOrb.md
    BP_SoM_GameMode.md
    BP_CombatLockOnComponent.md
    BP_Enemy_Base.md
    BPI_Lockable.md
    UI_HUD_Main.md
    UI_Radial_Main.md
  DataTables/
    DT_StatList.md
    DT_Weapons.md
    DT_Combo_Sword.md
    DT_Deities.md
    DT_Spells.md
  Structs/
    StatStruct.md
    FSoM_SpellData.md
```

### Format d'un fichier snapshot
Chaque fichier `Docs/Blueprints/[BP].md` contient :
- Role, Path UE5
- Variables : Nom | Type | Categorie | Notes
- Fonctions : Nom | Inputs | Outputs | Notes
- Dependances : qui appelle ce BP, qui il appelle
- Dettes actives liees a ce BP
- Date et jalon du dernier snapshot

### Quand mettre a jour
- **Fin de chaque jalon** qui modifie un BP -> mettre a jour le fichier snapshot correspondant
- **Pas a chaque commit** -- granularite = jalon
- **Nouveau BP cree** -> creer son snapshot avant la fin de la session
- **INDEX.md** -> mis a jour en meme temps que chaque snapshot

### Qui fait quoi
- **Agent UnrealClaude** : produit les donnees brutes (blueprint_query T3D)
- **Claude.ai** : formate les snapshots en Markdown et committe
- **Nico** : ne touche pas a ces fichiers manuellement

### Regle de lecture en debut de jalon
Avant de concevoir quoi que ce soit sur un BP, Claude lit son snapshot dans `Docs/Blueprints/`.
Si le snapshot est absent ou date de plus d'un jalon, demander un audit agent avant de continuer.

### Commit message pour les snapshots
```
doc: Blueprints/[BP].md - snapshot [NomJalon]
```

---

## Instructions pour l'agent UnrealClaude

### Ligne de contexte OBLIGATOIRE
```
CONTEXTE : Tu es l'assistant UnrealClaude lance dans UE5.7 depuis "Tools => Claude Assistant", tu as acces a 28 MCP Tools.
```

### Regles agent
- blueprint_query UNIQUEMENT. Jamais blueprint_modify, jamais execute_script.
- JAMAIS creer d'assets AnimGraph via MCP (add_state produit des shells corrompus)
- Agent = discovery/audit uniquement. Ouvrir une NOUVELLE session a chaque fois.

### Conventions architecture (IMPERATIVES)
- `SetStatValue(StatName, Value)` = UNIQUE point de modification des stats
- `GetStatValue(StatName)` = UNIQUE point de lecture des stats (Option B)
- `OnStatChanged` = dispatcher de notification
- `BP_SoM_GameMode` : Player Controller Class = BP_SoM_PlayerController
- Hit Flash ennemi : ABANDONNE
- Inputs : source unique Content/Input/InputActions/

---

## Architecture cle

### Personnage
- `BP_SoM_HeroCharacter` (Blueprint Only)
- Stats via `BP_AttributeSet_Base` (ref : `AttributeSetRef`)
- `bIsDead` + `IsDead()`, `bIsInvincible`, `OnPlayerDeath`, `OnStatChanged`
- `bRadialUnlocked` (bool, default=false)
- `BP_CombatLockOnComponent`, `MagicComponent`, `BP_ComboManagerComponent`, `BP_InventoryComponent`, `BP_CorruptionComponent` sur le Character
- HC.ChoosenWeapon SUPPRIME -- source unique : ComboManager.CurrentWeaponID (29/05/2026)
- DiscoveredWeapons SUPPRIME de HC -- migre vers BP_InventoryComponent (29/05/2026)

### Composants HC -- philosophie de factorisation
- HC = coordinateur leger, ne stocke pas d'etat metier
- BP_CombatLockOnComponent : tout l'etat lock-on
- BP_MagicComponent : tout l'etat magie
- BP_ComboManagerComponent : arme courante + niveau arme + etat combo
- BP_InventoryComponent : armes decouvertes (Content/Systems/Inventory/)
- BP_CorruptionComponent : tracking deites, purge, faiblesse 75 (Content/Systems/Corruption/)

### BP_InventoryComponent -- VALIDE PIE (29/05/2026)
- Variables : DiscoveredWeapons (Array<Name>)
- Fonctions : AddWeapon(WeaponID : Name), GetWeapons() -> Array<Name>
- Valeurs par defaut renseignees en Details panel instance HC (dette -> BeginPlay a terme)
- Radial lit GetWeapons() pour peupler les slots armes

### BP_CorruptionComponent -- VALIDE PIE (31/05/2026)
- Variables : DeityUsageMap (TMap<Name, int32>)
- Fonctions : InitCorruption, TrackDeityUsage(DeityName), GetWeakDeity()->Name, PurgeCorruption(CostAmount)
- TrackDeityUsage : incremente DeityUsageMap + Corruption +5.0 par sort via SetStatValue
- PurgeCorruption : SetStatValue(Corruption, 0) + Map_Clear(DeityUsageMap)
- GetWeakDeity : retourne la deite la plus utilisee depuis la derniere purge
- GOTCHA : NE PAS stocker AttributeSetRef en variable -- recup dynamiquement GetOwner/Cast

### BP_EssenceDrop -- VALIDE PIE (02/06/2026) -- mort hero uniquement
- Composants : SphereComponent (root, OverlapAllDynamic), StaticMesh (NoCollision), PointLight
- Variables : EssenceValue (Int64), bCanBePickedUp (Bool, default false)
- BeginPlay : Delay(1.5s) -> SET bCanBePickedUp = true
- ActorBeginOverlap : Branch(bCanBePickedUp) -> Cast HC -> AttributeSetRef -> GetStatValue(EssenceValue) + valeur drop -> SetStatValue(EssenceValue) -> DestroyActor
- Gotcha : StaticMesh NoCollision obligatoire + bCanBePickedUp obligatoire
- ROLE : drop passif au sol, recuperable par le joueur -- MORT HERO UNIQUEMENT

### BP_EssenceOrb -- VALIDE PIE (06/06/2026) -- mort ennemi uniquement
- Composants : SphereComponent (root), StaticMesh (NoCollision), PointLight
- Variables : EssenceDropValue (int64), TargetCharacter (HC), FlySpeed (float), ArrivalThreshold (float)
- BeginPlay : GetPlayerCharacter -> Cast HC -> SET TargetCharacter
- Tick : VInterpTo(SelfPos, TargetPos, DeltaSeconds, FlySpeed) -> SetActorLocation. VSize < ArrivalThreshold -> OnArrival
- OnArrival : GetStatValue(EssenceValue) + EssenceDropValue -> Conv_Int64ToDouble -> SetStatValue(EssenceValue) -> DestroyActor
- Path UE5 : /Game/Systems/Essence/BP_EssenceOrb
- ROLE : drop actif DS-like, vole automatiquement vers le hero -- MORT ENNEMI UNIQUEMENT
- GOTCHA : VLerp avec alpha > 1 = depasse la cible -> utiliser VInterpTo obligatoirement

### Lock-On -- BPI_Lockable -- VALIDE PIE (09/06/2026)
- BPI_Lockable : interface de ciblage (GetLockSocketName, IsDeadOrDestroyed, OnLockableTargetDied) -- Content/Systems/BPI/
- BP_CombatLockOnComponent : refacto complete -- DetectAvailableTargets via DoesImplementInterface(BPI_Lockable) + Message IsDeadOrDestroyed
- BP_Enemy_Base : implemente BPI_Lockable -- GetLockSocketName retourne "HeadLock", IsDeadOrDestroyed retourne (bIsDead OR IsActorBeingDestroyed)
- SwitchLockOnTarget : OnLockOnDeactivated appele AVANT Set CurrentTarget, puis OnLockOnActivated apres
- BP_Enemy_Base.BeginPlay : OnSelfLocked ET OnSelfUnlocked bindes en serie dans .then (IsValid(LockOnComp))
- GOTCHA : GetComponentByClass(BP_CombatLockOnComponent) -> cible = GetPlayerCharacter(0), PAS GetPlayerController(0)
- GOTCHA SelectInitialTarget : bIsDead output -> NOT Boolean -> AND.B (vivants seulement)
- GOTCHA : HandleTargetDeath NE DOIT PAS etre appele depuis SelectInitialTarget directement -- uniquement depuis OnLockableTargetDied
- GOTCHA : OnSelfUnlocked DOIT etre binde dans .then de Branch(IsValid(LockOnComp)), en serie avec OnSelfLocked -- jamais dans .else
- GOTCHA : SwitchLockOnTarget -- OnLockOnDeactivated DOIT etre appele AVANT Set CurrentTarget sinon l'ancienne cible ne recoit pas l'event
- Dette C2 : GetLockMesh() a ajouter dans BPI_Lockable pour eliminer le Cast BP_Enemy_Base dans UpdateLockOnUIIndicator

### Save System -- VALIDE PIE (03/06/2026)
- BPI_Saveable : interface SaveData(SaveGame) + LoadData(SaveGame) -- Content/Systems/Save/
- BP_SaveGame_SoM : conteneur pur, extends SaveGame. Variables : ActivatedFountains (TArray<FName>) ajoutee UI-FountainMenu
- BPI_Saveable sur : BP_InventoryComponent, BP_ComboManagerComponent, BP_MagicComponent, BP_AttributeSet_Base, BP_FountainComponent
- HP/ST/MP non persistees -- restaurees a max au load via GetStatValue(Max)
- Voir Docs/Architecture/SaveSystem.md

### Interaction -- BPI_Interactable -- VALIDE PIE (07/06/2026)
- BPI_Interactable : interface Interact(Instigator: BP_SoM_PlayerController) -- Content/Systems/
- PC.OnInteract (IA_Interact Triggered) : GetOverlappingActors(HC) -> ForEachLoop -> DoesImplementInterface -> Message Interact(Target=Element, Instigator=Self)
- BP_Fountain_Actor implemente BPI_Interactable
- Interfaces futures : BPI_Damageable, BPI_StatusEffectable (C2/C3)
- GOTCHA : ne jamais caster sur un type concret dans le PC pour gerer les interactables -- toujours passer par l'interface

### Fontaine de Fee -- VALIDE PIE (07/06/2026)
- BP_FountainComponent : bIsActivated (Bool, default false), FountainID (FName)
- 1ere interaction (bIsActivated=false) : SET bIsActivated=true + FountainLight couleur chaude + save (GameMode.OnFountainRest). PAS de menu.
- Interactions suivantes (bIsActivated=true) : CreateWidget(UI_FountainMenu) + AddToViewport + SetInputModeUIOnly + swap IMC
- UI_FountainMenu -- Se reposer : OnFountainRest + fermer menu + SetInputModeGameOnly + swap IMC
- UI_FountainMenu -- Menu Inventaire : stub WIP C1
- BPI_Saveable sur BP_FountainComponent : SaveData -> ActivatedFountains.Add(FountainID) / LoadData -> Contains -> SET bIsActivated
- FountainID doit etre renseigne dans le Details panel de chaque instance en niveau
- GOTCHA : SetInputModeUIOnly + SetShowMouseCursor obligatoires -- swap IMC seul ne bloque pas le mouvement
- GOTCHA : feedback PointLight doit etre pousse directement depuis FountainComponent a l'activation (pas seulement via BeginOverlap)

### Flux mort / respawn -- VALIDE PIE (03/06/2026)
- HC : bIsDead=true -> DisableInput -> PlayAnimMontage(AM_Death) -> Delay(0.2s) -> Call OnPlayerDeath
- PC BeginPlay : Cast HC -> SET PlayerCharacterRef -> Bind OnPlayerDeath -> OnHeroDied
- OnHeroDied : SpawnActor(BP_EssenceDrop) -> EssenceValue -> SetStatValue(EssenceValue, 0) -> CameraFade(noir) -> Delay(1.5s) -> SetStatValue(HP/ST/MP = GetStatValue(Max)) -> SET bIsDead=false -> IsValid(SaveGame) ? Fontaine : PlayerStart -> CameraFade(retour) -> EnableInput

### Stats heros -- SYS-StatSystem VALIDE PIE (04/06/2026)
- BP_AttributeSet_Base : TMap<Name, double> StatValues + StatMinValues + StatMaxValues
- Variables natives : HealthMax, StaminaMax, ManaMax UNIQUEMENT (cache synchronise par guards SetStatValue)
- HealthCurrent, StaminaCurrent, ManaCurrent : dans StatValues UNIQUEMENT -- pas de variable native
- GetStatValue(Name) -> double (Pure) : lecteur universel -- Map_Find + debug si absent
- SetStatValue : guards EssenceValue + Corruption + HealthMax + Default (FClamp via Maps) + 6 CallDelegate
- ConsumeStamina / HandleStaminaRegen / StartStaminaRegen : passent par GetStatValue + SetStatValue
- UI_HUD_Main : RefreshAllStats + InitHUD(AttributeSetRef) -- tout passe par GetStatValue
- Voir Docs/Blueprints/BP_AttributeSet_Base.md
- Voir Docs/Architecture/Stats_Progression.md

### Corruption Magique -- VALIDE PIE (31/05/2026)
- Phase 1 plafond 50 (bCorruptionUnlocked=false) / Phase 2 plafond 100 (bCorruptionUnlocked=true)
- Logique metier dans BP_CorruptionComponent
- Voir Docs/Architecture/Combat_StatusEffects.md

### Pipeline art 3D -- Phases 1, 2 et 3 COMPLETES (15/12/2026)
- Conventions : Docs/Architecture/ART_Pipeline.md -- 1 unite Blender = 1 m, origine au sol au centre, transforms appliques, prefixes SM_/SK_/T_/M_/A_
- Sources : Art/Source/<NomAsset>/ (concepts + scripts versionnes, .blend hors repo) -- Art/Source/Test/ = essais
- Dossiers UE : /Game/Art/<Categorie>/<NomAsset>/ (PAS de /Game/SoM/) -- essais dans /Game/Art/Test/, hors repo
- Export : preset `unreal` + `--set mesh_smooth_type=FACE` OBLIGATOIRE
- UCX_ seulement si la forme de collision compte, sinon collision auto Unreal
- Generation : ComfyUI portable v0.48.0 + TRELLIS.2 natif (int8) dans C:\AI\ComfyUI\ ; Pixal3D ECARTE (bloque UE)
- Lancement : `python Art/Pipeline/ComfyUI/run_prompt.py Art/Pipeline/ComfyUI/SoM_TRELLIS2_api_12GB.json --start-server --prefix X --image Y --copy-to Art/Source/<NomAsset>` (python embarque de ComfyUI)
- VRAM : run_prompt.py refuse sous 9,5 Go libres ; fermer UE, Blender, Ollama avant de generer
- .glb et .blend hors git pendant le pilote
- Suivi des tests T01-T14 : Docs/Architecture/ART_Pipeline_Session.md
- Rig + animation par Claude Code : rig par script, clips decrits en JSON (canaux semantiques) -> `Art/Pipeline/Blender/anim_build.py` (+ `anim_preview.py` pour les videos de validation)
- Pilote Lapyn : /Game/Art/Mobs/Lapyn/ -- SK_Lapyn 8 554 tris, 11 os (root au sol), 5 clips A_Lapyn_* (Idle, Hop, Attack_Bite, Hit, Death), MI_Lapyn (veines emissives, croc blanc : Art/Source/Lapyn/t12_02_veines.py), pas de Physics Asset
- Import UE : scripte par Claude Code via MCP UE5.9 (methode : ART_Pipeline.md « Import scripte ») ; normal map Blender = OpenGL -> Flip Green Channel ; ORM sRGB off + Masks
- Materiaux : maitre unique `/Game/Art/Materials/M_Master_PBR` (BaseColor / Normal / ORM) + `MI_<NomAsset>` par asset ; ne pas garder les materiaux crees par l'import FBX (Phong legacy, ORM ignore)

### Migration UE5.9 -- FAITE (15/12/2026)
- Copie hors git sur C:, UE5.9 dans E:/Epic/UE_5.9 ; UnrealClaude desactive, PythonScriptPlugin active
- MCP officiel : serveur `unreal59` de Claude Code (http://127.0.0.1:8000/mcp), actif quand UE5.9 est ouvert
- Valide sur la copie : 66/66 BP compilent, renommage des clips Lapyn, import scripte (identique au manuel), M_Master_PBR (+ emission optionnelle UseEmissive) + MI_Lapyn, veines Lapyn (t12_02_veines.py), PIE sans regression
- **Projet principal migre (15/12/2026)** : .uproject 5.9 (commit 8d4a507), 66/66 BP compilent ; Lapyn remplace par la version de la copie (commit 4ca68ee). Asset sauve en 5.9 = illisible en 5.7
- Copie de test SoM_250617_UE59 supprimee le 15/12/2026 (contenu reporte dans le projet)

### Hero 3D
- ABP actif : ABP_Manny_Platforming (pas ABP_Unarmed)
- Mesh : Meshy_AI_Crimson_Scarf_Adventu_0513214252_texture
- Rotation Rate Z = -1

### Camera -- VALIDE PIE (17/05/2026)
- SpringArm : 350, Z 60, Lag 8 -- IA_Look dans PC -- UpdateLockOnRotation V2

### Combat -- VALIDE PIE (29/05/2026)
- BP_ComboManagerComponent : TMap<Name, FComboStep>, InitComboTree, HandleAttack, EquipWeapon
- CanAttack : source unique ComboManager

### Armes -- VALIDE PIE (31/05/2026)
- DT_Combo_Sword : Start -> Light1 -> Light2 + Heavy1
- ComboManager.CurrentWeaponID = source unique arme equipee
- HC.EquipWeapon = spawn physique + InventoryComponent.AddWeapon + ComboManager.EquipWeapon

### Magie -- VALIDE PIE (27/05/2026)
- BP_MagicComponent : CastSpell, IsDeityAccessible, LockDeity, UnlockDeity, IncrementSpellUsage, LevelUpSpell
- ConsumeMana : GetStatValue(ManaCurrent) - cout -> SetStatValue(ManaCurrent)
- Deite C1 : Lumina

### UI / HUD -- VALIDE PIE (07/06/2026)
- UI_HUD_Main : event-driven, HP/ST/MP/Essence/Corruption VALIDE PIE
- UI_FountainMenu : /Game/UI/Widgets/FountainMenu/UI_FountainMenu -- deux boutons (Se reposer / Menu Inventaire stub)
- Ouverture UI_FountainMenu : CreateWidget depuis BP_FountainComponent + SetInputModeUIOnly + SetShowMouseCursor=true
- Fermeture : RemoveFromParent + SetInputModeGameOnly + SetShowMouseCursor=false

### Inputs -- VALIDE PIE (07/06/2026)
- IMC_Gameplay, IMC_Radial, IMC_Menu, IMC_Dialogue, IMC_Cutscene
- IA_Interact (Digital) : touche E / Gamepad Face Button Bottom -- ajout UI-FountainMenu

---

## Jalons completes

- [x] Jalons fondateurs (#1-#9, J-10 a J-15, J-RadialMenu, J-Cleanup) -- historique
- [x] COMBAT-LockOn, COMBAT-Camera, COMBAT-LockMove, COMBAT-ComboFix (15-18/05/2026)
- [x] COMBAT-InputsUI VALIDE PIE (23/05/2026)
- [x] MAGIC-RadialMagie, MAGIC-ProgressionDesign, MAGIC-DataLayer (25/05/2026)
- [x] MAGIC-UnlockSystem, COMBAT-CleanupDettes (27/05/2026)
- [x] DESIGN-StatsProgression, DESIGN-StatusEffects, DESIGN-Corruption, DESIGN-Economy (28/05/2026)
- [x] COMBAT-WeaponArchitecture COMPLET VALIDE PIE (29/05/2026)
- [x] DESIGN-WeaponProgression (30/05/2026)
- [x] HUD-Core VALIDE PIE (31/05/2026)
- [x] DESIGN-SaveDesign (31/05/2026)
- [x] COMBAT-SwordMoveset CLOS VALIDE PIE (31/05/2026)
- [x] SYS-CorruptionSystem VALIDE PIE (31/05/2026)
- [x] SYS-EssenceMana VALIDE PIE (02/06/2026)
- [x] SYS-SaveGame VALIDE PIE (03/06/2026)
- [x] INFRA-BlueprintSnapshotLayer (04/06/2026)
- [x] SYS-StatSystem VALIDE PIE (04/06/2026)
- [x] ENEMY-DropSystem VALIDE PIE (06/06/2026)
- [x] UI-FountainMenu VALIDE PIE (07/06/2026)
- [x] COMBAT-LockOnRefacto VALIDE PIE (09/06/2026)
- [x] ART-Pipeline Phase 1 COMPLET (14/12/2026) -- T01/T03/T04 OK, export Blender -> UE5.7 valide
- [x] ART-Pipeline Phase 2 COMPLET (14/12/2026) -- T05 a T08 OK, generation TRELLIS.2 locale pilotee par Claude Code
- [x] ART-Pipeline Phase 3 COMPLET (15/12/2026) -- T09 a T12 OK, pilote Lapyn du concept au mob anime dans UE5.7
- [x] INFRA-MigrationUE59 COMPLET (15/12/2026) -- projet en UE5.9, MCP officiel, import art scripte, Lapyn PBR + veines

## Jalon en cours

**ENEMY-Base** : stats sur BP_Enemy_Base, HandleTargetDeath, OnLockableTargetDied

## Prochains jalons C1 (dans l'ordre recommande)

1. **ENEMY-Base** : stats sur BP_Enemy_Base
2. **ENEMY-Boss1** : 1 boss, 1-2 patterns
3. **MAP-C1Level** : couloir -> mobs -> fontaine -> arene boss

## Dettes techniques

- **Roll en lock-on** -> ANIM-Pass1 (C2)
- **Rename ABP_Manny_Platforming -> ABP_Hero** -> ANIM-Pass1 (C2)
- **WeaponClass hardcode BP_Enemy_Sword01** -> ENEMY-Types (C2)
- **Retopo hero 246K -> 10-15K** -> ART-Hero
- **Radial curseur position initiale a l'ouverture** -> UI-RadialRefacto (C2)
- **Stats ennemis BP_Enemy_Base** -> ENEMY-Base (C1)
- **BP_StatusEffectComponent** -> SYS-StatusEffects (C2)
- **DiscoveredWeapons par defaut via Details panel HC** -> migrer vers BeginPlay (C2)
- **HUD Designer : TextBlock_Essence et CorruptionBar hors Overlay/SizeBox standard** -> UI-HUDPolish (C4)
- **Calibrage couts purge Corruption** -> SESSION-Economie
- **NextStepID et AnimToPlay dans ComboManager** : variables non utilisees -> nettoyage futur
- **ANIM-DeathMontage** -> ANIM-Pass1 (C2)
- **Mob porteur Essence** -> C2
- **SetStatValue HP/ST/MP dans OnHeroDied ET dans AttributeSet.LoadData** -- doublon a nettoyer
- **CollectFountainTransform prend index 0** -- filtrage par FountainID -> C2
- **MAGIC-TreeModule** -> reporte C2
- **BP_EssenceOrb EssenceDropValue hardcode 15** -> DT_Enemy C2
- **BP_EssenceOrb ItemDropChance hardcode 0.5** -> DT_Item C2
- **BP_EssenceOrb + BP_Enemy_Base + BP_CombatLockOnComponent : DebugPrintVar a supprimer** -> avant MAP-C1Level
- **UI_FountainMenu FountainID hardcode None** -> passer via variable widget C2
- **UI_FountainMenu Se reposer : PurgeCorruption non branche** -> corriger avant ENEMY-Base
- **UI_FountainMenu Se reposer : respawn ennemis stub** -> MAP-C1Level
- **UI_FountainMenu Menu Inventaire stub vide** -> jalon dedie C2
- **BPI_Interactable : priorite entre interactables superposees** -> UI-InteractPriority C2
- **BPI_Lockable GetLockMesh()** : eliminer Cast BP_Enemy_Base dans UpdateLockOnUIIndicator -> C2
- **OnLockableTargetDied binding HandleTargetDeath** : implementer proprement le callback mort cible -> ENEMY-Base
- **ObjectTypeQuery3 (PhysicsBody) dans DetectAvailableTargets** : peut rater des ennemis -> ENEMY-Base
- **Docs/Registry/ non versionne** : versionner ou .gitignore -> a trancher
- **Role de l'agent UnrealClaude** : plugin desactive en 5.9 ; regles « blueprint_query uniquement » et workflow dual-agent a transposer au MCP officiel -> a trancher
- **UpdateLockOnUIIndicator sans garde IsValid(CurrentTarget)** : 124 erreurs/s quand la cible verrouillee meurt (5.7 et 5.9) -> ENEMY-Base, avec le binding OnLockableTargetDied

---

## Notes techniques importantes

- SetStatValue = UNIQUE point de modification stats
- GetStatValue(Name) -> double (Pure) = UNIQUE point de lecture stats
- Variables natives BP_AttributeSet_Base : HealthMax, StaminaMax, ManaMax UNIQUEMENT
- HealthCurrent/StaminaCurrent/ManaCurrent vivent UNIQUEMENT dans StatValues (TMap)
- Guard HealthMax dans SetStatValue : Value -> SET HealthMax natif DIRECTEMENT, sans FMin
- GOTCHA CRITIQUE : FMin(Value, GetStatValue("HealthCurrent")) dans guard HealthMax -> HealthMax = 0
- InitHUD doit recevoir AttributeSetRef en parametre et SET HUD.AttributeSetRef AVANT RefreshAllStats
- HUD_OnStatChanged : appel RefreshAllStats + UpdateStatText
- EssenceValue dans UpdateStatText : Conv_DoubleToInt64 -> Conv_Int64ToString (affichage entier sans decimales)
- CorruptionPercent = GetStatValue("Corruption") / 100 (ProgressBar attend 0..1)
- BP_EssenceDrop = drop passif sol, mort hero. BP_EssenceOrb = drop actif vol, mort ennemi. NE PAS confondre.
- BP_EssenceOrb : utiliser VInterpTo (pas VLerp -- alpha > 1 depasse la cible)
- BP_EssenceOrb : condition arrivee = VSize < ArrivalThreshold (pas >)
- ABP_Manny_Platforming = ABP du HERO (pas ABP_Unarmed)
- SwitchCooldown = dans BP_CombatLockOnComponent UNIQUEMENT
- T3D export = meilleur outil d'audit Blueprint
- search_nodes UnrealClaude : utiliser espaces ("Set Stat Value" pas "SetStatValue")
- add_state MCP AnimGraph = shell corrompu -> creer manuellement
- IA_Look dans PC (pas HeroCharacter)
- LevelMin = 0 dans DT_Combo
- HandleAttack sans parametre ChoosenWeapon
- HC.ChoosenWeapon SUPPRIME -- source unique ComboManager.CurrentWeaponID
- PopulateWeaponSlots lit InventoryComponent.GetWeapons()
- TenaciteEtat heros : base 25, Float dans StatValues
- UnlockDeity : "Set Members in FSoM_DeitySpells" NON "Make FSoM_DeitySpells"
- UnlockDeity Map_Contains : TRUE = deja present -> return
- IsDeityAccessible = Contains(UnlockedSpells) AND NOT Contains(LockedDeities)
- DT_Deities BaseSpells : [0=Attack, 1=Heal, 2=Buff, 3=Debuff]
- Athanor = Salamandre
- Corruption faiblesse 75 = deite la plus utilisee DEPUIS LA DERNIERE PURGE
- BP_CorruptionComponent : NE PAS stocker AttributeSetRef en variable -- recup dynamiquement GetOwner->Cast
- BP_EssenceDrop : StaticMesh NoCollision + bCanBePickedUp Delay 1.5s
- BP_FountainComponent : GetComponentByClass Target = self (la Fontaine, pas le HC)
- BPI_Saveable : GetComponentsByInterface + K2Node_Message = appel interface sans Cast explicite
- LockedDeities sauvegarde (delta) / UnlockedSpells reconstruit depuis DT_Deities au load
- Git : si conflit LFS -> git checkout origin/main -- Docs/ + commit + push --force-with-lease
- Fontaine : bIsActivated=false -> 1ere interaction = regen/save SANS menu. bIsActivated=true -> mini-menu
- Essence = monnaie unique (level up + upgrade magie + purge Corruption) -- tension intentionnelle
- GOTCHA UI Fontaine : SetInputModeUIOnly + SetShowMouseCursor=true OBLIGATOIRES a l'ouverture menu
- GOTCHA UI Fontaine : feedback PointLight doit etre pousse depuis FountainComponent directement a l'activation
- BPI_Interactable : PC.OnInteract utilise GetOverlappingActors(HC) + DoesImplementInterface -- NE PAS caster sur types concrets
- FountainID doit etre renseigne manuellement dans le Details panel de chaque instance BP_Fountain_Actor en niveau
- GOTCHA Lock-On : GetComponentByClass(BP_CombatLockOnComponent) -> sur GetPlayerCharacter(0), PAS GetPlayerController(0)
- GOTCHA Lock-On SelectInitialTarget : bIsDead -> NOT Boolean -> AND.B (filtre vivants uniquement)
- GOTCHA Lock-On : HandleTargetDeath appele uniquement depuis OnLockableTargetDied, jamais depuis SelectInitialTarget
- GOTCHA Lock-On : OnSelfUnlocked DOIT etre binde dans .then de Branch(IsValid(LockOnComp)), en serie avec OnSelfLocked -- jamais dans .else
- GOTCHA Lock-On : SwitchLockOnTarget -- OnLockOnDeactivated AVANT Set CurrentTarget, OnLockOnActivated APRES
- GOTCHA Export Blender : le preset `unreal` de Blender Skills ne regle pas le lissage -> toujours `--set mesh_smooth_type=FACE`
- GOTCHA Persona : le sol de preview suit le bas des bounds (Physics Asset compris), pas z=0 -> un mesh qui flotte en preview peut etre au sol en niveau ; verifier en posant l'acteur
- GOTCHA Export FBX rig Blender : objet armature nomme `Armature` (sinon os racine parasite) + `use_armature_deform_only=False` (sinon root/body non-deform perdus)
- GOTCHA Import FBX Interchange : les materiaux crees sont des instances de FBXLegacyPhongSurfaceMaterial (BC + N, pas d'ORM) -> toujours remplacer par une MI de M_Master_PBR
- GOTCHA UE5.9 : /Engine/EngineMaterials/DefaultTexture et DefaultWhite n'existent plus -> defauts de parametres DefaultDiffuse, FlatNormal, DefaultDiffuse_TC_Masks
- GOTCHA ComfyUI sans interface : Save3DAdvanced/Preview3DAdvanced exigent le navigateur -> SaveGLB ; widgets COMFY_DYNAMICCOMBO_V3 passes en `nom.sousparam` dans le prompt API

---

## Comment demarrer une session

### Session claude.ai
1. Nico dit : "on travaille sur SoM"
2. Lire CLAUDE.md + Journal_Modifications.md
3. Si la session touche un BP specifique : lire son snapshot dans Docs/Blueprints/
4. Resume etat actuel + proposition suite

### Session UnrealClaude
1. Tools -> Claude Assistant -> NOUVELLE session
2. "CONTEXTE : Tu es l'assistant UnrealClaude lance dans UE5.7 depuis 'Tools => Claude Assistant', tu as acces a 28 MCP Tools."
3. DISCOVERY UNIQUEMENT

---

*Derniere mise a jour : 15/12/2026 (migration UE5.9 faite)*
