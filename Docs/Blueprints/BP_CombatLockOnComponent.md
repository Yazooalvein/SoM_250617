# BP_CombatLockOnComponent -- Snapshot

**Role** : Gestion complete du systeme lock-on. Detecte, selectionne, maintient et desactive le ciblage d'un ennemi.
**Path UE5** : /Game/Systems/LockOn/BP_CombatLockOnComponent
**Type** : ActorComponent Blueprint
**Jalon** : ENEMY-Base (15/12/2026)

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| bisLockOnActive | bool | true = lock actif |
| CurrentTarget | Actor ref | Cible actuellement lockee (null si inactif) |
| AvailableTargets | Array<Actor> | Liste des cibles valides dans le rayon |
| LockOnRange | float | Rayon de detection et de maintien |
| SwitchCooldown | float | Delai entre deux switches de cible |
| OnLockOnActivated | Dispatcher | Notifie quand le lock s'active |
| OnLockOnDeactivated | Dispatcher | Notifie quand le lock se desactive |

---

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| ActivateLockOn | - | - | DetectAvailableTargets -> SelectInitialTarget -> Branch IsValid(CurrentTarget) -> SET bisLockOnActive=true -> DoesImplementInterface check -> Call OnLockOnActivated |
| DeactivateLockOn | - | - | SET bisLockOnActive=false -> Call OnLockOnDeactivated (toujours) -> SET CurrentTarget=null |
| DetectAvailableTargets | - | - | Clear AvailableTargets -> SphereOverlap(ObjectTypeQuery3) -> ForEachLoop -> IsValid AND DoesImplementInterface(BPI_Lockable) -> Message IsDeadOrDestroyed -> Branch(NOT bIsDead) -> Array_Add |
| SelectInitialTarget | - | - | Branch(Length > 0) -> ForEachLoop -> IsValid AVANT Message IsDeadOrDestroyed -> NOT bIsDead -> update BestTarget par distance -> SET CurrentTarget=BestTarget |
| SwitchLockOnTarget | Direction : float | - | Trouve la prochaine cible dans la direction (gauche/droite) avec SwitchCooldown |
| HandleTargetDeath | - | - | CurrentTarget mort -> DetectAvailableTargets -> si cibles disponibles : SelectInitialTarget, sinon : DeactivateLockOn |
| GetCurrentLockOnTarget | - | CurrentTarget : Actor | Getter pure |

---

## Event Tick

```
bisLockOnActive
  -> NOT IsValid(CurrentTarget)            : HandleTargetDeath
  -> sinon Message IsDeadOrDestroyed
       -> mort                             : HandleTargetDeath
       -> distance > LockOnRange           : DeactivateLockOn
```
C'est le Tick qui detecte la mort de la cible (pas de binding OnLockableTargetDied) : la mort de l'ennemi est visible une frame avant sa destruction (SetLifeSpan 0.1).

---

## Dependances

- **Utilise** : BPI_Lockable (DoesImplementInterface + Message IsDeadOrDestroyed + Message OnLockableTargetDied)
- **Dispatchers ecoutes par** : BP_Enemy_Base (OnLockOnActivated -> OnSelfLocked, OnLockOnDeactivated -> OnSelfUnlocked)
- **Appele par** : BP_SoM_PlayerController (via GetBP_CombatLockOnComponent accessor)
- **Sur** : BP_SoM_HeroCharacter

---

## Gotchas

- GetComponentByClass(BP_CombatLockOnComponent) -> cible = GetPlayerCharacter(0), PAS GetPlayerController(0)
- SelectInitialTarget : bIsDead output -> NOT Boolean -> AND.B (filtre vivants uniquement)
- HandleTargetDeath NE DOIT PAS etre appele depuis SelectInitialTarget directement -- uniquement depuis le Tick (cible morte ou invalide)
- IsValid(cible) AVANT tout message BPI_Lockable : sinon erreur "pending kill" a chaque frame (bug corrige le 15/12/2026)

---

## Dettes actives

- ObjectTypeQuery3 dans DetectAvailableTargets : probablement Pawn et non PhysicsBody, a verifier

---

*Dernier snapshot : 15/12/2026 -- ENEMY-Base*
