# BP_QuickUseComponent -- Snapshot

**Path UE5 :** `/Game/Systems/QuickUse/BP_QuickUseComponent`
**Parent :** ActorComponent (sur BP_SoM_HeroCharacter, variable `QuickUseComponent`)
**Role :** point d'usage UNIQUE d'un emplacement sort / objet / arme (radial, raccourcis, plus tard menu) + proprietaire des quickslots
**Dernier snapshot :** 20/12/2026 -- SYS-Consumables (compile, coeur valide Nico)

## Variables
| Nom | Type | Notes |
|---|---|---|
| Quickslots | Map String -> FSoM_UseSlot | SlotKey (Up / Left / Right) -> {Kind, SlotID} ; SOURCE UNIQUE ; ecriture par SetQuickslot uniquement |
| ItemCooldown | float (1.0) | delai entre deux objets (temps reel) |
| ItemCooldownEnd | float | instant (GetRealTimeSeconds) avant lequel UseItem refuse |
| bUsingItem | bool | vrai pendant l'usage d'un objet (lu par IsBusy) |
| PendingItemID | Name | objet en cours d'usage |
| ItemUseDuration | float (0.6) | duree provisoire de l'usage (s), avant ANIM-Pass1-Hero |
| OnQuickslotChanged | Dispatcher | envoye par SetQuickslot et LoadData |

## Fonctions
| Nom | Notes |
|---|---|
| UseSlot(Kind, SlotID) -> Success | Weapon -> HC.EquipWeapon ; Spell -> MagicComponent.CastSpell ; Item -> UseItem ; autre -> false |
| UseItem(ItemID) -> Success | gardes : pas deja en usage, cooldown, quantite > 0 ; refuse HealHP a PV pleins, RestoreMana a mana plein, PurgeStatus (log, objet conserve) ; sinon bUsingItem = true, PendingItemID, timer K2_SetTimer "FinishItemUse" (ItemUseDuration) |
| FinishItemUse | fin du timer : RemoveItem(ID, 1) puis ApplyItemEffect(Effect, Value), cooldown, bUsingItem = false |
| ApplyItemEffect(Effect, Value) | HealHP / RestoreMana -> SetStatValue (borne par Max) + NS_Heal_Halo sur le heros ; autre -> PrintString |
| CancelItemUse | si bUsingItem : K2_ClearTimer "FinishItemUse", bUsingItem = false ; rien consomme, pas de cooldown |
| IsBusy (pure) -> Busy | = bUsingItem (bIsCasting s'y ajoutera avec le refactor magie) |
| GetQuickslot(SlotKey) -> Kind, SlotID | None / None si vide |
| SetQuickslot(SlotKey, Kind, SlotID) | seul point d'ecriture ; REFUSE Kind = Weapon (PrintString, rien ecrit) ; appelle OnQuickslotChanged |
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
**Appele par :** BP_SoM_HeroCharacter (Move : IsBusy ; ReceiveDamage, IA_Dodge, IA_Attack_Light / Heavy : CancelItemUse), BP_SoM_PlayerController (ValidateRadial, IA_Quickslot_*), UI_QuickslotIcon (GetQuickslot), UI_QuickslotRow / UI_QuickslotPicker / UI_Pg_Shortcuts (GetQuickslot, SetQuickslot)
**Appelle :** BP_SoM_HeroCharacter.EquipWeapon, BP_MagicComponent.CastSpell, BP_InventoryComponent.GetCount

## Dettes actives
- Bouton Utiliser (page Objets), quantite HUD, FX de debut d'usage, 2e page (Fl. Bas) ; purge de l'Herbe -> SYS-StatusEffects ; blocage du deplacement en magie -> refactor magie ; assignation faite par les pages du menu (UI-QuickslotAssign, fiche UI_Shortcuts)

- (20/12/2026, SYS-StatusEffects) PurgeStatus : UseItem refuse si le heros n'a aucun effet actif (HasAnyEffect) ; ApplyItemEffect -> StatusEffects.ClearEffects + halo.
- (22/12/2026) ApplyItemEffect : EssenceGain ajoute ; UseItem est aussi appele par UI_Pg_Items (bouton Utiliser)
