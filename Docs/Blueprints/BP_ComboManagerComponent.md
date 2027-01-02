# BP_ComboManagerComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Combo/BP_ComboManagerComponent`
**Parent :** ActorComponent
**Dernier snapshot :** 17/12/2026 -- QA-DettesC1 (CanAttack supprime)

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| CurrentWeaponID | FName | Source unique arme equipee |
| CurrentWeaponLevel | int32 | |
| CurrentStepID | FName | Etape combo courante ("Start" = debut de chaine) |
| bIsInComboWindow | bool | |
| bIsAttacking | bool | Coup en cours, fenetre d'enchainement pas encore ouverte (cat. Combo/File) |
| bHasBufferedInput | bool | Un appui attend dans la file |
| BufferedInput | EAttackInputType | Type d'attaque en file (un seul, le dernier gagne) |
| bInPerfectWindow | bool | Fenetre de coup parfait ouverte (cat. Combo/PerfectHit) |
| bBufferedBeforeWindow | bool | Appui deja en file a l'ouverture : pas de coup parfait |
| bNextHitPerfect / bCurrentHitPerfect | bool | Prochain coup / coup en cours parfait (lu par BP_Weapon_Base) |
| PerfectWindowStart / PerfectWindowDuration | float | Debut (temps de jeu) et duree reelle de la fenetre (lus par UI_PerfectHitCue) |
| LastPerfectHitTime | float | Dernier coup parfait (texte "Parfait !") |
| CurrentPlayRate | float | Vitesse du montage en cours (1.25 ou PerfectHitPlayRate) |
| PerfectHitPlayRate | float | 1.4 |
| PerfectHitDamageMultiplier | float | 1.3 -- bonus propre, distinct du critique |
| ComboStepMap | TMap<FName,FComboStep> | |
| NextStepID | FName | non utilise -- dette nettoyage |
| AnimToPlay | FName | non utilise -- dette nettoyage |

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| EquipWeapon | WeaponID:FName, WeaponLevel:int32 | -- | SET CurrentWeaponID -- point d'entree unique |
| InitComboTree | WeaponData:FWeaponData | -- | Peuple ComboStepMap depuis DT_Combo |
| HandleAttack | AttackType:EAttackInputType | -- | bIsAttacking + fenetre parfaite (sans appui en file avant) -> coup parfait immediat ; bIsAttacking -> met en file ; sinon etape suivante ; fin de chaine -> ResetCombo + relance depuis Start ; le blocage pendant roulade/dash est fait par le heros avant l'appel |
| PlayAttackMontage | StepID:FName | -- | bIsAttacking = true, CurrentPlayRate = 1.25 ou PerfectHitPlayRate, bCurrentHitPerfect = bNextHitPerfect, timer ResetCombo = longueur / CurrentPlayRate |
| OpenPerfectWindow | Duration:float | Appele par ANS_PerfectWindow (debut) : ouvre la fenetre, note bBufferedBeforeWindow, duree / CurrentPlayRate |
| ClosePerfectWindow | -- | Fin de ANS_PerfectWindow |
| OnComboWindow | -- | -- | Appele par AN_ComboWindow : bIsAttacking = false, lance le coup en file |
| CancelCombo | -- | -- | Esquive : vide la file, ClearTimer ResetCombo, ResetCombo |
| ResetCombo | -- | -- | Start, bIsAttacking = false ; si appui en file -> HandleAttack (repli des coups sans repere) |
| UpgradeWeaponLevel | NewLevel:int32 | -- | |
| RotateTowardLockTarget | -- | -- | |
| GetOwningMesh | -- | AnimInstance* | |
| GetBP_CombatLockOnComponent | -- | BP_CombatLockOnComponent_C* | |

## Intentions et gotchas

- File des coups style Dark Souls : un appui pendant un coup ne coupe pas le coup ; seule l'esquive coupe (CancelCombo)
- Le moment d'enchainement vit dans le montage (notify AN_ComboWindow, 65 % des coups legers) : se regle a l'oeil, pas dans le code
- Coups sans AN_ComboWindow (lourds) : l'enchainement se fait en fin de montage via ResetCombo
- Coup parfait : fenetre ANS_PerfectWindow (finit sur ComboWindow) ; ResetCombo ne vide pas bNextHitPerfect (un coup parfait en fin de chaine relance la chaine avec le bonus) ; CancelCombo le vide

## Dependances

