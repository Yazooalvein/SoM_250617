# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 20/12/2026 -- SYS-Consumables (usage des objets : soin / mana, annulation, icones HUD) -- COMPILE, a valider PIE

#### BP_QuickUseComponent -- usage d'un objet (valide en jeu par Nico pour le coeur)
- UseItem (etait un stub) : refuse si bUsingItem, cooldown (ItemCooldownEnd, temps reel 1 s) ou quantite 0 ; lit DT_Item (FSoM_Item) ; refuse HealHP si PV pleins et RestoreMana si mana plein (objet non consomme) ; PurgeStatus refuse + log (pas de StatusEffects, objet conserve) ; sinon bUsingItem = true, PendingItemID, timer K2_SetTimer "FinishItemUse" (ItemUseDuration 0.6 s)
- FinishItemUse : RemoveItem(ID, 1) puis ApplyItemEffect(Effect, Value), cooldown, bUsingItem = false
- ApplyItemEffect(Effect, Value) : HealHP / RestoreMana -> SetStatValue(HealthCurrent / ManaCurrent, min(cur + Value, max)) + NS_Heal_Halo sur le heros (meme FX que la Pretresse) ; autre -> PrintString
- CancelItemUse : K2_ClearTimer "FinishItemUse", bUsingItem = false (rien consomme, pas de cooldown)
- IsBusy (pure) : renvoie bUsingItem (le blocage du lancer de sort viendra avec le refactor magie)
- Variables ajoutees : bUsingItem, PendingItemID, ItemUseDuration

#### BP_SoM_HeroCharacter
- Move : sort sans rien faire si QuickUseComponent.IsBusy() (pas de deplacement pendant l'usage)
- CancelItemUse appele dans ReceiveDamage (avant ResolveBlock : coup subi, pare ou non), IA_Dodge (apres l'acceptation, avec StopSprint / CancelCombo), IA_Attack_Light et IA_Attack_Heavy (attaque acceptee)

#### UI_QuickslotIcon -- icones d'objets
- Tick : si le slot est de type Item, icone depuis DT_Item (FSoM_Item.Icon) et voile vide ; sinon comportement des sorts inchange

#### Decisions de design (Nico)
- Un objet n'est jamais consomme s'il ne sert a rien (PV / mana pleins) ; la magie, elle, est consommee meme a PV pleins
- Coup subi, esquive et attaque annulent l'usage ; pas de deplacement pendant l'usage ; pas d'animation heros -> FX visuel seul
- Blocage du deplacement pendant un sort : reporte au refactor magie (CastSpell ne tient jamais bIsCasting, instantane, CastTime inutilise)

#### Pieges
- DSL : les noms de liaison (bind) sont uniques dans tout l'evenement, y compris entre branches (_category deja pris) -> prefixer (_i_)
- DSL : dans un composant, Actor.K2_GetActorLocation avec la cible (self.K2_GetActorLocation n'existe pas)
- DSL : une entree de graphe qui partage des noeuds avec d'autres (IA_Dodge) ne se lit que par EventGraph entier ; segment avec "/" entre accents graves ; l'ordre des champs du break de FSoM_Item = displayname, effect, stacksize, description, questid, category, value, pricepo, droppable, icon
- MCP : les modifications BP ne sont ecrites sur disque qu'apres save_asset (git status reste propre sinon)

#### Dettes restantes
- Bouton Utiliser (UI_ItemRow / page Objets) : non fait, decision Nico (plus tard)
- Quantite dans le HUD des quickslots ; FX des le debut de l'usage (le halo n'apparait qu'a la fin des 0.6 s) ; 2e page de raccourcis (Fl. Bas) ; Miel / Plante (lignes DT_Item) ; purge de l'Herbe -> SYS-StatusEffects ; blocage du deplacement en magie -> refactor magie ; animation d'usage -> ANIM-Pass1-Hero
- Edition de l'EventGraph du heros : le serveur a reconstruit les evenements Started (compile OK) ; surveiller roulade / dash / attaques

#### Etat final
Les consommables (Bonbon, Noix : soin ; Plante : mana a venir) s'utilisent via le radial et les raccourcis : 0.6 s, annulable par coup / esquive / attaque, objet consomme a la fin ; icones d'objets dans le HUD.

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

