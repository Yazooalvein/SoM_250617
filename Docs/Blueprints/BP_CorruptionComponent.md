# BP_CorruptionComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Corruption/BP_CorruptionComponent`
**Parent :** ActorComponent
**Dernier snapshot :** 28/12/2026 -- lot 2 Corruption

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| DeityUsageMap | TMap<FName,int32> | Usages par deite depuis derniere purge |

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| InitCorruption | -- | -- | |
| TrackDeityUsage | DeityName:FName | -- | Incremente Map + Corruption +5 via SetStatValue |
| GetWeakDeity | -- | FName | Deite la plus utilisee depuis derniere purge |
| PurgeCorruption | CostAmount:double | -- | SetStatValue(Corruption,0) + Map_Clear(DeityUsageMap) |

## Dependances

**Appelle :** BP_AttributeSet_Base (SetStatValue -- recup dynamique GetOwner->Cast, jamais variable stockee)
**Appele par :** BP_MagicComponent (TrackDeityUsage apres CastSpell), BP_SoM_GameMode (PurgeCorruption via Se reposer fontaine)

## Notes techniques

- NE PAS stocker AttributeSetRef en variable -- recup dynamiquement GetOwner->Cast a chaque appel
- Corruption faiblesse 75 = deite la plus utilisee DEPUIS LA DERNIERE PURGE (pas depuis debut partie)
- Phase 1 plafond 50 (bCorruptionUnlocked=false) / Phase 2 plafond 100 (bCorruptionUnlocked=true)
- +5 Corruption par sort = POC C1 -- calibrage SESSION-Economie

## Eveil et dash d'ombre (28/12/2026)
- Variables : Burst, Visual, DashTime, DashDuration (float), DashDir (Vector), DashHit (acteurs), bShadowDashing, bAirDashUsed, bAwakening, bAwakenDash (bool), Overlay (MID)
- Tick -> UpdateEffects : avance du dash (1650 cm/s), DashDamage, voile (1 pendant dash / eveil, 0.45 si eveille et Corruption >= 25)
- IsAwakened (feature ShadowDash), GardienActif, TryAwaken -> AwakenRise -> AwakenStand -> AwakenStrike -> AwakenEnd
- TryShadowDash(Direction, bSprint) -> BeginDash ; EndShadowDash ; DashDamage (Attaque, ou 10 % vie max au reveil, une fois par ennemi)
- Pendant le dash : invincible, gravite 0, capsule ignore ECC_Pawn
- Appele par HC (event Die, IA_Dodge) ; appelle WorldState, GameMode.AutoSave, ComboManager.CancelCombo, BPFL_CombatFX, BPI_TakeDamage
- Sauvegarde ou le Gardien est deja vaincu : eveil impossible

## 30/12/2026 -- cinematique de l'eveil
- CineDebut / CineFin / CinePlan (camera placee par rapport a l'axe heros -> boss), UI masquee, patterns et IA du boss arretes
- AwakenRise (AM_Cine_ReleveDos) -> AwakenStand -> AwakenStrike (saut) -> AwakenHold (temps quasi fige) -> AwakenLeap (BeginDash) -> AwakenEnd
- BeginDash joue AM_Cine_Dash au rythme 0.8 / duree. Pas de saut de cinematique possible.
