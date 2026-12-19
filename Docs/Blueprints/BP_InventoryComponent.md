# BP_InventoryComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Inventory/BP_InventoryComponent`
**Parent :** ActorComponent
**Noeuds totaux :** 16
**Dernier snapshot :** 16/12/2026 -- SYS-LoadGame

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| DiscoveredWeapons | TArray<FName> | Vide par defaut ; Sword_01 ajoutee au BeginPlay (19/12/2026), le reste par ramassage |

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| AddWeapon | WeaponID:FName | -- | Ajoute a DiscoveredWeapons |
| GetWeapons | -- | TArray<FName> | Retourne DiscoveredWeapons |

## Dependances

**Appelle :** --
**Appele par :** BP_SoM_HeroCharacter (EquipWeapon -> AddWeapon), UI_Radial_Main (GetWeapons pour slots)
**BPI_Saveable :** oui -- SaveData ecrit DiscoveredWeapons ; LoadData REMPLACE DiscoveredWeapons par la liste de la save (16/12/2026 ; avant : Array_Add -> doublons a chaque mort)

## Dettes actives

- Accueillera a terme : consommables Seiken, materiaux craft, equipement

## Mise a jour 19/12/2026 -- SYS-FixSaveFontaines

- **ReceiveBeginPlay** : AddWeapon("Sword_01") (arme de depart, nouvelle partie) ; une save chargee REMPLACE la liste ensuite (ApplyLoadedSave -> LoadData)
- Liste du Details panel de l'instance HC videe (elle contenait Sword_01 + 2HSword_01) ; **2HSword_01 n'est plus donnee au depart** (a debloquer plus tard)
