# UI_MainMenu + UI_ConfirmDialog -- Snapshot

**Path UE5 :** `/Game/UI/Widgets/Main/UI_MainMenu`, `/Game/UI/Widgets/Main/UI_ConfirmDialog`
**Parent :** UserWidget
**Dernier snapshot :** 16/12/2026 -- SYS-LoadGame (crees)

---

## UI_MainMenu

Arbre : Root (Overlay) > Background (Border plein ecran) + Content (VerticalBox centre) > Txt_Title, Btn_NewGame, Btn_Continue, Btn_Delete (Button + TextBlock)

| Variable / fonction / event | Notes |
|---|---|
| PendingAction : Name | "New" ou "Delete" pendant la confirmation |
| Construct | RefreshButtons |
| RefreshButtons | GameMode.HasSave -> Btn_Continue / Btn_Delete actives ou grises ; focus sur Reprendre (save) sinon Nouvelle partie (clavier/manette) |
| ShowConfirm(Question:Text, Action:Name) | CreateWidget UI_ConfirmDialog, bind OnAnswered -> HandleConfirm, AddToViewport(10) |
| HandleConfirm(bConfirmed) | Oui : GameMode.DeleteSave, puis OpenGameplay(NewGame) si Action = New ; puis RefreshButtons |
| OpenGameplay(Intent) | GameInstance.LaunchIntent = Intent, SetInputMode_GameOnly, OpenLevel(GameInstance.GameplayMap) |
| Btn_NewGame.OnClicked | save existante -> confirmation (efface) ; sinon OpenGameplay(NewGame) |
| Btn_Continue.OnClicked | OpenGameplay(Continue) |
| Btn_Delete.OnClicked | confirmation puis DeleteSave |

## UI_ConfirmDialog (reutilisable)

Arbre : Root (Overlay) > Background (Border noir 75 %) + Content > Txt_Message, Buttons > Btn_Yes (Oui), Btn_No (Non)

| Element | Notes |
|---|---|
| Message : Text | Texte affiche (Construct -> SetText) |
| OnAnswered(bConfirmed) | Dispatcher ; envoye apres RemoveFromParent |
| Construct | focus sur Btn_No (action destructive) |

## Intentions et gotchas

- Boutons simples (visuel provisoire) ; menu pause / options / 3 emplacements = plus tard
- Le menu ne touche jamais aux fonctions de save du moteur : HasSave / DeleteSave du GameMode (BP_SoM_GameMode_Menu herite de BP_SoM_GameMode)

## Dependances

**Appelle :** BP_SoM_GameMode (HasSave, DeleteSave), BP_SoM_GameInstance (LaunchIntent, GameplayMap), UI_ConfirmDialog
**Cree par :** BP_SoM_GameMode_Menu.ReceiveBeginPlay (niveau L_MainMenu)
