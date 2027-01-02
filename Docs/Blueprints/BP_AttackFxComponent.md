# BP_AttackFxComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Combat/BP_AttackFxComponent`
**Parent :** ActorComponent (heros, "AttackFx")
**Role :** Effets et mouvement des coups forts.
**Dernier snapshot :** 28/12/2026 -- COMBAT-HitFeel 1d

## Variables
bHook, bHeavy, bDashing (bool) ; DashTime (float) ; WeaponID (name) ; DashVelocity (vector)

## Fonctions
| Nom | Notes |
|---|---|
| OnAttack(StepID, PlayRate) | Cancel puis, si Heavy1, arme les timers selon l'arme (/ PlayRate) |
| StartDash / StartSidestep | Percee (avant) / pas de cote de l'accroche ; deplacement au Tick pendant 0,28 s |
| Impact | 2HSword : onde + StrikeArea(230, tout autour) ; sinon lueur + StrikeArea (hachette 260, une cible ; epee 190) |
| StrikeArea(Reach, MinDot, bSingle) | Ennemis vivants dans le cone -> BP_Weapon_Base.HitTarget |
| NotifyHit(Target) | Si bHook et la cible a BP_HookTargetComponent -> Hook |
| Cancel | Coupe timers et deplacement, desactive la collision de l'arme |

## Dependances
Appele par BP_ComboManagerComponent (OnAttack / Cancel), BP_Weapon_Base (NotifyHit). Appelle BPFL_CombatFX, BP_Weapon_Base, BP_HookTargetComponent.

## Gotchas
- Timings en dur, lies aux montages de Weapons/Animation/Moves : a revoir si une animation change.

## Ajouts 02/01/2027
- Timers des coups lourds cales sur les montages Poids (0,75 / 0,93)
