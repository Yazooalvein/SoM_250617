# BP_InventoryComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Inventory/BP_InventoryComponent`
**Parent :** ActorComponent
**Noeuds totaux :** 16
**Dernier snapshot :** 16/12/2026 -- SYS-LoadGame

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| DiscoveredWeapons | TArray<FName> | Valeurs par defaut via Details panel instance HC -- dette BeginPlay C2 |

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

- Valeurs par defaut via Details panel HC -> migrer vers BeginPlay C2
- Accueillera a terme : consommables Seiken, materiaux craft, equipement
