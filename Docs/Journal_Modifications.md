# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 19/12/2026 -- COMBAT-Block (garde simple a absorption partielle) -- VALIDE PIE (Nico)

#### Blocage -- VALIDE PIE
- Nouveau composant BP_BlockComponent (/Game/Systems/Combat/, sur le heros : BlockComponent) : StartBlock / StopBlock / ResolveBlock(Damage, Causer, Instigator) -> FinalDamage, bBlocked, bBroken ; ClearGuardBreak (timer)
- IA_Block (Started / Canceled / Completed) -> StartBlock / StopBlock ; refuse en roulade / dash ; marche lente 220 pendant la garde ; lock-on independant de la garde
- HC.ReceiveDamage : apres bIsInvincible / bIsDead, ResolveBlock puis SetStatValue(HealthCurrent, PV - FinalDamage) ; coup pare = son d'impact seul (pas de flash ni de camera shake)
- ResolveBlock : garde levee ET Causer sans tag Unblockable ET Instigator dans l'arc frontal (120 deg) ; absorption = clamp(AbsorptionBase1H 0.6 + 0.03 x (HeroLevel - 1), 0.2, 0.9)
- Cout stamina en POURCENTAGE (retour Nico) : (Damage / HealthMax) x StaminaMax x StaminaCostRatio (1.5) ; stamina insuffisante -> garde brisee (degats complets, StopBlock, indisponible GuardBreakDuration 1 s)
- Sprint, attaques legeres / lourdes impossibles pendant la garde ; IA_Dodge appelle StopBlock avant StopSprint
- Tag Unblockable pose sur le CDO de BP_SporeCloud (les autres sources restent blocables)
- Bug resolu : mort du heros un coup trop tard -- cause : le test PV <= 0 lisait les PV AVANT le SetStatValue ; fix : test sur PV - FinalDamage (dans les deux branches de ReceiveDamage)

#### Dettes restantes
- HeroLevel (variable provisoire du composant) et niveau du mob fixe a 1 -> SYS-ZoneLevel / stat de niveau
- AbsorptionBase2H non lue (pas d'arme 2M) ; reglages de garde dans le composant, pas dans DT_Weapons -> avec les armes 2M / evolutions du bouclier
- Regeneration de stamina non suspendue pendant la garde ; PlayGuardPose absente (pas de pose de garde) -> ANIM-Pass1-Hero
- Strafe du lock-on = BS_Unarmed_Strafe (placeholder, anim sans arme) -> ANIM-Pass1-Hero

#### Etat final
Garde fonctionnelle et validee en jeu par Nico ; valeurs (ratio 1.5, absorption 60 %) a reajuster a l'usage.

