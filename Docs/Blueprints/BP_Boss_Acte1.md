# BP_Boss_Fauve / BP_Boss_Artificier / BP_Boss_Gardien + BP_GroundAOE -- Snapshot

**Jalon** : ENEMY-Acte1 (26/12/2026). Generes par Outils/boss_acte1.py, boss_zone_sol.py, placement_boss.py. Niveaux revus le 27/12/2026.

## Boss (/Game/Characters/Enemies/Boss/, parent BP_Enemy_Boss_Base, copies de BP_Enemy_Boss1)
| Boss | Niv. | BossID | Carte | Attaques (phase 2 en plus) |
|---|---|---|---|---|
| Fauve (x1.4) | 17 | Boss_Fauve | SL_C4a, fontaine F_C4a | Griffes, Bond, Charge (+ Rugissement) |
| Artificier (x1.1) | 20 | Boss_Artificier | SL_C4b | Sabre, Bombes, Assaut (+ Drone niv. 19, 30 s) |
| Gardien (x2.5) | 9 | Boss_Gardien | SL_C2b | Entaille, Frappe, Charge (+ Tourbillon, Cristaux) |

- Fonctions ajoutees : PoserZone, Charger, AppelerDrone (Artificier). Evenements : SweepHit, LeapTakeoff, LeapImpact, Charge, Zones, Drone
- Les fonctions heritees de la copie (SpawnShard...) restent presentes et inutilisees

## BP_GroundAOE (/Game/Characters/Enemies/Patterns/Attacks/)
- Damage / Radius / WarnTime / bBombe poses par le lanceur apres SpawnActor (BeginPlay attend 0.05 s)
- COMBAT-HitFeel (27/12) : onde SpawnShockwave a l'explosion ; boss : onde dans DoLeapImpact, arc SpawnSweepArc dans DoSweepHit
- Disque M_ZoneSol ; la bombe tombe pendant l'annonce ; degats si le heros est a moins de Radius (et 250 en Z)

## Gotchas
- DSL : Write sur un evenement d'interface existant cree un doublon -> Read puis Edit
- DSL : sur une fonction de composant, passer les broches par nom (:`self`, :`bNewVisibility`)
- SpawnActor d'un BP_Enemy_* : la broche EnemyLevel (Expose on Spawn) se passe par nom

## Gardien : eveil du heros (28/12/2026)
- OnPhaseChanged (50 %) : si heros non eveille -> onde, timer CoupInevitable (1 s) : onde sur le heros, PV 0, Die -> intercepte par CorruptionComponent.TryAwaken

## Ajouts 29/12/2026 -- Gardien
- PoserAlerte(Annonce) : disque LeapImpactRadius au pied du boss, Damage 0 (BP_GroundAOE : Damage 0 = visuel seul)
- Notifs AlerteFrappe / AlerteTourbillon a 0,02 s (AM_B_Boss2_Frappe / Tourbillon)
