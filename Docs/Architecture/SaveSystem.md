# SaveSystem -- Shadow of Mana
# Derniere mise a jour : 16/12/2026 (SYS-LoadGame)

---

## Statut : VALIDE PIE (03/06/2026)

---

## 1. Lore -- Ce qu'est la Fontaine de Fee

Les Fontaines de Fee sont des vestiges de l'epoque ou l'Arbre Mana etait intact : des points d'ancrage du Mana pur dans le monde physique. Depuis le cataclysme, elles sont presque toutes taries ou corrompues. Celles qui restent actives sont des oasis.

**Justification narrative du mecanisme de save :**
La Fee porte un fragment d'ame (celui de la soeur du heros). Ce fragment est instable, et le voyage l'use. Les Fontaines sont les seuls endroits ou ce fragment peut se stabiliser temporairement -- et ou la Fee "grave" le souvenir du monde autour d'elle (= le point de respawn).

Ce n'est pas le heros qui sauvegarde. C'est la Fee qui se souvient.

Les Fontaines se "reveillent" au fur et a mesure que le Mana se restaure -- coherent avec la progression narrative (liberation des deites, restauration des zones).

---

## 2. Declencheurs de sauvegarde

| Declencheur | Type de save | Respawn point |
|---|---|---|
| Interaction Fontaine | Save complete | Oui -- mis a jour |
| Fontaine contextuelle (post-boss, entree zone) | Save complete | Oui -- mis a jour |
| Jalon narratif specifique | Save progression uniquement | Non -- respawn = derniere Fontaine |

