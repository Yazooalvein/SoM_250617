# BP_SoM_HeroCharacter -- Snapshot

**Path UE5 :** `/Game/Characters/Players/Blueprint/BP_SoM_HeroCharacter`
**Parent :** Character (Blueprint Only)
**Noeuds totaux :** 395
**Dernier snapshot :** 05/06/2026 -- Audit global (composants et EquipWeapon mis a jour le 15/12/2026 -- ART-Hero ; evenements COMBAT-MovementFeel / COMBAT-Block en fin de fichier)

---

## Variables

| Nom | Type | Categorie | Notes |
|---|---|---|---|
| AttributeSetRef | BP_AttributeSet_Base_C* | Stats\|Principals | Reference principale stats |
| StatsDataTable | DataTable* | Stats\|Principals | DT source init stats |
| CurrentWeapon | BP_Weapon_Base_C* | Weapons | Arme physique spawnee |
| bIsDead | bool | Default | |
| bIsInvincible | bool | Default | |
| OnPlayerDeath | Dispatcher | Default | Binde par PC.BeginPlay |
| LastAxisX / LastAxisY | double | Default | Dernier input mouvement |
| ~~bRadialUnlocked~~ | -- | -- | SUPPRIME 16/12/2026 : deblocage = WorldState.UnlockFeature/IsFeatureUnlocked("Radial") (sauvegarde) |
| DashMontage | AnimMontage* | Dash | |
| RollMontage | AnimMontage* | Dash | |
| Has Dashed / Has Rolled / Has Jumped | bool | Dash/Jump | Runtime flags |
| Is Dashing / Is Rolling | bool | Dash | Runtime flags |
| bIsGrounded | bool | Dash | |
| Wall Jump * (4 params), Has Wall Jumped, Has Double Jumped, Delay Between Wall Jumps | -- | Wall Jump | INUTILISES depuis 19/12/2026 (saut mural / double saut supprimes) : a supprimer |
| RollPlayRate / RollIFrameDuration / RollMontageFraction | float | Tuning\|Roulade | 1.28 / 0.3 s / 0.72 (19/12/2026) |
| RunSpeed / SprintSpeed / SprintStaminaPerSecond / bIsSprinting | float / bool | Tuning\|Sprint | 550 / 700 / 8 / etat du sprint |
| Trail Color | LinearColor | Jump Trail | |

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| Add_Main_HUD | -- | -- | Cree + ajoute UI_HUD_Main |
| InitAttributesFromDatatable | -- | -- | Appelle AttributeSet.InitStats |
| EquipWeapon | RowName:FName | -- | Spawn BP + attache a HeroVisual sur DT_Weapons.Socket (22/12/2026) + InventoryComp.AddWeapon + ComboManager.EquipWeapon |
| IsDead | -- | bool | Pure getter bIsDead |
| Move | AxisX:double, AxisY:double | -- | |
| Aim | AxisX:float, AxisY:double | -- | |

**EventGraph :** 11 events, 287 noeuds

## Composants

