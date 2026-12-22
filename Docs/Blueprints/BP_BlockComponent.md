# BP_BlockComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Combat/BP_BlockComponent`
**Parent :** ActorComponent -- porte par BP_SoM_HeroCharacter (variable BlockComponent)
**Dernier snapshot :** 19/12/2026 -- COMBAT-Block (VALIDE PIE)

## Role
Etat et resolution de la garde du heros (hors HC, pattern etat metier). Pas de BPI_Saveable : etat transitoire.

## Variables
| Nom | Type | Defaut | Role |
|---|---|---|---|
| bIsBlocking / bGuardBroken | bool | false | etat de garde |
| BlockArcDegrees | float | 120 | arc frontal protege |
| BlockMoveSpeed | float | 220 | vitesse de marche gardee |
| StaminaCostRatio | float | 1.5 | coup evitant X % des PV max coute X % x ratio de la stamina max |
| GuardBreakDuration | float | 1.0 | duree d'indisponibilite apres rupture |
| AbsorptionBase1H / 2H | float | 0.6 / 0.45 | absorption de base (2H non lue) |
| AbsorptionPerLevel / Min / Max | float | 0.03 / 0.2 / 0.9 | absorption = clamp(base + par niveau x (HeroLevel - 1)) |
| HeroLevel | int | 1 | PROVISOIRE (pas de stat de niveau ; niveau du mob fixe a 1) |

## Fonctions
- StartBlock : refuse si bGuardBroken ou heros mort ; bIsBlocking = true, StopSprint, MaxWalkSpeed = BlockMoveSpeed
- StopBlock : bIsBlocking = false, MaxWalkSpeed = RunSpeed
- ResolveBlock(Damage, Causer, Instigator) -> FinalDamage, bBlocked, bBroken : garde levee ET pas de tag Unblockable sur Causer ET Instigator dans l'arc ; cout = Damage / HealthMax x StaminaMax x StaminaCostRatio ; stamina < cout -> garde brisee (degats complets, timer ClearGuardBreak) ; sinon ConsumeStamina et FinalDamage = Damage x (1 - absorption)
- ClearGuardBreak (evenement) : bGuardBroken = false

## Dependances
- Appele par : BP_SoM_HeroCharacter (IA_Block, ReceiveDamage, IA_Dodge, IA_Sprint, IA_Attack_*)
- Appelle : HC (StopSprint, AttributeSetRef, RunSpeed, bIsDead), BP_AttributeSet_Base (GetStatValue, ConsumeStamina)

## Dettes
Voir Dettes.md section COMBAT-Block (HeroLevel, 2M, DT_Weapons, pose de garde, regen stamina).

## MAJ 22/12/2026 (SYS-LevelUp / FountainTravel / ZoneLevel)
- GetLevelDelta(Attacker) = niveau heros - EnemyLevel (0 si pas un BP_Enemy_Base), utilise par ResolveBlock ; variable HeroLevel provisoire supprimee
