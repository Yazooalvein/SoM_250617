# BP_ItemDrop (+ UI_ItemRow, UI_Pg_Items) -- Snapshot

**Path UE5 :** /Game/Systems/Items/BP_ItemDrop ; /Game/UI/GameMenu/Pages/UI_ItemRow, UI_Pg_Items
**Dernier snapshot :** 19/12/2026 -- SYS-Items + UI-Inventory

## BP_ItemDrop (Actor, copie de BP_EssenceDrop)
- Variables : ItemID (Name), Qty (Integer, defaut 1), bCanBePickedUp (true apres 1,5 s)
- ReceiveActorBeginOverlap : cast heros -> InventoryComponent.AddItem(ItemID, Qty) -> PrintString "Objet ramasse" -> destroy
- ItemID / Qty se posent apres SpawnActor (BP_Enemy_Base.RollDrops) ; non exposees au spawn
- Dette : visuel = celui d'EssenceDrop (placeholder)

## Donnees
- /Game/Systems/Items/ : FSoM_Item, DT_Item, FSoM_EnemyDrop, DT_EnemyDrops (voir Architecture/Items_Design.md)

## UI_ItemRow (UserWidget)
- Img_Icon, Txt_Name, Txt_Desc, Txt_Count ; Setup(ItemID, Carried, Stored) lit DT_Item ; affiche "xN   (stock : M)"

## UI_Pg_Items (page du menu de jeu)
- Box_Items (ScrollBox) ; Refresh : union des ids portes + stockes, une UI_ItemRow chacun ; Construct s'abonne a InventoryComponent.OnInventoryChanged
- UI-QuickslotAssign (19/12/2026) : UI_ItemRow + Btn_Assign (visible si DT_Item.Category = Consumable et Carried > 0), variable ItemID, dispatcher OnAssign(ItemID) ; UI_Pg_Items + Picker (UI_QuickslotPicker), BindRows, PgOnAssign -> Picker.Open("Item", id)

## MAJ 22/12/2026 (retours de playtest) -- remplace le ramassage au contact ci-dessus
- BPI_Interactable.Interact : AddItem puis destroy ; Begin / EndOverlap affiche / masque le composant Prompt (UI_PickupPrompt, "Ramasser") ; bCanBePickedUp n'est plus lu
- BP_Enemy_Base.RollDrops : un seul tirage, au plus un objet par ennemi
- UI_Pg_Items : variable Filter, Btn_Cat* + RefreshTabs, Txt_Empty
- (22/12/2026) UI_ItemRow : Btn_Use + dispatcher OnUse ; UI_Pg_Items : PgOnUse, Txt_Msg

## MAJ 23/12/2026 (UI-InteractPrompt)
- Composant Prompt et evenements Begin / EndOverlap retires ; GetInteractPrompt = "Ramasser"
