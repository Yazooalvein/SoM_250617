# BP_EnemySpawnPoint -- Snapshot

**Role** : Point d'apparition d'un ennemi normal ; le fait reapparaitre a chaque remise a zero du monde (repos a la fontaine, mort du heros, Reprendre).
**Path UE5** : /Game/Characters/Enemies/Blueprints/BP_EnemySpawnPoint
**Parent** : Actor
**Jalon** : MAP-C1Level (16/12/2026, cree)

---

## Composants et variables

| Nom | Type | Notes |
|---|---|---|
| Direction / Icone | ArrowComponent / BillboardComponent | Reperes editeur |
| EnemyClass | Classe BP_Enemy_Base | Instance Editable (cat. Spawn) |
| EnemyLevel | int (1) | Instance Editable, passe a la creation (Expose on Spawn de BP_Enemy_Base) |
| SpawnedEnemy | BP_Enemy_Base | Ennemi vivant de ce point |

## Events

| Nom | Role |
|---|---|
| BeginPlay | Bind GameMode.OnWorldReset -> RespawnEnemy ; SpawnEnemy |
| RespawnEnemy | Detruit SpawnedEnemy s'il existe, puis SpawnEnemy |
| SpawnEnemy | Si IsValidClass(EnemyClass) : SpawnActor (AdjustIfPossibleButAlwaysSpawn, transform du point, EnemyLevel) -> SpawnedEnemy |

## Intentions et gotchas

- Les boss ne passent PAS par ce point (etat dans WorldState.DefeatedBossIDs)
- Poser le point a la hauteur du centre de la capsule (Lapyn : Z 60)
- Au Reprendre, l'ennemi est cree au BeginPlay puis recree 0.1 s plus tard (ApplyLoadedSave) : sans effet visible

## Dependances

- **Ecoute** : BP_SoM_GameMode.OnWorldReset
- **Cree** : toute classe enfant de BP_Enemy_Base
