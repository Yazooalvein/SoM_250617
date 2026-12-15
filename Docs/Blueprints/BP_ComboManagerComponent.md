# BP_ComboManagerComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Combo/BP_ComboManagerComponent`
**Parent :** ActorComponent
**Dernier snapshot :** 15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| CurrentWeaponID | FName | Source unique arme equipee |
| CurrentWeaponLevel | int32 | |
| CurrentStepID | FName | Etape combo courante ("Start" = debut de chaine) |
| CanAttack | bool | Jamais mis a false aujourd'hui |
| bIsInComboWindow | bool | |
| bIsAttacking | bool | Coup en cours, fenetre d'enchainement pas encore ouverte (cat. Combo/File) |
| bHasBufferedInput | bool | Un appui attend dans la file |
| BufferedInput | EAttackInputType | Type d'attaque en file (un seul, le dernier gagne) |
| ComboStepMap | TMap<FName,FComboStep> | |
| NextStepID | FName | non utilise -- dette nettoyage |
| AnimToPlay | FName | non utilise -- dette nettoyage |

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| EquipWeapon | WeaponID:FName, WeaponLevel:int32 | -- | SET CurrentWeaponID -- point d'entree unique |
| InitComboTree | WeaponData:FWeaponData | -- | Peuple ComboStepMap depuis DT_Combo |
| HandleAttack | AttackType:EAttackInputType | -- | bIsAttacking -> met en file ; sinon etape suivante ; fin de chaine -> ResetCombo + relance depuis Start |
| PlayAttackMontage | StepID:FName | -- | bIsAttacking = true, Montage_Play 1.25, timer ResetCombo = longueur / 1.25 |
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
- Base du futur COMBAT-PerfectHit (fenetre courte autour de ComboWindow)

## Dependances

**Appelle :** BP_CombatLockOnComponent, DT_Combo_Sword
**Appele par :** BP_SoM_HeroCharacter (EquipWeapon, HandleAttack, CancelCombo sur IA_Dodge), AN_ComboWindow (OnComboWindow)
**BPI_Saveable :** oui -- SaveData/LoadData implementes

## Dettes actives

- `NextStepID` et `AnimToPlay` non utilises -> supprimer jalon nettoyage
- `CanAttack` jamais mis a false : a clarifier ou supprimer
- LevelMin = 0 dans DT_Combo (regle permanente)
