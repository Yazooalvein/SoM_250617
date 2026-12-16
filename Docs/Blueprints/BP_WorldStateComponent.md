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

## Mise a jour 16/12/2026 -- UI-RadialRefacto
- Variable UnlockedFeatures (Array of Name), sauvegardee dans BP_SaveGame_SoM.UnlockedFeatures (SaveData/LoadData)
- UnlockFeature(FeatureID) = seul point d'ecriture ; IsFeatureUnlocked(FeatureID) (pure)
- Usage : "Radial" (debloque par BP_WeaponPickup de la hache et BP_Debug_UnlockDeity ; lu par PC.OpenRadial)

## Mise a jour 16/12/2026 -- MAP-C1Level

- Dispatcher **OnBossDefeated(BossID)** : envoye par MarkBossDefeated ; ecoute par BP_Fountain_Actor (fontaine contextuelle)