- CapsuleComponent (root)
- SkeletalMeshComponent Mesh : SKM_Manny_Simple INVISIBLE, porte ABP_Hero (VisibilityBasedAnimTickOption = AlwaysTickPoseAndRefreshBones) -- depuis 15/12/2026
- SkeletalMeshComponent HeroVisual (enfant de Mesh) : SK_Hero, anim class ABP_Hero_RetargetFromParent (retarget a l'execution depuis Mesh) -- 15/12/2026
- CameraBoom (SpringArmComponent ; SocketOffset.Y decale par UI_GameMenu quand le menu est ouvert) -- le composant s'appelle CameraBoom, pas SpringArmComponent
- CameraComponent
- BP_CombatLockOnComponent
- BP_ComboManagerComponent
- BP_MagicComponent
- BP_InventoryComponent
- BP_CorruptionComponent

## Dependances

**Appelle :** BP_AttributeSet_Base, BP_ComboManagerComponent, BP_InventoryComponent, UI_HUD_Main
**Appele par :** BP_SoM_PlayerController (BeginPlay Cast), BP_SoM_GameMode (OnHeroDied)

## Dettes actives

- ~~DiscoveredWeapons par defaut via Details panel~~ : resolu le 19/12/2026 (Sword_01 au BeginPlay de BP_InventoryComponent, liste du Details videe, 2HSword_01 retiree du depart)
- `EquipWeapon` spawn physique = point d'entree unique OK

## Ajouts 15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer

- IA_Dodge (esquive acceptee, apres ConsumeStamina) : ComboManager.CancelCombo + DisableWeaponCollision sur CurrentWeapon si valide
- Gotcha : editer ce BP en DSL avec scope = "EventGraph" (un Edit global casse EquipWeapon)

## Ajouts 15/12/2026 -- COMBAT-DegatsCritique + QA-NettoyagePreBoss1

- Prints retires (DIAG ReceiveDamage, OnLockOnActivated_Handler, SHAKE, InitAttributesFromDatatable)
- IA_Jump : StopJumping dans Canceled ET Completed (avant : instruction apres les blocs de pins, recablee par une reconstruction -> saut casse)

## Ajouts 16/12/2026 -- ENEMY-Boss1

- Composant WorldState (BP_WorldStateComponent, BPI_Saveable) : boss vaincus.
- Fin de ReceiveBeginPlay : si CurrentWeapon invalide -> EquipWeapon("Sword_01") (arme de depart ; le radial reste verrouille tant que WorldState n'a pas "Radial", debloque au ramassage de la hache -> COMBAT-Hache1H).
- L'Edit DSL de BeginPlay a reconstruit tout l'EventGraph (full-rebuild) : saut, esquive, attaques et lock-on reverifies en jeu par Nico le 16/12.

## 17/12/2026 -- QA-DettesC1 (partiel, fiche toujours PERIME)

- IA_Attack_Light / IA_Attack_Heavy (Started) : HandleAttack seulement si not (Is Rolling or Is Dashing) ; avant : Branch sur ComboManager.CanAttack (toujours true, supprime).
- IA_Dodge (roulade au sol) : orientation vers la direction d'input (camera + LastAxisX/Y) si VSize >= 0.1 (avant : < 0.1, condition inversee -> roulade vers la camera en lock-on).
- Dettes : LastAxisX/Y jamais remis a zero au relachement du stick ; montage de roulade sans OnInterrupted (Is Rolling / bIsInvincible restent a true s'il est coupe).

## 17/12/2026 -- HUD-LockOutline
- FollowCamera : PostProcessSettings.WeightedBlendables = MI_PP_LockHalo (poids 1), PostProcessBlendWeight 1 -- halo de la cible verrouillee
- HeroVisual : PAS de CustomDepth (essai stencil 3 abandonne : le masquage du halo se fait par profondeur dans le materiau)

## 19/12/2026 -- COMBAT-MovementFeel
- CharacterMovement : MaxWalkSpeed 550 (RunSpeed), accel 1400, freinage 1800, controle en l'air 0.35
- Evenements : IA_Sprint (Started / Completed / Canceled), StartSprint, StopSprint, SprintTick (timer 0.1 s, ConsumeStamina SprintStaminaPerSecond x 0.1 ; arret si stamina 0 ou vitesse < 10), RollTimers (fin des i-frames puis StopAnimMontage a RollMontageFraction), RollReset (fin de roulade, appele par OnCompleted / OnBlendOut / OnInterrupted et EndRoll)
- StopSprint appele depuis IA_Attack_Light / Heavy, IA_Dodge (apres la consommation de stamina) et ReceiveDamage ; pas depuis le lock-on
- IA_Dodge : le dash aerien exige WorldState.IsFeatureUnlocked("ShadowDash") ; stamina non prelevee si verrouille
- IA_Jump : pas de saut ni de stamina en l'air ; Try Multi Jump = saut simple au sol
- Dettes : variables du saut mural a supprimer ; timers vises sur GetPlayerCharacter(0)

## 19/12/2026 -- COMBAT-Block
- Composant BlockComponent (BP_BlockComponent) ; IA_Block (Started -> StartBlock sauf roulade / dash ; Canceled / Completed -> StopBlock)
- ReceiveDamage : apres bIsInvincible / bIsDead -> ResolveBlock(DamageAmount, Causer, Instigator) ; PV -= FinalDamage ; bBlocked = son d'impact seul ; test de mort sur PV - FinalDamage (bug de mort tardive corrige) dans les deux branches
- IA_Sprint refuse pendant la garde ; IA_Attack_Light / Heavy ignores pendant la garde ; IA_Dodge appelle StopBlock avant StopSprint
- Lock-on : independant de la garde

## Mise a jour 19/12/2026 -- UI-RadialRefacto2
- Nouveau composant **QuickUseComponent** (BP_QuickUseComponent) : UseSlot / quickslots ; appele par PC.ValidateRadial et IA_Quickslot_*
- Fiche toujours PERIME (voir INDEX) : a regenerer depuis le graphe reel

## Mise a jour 20/12/2026 -- SYS-Consumables
- Move : sort sans rien faire si QuickUseComponent.IsBusy() (en plus de Has Wall Jumped)
- QuickUseComponent.CancelItemUse appele dans ReceiveDamage (avant ResolveBlock), IA_Dodge (apres l'acceptation, avant CancelCombo), IA_Attack_Light / IA_Attack_Heavy (apres StopSprint, attaque acceptee)
- EventGraph edite par le serveur en mode reconstruction (evenements Started) : compile OK, a surveiller en jeu
- Fiche toujours PERIME (voir INDEX) : a regenerer depuis le graphe reel

- (20/12/2026, SYS-StatusEffects) composant `StatusEffects` (BP_StatusEffectComponent) + tag Unblockable sur le CDO.

## MAJ 22/12/2026 (SYS-LevelUp / FountainTravel / ZoneLevel)
- Composant ProgressionComponent ; ReceiveDamage : ResolveBlock puis ProgressionComponent.ApplyDefense

## MAJ 23/12/2026 (UI-InteractPrompt)
- Nouveau composant InteractionComponent (BP_InteractionComponent)

## MAJ 23/12/2026 (ANIM-Pass1-Tech)
- Die(DamageSource:Actor) : bIsDead, DisableInput, AM_Death_FallBackward (coup de face ou source invalide) / FallForward (coup de dos), puis FinishDeath
- FinishDeath : Delay 1.8 -> OnPlayerDeath ; ReceiveDamage appelle Die(Causer) dans ses deux branches

## Ajouts 23/12/2026 -- FORGE-Draft

- EquipWeapon : GetEffectiveWeaponData au lieu de DT_Weapons ; niveau transmis au ComboManager

## Ajouts 23/12/2026 -- SYS-TalentTree

- Composant TalentComponent ajoute

## MAJ 24/12/2026 (MAP-Mantis)
- ReceiveDamage (BPI_TakeDamage) : les deux tests de mort sont GetStatValue(HealthCurrent) <= 0 apres SetStatValue (remplace PV - FinalDamage, qui soustrayait deux fois)

## 27/12/2026 -- COMBAT-HitFeel
- Composant HitFeedback ; ReceiveDamage -> PlayHit (bloque et non bloque, coup non mortel) ; si bInterrupt : StopBlock, CancelCombo, DisableWeaponCollision
- HitFeedback.bStaggered bloque IA_Attack_Light / Heavy, IA_Dodge, IA_Block, IA_Jump, IA_Move

## 27/12/2026 -- COMBAT-HitFeel 1c
- Composant ItemProp (sphere, sous HeroVisual, cache) ; IA_Jump refuse si QuickUse.IsBusy ; IA_Block / Dodge / Attack annulent objet et sort

## 28/12/2026 -- Corruption
- Die : CorruptionComponent.TryAwaken d'abord (mort annulee face au Gardien)
- IA_Dodge : TryShadowDash (sprint ou saut) avant la roulade ; dash aerien conditionne a la feature ShadowDash

## 28/12/2026 -- endurance
- IA_Dodge et IA_Jump : seuil StaminaCurrent >= 0,001 (au lieu du cout complet) ; le cout preleve est inchange

## 28/12/2026 -- coup parfait
- PerfectDodgeRecovery (ComboManagerComponent.TryDodgeRecovery), appele au Started d'IA_Dodge avant le test d'endurance

## 29/12/2026
- FollowCamera : MI_PP_LockHalo a poids 0 par defaut (pilote par le PlayerController)
- Composant FallDamage (BP_FallDamageComponent) : degats de chute -- voir sa fiche

## Ajouts 02/01/2027
- HeroVisual = SK_Hero_v0_24 (et non SK_Hero) -- 02/01/2027
- IA_Dodge -> ComboManager.DeferDodge ; ExecuteBufferedDodge lance l'esquive retenue
- Move : sort aussi tant que ComboManager.CurrentAttackMontage joue sur Mesh (ni deplacement ni rotation)
