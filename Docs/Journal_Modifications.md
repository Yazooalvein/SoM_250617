# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 20/12/2026 -- ART-Bestiaire (Loup, Taupe, Blob, Chauvesouris, Boss2 + Pretresse : creation, process automatique, rigs v2, clips, import UE, mini-map) -- IMPORTE, a valider en jeu (PIE)

#### Creation et process -- IMPORTE UE
- Nuit (Nico absent) : 5 creatures de bout en bout ; 4 rates (loup a 5 pattes, blob laid, taupe obese, Boss2 sans rapport avec la reference) -> **boucle automatique** `Art/Pipeline/auto/` : concept Qwen-Image-Edit PARTANT de la capture de Nico, juge VLM local Ollama `qwen2.5vl:7b` par questions oui/non (les notes 0-10 etaient trop genereuses), TRELLIS.2, controle de maillage Blender, juge sur 4 rendus, retries. Loup, Blob, Taupe, Boss2 regeneres ; Chauvesouris regeneree avec la boucle complete (juge par paires + vues LoRA Qwen Multiple Angles, Apache-2.0).
- Rigs v2 (skin auto Blender `ARMATURE_AUTO`) : cou/machoire/queue 3 segments/pattes 2 segments (Loup), crete + bras 2 segments (Taupe), face + 6 pattes 2 segments + faux 3 segments (Boss2), ailes 2 segments + membrane (Chauvesouris). Blob inchange (valide par Nico).
- Fiches d'animation `Docs/Architecture/Bestiaire_Fiches_Anim.md` (ecrites par Claude, a corriger par Nico) ; clips reecrits (anticipation, tenues, ressorts) dont des morts propres a chaque creature. 37 clips au total.
- Mini-map `/Game/Maps/Test/L_Test_Bestiaire` : 5 zones, un acteur par clip, sol solide, lecture en boucle reglee sur le composant, chauves-souris a 70 cm. Generee par `Art/Pipeline/auto/ue/mk_level.py`.
- Pretresse (humanoide, sans animation) dans /Game/Art/Characters/Pretresse/ ; baton non fait. UniRig etudie et ecarte (WSL2 absent, noeud ComfyUI experimental, noms d'os incompatibles avec les clips).

#### Garde-fous -- VALIDE (automatique)
- `anim_qa.py` (Blender, branche dans rest.sh) : etirement d'arete, clip fige, penetration du sol. A trouve le bras-ruban de la taupe et la mort du Boss2 sous le sol (corriges). `ue/qa_level.py` : 37 acteurs OK (mesh, materiau, animation en boucle, pose qui change).
- Bugs resolus : lumiere noire dans la map = `unreal.Rotator(roll, pitch, yaw)` (ordre des arguments) ; pas de sol = plans sans collision, ajout d'un cube `Sol_Collision` ; "aucune animation" au PIE = `set_animation/play` non persistes, il faut `SingleAnimationPlayData` sur le composant ; un seul clip importe = FBX sans `bake_anim_use_all_actions=True`.

#### Dettes restantes
- Pas de BP d'ennemi ni d'ABP pour ces mobs ; AnimNotify a poser (cle `evenements` des JSON) -> ENEMY-Mountain / ENEMY-Boss2
- Mort de la Chauvesouris : l'acteur doit tomber (gravite) via BP_FlyingComponent ; mort de la Taupe : passe sous z = 0 volontairement (dissolution) -> ENEMY-Mountain
- Kid Goblin, baton et animations de la Pretresse, validation visuelle de Nico (fiches d'animation, echelles, poids des faux) -> prochaine session art

#### Etat final
Bestiaire importe dans UE et teste automatiquement ; seul le jugement en PIE de Nico manque.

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
