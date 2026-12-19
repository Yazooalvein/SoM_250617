# BP_QuickUseComponent -- Snapshot

**Path UE5 :** `/Game/Systems/QuickUse/BP_QuickUseComponent`
**Parent :** ActorComponent (sur BP_SoM_HeroCharacter, variable `QuickUseComponent`)
**Role :** point d'usage UNIQUE d'un emplacement sort / objet / arme (radial, raccourcis, plus tard menu) + proprietaire des quickslots
**Dernier snapshot :** 19/12/2026 -- UI-RadialRefacto2 (compile ; radial valide PIE ; migration des quickslots A VALIDER EN JEU)

## Variables
| Nom | Type | Notes |
|---|---|---|
| Quickslots | Map String -> FSoM_UseSlot | SlotKey (Up / Left / Right) -> {Kind, SlotID} ; SOURCE UNIQUE ; ecriture par SetQuickslot uniquement |
| ItemCooldown | float (1.0) | delai entre deux objets (temps reel) |
| ItemCooldownEnd | float | instant (GetRealTimeSeconds) avant lequel UseItem refuse |
| OnQuickslotChanged | Dispatcher | envoye par SetQuickslot et LoadData |

## Fonctions
| Nom | Notes |
|---|---|
| UseSlot(Kind, SlotID) -> Success | Weapon -> HC.EquipWeapon ; Spell -> MagicComponent.CastSpell ; Item -> UseItem ; autre -> false |
| UseItem(ItemID) -> Success | STUB : quantite > 0 (InventoryComponent.GetCount) et cooldown OK -> journalise, ne consomme rien. SYS-Consumables : effet (DT_Item.Effect), animation interruptible, RemoveItem a la fin |
| GetQuickslot(SlotKey) -> Kind, SlotID | None / None si vide |
| SetQuickslot(SlotKey, Kind, SlotID) | seul point d'ecriture ; appelle OnQuickslotChanged |
| UseQuickslot(SlotKey) -> Success | GetQuickslot puis UseSlot |
| ApplyDefaultQuickslots | Up Spell Lumina_Heal, Left Spell Lumina_Attack, Right Spell Lumina_Buff (BeginPlay, et LoadData sans donnees) |

## BPI_Saveable
- SaveData : BP_SaveGame_SoM.QuickUseSlots = Quickslots (delta : les assignations)
- LoadData : QuickUseSlots si non vide ; sinon conversion de l'ancien SaveGame.Quickslots (Spell) ; sinon ApplyDefaultQuickslots

## Intentions et gotchas
- Kind et SlotID sont des Name (Weapon / Spell / Item), pas un enum Blueprint (noms internes figes, comparaison par chaine illisible)
- Le cooldown utilise le temps REEL : le jeu est au ralenti (0.15) pendant le radial
- Struct FSoM_UseSlot : /Game/Systems/QuickUse/FSoM_UseSlot (Kind, SlotID)
- Map creee par AddStructVariable (containerType Map) : la cle est un String, le DSL convertit les Name

## Dependances
**Appele par :** BP_SoM_PlayerController (ValidateRadial, IA_Quickslot_*), UI_QuickslotIcon (GetQuickslot)
**Appelle :** BP_SoM_HeroCharacter.EquipWeapon, BP_MagicComponent.CastSpell, BP_InventoryComponent.GetCount

## Dettes actives
- UseItem stub -> SYS-Consumables ; assignation depuis le radial, icones d'objets du HUD, 2e page (Fl. Bas) -> C2
