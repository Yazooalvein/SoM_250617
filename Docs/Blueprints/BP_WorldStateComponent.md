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

## Mise a jour 19/12/2026 -- SYS-FixSaveFontaines

- Variable **ActivatedFountainIDs** (Array Name, categorie Progression monde) : source unique des fontaines activees
- **MarkFountainActivated(FountainID)** : Array_AddUnique, seul point d'ecriture ; appele par GameMode.ActivateFountain AVANT CollectSaveData
- **IsFountainActivated(FountainID)** -> bActivated : Array_Contains (impure) ; lu par BP_FountainComponent.RefreshFromWorldState
- **GetActivatedFountains()** -> Array Name : lecture pour la future teleportation entre fontaines (SYS-FountainTravel)
- SaveData : SaveGame.ActivatedFountains = ActivatedFountainIDs (REMPLACE, liste complete) ; LoadData : l'inverse
- Gotcha : le champ BP_SaveGame_SoM.ActivatedFountains existait deja ; plus aucun autre code n'y ecrit

## Mise a jour 20/12/2026 -- SYS-Shortcuts

- Variable **OpenedShortcutIDs** (Array Name, categorie Progression monde) : source unique des raccourcis ouverts
- **MarkShortcutOpened(ShortcutID)** : Array_AddUnique, seul point d'ecriture ; appele par BP_Shortcut_Base.Interact (cote autorise)
- **IsShortcutOpened(ShortcutID)** -> bOpened : Array_Contains ; lu par BP_Shortcut_Base.RefreshFromWorldState
- **GetOpenedShortcuts()** -> Array Name : lecture (futurs raccourcis magiques, UI de carte)
- SaveData : SaveGame.OpenedShortcuts = OpenedShortcutIDs (REMPLACE) ; LoadData : l'inverse ; champ BP_SaveGame_SoM.OpenedShortcuts (Array Name) cree par ce jalon

## Mise a jour 21/12/2026 -- SYS-EssenceDrop

- Variables **PendingEssenceAmount** (int64), **PendingEssenceMap** (Name), **PendingEssenceLocation** (Vector), categorie Progression monde : source unique du drop d'Essence du heros (BP_EssenceDrop n'en est que le reflet)
- **SetEssenceDrop(Amount, MapName, DropLocation)** : seul point d'ecriture, REMPLACE toujours le drop precedent (meme a 0) ; appele par PC.OnHeroDied
- **ClearEssenceDrop()** : remet montant 0, carte "None", position nulle ; appele par BP_EssenceDrop a la recuperation
- SaveData : SaveGame.DroppedEssenceAmount / DroppedEssenceMap / DroppedEssenceLocation = les trois variables ; LoadData : l'inverse
- Appele par : PC.OnHeroDied (SetEssenceDrop), BP_EssenceDrop (ClearEssenceDrop), GameMode.RespawnPendingEssenceDrop (lecture)
