# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 19/12/2026 -- UI-RadialRefacto2 (radial a 3 onglets, point d'usage unique, quickslots generiques) -- radial VALIDE PIE (Nico) ; migration quickslots compilee + PIE sans erreur, A VALIDER EN JEU

#### Radial -- VALIDE PIE (Nico)
- UI_Radial_Main : CurrentTab (0 Armes / 1 Magie / 2 Objets, entier documente ; CurrentCategory reste le niveau Armes / Ecoles / Sorts) ; SwitchCategory(Direction) cycle a 3 onglets dans les deux sens, saute Magie sans ecole debloquee
- PopulateItemSlots (nouvelle) : consommables portes (DT_Item.Category = Consumable), nom / icone / description, quantite dans la description et StatA, slot "Aucun objet" si vide (evite la division par zero de GetAnglePerSlot)
- PopulateMagicSpells : nom, description (Mana / Recharge) et icone lus dans DT_Spells ; categorie des slots corrigee (NewEnumerator2) ; CurrentMagicSchool memorise l'ecole (avant : remis a "None")
- UpdateCenterInfo : Armes / Magie / Magie - [Ecole] / Objets
- PC.ValidateRadial : tout passe par QuickUseComponent.UseSlot (Item / Spell / Weapon) ; un objet qui echoue (cooldown, quantite 0) laisse le radial ouvert
- PC Cancel : Sorts -> Ecoles (remet CurrentCategory), ailleurs -> ferme (avant : inverse, Ecoles ne fermait jamais) ; PC ChangeCat transmet le signe de l'axe
- ValidateSelectedWeapon (widget) n'est plus appelee (conservee)

