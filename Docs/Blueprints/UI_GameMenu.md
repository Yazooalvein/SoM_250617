# UI_GameMenu (+ UI_GameMenuTab, pages) -- Snapshot

**Path UE5 :** `/Game/UI/GameMenu/` (UI_GameMenu, UI_GameMenuTab, FSoM_GameMenuPage, DT_GameMenuPages, Pages/UI_Pg_*)
**Parent :** UserWidget (is_focusable = True sur UI_GameMenu)
**Dernier snapshot :** 22/12/2026 -- SYS-WeaponXP (bouton de rechargement) ; 19/12/2026 -- UI-QuickslotAssign (cas Shortcuts dans Construct ; ligne DT) ; UI-GameMenu (VALIDE PIE)

**Role** : menu de jeu a pages, SANS pause (le jeu tourne, le heros reste vulnerable). Ouvert par PC.OpenGameMenu (T / Start), ferme par T ou Retour depuis l'accueil.

---

## Arbre UMG (UI_GameMenu)
Root (Overlay) > [Veil (Border, noir 60 %, plein ecran), Split (HorizontalBox, Fill/Fill) > [LeftBg (Border parchemin 0.85/0.75/0.55, 80 %, marge 40) > Row (HorizontalBox) > [TabBar (VerticalBox, 20 %), PanelBg (Border teinte, 80 %) > Pages (WidgetSwitcher)], CharStrip (Spacer, 20 %, laisse voir le heros)]]
Variables widget : TabBar, Pages, PanelBg.

## Variables (UI_GameMenu)
- VisiblePageIDs (Array Name) : une entree par page visible, index 0 = "Stats" (onglet Personnage, page d'ouverture) ; l'index = celui du WidgetSwitcher
- bInPage (bool) : true dans une page, false sur l'accueil
- bClosing (bool) : fermeture en cours (camera de retour)
- CamTargetY (float, -280) : decalage lateral du CameraBoom ; CamSpeed (float, 8)

## Fonctions / evenements
- Construct : boucle sur DT_GameMenuPages (FeatureRequired == None ou WorldState.IsFeatureUnlocked) -> UI_GameMenuTab (Setup, OnTabClicked -> OnTabPressed) + page ; masque le HUD (UI_HUD_Main) ; ShowHome (= page Personnage)
- Tick : decale CameraBoom.SocketOffset.Y vers CamBaseY + CamTargetY (retour x2.5 si bClosing) ; en fermeture, a CamBaseY -> RemoveFromParent
- OnTabPressed(PageID) -> SelectPage + EnterPage ; SelectPage(PageID) (Array_Find -> SetActiveWidgetIndex)
- EnterPage / ShowHome : bInPage, visibilite, RefreshTabHighlight, focus du 1er onglet (UI_GameMenuTab.FocusBtn)
- SwitchTab(Delta) : seulement si bInPage, cycle sur les pages 1..n-1 (jamais l'accueil) ; RefreshTabHighlight
- HandleBack : bInPage -> ShowHome ; sinon PC.CloseGameMenu
- BeginClose : bClosing, RenderOpacity 0 + HitTestInvisible (un widget Hidden ne tick plus), HUD revient
- RefreshTabHighlight : UI_GameMenuTab.SetActive(true) sur l'onglet de la page ouverte

## UI_GameMenuTab
Button Btn > TextBlock Txt_Label (police 28) ; PageID (Name) ; dispatcher OnTabClicked(PageID) ; Setup(InPageID, InLabel) ; SetActive(bActive) (fond brun fonce / clair) ; FocusBtn.

## Donnees
- FSoM_GameMenuPage : PageID Name, Label Text, Order int (non trie, l'ordre des lignes fait foi), FeatureRequired Name
- DT_GameMenuPages : Stats (None), Weapons (None depuis 22/12/2026), Magic (Menu_Magic), Items (Menu_Items), Shortcuts (None), Settings (None) ; ordre des lignes = ordre des onglets (Settings en dernier)

## Pages
- UI_Pg_Home : SUPPRIMEE le 22/12/2026, fusionnee dans UI_Pg_Stats
- UI_Pg_Stats : page "Personnage" (niveau + points en reserve, PV, endurance, mana, attaque, defense, critique, essence, corruption, arme, deite provisoire ; arme = DisplayName de WeaponData depuis le 24/12/2026) ; rafraichie par OnStatChanged et par UI_GameMenu.RefreshTabHighlight. UI_Pg_Settings : plein ecran (console fullscreen), Btn_Load "Charger la derniere sauvegarde" (GameMode.LoadGame + ApplyLoadedSave + PC.CloseGameMenu), Quitter avec confirmation -> L_MainMenu ; UI_Pg_Items = page Objets (voir BP_ItemDrop.md) ; UI_Pg_Magic = liste des sorts + Assigner et UI_Pg_Shortcuts = voir UI_Shortcuts.md (UI-QuickslotAssign) ; UI_Pg_Weapons : liste des armes (UI_WeaponRow, SYS-WeaponXP 22/12/2026), debloquee des le depart

## Dependances
- Appele par : BP_SoM_PlayerController (OpenGameMenu, CloseGameMenu, IA_UI_Back -> HandleBack, IA_UI_TabPrev / TabNext -> SwitchTab)
- Appelle : BP_SoM_HeroCharacter (CameraBoom, WorldState, CurrentWeapon, AttributeSetRef), BP_WorldStateComponent.IsFeatureUnlocked, BP_AttributeSet_Base.OnStatChanged, UI_HUD_Main (visibilite), BP_SoM_PlayerController (CamBaseY, bCamBaseSet)

## Gotchas
- Un widget Hidden / Collapsed ne tick plus -> fermeture par opacite 0
- Slots Overlay / HorizontalBox : alignement Fill obligatoire ; ReplaceWidgetWithTemplate a produit un panneau a largeur nulle
- Mode GameAndUIEx : les actions IMC_GameMenu atteignent le PC (UIOnly les bloquerait)

## Dettes actives
Voir Docs/Dettes.md, section UI-GameMenu (volume, deite du jour, nom d'arme, pages a remplir, habillage, tests manette).
