# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 19/12/2026 -- UI-QuickslotAssign (attribution des raccourcis depuis le menu de jeu) -- VALIDE PIE (Nico)

#### Page Raccourcis (nouvel onglet, avant Reglages) -- VALIDE PIE
- UI_Pg_Shortcuts (/Game/UI/GameMenu/Pages/) : vue par defaut = les 3 slots (Up / Left / Right) via UI_QuickslotRow ; clic sur un slot -> panneau de choix a 2 onglets Magie / Objets (UI_SpellRow / UI_ItemRow, bouton Assigner), Retirer ce raccourci, Retour ; apres choix on revient aux slots
- Ligne Shortcuts ajoutee dans DT_GameMenuPages (visible des le depart) ; Settings recree apres pour rester en dernier ; UI_GameMenu.Construct : cas Shortcuts du switch
- Variable Tab (Magic / Items), SelectedKey ; Refresh remplit Box_Choices selon Tab ; BindRows abonne chaque ligne (OnAssign) ; CloseChooser / SelectSlot gerent visibilite et focus manette

#### Widgets partages (nouveaux, /Game/UI/GameMenu/Pages/ sauf le selecteur)
- UI_QuickslotRow : bouton Btn > Txt_Key + Txt_Content ; Setup(InKey), Refresh (GetQuickslot -> nom DT_Item / DT_Spells, "(vide)" sinon) ; s'abonne a OnQuickslotChanged ; dispatcher OnSlotClicked(SlotKey)
- UI_SpellRow : icone, nom, Mana / Recharge (DT_Spells), Btn_Assign ; dispatcher OnAssign(SpellID)
- UI_ItemRow (existant) : + Btn_Assign (visible si Consumable et porte > 0), variable ItemID, dispatcher OnAssign(ItemID)
- UI_QuickslotPicker (/Game/UI/GameMenu/) : popup 3 slots + Annuler, Open(Kind, SlotID) / Assign(SlotKey) / Close ; utilise par les pages Objets et Magie

#### Pages Objets / Magie
- UI_Pg_Items : + Picker, BindRows, PgOnAssign -> Picker.Open("Item", id)
- UI_Pg_Magic (etait un titre) : Box_Spells liste les sorts des deites accessibles (UnlockedSpells + IsDeityAccessible), Assigner -> Picker.Open("Spell", id) ; cachee tant que Menu_Magic est faux

#### Regles et debug
- BP_QuickUseComponent.SetQuickslot refuse Kind = Weapon (PrintString) : jamais d'arme en raccourci (decision Nico) ; UseSlot(Weapon) reste pour le radial
- BP_Debug_UnlockDeity (cube de la carte NewMap) : + BeginPlay qui debloque Lumina et Menu_Magic (tests ; a retirer plus tard)

#### Pieges
- Un delegue (delegate X) ne traverse pas les graphes : l'abonnement se fait dans un evenement de l'EventGraph (BindRows, Construct), pas dans une fonction ; une fonction l'appelle ensuite
- Pas de :!signature vers le dispatcher d'une AUTRE classe : ecrire un evenement personnalise avec les memes params
- Python editeur : BlueprintToolset n'expose pas add_event_dispatcher (AddEventDispatcher par call_tool) ; les paths d'objet widget demandent Asset.Asset ; print non renvoye -> ecrire dans un fichier du scratchpad ; widget_name est un Name (str())
- Un widget supprime laisse son evenement lie : tombstone (event `self.X.OnClicked` :!delete) AVANT RemoveWidget, sinon compile en erreur

#### Dettes restantes
- Icones d'objets dans le HUD des quickslots et UseItem (stub) -> SYS-Consumables ; 2e page (Fl. Bas) : ajouter des lignes UI_QuickslotRow a UI_Pg_Shortcuts
- Retour manette (B) dans le panneau de choix ferme tout le menu ; libelles bruts (Up / Left / Right), habillage -> UI-HUDPolish

#### Etat final
Les raccourcis (sorts et objets, jamais d'armes) s'assignent depuis le menu de jeu (page Raccourcis, ou Assigner dans Objets / Magie) ; valide en jeu par Nico, y compris la migration des quickslots de UI-RadialRefacto2.

### 19/12/2026 -- UI-RadialRefacto2 (radial a 3 onglets, point d'usage unique, quickslots generiques) -- VALIDE PIE (Nico, migration des quickslots validee avec UI-QuickslotAssign)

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