**Fontaines contextuelles** : apparaissent dans le monde a des moments cles (salle apres un boss, entree d'une nouvelle zone, apres une cinematique majeure). Pas de save silencieuse abstraite -- toujours via une Fontaine physique dans le niveau.

**Jalons narratifs** : sauvegardent la progression (flags, inventaire, etat monde) mais ne deplacent pas le point de respawn. Evite les incoherences (mourir apres une cinematique et respawner au milieu d'une scene).

---

## 3. Mecanique Fontaine -- Interaction de base (C1)

C1 : declenchement automatique par overlap (pas de prompt). C2 : prompt d'interaction + animation.

| Effet | Detail | Statut C1 |
|---|---|---|
| HP / ST / MP restaures a 100% | Instantane | VALIDE |
| Corruption purgee (cout 0 en C1) | Remise a 0 via PurgeCorruption(0.0) | VALIDE (cout -> SESSION-Economie) |
| Fee regeneree | Reset de ses etats | C2 |
| Ennemis normaux respawn | Immediat a la reprise | C2 |
| Boss / mini-boss | Jamais respawn | -- |
| Point de respawn mis a jour | LastFountainTransform | VALIDE |
| Montee niveau deite disponible | Sauf Corruption >= 100 | C2 |

---

## 4. Systeme Corruption / Essence / Fontaine

### Cout des depenses Essence selon Corruption

| Corruption | Modificateur cout Essence |
|---|---|
| 0 -- 74% | x1.0 (normal) |
| 75 -- 99% | x1.15 (+15%) |
| 100% | Essence inutilisable |

### Cout de purge Corruption a la Fontaine

| Corruption au moment du repos | Cout de purge |
|---|---|
| 0 -- 74% | Gratuit |
| 75 -- 99% | 25% du cout du niveau hero (Economy_Drops.md 10.6) |
| 100% | 100% du cout du niveau hero ; Essence insuffisante = repos sans purge |

C1 : purge toujours gratuite (PurgeCorruption(0.0)). Couts calibres (SESSION-Economie 19/12/2026) : a implementer avec SYS-FixSaveFontaines ou jalon dedie.

### Tension de design

```
Corruption monte vers 100%
  -> Depenses Essence coutent plus cher (x1.15)
  -> Purge a la Fontaine coute de l'Essence
  -> Moins d'Essence disponible car depensee plus vite
  -> Double penalite economique si on attend trop longtemps
```

---

## 5. Essence de Mana -- comportement a la mort

| Scenario de mort | C1 | C2+ |
|---|---|---|
| Mort par environnement | Drop au sol (BP_EssenceDrop) | idem |
| Mort par ennemi | Drop au sol (C1) | Mob porteur |
| Mort par boss / mini-boss | Drop au sol | idem (boss jamais re-tuable) |

- Essence non recuperee avant 2eme mort : perdue definitivement (la 2e mort remplace le drop, meme a 0 Essence -- SYS-EssenceDrop 21/12/2026) ; le drop est persiste (WorldState.PendingEssence* -> SaveGame.DroppedEssence*) et recree au Continue
- La Fontaine ne redonne pas l'Essence -- uniquement point de respawn

---

## 6. Slots de sauvegarde

- **Multi-parties** : 3 slots, chaque slot = une partie distincte
- **Intra-partie** : slot unique, ecrasement automatique -- souls-like strict
- Nom slot courant : stocke dans GameMode.CurrentSlotName (String, default "Slot_1")

---

## 7. Architecture technique -- VALIDE PIE (03/06/2026)

### Principe -- BPI_Saveable

Chaque systeme est responsable de ses propres donnees de persistance.
Le GameMode ne connait pas les details -- il itere sur l'interface.

```
BPI_Saveable
  SaveData(SaveGame : BP_SaveGame_SoM)   -- ecriture dans le SaveGame
  LoadData(SaveGame : BP_SaveGame_SoM)   -- lecture et reconstruction
```

Systemes qui implementent BPI_Saveable :
| Composant | SaveData ecrit | LoadData reconstruit |
|---|---|---|
| BP_InventoryComponent | DiscoveredWeapons | SET DiscoveredWeapons (remplace, 16/12/2026) ; arme de depart Sword_01 donnee au BeginPlay (19/12/2026) |
| BP_ComboManagerComponent | CurrentWeaponID + CurrentWeaponLevel | si ID != None : HC.EquipWeapon(ID) -- spawn, main, combo, posture (16/12/2026) |
| BP_MagicComponent | LockedDeities, SpellUsageCounts, UnlockedDeities (cles de UnlockedSpells), SpellLevels, TalentPoints, Quickslots | SET + UnlockDeity pour chaque deite de UnlockedDeities (corrige 16/12/2026 : Save/Load etaient inverses) |
| BP_AttributeSet_Base | EssenceValue | SET EssenceValue |
| BP_WorldStateComponent (HC, 16/12/2026) | DefeatedBossIDs, UnlockedFeatures, ActivatedFountainIDs (19/12/2026) | SET des trois listes -- un boss vaincu se detruit a son BeginPlay, une fontaine activee se rallume (BP_FountainComponent.RefreshFromWorldState sur OnGameLoaded) |
| BP_QuestComponent (C4) | NarrativeFlags | -- |
| BP_ForgeComponent (C3) | WeaponLevels | -- |

HP/ST/MP non persistees -- restaurees a Max au load (inutile de sauvegarder l'etat instantane).

### Decision cle -- LockedDeities vs UnlockedSpells

On sauvegarde **LockedDeities** (Array<Name>, delta = ce qui est bloque) et non UnlockedSpells (Map<Name, FSoM_DeitySpells>).
Au load : GetDataTableRowNames(DT_Deities) -> ForEachLoop -> si NOT IN LockedDeities -> UnlockDeity(RowName).
Raison : robuste aux modifications futures de DT_Deities, pas de desync possible.

### Structure BP_SaveGame_SoM (implementee)

```
BP_SaveGame_SoM (extends SaveGame)
|
+-- [Meta]
|   +-- SaveSlotName : String          -- "Slot_1", "Slot_2", "Slot_3"
|   +-- SaveVersion : Int              -- pour migrations futures
|   +-- LastFountainID : Name          -- ID de la derniere Fontaine activee
|   +-- LastFountainTransform : Transform -- position de respawn precise
|
+-- [Stats heros]
|   +-- EssenceValue : Int64           -- Essence sur le heros (souls-like)
|   +-- HeroLevel : Int                -- (C2 -- pas encore incremente)
|
+-- [Inventaire]
|   +-- DiscoveredWeapons : Array<Name>
|   +-- CurrentWeaponID : Name
|   +-- CurrentWeaponLevel : Int
|
+-- [Magie]
|   +-- LockedDeities : Array<Name>    -- deites bloquees (delta)
|   +-- SpellUsageCounters : Map<Name, Int>
|   +-- UnlockedDeities : Array<Name>  -- deites debloquees (16/12/2026)
|   +-- SpellLevels : Map<Name, Int>
|   +-- TalentPoints : Int
|   +-- Quickslots : Map<Name, Name>   -- Up/Left/Right -> SpellID
|
+-- [Progression monde]
|   +-- ActivatedFountains : Array<Name>
|   +-- CompletedNarrativeFlags : Array<Name>
|
+-- [Essence au sol]
    +-- DroppedEssenceAmount : Int64
    +-- DroppedEssenceMap : Name
    +-- DroppedEssenceLocation : Vector
```

Note : HealthCurrent/StaminaCurrent/ManaCurrent/Corruption/bCorruptionUnlocked/MoralChoiceMade
preserves dans la struct pour C2/C3 -- non utilises en C1.

### Flux de sauvegarde (interaction Fontaine) -- MAJ 16/12/2026 (MAP-C1Level)

Logique des feux Dark Souls : activer = point de reprise ; se reposer = soin + reapparition des ennemis.

```
BPI_Interactable.Interact -> BP_FountainComponent.OnPlayerInteract
  1re activation (bIsActivated = false)
    -> lumiere allumee, bIsActivated = true
    -> GameMode.ActivateFountain(FountainID)       (PAS de soin, PAS de reapparition)
         WorldState.MarkFountainActivated(FountainID) -> CollectSaveData(FountainID) -> CollectFountainTransform(FountainID) -> WriteSave
  Interactions suivantes
    -> CreateWidget UI_FountainMenu (FountainID passe a la creation)
    -> Se reposer : GameMode.OnFountainRest(FountainID)
         ApplyFountainEffects()      HP/ST/MP = Max, PurgeCorruption (AVANT la collecte)
         OnWorldReset               BP_EnemySpawnPoint detruit et recree son ennemi
         CollectSaveData(FountainID) CreateSaveGameObject, LastFountainID, SaveData sur les BPI_Saveable du heros (WorldState ecrit ActivatedFountains)
         CollectFountainTransform(FountainID)  fontaine dont le FountainComponent porte FountainID (1re fontaine par defaut)
         WriteSave()                 SaveGameToSlot
```

### Etat d'activation des fontaines (SYS-FixSaveFontaines, 19/12/2026)

- Proprietaire unique : BP_WorldStateComponent.ActivatedFountainIDs (sur le heros, BPI_Saveable) ; ecriture seulement par MarkFountainActivated
- Une fontaine n'est PAS un composant du heros : BP_FountainComponent ne peut pas etre BPI_Saveable. Il lit l'etat dans le WorldState au BeginPlay et sur GameMode.OnGameLoaded
- La liste cumulative sert aussi a la future teleportation entre fontaines (SYS-FountainTravel)

### Fontaine contextuelle (post-boss)

- BP_Fountain_Actor.RequiredBossID renseigne -> cachee et sans collision tant que WorldState.IsBossDefeated(RequiredBossID) est faux
- Reverifiee au BeginPlay, sur WorldState.OnBossDefeated (mort du boss) et sur GameMode.OnGameLoaded
- L_C1_Zone01 : Fountain_C1_Boss1 (RequiredBossID = Boss1_Mante) -> le boss vaincu est sauvegarde en activant cette fontaine

### Flux de chargement -- lancement et mort (SYS-LoadGame, 16/12/2026)

```
Ecran titre L_MainMenu (BP_SoM_GameMode_Menu, UI_MainMenu)
  Nouvelle partie : save existante -> UI_ConfirmDialog -> GameMode.DeleteSave ; LaunchIntent = NewGame ; OpenLevel(GameplayMap)
  Reprendre (grise sans save) : LaunchIntent = Continue ; OpenLevel(GameplayMap)
  Effacer (grise sans save) : UI_ConfirmDialog -> GameMode.DeleteSave

BP_SoM_GameMode.ReceiveBeginPlay (niveau de jeu)
  LaunchIntent == Continue -> LaunchIntent = None, fondu noir, Delay 0.1
    -> LoadGame()            : LoadGameFromSlot(CurrentSlotName) -> CurrentSaveGame
    -> ApplyLoadedSave()     : seul chemin de chargement
         LoadData(CurrentSaveGame) sur tous les BPI_Saveable du heros (REMPLACE l'etat)
         heros a LastFountainTransform (PlayerStart si pas de save)
         OnGameLoaded -> BP_Enemy_Boss_Base / BP_WeaponPickup se reverifient
    -> fondu retour
  Pas d'intention (PIE lancee directement sur une carte) : rien, comme avant

OnHeroDied (BP_SoM_PlayerController)
  -> WorldState.SetEssenceDrop(Essence, carte, sol sous le heros) + Essence a 0 + GameMode.RespawnPendingEssenceDrop (drop recree, ancien remplace)
  -> fondu, Delay 1.5, HP/ST/MP = Max, bIsDead = false
  -> GameMode.RespawnAtLastFountain()   (PAS de rechargement : heros a la fontaine + demi-capsule, OnWorldReset -> ennemis normaux recrees, AutoSave)
  -> fondu retour, EnableInput
```

Points d'entree uniques : HasSave / LoadGame / DeleteSave / ApplyLoadedSave (GameMode) ; ecriture = OnFountainRest.
La GameInstance (BP_SoM_GameInstance) ne porte que LaunchIntent + GameplayMap, aucune donnee de jeu.

---

## 8. BP_FountainComponent

| Variable / Fonction | Detail |
|---|---|
| FountainID : Name | Instance Editable (16/12/2026) -- identifiant unique par fontaine posee |
| bIsActivated : Bool | (C2 -- animation speciale premiere activation) |
| OnPlayerInteract() | 1re fois : GameMode.ActivateFountain(FountainID) ; ensuite UI_FountainMenu (FountainID) |

### Gotcha implementation

- `GetComponentByClass` dans BP_Fountain_Actor : **Target = self (la Fontaine)**, pas le HC
- `GetComponentsByInterface` + `K2Node_Message` = appel interface sans Cast explicite -- pattern correct
- Le Cast to BP_FountainComponent apres GetComponentByClass est superflu si la classe est specifiee

### Convention de nommage FountainID

```
Fountain_A1_Village
Fountain_A1_Gnome_01
Fountain_A1_Ombre_Entry
Fountain_A2_Hub_01
Fountain_A2_PostBoss_General
Fountain_C1_Depart / Fountain_C1_Boss1   (carte C1, 16/12/2026)
```

---

## 9. Dettes C1 -> C2+

| Dette | Cible |
|---|---|
| Overlap automatique (pas de prompt d'interaction) | C2 |
| PurgeCorruption gratuite (cout 0) | SESSION-Economie |
| Mob porteur Essence | C2 |
| SetStatValue HP/ST/MP dans OnHeroDied ET AttributeSet.LoadData (doublon) | C2 |
| Animation "reveil a la Fontaine" | C2 |
| Heros place exactement a la transform de la fontaine au chargement (pas de decalage, sans gene en PIE) | C2 |
| Plusieurs emplacements de save, menu pause, options | plus tard |
| HeroLevel non incremente (variable presente, logique absente) | C2 |
| QuestComponent, ForgeComponent (BPI_Saveable a implementer) | C3/C4 |

---

## Historique

- Creation : 31/05/2026 -- session SaveDesign complete (DESIGN VALIDE)
- MAJ 03/06/2026 -- SYS-SaveGame VALIDE PIE : architecture BPI_Saveable implementee, flux complets documentes, dettes C2 listees
- MAJ 16/12/2026 -- MAP-C1Level VALIDE PIE : activation = save seule, repos = soin + reapparition (OnWorldReset), fontaine contextuelle post-boss, FountainID par instance
- MAJ 16/12/2026 -- SYS-LoadGame VALIDE PIE : page d'accueil, chargement au lancement, LoadData remplace l'etat, arme equipee restituee

## MAJ 24/12/2026 (MAP-Mantis)
- GameMode.CreateInitialSave : au BeginPlay sans chargement et sans save existante (nouvelle partie, PIE direct) -> objet SaveGame, Radial debloque, CollectSaveData("None"), WriteSave. Les autosaves ont donc toujours ou ecrire
- CanSpawnAtSavedFountain (saves anciennes sans carte) exige LastFountainID != None ; sinon reprise au PlayerStart
- Effondrement de F2 : WorldState.UnlockFeature("C2a_F2_Effondre") ; porte de sortie : OpenedShortcutIDs ("Shortcut_C2a_SortieMante")
