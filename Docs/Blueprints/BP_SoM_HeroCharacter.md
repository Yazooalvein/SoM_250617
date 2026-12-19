# BP_SoM_HeroCharacter -- Snapshot

**Path UE5 :** `/Game/Characters/Players/Blueprint/BP_SoM_HeroCharacter`
**Parent :** Character (Blueprint Only)
**Noeuds totaux :** 395
**Dernier snapshot :** 05/06/2026 -- Audit global (composants et EquipWeapon mis a jour le 15/12/2026 -- ART-Hero)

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
| Wall Jump * (4 params) | double | Wall Jump | Params mecanique wall jump |
| Trail Color | LinearColor | Jump Trail | |

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| Add_Main_HUD | -- | -- | Cree + ajoute UI_HUD_Main |
| InitAttributesFromDatatable | -- | -- | Appelle AttributeSet.InitStats |
| EquipWeapon | RowName:FName | -- | Spawn BP + attache a HeroVisual socket HandGrip_R (15/12/2026) + InventoryComp.AddWeapon + ComboManager.EquipWeapon |
| IsDead | -- | bool | Pure getter bIsDead |
| Move | AxisX:double, AxisY:double | -- | |
| Aim | AxisX:float, AxisY:double | -- | |

**EventGraph :** 11 events, 287 noeuds

## Composants

- CapsuleComponent (root)
- SkeletalMeshComponent Mesh : SKM_Manny_Simple INVISIBLE, porte ABP_Manny_Platforming (VisibilityBasedAnimTickOption = AlwaysTickPoseAndRefreshBones) -- depuis 15/12/2026
- SkeletalMeshComponent HeroVisual (enfant de Mesh) : SK_Hero, anim class ABP_Hero_RetargetFromParent (retarget a l'execution depuis Mesh) -- 15/12/2026
- SpringArmComponent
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