#### BP_QuickUseComponent (nouveau, /Game/Systems/QuickUse/, sur le heros : QuickUseComponent) -- compile, PIE charge sans erreur, A VALIDER EN JEU
- UseSlot(Kind, SlotID) : Weapon -> HC.EquipWeapon, Spell -> MagicComponent.CastSpell, Item -> UseItem ; UseItem = STUB (quantite + cooldown 1 s en temps reel, journalise, ne consomme rien) -> SYS-Consumables
- Quickslots (Map String -> FSoM_UseSlot{Kind, SlotID}) = source UNIQUE des raccourcis ; GetQuickslot / SetQuickslot (seul point d'ecriture) / UseQuickslot / ApplyDefaultQuickslots (Up Lumina_Heal, Left Lumina_Attack, Right Lumina_Buff) ; dispatcher OnQuickslotChanged
- BPI_Saveable : SaveData ecrit BP_SaveGame_SoM.QuickUseSlots ; LoadData : QuickUseSlots si present, sinon conversion de l'ancien champ Quickslots (sorts), sinon defauts
- MagicComponent : Quickslots, GetQuickslotSpell, SetQuickslotSpell supprimes ; PC.IA_Quickslot_* -> UseQuickslot ; UI_QuickslotIcon.GetSlotSpellID lit le composant (icones d'objets : SYS-Consumables)
- FSoM_UseSlot : Kind et SlotID en Name (pas d'enum a noms internes figes)

#### Pieges
- AddVariable ne sait pas typer une Map vers une struct utilisateur ("Map of Name to /Game/..." refuse) : utiliser AddStructVariable avec options.containerType = Map (cle String)
- execute_python : le parametre s'appelle script ({language, content}), pas code ; RemoveFunctionGraph prend graphName
- Edit DSL sur une entree de l'EventGraph : scope EventGraph/`EnhancedInput|/Game/Input/InputActions/IA_X` (Read puis Edit avec cette revision)
- Les fichiers .uasset ne sont a jour sur disque qu'apres save_asset : un grep sur Content/ avant sauvegarde lit l'ancien etat

#### Dettes restantes
- Icones d'objets dans le HUD des quickslots, assignation depuis le radial, 2e page (Fl. Bas) -> SYS-Consumables / C2
- ValidateSelectedWeapon inutilisee ; ancien champ SaveGame.Quickslots en lecture seule (a retirer apres quelques saves) ; icones d'ecoles / sorts -> ART-MagicIcons
- Sens de Z/S dans IMC_Radial non verifie (ChangeCat lit le signe)

#### Etat final
Le radial a 3 onglets et le point d'usage unique sont en place et valides par Nico ; la migration des quickslots est compilee et sans erreur au chargement, a valider en jeu (Fl. Haut / Gauche / Droite, ancienne et nouvelle save).

### 19/12/2026 -- SYS-Items + UI-Inventory (objets, inventaire, butin, page Objets) -- VALIDE PIE (Nico)

#### Donnees -- VALIDE PIE
- /Game/Systems/Items/ : FSoM_Item + DT_Item (DisplayName, Category, Icon, Effect, Value, StackSize, PricePO, Description, Droppable, QuestId) ; 7 lignes : Bonbon, Noix, Herbe, Fragment_S, Mat_PoilLapyn, Mat_SporeSeche, Mat_DardDardelle (valeurs de soin / prix provisoires)
- FSoM_EnemyDrop + DT_EnemyDrops : une ligne par (EnemyID, ItemID) avec Chance, QtyMin, QtyMax ; EnemyID = Default / Lapyn / Sporgnon / Dardelle ; tirage independant par ligne
- Icones placeholder (carre colore + lettre) : /Game/UI/Icons/Items/T_Item_*

#### Inventaire -- VALIDE PIE (option A : tout dans BP_InventoryComponent)
- Variables CarriedItems / StoredItems (Map Name->Integer) + dispatcher OnInventoryChanged
- AddItem(ItemID, Qty) -> Surplus = UNIQUE point d'entree des gains ; plafond = DT_Item.StackSize (0 = sans limite), le surplus va au stock de fontaine (aussi pour les materiaux : rien n'est perdu)
- RemoveItem, GetCount, GetStorageCount, GetStackLimit, RefillFromStorage, GetCarriedItemIDs, GetStoredItemIDs, StartingKit (2 Bonbons + 1 Herbe)
- Save : BP_SaveGame_SoM.CarriedItems / StoredItems / bItemsInitialized ; une save sans bItemsInitialized recoit le kit de depart (LoadData)
- Refill auto : BP_SoM_GameMode.ApplyFountainEffects appelle RefillFromStorage (avant la save, via OnFountainRest)

#### Butin et ramassage -- VALIDE PIE
- BP_Enemy_Base : variable DropID (Default ; Lapyn / Sporgnon / Dardelle sur les enfants) + fonction RollDrops (parcourt DT_EnemyDrops) appelee en fin de KillMeNow ; le stub `ItemDropChance 0.5` est supprime
- BP_ItemDrop (/Game/Systems/Items/) : copie de BP_EssenceDrop ; ItemID + Qty, ramassage apres 1,5 s -> AddItem -> destroy ; ItemID / Qty se posent apres SpawnActor (pas exposees au spawn)

#### UI -- VALIDE PIE
- UI_ItemRow (icone, nom, description, quantite + "stock : N") et UI_Pg_Items (ScrollBox Box_Items, Refresh a la construction et sur OnInventoryChanged)
- DT_GameMenuPages : Items.FeatureRequired = None (page visible des le depart)
- UI_FountainMenu.Btn_MenuInventaire : restaure IMC_Gameplay puis ouvre le menu de jeu sur la page Objets (OpenGameMenu + SelectPage + EnterPage)

#### Pieges
- MCP : des appels call_tool en parallele sont refuses ("slow task") -> les enchainer dans un execute_python avec await call_tool
- DataTable SetRows : les noms de colonne sont les noms de variable en camelCase (displayName, stackSize), une reference d'asset s'ecrit "/Script/Engine.Texture2D'/Game/...'"
- DSL : les champs d'un struct utilisateur se lisent en `(.StackSize (break /Game/.../FSoM_Item _row))` (nom court accepte) ; le premier champ d'un struct s'affiche comme le break seul
- Python PIE : EditorLevelLibrary.spawn_actor_from_class spawne dans le monde de l'editeur, pas celui du PIE (utiliser `summon BP_X_C`) ; une variable non "Instance Editable" refuse set_editor_property
- Test UI en PIE : WidgetFinder.StartService puis Query sur le texte, WidgetExecutor.Click sur la ref (InputToolset / PressKey ne naviguent pas dans l'UI)

#### Dettes restantes
- Mort : les consommables reviennent a l'etat de la derniere save (pas de save a la mort ; design = ils restent sur le heros) -> a trancher avec SYS-Consumables
- Usage des objets (radial, quickslots, effets Effect / Value) -> SYS-Consumables ; achats -> marchand ; fabrication -> FORGE
- Refill seulement sur "Se reposer" (pas a la 1re activation) ; refill / bouton Inventaire fontaine / plafond 5 non testes en PIE
- Tableaux de valeurs a calibrer (SESSION-Economie) : soin, prix, taux de drop ; noms definitifs (Lore) ; vraies icones (ART)

#### Etat final
Les objets sont ramassables, portes (5 par type), sauvegardes et visibles dans la page Objets ; le butin des ennemis passe par des tables de donnees.

### 19/12/2026 -- UI-GameMenu (menu de jeu a pages, sans pause) -- VALIDE PIE (Nico)

#### Menu -- VALIDE PIE
- UI-PauseMenu renomme UI-GameMenu : le jeu ne se met PAS en pause (esprit DS, heros vulnerable, jeu visible en transparence) ; touche T / Start (IA_GameMenu), Retour = BackSpace / Rond (IA_UI_Back), page precedente / suivante = A / E ou L1 / R1 (IA_UI_TabPrev / IA_UI_TabNext)
- Inputs : IMC_GameMenu (nouveau, priorite 1, remplace IMC_Gameplay a l'ouverture) ; IA_GameMenu ajoutee aussi a IMC_Gameplay (Escape retire : il sort du PIE) ; IMC_Menu (reste du template TPS) non touche
- Assets /Game/UI/GameMenu/ : UI_GameMenu, UI_GameMenuTab, FSoM_GameMenuPage + DT_GameMenuPages (PageID, Label, Order, FeatureRequired), Pages/UI_Pg_Home, Stats, Settings, Weapons / Magic / Items (placeholders) ; Weapons / Magic / Items masquees tant que WorldState.IsFeatureUnlocked(Menu_Weapons / Menu_Magic / Menu_Items) est faux
- Mise en page : voile noir 60 % plein ecran, parchemin 80 % a gauche (marge 40), bande libre 20 % a droite ; colonne d'onglets (20 %) toujours visible, onglet actif surligne, page a droite (80 %)
- Navigation a 2 niveaux : accueil (liste + resume : stats, arme equipee, deite du jour provisoire) -> page ; Retour = page -> accueil -> fermeture (UI_GameMenu.HandleBack)
- Camera decalee (CameraBoom.SocketOffset.Y de CamTargetY -280, CamSpeed 8, retour x2.5) pour montrer le heros dans la bande de droite ; HUD principal masque pendant le menu
- PlayerController : GameMenuRef, CamBaseY, bCamBaseSet ; OpenGameMenu / CloseGameMenu / ToggleGameMenu ; input mode GameAndUIEx (pas UIOnly : les actions IMC doivent atteindre le PC)
- Page Reglages : plein ecran (console fullscreen), Quitter avec confirmation (retour L_MainMenu)
- Bugs resolus : menu minuscule (slots Overlay / HorizontalBox centres a la taille du contenu -> alignement Fill) ; camera qui ne revenait pas (un widget Hidden ne tick plus -> fermeture = RenderOpacity 0 + HitTestInvisible, le Tick ramene la camera puis RemoveFromParent) ; contenu invisible apres ReplaceWidgetWithTemplate Col -> HorizontalBox (largeur nulle -> nouvelle HorizontalBox + MoveWidget des enfants) ; T sans effet (mappe seulement dans IMC_GameMenu)

#### Dettes restantes
- Volume : pas de mix audio dans le projet, option non faite ; deite du jour : lore a fixer ; nom d'arme affiche = nom de ligne (Sword_01), pas de nom d'affichage
- Pages Armes / Magie / Objets vides -> SYS-WeaponXP / SYS-TalentTree / SYS-Items + UI-Inventory ; page Stats = doublon de l'accueil (a detailler)
- Habillage (texture de parchemin, onglets plus grands, separateur) ; focus manette (stick + A) et retour de camera dans un couloir etroit non testes

#### Etat final
Menu de jeu a pages fonctionnel et valide en jeu par Nico ; les pages se remplissent avec les systemes (objets, armes, magie) qui arrivent.