**Appelle :** BP_CombatLockOnComponent, DT_Combo_Sword
**Appele par :** BP_SoM_HeroCharacter (EquipWeapon, HandleAttack, CancelCombo sur IA_Dodge), AN_ComboWindow (OnComboWindow), ANS_PerfectWindow (Open/ClosePerfectWindow) ; lu par BP_Weapon_Base et UI_PerfectHitCue
**BPI_Saveable :** oui -- SaveData ecrit CurrentWeaponID/Level ; LoadData : si CurrentWeaponID de la save != None -> GetOwner -> cast HC -> HC.EquipWeapon(ID) (spawn, main, combo, posture ; 16/12/2026, avant : combo seul, l'epee de depart restait en main). CurrentWeaponLevel de la save non relu (niveau = DT_Weapons en C1)

## Dettes actives

- `NextStepID` et `AnimToPlay` non utilises -> supprimer jalon nettoyage
- Bonus coup parfait en variables (pas en stats) -> talents C2
- LevelMin = 0 dans DT_Combo (regle permanente)

## Ajouts 15/12/2026 -- COMBAT-DegatsCritique + QA-NettoyagePreBoss1

- Variable LastCritHitTime (float, -100) : ecrite par BP_Weapon_Base sur critique, lue par UI_PerfectHitCue
- NextStepID et AnimToPlay supprimees

## Ajouts 16/12/2026 -- Motion Warping

- RotateTowardLockTarget : si cible de lock-on -> owner.bUseControllerRotationYaw = false + MotionWarping.AddOrUpdateWarpTargetFromLocation("AttackTarget", cible) ; sinon RemoveWarpTarget. La rotation se fait pendant la piste Warp (AnimNotifyState_MotionWarping, rotation seule, 0 -> 30 % du montage) des 7 montages d'attaque.
- ResetCombo : si lock-on actif -> bUseControllerRotationYaw = true (le heros suit de nouveau la camera).
- Verifie en PIE : heros tourne de 90 a 0 deg en ~0.4 s vers la cible au lieu d'un claquement.

## 17/12/2026 -- QA-DettesC1

- Variable CanAttack supprimee (toujours true) : retiree de EquipWeapon, ResetCombo et HandleAttack (le `elif CanAttack` devient `else`). Le heros bloque IA_Attack_Light/Heavy pendant roulade/dash (Is Rolling / Is Dashing).

## Ajout 22/12/2026
- Dispatcher OnWeaponChanged : appele en fin de EquipWeapon (HUD : image d'arme et anneau d'XP)

## Ajouts 23/12/2026 -- FORGE-Draft

- UpgradeWeaponLevel supprimee (jamais appelee) ; EquipWeapon recoit le vrai niveau (GetWeaponLevel)

## Ajouts 23/12/2026 -- SYS-TalentTree

- PlayAttackMontage : vitesse = base x PlayRateMult du coup x (1 + bonus AttackSpeed)
- HandleAttack : coup suivant exige dans ComboStepMap ; LevelMin >= 2 exige le noeud Combo

## Ajouts 28/12/2026 -- COMBAT-HitFeel 1d

- Appelle BP_AttackFxComponent.OnAttack au lancement d'un coup et Cancel a l'annulation

## 28/12/2026 -- endurance
- StaminaCostLight 10 / StaminaCostHeavy 20 ; HandleAttack : l'etape suivante ne part que si StaminaCurrent > 0 (ConsumeStamina), sinon ResetCombo ; un appui mis en file ne paie qu'au moment ou le coup part

## 28/12/2026 -- coup parfait : recharge et surbrillance
- Variables : RecoveryRatio 0,3, RecoverableStamina, LastRecoverTime (lu par le HUD), InstantParfait (Map montage -> instant), LueurDebut, LueurMontage, LueurMID
- RecoverPerfect (rend si >= 1) ; TryDodgeRecovery (fenetre ouverte, pas d'appui anterieur) ; DemarrerLueur / MajLueur (timer 0,015) / ArreterLueur ; FlashPerfect = son seul
- PlayAttackMontage appelle DemarrerLueur ; ResetCombo et ClosePerfectWindow (seulement si fenetre ouverte) effacent la remanence
- Surbrillance = M_Eclat_Parfait en overlay (parametre Plein) sur les StaticMesh de l'arme
- Gotcha : InstantParfait est releve des notifies ANS_PerfectWindow ; a regenerer si un montage change

## Ajouts 02/01/2027 -- ANIM-Pass1-Hero etape A (priment sur les valeurs plus haut)
- Vitesse de base 1.0 (au lieu de 1.25), PerfectHitPlayRate 1.12 (au lieu de 1.4)
- CurrentAttackMontage ; DodgeLock (Map par montage) ; DeferDodge / ReleaseDodge : esquive engagee, mise en attente puis relachee
