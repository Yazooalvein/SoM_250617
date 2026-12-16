# BP_WorldStateComponent -- Snapshot

**Role** : Etat du monde persistant porte par le heros. C1 : boss vaincus.
**Path UE5** : /Game/Systems/World/BP_WorldStateComponent
**Type** : ActorComponent, sur BP_SoM_HeroCharacter (composant "WorldState")
**Interfaces** : BPI_Saveable
**Jalon** : ENEMY-Boss1 (16/12/2026, cree)

---

| Nom | Role |
|---|---|
| DefeatedBossIDs | Array Name -- source unique des boss vaincus |
| MarkBossDefeated(BossID) | Array_AddUnique |
| IsBossDefeated(BossID) -> bDefeated | Array_Contains (impure : le drapeau pure n'est pas reglable via MCP) |
| SaveData / LoadData | BP_SaveGame_SoM.DefeatedBossIDs |

## Intentions

- Accueillera les autres etats du monde (coffres, portes, evenements narratifs) plutot que de les mettre dans HC.
- Lu par les boss via GetComponentByClass sur le heros (pas de cast).

## Dependances

- **Appele par** : BP_Enemy_Boss_Base (BeginPlay : IsBossDefeated ; KillMeNow : MarkBossDefeated), GameMode (BPI_Saveable)
