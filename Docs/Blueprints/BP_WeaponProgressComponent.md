# BP_WeaponProgressComponent -- Snapshot

**Path UE5 :** `/Game/Systems/WeaponProgress/BP_WeaponProgressComponent`
**Parent :** ActorComponent (sur BP_SoM_HeroCharacter, variable WeaponProgressComponent)
**Role :** XP et niveau par arme (SYS-WeaponXP). Proprietaire unique de WeaponProgress.
**Dernier snapshot :** 22/12/2026 -- SYS-WeaponXP (save differee)

## Variables
| Nom | Type | Notes |
|---|---|---|
| WeaponProgress | Map<String, FSoM_WeaponProgress{Level int, XP double}> | Cle = WeaponID en String (outil : cle String imposee) ; absent = niveau 1, XP 0 |

## Fonctions / events
| Nom | Notes |
|---|---|
| GrantWeaponXP(WeaponID) | UNIQUE point d'entree. Gain = XPBar(niveau) x GainPercent / 100 x Multiplier(arme), plafonne a XPBar ; ecrit la map ; OnWeaponXPChanged ; OnWeaponLevelReady quand la barre vient d'etre atteinte. Ligne DT_WeaponXP absente -> ne fait rien. Pose le timer FlushSave (5 s) s'il n'est pas actif |
| FlushSave | Cast GameMode -> BP_SoM_GameMode.AutoSave |
| GetWeaponXP(WeaponID) / GetWeaponLevel(WeaponID) | Lecture (0 / 1 par defaut) |
| SaveData / LoadData (BPI_Saveable) | Champ SaveGame.WeaponProgress ; LoadData remplace l'etat puis OnWeaponXPChanged |
| OnWeaponXPChanged / OnWeaponLevelReady | Dispatchers sans parametre (l'UI relit via les getters) |

## Donnees
- `DT_WeaponXP` (FSoM_WeaponXPRow : XPBar, GainPercent) : lignes 1 a 9 ; XPBar = 100 x niveau (a recaler), GainPercent = 9 - niveau
- `DT_WeaponXPMult` (FSoM_WeaponXPMult : Multiplier) : une ligne par arme (Sword_01, 2HSword_01, Axe_01, Dagger_01) -- ajouter une ligne a chaque nouvelle arme

## Intentions et gotchas
- Le niveau reste a 1 : la montee est la forge (FORGE-Draft, C2b) ; CurrentWeaponLevel du ComboManager n'est pas migre (a faire avec la forge)
- XP accordee par BP_Weapon_Base (overlap, apres ReceiveDamage) ; l'arc (COMBAT-BowPOC) devra appeler GrantWeaponXP aussi

## Dependances
**Appele par :** BP_Weapon_Base ; **Lit :** DT_WeaponXP, DT_WeaponXPMult ; **Sauvegarde dans :** BP_SaveGame_SoM ; **Appelle :** BP_SoM_GameMode.AutoSave

## Dettes actives
- Quitter moins de 5 s apres une touche perd les derniers gains

## Ajouts 23/12/2026 -- FORGE-Draft

- GetEffectiveWeaponData(WeaponID) -> FWeaponData : DT_Weapons + DT_ForgeRecipes du niveau (WeaponCoeff x DamageMult, VisualMesh)
- CanUpgrade(WeaponID) -> (bCan, Reason) ; UpgradeWeapon(WeaponID) -> bSuccess (Essence, materiaux, niveau +1, XP 0, reequipe, FlushSave)
- LoadData reequipe SaveGame.CurrentWeaponID (niveau applique quel que soit l'ordre des LoadData)
- Le niveau n'est plus bloque a 1
