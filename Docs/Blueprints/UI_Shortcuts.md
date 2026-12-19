# UI_Pg_Shortcuts (+ UI_QuickslotRow, UI_SpellRow, UI_QuickslotPicker) -- Snapshot

**Path UE5 :** /Game/UI/GameMenu/Pages/ (UI_Pg_Shortcuts, UI_QuickslotRow, UI_SpellRow, UI_ItemRow) ; /Game/UI/GameMenu/UI_QuickslotPicker
**Parent :** UserWidget
**Dernier snapshot :** 19/12/2026 -- UI-QuickslotAssign (VALIDE PIE)
**Role :** attribuer sorts et objets aux raccourcis (jamais d'armes) depuis le menu de jeu ; seule ecriture = BP_QuickUseComponent.SetQuickslot, lecture = GetQuickslot + OnQuickslotChanged

## UI_QuickslotRow
Btn (Button) > Row (HBox) > Txt_Key, Txt_Content. Variable SlotKey ; dispatcher OnSlotClicked(SlotKey) ; Setup(InKey) ; Refresh (nom via DT_Item / DT_Spells, "(vide)" sinon) ; Construct s'abonne a OnQuickslotChanged (evenement OnQSChanged).

## UI_SpellRow
Img_Icon, Txt_Name, Txt_Desc (Mana / Recharge), Btn_Assign. Variable SpellID ; dispatcher OnAssign(SpellID) ; Setup(InSpellID) lit DT_Spells.

## UI_ItemRow (voir BP_ItemDrop.md)
+ Btn_Assign (Consumable et porte > 0), ItemID, OnAssign(ItemID).

## UI_QuickslotPicker (popup)
Root (VBox) : Txt_Title, Row_Up / Row_Left / Row_Right (UI_QuickslotRow), Btn_Clear (cache), Btn_Cancel. Variables PendingKind / PendingSlotID. Open(InKind, InSlotID) : visible + focus Row_Up ; Assign(SlotKey) : SetQuickslot puis Close ; OnPickSlot (evenement) relie les 3 lignes. Collapsed au Construct.

## UI_Pg_Shortcuts
Root (VBox) : Txt_Title, Split (HBox) > [Col_Slots (3 UI_QuickslotRow), Panel_Choose (Tabs : Btn_TabMagic / Btn_TabItems, Box_Choices, Btn_Clear, Btn_Back ; Collapsed par defaut)]. Variables SelectedKey, Tab (Magic / Items). SelectSlot(SlotKey) : cache les slots, montre Panel_Choose, Tab = Magic ; Refresh remplit Box_Choices selon Tab (consommables portes ou sorts des deites accessibles) puis BindRows ; PgOnItem / PgOnSpell : SetQuickslot(SelectedKey, ...) puis CloseChooser ; Btn_Clear : SetQuickslot(key, None, None).

## Pages Objets / Magie
UI_Pg_Items et UI_Pg_Magic ont chacune un Picker + BindRows + PgOnAssign ; UI_Pg_Magic.Refresh liste UnlockedSpells (deites IsDeityAccessible).

## Gotchas
- (delegate X) uniquement dans le graphe de X : abonnement dans l'EventGraph (BindRows / Construct), pas dans une fonction
- Evenement personnalise (params Name) plutot que :!signature pour le dispatcher d'un autre widget
- Panel_Choose et Box_Choices : slots Fill (sinon liste invisible)

## Dependances
**Appelle :** BP_QuickUseComponent (GetQuickslot, SetQuickslot), BP_InventoryComponent (GetCarriedItemIDs, GetCount), BP_MagicComponent (UnlockedSpells, IsDeityAccessible), DT_Item, DT_Spells
**Appele par :** UI_GameMenu.Construct (cas Shortcuts / DT_GameMenuPages) ; debug : BP_Debug_UnlockDeity (BeginPlay -> Menu_Magic)

## Dettes actives
Retour manette (B) ferme tout le menu depuis le panneau de choix ; libelles bruts ; 3 slots codes en dur ; 2e page (Fl. Bas) ; voir Docs/Dettes.md.
