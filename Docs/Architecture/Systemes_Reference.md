# Reference systemes -- Shadow of Mana

Detail des systemes valides et regles/gotchas Blueprint. Extrait de CLAUDE.md le 15/12/2026 (contenu inchange).
A lire quand un jalon touche le systeme concerne ; la fiche Docs/Blueprints/[BP].md et le graphe reel completent.
A maintenir : ajouter ici les gotchas decouverts (CLAUDE.md ne garde que les regles transverses).

---

## Systemes (etat valide)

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
- ~~Dette GetLockMesh / cast BP_Enemy_Base~~ : cast supprime 15/12/2026 ; GetLockMeshes ajoute 17/12/2026
- Halo de lock (HUD-LockOutline, 17/12/2026) : BPI_Lockable.GetLockMeshes (meshes + stencil 1 ennemi / 2 autre) -> PC.SetLockHighlight (CustomDepth + stencil) sur OnLockOnActivated/Deactivated, HighlightedTarget ; post-process MI_PP_LockHalo sur FollowCamera ; halo masque par profondeur (tout ce qui est devant, murs compris) ; point de lock masque (bShowLockDot)
- GOTCHA : HandleTargetDeath (re-selection apres mort) envoie OnLockOnActivated SANS OnLockOnDeactivated -> tout ce qui s'allume sur la cible doit memoriser la cible precedente pour l'eteindre
- GOTCHA materiau Custom : SceneTextureLookup(uv, id) ne marche que si un noeud SceneTexture du meme id est present et cable dans le graphe (entree factice x 0) ; ids : 1 SceneDepth, 13 CustomDepth, 25 CustomStencil

### Save System -- VALIDE PIE (03/06/2026)
- BPI_Saveable : interface SaveData(SaveGame) + LoadData(SaveGame) -- Content/Systems/Save/
- BP_SaveGame_SoM : conteneur pur, extends SaveGame. Variables : ActivatedFountains (TArray<FName>) ajoutee UI-FountainMenu
- BPI_Saveable sur : BP_InventoryComponent, BP_ComboManagerComponent, BP_MagicComponent, BP_AttributeSet_Base, BP_FountainComponent, BP_WorldStateComponent (boss vaincus, 16/12/2026)
- HP/ST/MP non persistees -- restaurees a max au load via GetStatValue(Max)
- Voir Docs/Architecture/SaveSystem.md

### Boss -- ENEMY-Boss1 VALIDE PIE (16/12/2026)
- BP_Enemy_Boss_Base (enfant de BP_Enemy_Base) : StartEncounter (trigger d'arene ou 1er coup) / EndEncounter, phase 2 a Phase2Threshold, mort = montage complet puis parent.KillMeNow, reset complet a OnPlayerDied
- BP_EnemyPatternComponent (ex-BP_BossPatternComponent, ENEMY-Types) : Patterns (S_EnemyPattern) passes par Init depuis la variable d'acteur ; BTTask_RunEnemyPattern ; degats par AN_EnemyEvent -> BPI_EnemyEvents.HandleBossEvent ; rotation reduite pendant l'attaque = AttackTurnRate du composant (25 pour le boss, -1 = inchange)

### Mobs a plusieurs attaques -- ENEMY-Types VALIDE PIE (17/12/2026)
- Meme systeme que le boss : composant EnemyPatterns + variable Patterns sur l'enfant, Init au BeginPlay, BPI_EnemyEvents implemente, BehaviorTree = BT_Enemy_Patterns (aggro, MoveTo par pas de 0.8 s, retour au point d'apparition)
- Acteurs d'attaque generiques : BP_SporeCloud (ApplyToTarget = point unique, futur Poison), BP_EnemyProjectile_Homing
- Vol : BP_FlyingComponent (Flying + contrainte de plan horizontal + altitude par rayon) ; Land a la mort
- Gotcha DSL : un appel sur une autre cible avec autant d'arguments que d'entrees non-self prend self implicitement (ex. K2_SetWorldLocation capsule vec sweep -> passer aussi bTeleport) ; sorties multiples = (.OutHit _x) / (.ReturnValue _x)
- Gotcha : RenameGraph sur une fonction d'interface laisse les evenements des implementeurs orphelins (Missing Event)
- Combat tutoriel : bHeroCannotDie -> SetStatBounds(HealthCurrent, 1, HealthMax) ; BP_NPC_Pretresse soigne via BP_Spell_Heal
- Gotcha : reglage d'un composant herite pour un enfant = get_object_for_blueprint(data, enfant), jamais get_object (ecrit sur le parent)
- Gotcha : StopPattern garde par bIsRunning, sinon l'abort BT tardif coupe le montage de mort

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
- HC : Die(DamageSource) : bIsDead=true -> DisableInput -> AM_Death_FallForward / FallBackward -> FinishDeath : Delay(1.8s) -> Call OnPlayerDeath (PC arrete le montage sous le fondu) -- 23/12/2026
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
- ABP actif : ABP_Hero (pas ABP_Unarmed)
- Mesh : Meshy_AI_Crimson_Scarf_Adventu_0513214252_texture
- Rotation Rate Z = -1

### Camera -- VALIDE PIE (17/05/2026)
- SpringArm : 350, Z 60, Lag 8 -- IA_Look dans PC -- UpdateLockOnRotation V2

### Combat -- VALIDE PIE (29/05/2026)
- BP_ComboManagerComponent : TMap<Name, FComboStep>, InitComboTree, HandleAttack, EquipWeapon
- Blocage des attaques : HC.IA_Attack_Light/Heavy testent not (Is Rolling or Is Dashing) -- CanAttack supprime le 17/12/2026 (toujours true)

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

## Regles et gotchas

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
- ABP_Hero = ABP du HERO (pas ABP_Unarmed)
- SwitchCooldown = dans BP_CombatLockOnComponent UNIQUEMENT
- Lecture Blueprint : BlueprintDslToolset.Read (parametre assetPath, scope = nom de graphe/fonction) -- remplace l'export T3D
- DSL : (range stop) est exclusif -> parcourir un tableau = (range (Array_Length X)) ; (range (- Length 1)) saute le dernier element (bug des Eclats 17/12/2026). Une condition de Tick qui coupe tout pendant la roulade coupe aussi le HUD (point de lock fige, 17/12/2026)
- AnimGraph via MCP UE5.9 : AnimBlueprintDslToolset (ecriture transactionnelle) ; l'ancien add_state UnrealClaude produisait des shells corrompus -- tester sur copie d'abord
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
