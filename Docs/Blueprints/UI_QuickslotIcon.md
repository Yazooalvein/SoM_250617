# UI_QuickslotIcon -- Snapshot

**Path UE5 :** `/Game/UI/Widgets/Quickslot/UI_QuickslotIcon`
**Parent :** UserWidget
**Role :** icone d'un sort rapide avec voile et secondes de cooldown

## Arbre

- SizeBox_Root (64x64, HitTestInvisible) > Overlay_Slot
  - Image_Icon [var]
  - ProgressBar_Cooldown [var] (BottomToTop, noir alpha 0.65, fond transparent)
  - Text_Cooldown [var] (22, centre)

## Variables

| Nom | Type | Notes |
|---|---|---|
| SlotKey | Name | Up / Left / Right, Instance Editable |
| ShownSpellID | Name | Sort affiche (evite de recharger l'icone a chaque Tick) |

## Fonctions

- `GetSlotSpellID` (pure) : cast BP_SoM_PlayerController -> QuickslotUp/Left/Right selon SlotKey ; sinon "None"
- Tick : ligne DT_Spells -> Icon (si sort change) ; MagicComponent.SpellCooldowns -> SetPercent(restant / cooldown) + secondes (FCeil) ; sinon voile vide

## Dependances

**Lit :** BP_SoM_PlayerController (QuickslotUp/Left/Right), DT_Spells (FSoM_SpellData.Icon, cooldown), BP_MagicComponent (SpellCooldowns)
**Contenu dans :** UI_HUD_Main (Quickslot_Up/Left/Right)

## Dettes actives

- Lit PC.Quickslot* alors que MagicComponent a aussi QuickslotSlots (doublon) -> UI-RadialRefacto C2

*Dernier snapshot : 15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer (cree)*

## Mise a jour 16/12/2026
- GetSlotSpellID lit BP_MagicComponent.GetQuickslotSpell(SlotKey) via le pion proprietaire (plus le PlayerController)

## Mise a jour 19/12/2026 -- UI-RadialRefacto2
- GetSlotSpellID lit BP_QuickUseComponent.GetQuickslot(SlotKey) via le pion proprietaire ; renvoie le SlotID seulement si Kind = Spell, sinon None
- Icones d'objets non gerees (aucun objet assignable en C2a avant SYS-Consumables)

## Mise a jour 20/12/2026 -- SYS-Consumables
- Tick : lit BP_QuickUseComponent.GetQuickslot(SlotKey) ; si Kind = Item : icone depuis DT_Item (FSoM_Item.Icon, ShownSpellID sert de cache), voile et texte vides ; sinon branche sort inchangee
- Dette : quantite non affichee (pas de TextBlock dedie) ; voile de recharge d'objet absent

## Mise a jour 24/12/2026 -- SYS-Consumables finitions
- Text_Count (bas droite) : quantite si Kind = Item, icone grisee a 0 ; evenement RefreshCount, abonne une fois au premier Tick (bCountBound) a InventoryComponent.OnInventoryChanged et QuickUseComponent.OnQuickslotChanged
- ProgressBar_Cooldown pour un objet = QuickUseComponent.GetItemLockPercent
- Dettes de quantite et de voile resolues
