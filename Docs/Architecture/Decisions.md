# Decisions Architecturales -- Shadow of Mana

Ce fichier centralise toutes les decisions importantes prises sur le projet.
Objectif : retrouver en 30 secondes POURQUOI une chose a ete faite sans fouiller le journal.

Format : chaque decision = date + contexte + decision + raison + consequences.

---

## PATTERNS ETABLIS -- Constitution technique du projet

### [PERMANENT] Actions contextuelles (23/12/2026, demande de Nico)
**Regle** : toute action contextuelle (ramasser, ouvrir, activer, parler...) passe par BPI_Interactable : GetInteractPrompt donne le verbe (vide = pas d'invite), Interact execute. Aucun widget d'invite ni ecoute de la touche propre a un acteur : BP_InteractionComponent choisit la cible et affiche l'invite.

### [PERMANENT] Blocage et poison (24/12/2026, demande de Nico)
**Regle** : la garde reduit les degats bruts d'une attaque empoisonnee mais n'empeche jamais l'empoisonnement.

Ces regles s'appliquent a TOUT nouveau systeme. Les lire avant de concevoir quoi que ce soit.

### [PERMANENT] Persistance -- BPI_Saveable
**Regle** : Tout systeme ayant un etat a persister entre les sessions implemente BPI_Saveable.
SaveData() ecrit dans BP_SaveGame_SoM. LoadData() reconstruit l'etat depuis les donnees sauvegardees.
Le GameMode itere sur GetComponentsByInterface(BPI_Saveable) -- il ne connait pas les details.
**Raison** : Decouplage total. Ajouter un nouveau systeme = implementer l'interface, zero modification du GameMode.
**Systemes actuels** : BP_InventoryComponent, BP_ComboManagerComponent, BP_MagicComponent, BP_AttributeSet_Base, BP_WorldStateComponent (fontaines activees, boss vaincus, fonctions debloquees)
**Limite** : l'interface n'atteint que les composants du heros ; un composant porte par un acteur du niveau (ex. BP_FountainComponent) lit son etat dans un composant du heros (WorldState)
**Systemes futurs** : BP_QuestComponent (C4), BP_ForgeComponent (C3), BP_CorruptionComponent si etat persistant
**Ne pas faire** : Collecter les donnees directement dans GameMode.OnFountainRest par type concret.

### [PERMANENT] Modification de stats -- SetStatValue
**Regle** : Toute modification de stat passe par SetStatValue(StatName, Value). Zero exception.
Notification via OnStatChanged. L'UI ne poll jamais.
**Raison** : Un seul point de modification = debug trivial, pas de desync UI possible.
**Ne pas faire** : SET direct sur une variable de stat depuis un Blueprint externe.

### [PERMANENT] Etat metier -- jamais dans HC
**Regle** : BP_SoM_HeroCharacter = coordinateur leger uniquement. Tout etat metier vit dans un composant dedie.
Si une donnee peut appartenir a un composant existant, elle y va.
Si aucun composant n'est adapte, creer un nouveau composant avant d'ajouter a HC.
**Raison** : HC devient un God Object si on y accumule de l'etat. Chaque composant est testable et remplacable independamment.
**Composants actuels** : BP_ComboManagerComponent (arme+combat), BP_InventoryComponent (armes connues),
BP_MagicComponent (sorts+deites), BP_CorruptionComponent (corruption), BP_CombatLockOnComponent (lock-on)
**Ne pas faire** : Ajouter une variable d'etat directement sur HC sans passer par un composant.

### [PERMANENT] Source de verite unique
**Regle** : Toute donnee a un et un seul proprietaire. Jamais dupliquer une donnee entre deux systemes.
| Donnee | Proprietaire unique |
|---|---|
| Arme equipee | ComboManager.CurrentWeaponID |
| Armes connues | InventoryComponent.DiscoveredWeapons |
| Objets portes / stock de fontaine | InventoryComponent.CarriedItems / StoredItems (ecriture par AddItem / RemoveItem / RefillFromStorage uniquement) |
| Etat magie (sorts, deites) | MagicComponent |
| Raccourcis (quickslots sort-ou-objet) | BP_QuickUseComponent.Quickslots (ecriture : SetQuickslot) ; le champ SaveGame.Quickslots est en lecture seule (anciennes saves) |
| Stats heros | AttributeSet |
| Etat corruption | CorruptionComponent |
| Save courante | GameMode.CurrentSaveGame |
| Raccourcis ouverts | BP_WorldStateComponent.OpenedShortcutIDs (BP_Shortcut_Base.bOpened n'est qu'un reflet lu au BeginPlay / OnGameLoaded) |
| Fontaines activees | BP_WorldStateComponent.ActivatedFountainIDs (BP_FountainComponent.bIsActivated n'est qu'un reflet lu au BeginPlay / OnGameLoaded) |
| Essence lachee a la mort (valeur, carte, position) | BP_WorldStateComponent.PendingEssenceAmount / Map / Location (ecriture : SetEssenceDrop ; effacement : ClearEssenceDrop) ; BP_EssenceDrop n'est qu'un reflet, recree par GameMode.RespawnPendingEssenceDrop |
| XP et niveau par arme | BP_WeaponProgressComponent.WeaponProgress (ecriture : GrantWeaponXP uniquement) |
| Etat lock-on | BP_CombatLockOnComponent |
| Stats ennemi | BP_EnemyStatsComponent (sur chaque ennemi) |
| Boss vaincus (etat du monde) | BP_WorldStateComponent.DefeatedBossIDs (sur HC) |
| Bornes min/max des stats | BP_AttributeSet_Base.SetStatBounds (seul point d'ecriture) |
**Ne pas faire** : Stocker CurrentWeaponID a la fois dans HC et dans ComboManager.

### [PERMANENT] Extensibilite par interface Blueprint
**Regle** : Des qu'un comportement va concerner plusieurs systemes heterogenes, creer une interface Blueprint.
Ne pas brancher en dur sur des types concrets quand une interface suffit.
**Raison** : Un nouveau systeme = implementer l'interface, pas modifier tous les appelants.
**Interfaces actuelles** : BPI_Saveable, BPI_Interactable, BPI_Lockable, BPI_EnemyEvents (ex-BPI_BossEvents)
**Interfaces futures probables** : BPI_Damageable, BPI_StatusEffectable
**Ne pas faire** : Switch sur des types concrets pour appeler des comportements communs.

### [PERMANENT] Points d'entree uniques
**Regle** : Toute action significative a un unique point d'entree nomme explicitement.
Ne jamais contourner ces points d'entree, meme "pour aller plus vite".
| Action | Point d'entree unique |
|---|---|
| Changer l'arme equipee | ComboManager.EquipWeapon(WeaponID, WeaponLevel) |
| Modifier une stat | AttributeSet.SetStatValue(StatName, Value) |
| Declencher une save | GameMode.ActivateFountain(FountainID) (1re activation) / OnFountainRest(FountainID) (repos) |
| Remettre le monde a zero (ennemis normaux) | GameMode.OnWorldReset (dispatcher, envoye par OnFountainRest et ApplyLoadedSave) |
| Laisser / recreer le drop d'Essence du heros | WorldState.SetEssenceDrop (ecriture) puis GameMode.RespawnPendingEssenceDrop (acteur) ; jamais de SpawnActor de BP_EssenceDrop direct |
| Lire / appliquer / effacer la save | GameMode.LoadGame / ApplyLoadedSave / DeleteSave (HasSave pour tester) |
| Lancer un sort | MagicComponent.CastSpell(SpellID) |
| Ajouter une arme connue | InventoryComponent.AddWeapon(WeaponID) |
| Gagner un objet (drop, coffre, achat) | InventoryComponent.AddItem(ItemID, Qty) |
| Utiliser un emplacement sort / objet / arme (radial, quickslots, menu) | BP_QuickUseComponent.UseSlot(Kind, SlotID) ; UseQuickslot(SlotKey) pour un raccourci |
| Interagir avec un Actor | BP_InteractionComponent.TryInteract -> BPI_Interactable.Interact(Instigator) |
| Activer le lock-on | BP_CombatLockOnComponent.ActivateLockOn |
**Ne pas faire** : Appeler SaveGameToSlot directement depuis un Blueprint quelconque.

### [PERMANENT] Persistance du monde facon Dark Souls (20/12/2026, decision de Nico)
**Regle** : tout changement durable de l'etat du monde ou du heros est sauvegarde IMMEDIATEMENT (GameMode.AutoSave) et ne s'annule jamais a la mort : raccourcis ouverts (porte, echelle, ascenseur, pont), boss et mini-boss vaincus, objets et armes ramasses, coffres ouverts, murs illusoires dissipes, PNJ / ennemis uniques vaincus. Seuls reapparaissent les ennemis normaux (OnWorldReset) ; l'Essence est lachee au sol a l'endroit de la mort (BP_EssenceDrop).
**Mise en oeuvre** : la mort NE recharge PAS la save (GameMode.RespawnAtLastFountain : heros a la derniere fontaine, effets de statut purges, OnWorldReset, AutoSave) ; ApplyLoadedSave = lancement / Continue uniquement (puis PV / endurance / mana au max). AutoSave reutilise LastFountainID de la save courante ; sans save courante (aucune fontaine activee) il ne fait rien.
**Hooks actuels** : BP_Shortcut_Base.Interact, BP_Enemy_Boss_Base.KillMeNow, BP_WeaponPickup.Interact, RespawnAtLastFountain (qui persiste aussi le drop d'Essence), BP_EssenceDrop (recuperation). **A brancher** a chaque nouveau systeme persistant (coffre, mini-boss, mur illusoire, raccourci magique) ; ne PAS brancher AddItem tel quel (appele au BeginPlay avant LoadData : risque d'ecraser la save).
**Essence (SYS-EssenceDrop, 21/12/2026)** : le drop est dans le WorldState (un seul a la fois, avec sa carte) et dans la save ; une 2e mort le remplace, meme a 0 Essence ; mort en arene de boss : le drop reste dans l'arene (decision Nico). Respawn a la fontaine : heros pose a la position de la fontaine + demi-hauteur de capsule + 5 (l'origine d'un acteur fontaine est au sol).
**Dettes** : drops d'objets des ennemis et achats non sauvegardes en continu ; la save courante vit dans le GameMode (perdue au changement de carte) -> SYS-FountainTravel.

### [PERMANENT] Sauvegarde -- sauvegarder le delta, pas l'etat derive
**Regle** : Ne jamais sauvegarder une donnee qui peut etre reconstruite depuis une source existante (DataTable, calcul).
Sauvegarder uniquement ce qui ne peut pas etre recalcule : le delta, les flags, les compteurs.
**Exemple concret** : LockedDeities (Array<Name>) est sauvegarde, pas UnlockedSpells (Map<Name, FSoM_DeitySpells>).
Au load : reconstruction depuis DT_Deities via UnlockDeity() pour chaque deite non bloquee.
**Raison** : Robuste aux modifications futures des DataTables. Pas de desync possible entre SaveGame et source de verite.
**Ne pas faire** : Sauvegarder une Map complexe qui est une vue calculee depuis une DataTable.

---

## MONDE -- C2b (25/12/2026, MAP-Mountain)

### [27/12/2026] Niveaux de l'acte 1 : arriver au 20 sans farm
**Decision** (Nico) : un joueur qui ne farm pas affronte l'Artificier (20) au niveau 20 ; un peu de farm paie la forge ou donne 22+. Leviers : Essence x1.7 des le niveau 9, C3 / C4b / Fauve / Artificier abaisses.

### [25/12/2026] Magie acte 1, niveau 25, compagnons
**Decision** (Nico) : pendant l'acte 1 seule la Pretresse lance de la magie (heros et Suivante : acte 2) -- a appliquer au sort Lumina du heros ; niveau max 25 avec cout d'Essence adouci apres 10 ; garcon loup = forgeron de fortune apres le Jewel ; PNJ accompagnateurs mis de cote.

### [25/12/2026] Acte 1 : boss de la montagne, magie et niveau max
**Decision** (Nico) : Gardien = Boss2 a l'entree du village des nains (eveil a la Corruption) ; Jewel = boss de fin des Mines (libere Colosse et Gnome) ; Suivante presente des le debut, separee au Boss1 et au Boss2 ; magies utilisables par le heros seulement apres la fin de l'acte 1 ; niveau max de l'acte 1 = 25. Plan : Continent_Sud_Plan.md.

### [25/12/2026] Fin de C2 : Gardien, puis village des Gnomes, puis Mines
**Decision** (Nico) : la grotte mene au village par un tunnel, les Mines sont une branche depuis le village ; greybox en blocs de tout C2 avant d'affiner. L_C2_Region testee en jeu : suffisante pour l'instant, a affiner plus tard.
**Consequences** : forge / arc / Gnome apres le Boss2.

### [25/12/2026] Boss a l'entree de la grotte et nacelle vers la prairie
**Decision** (Nico) : un boss garde l'entree de la grotte de C2b ; R3 relie le parvis a la prairie de depart pour y revenir vite ; la Pretresse ne pourra pas sauver le heros cette fois (raison a trouver ; piste proposee par Claude, non validee : eboulement qui scelle la grotte, coherent avec l'Eveil d'Ombre = mort face au Boss2).
**A revoir** : articulation avec les zones 5/6, le hub Gnomes et l'arene Boss2 de Zones_C2.md.

### [25/12/2026] Ascenseurs -- BP_Shortcut_Lift (SYS-ShortcutLift)
**Decision** : enfant de BP_Shortcut_Base (meme etat WorldState.OpenedShortcutIDs + AutoSave) ; seule l'activation est sauvegardee, pas la position de la plateforme (en bas au chargement si active). Un seul Blueprint pour vertical et diagonale (TravelOffset).

## INFRA -- economie de tokens (19/12/2026, INFRA-EconomieTokens)

- **Contexte** : quota hebdomadaire Pro epuise trop vite ; ~30k tokens charges avant tout travail (CLAUDE.md 24 Ko lu deux fois, Journal et ART_Pipeline_Session entiers, ~60 descriptions de skills a chaque echange, connecteurs inutiles).
- **Decision** : CLAUDE.md < 6 Ko, detail lu a la demande (table "A lire quand") ; opusplan + effort medium + sous-agents Haiku ; plugins Blender/mattpocock et connecteurs claude.ai coupes par defaut ; skills som-* versionnes dans .claude/skills ; tout le travail dans Claude Code (claude.ai ne relit plus le repo).
- **Consequences** : ne jamais remettre de detail dans CLAUDE.md (jalons -> Roadmap, dettes -> Dettes.md, gotchas -> Regles_BP.md, carte -> Carte_Architecture.md) ; session art via Outils/claude_art.bat ; lire les docs par section.

---

## ART -- generation automatique du bestiaire (20/12/2026, ART-Bestiaire)

- **Contexte** : les 4 mobs generes de nuit etaient rates (loup a 5 pattes, blob laid, taupe obese, Boss2 sans rapport avec la reference) : prompts inventes au lieu de la capture de Nico, controle trop leger.
- **Decision** : boucle `Art/Pipeline/auto/` hors Claude : concept Qwen-Image-Edit en img2img sur la reference ; juge VLM local Ollama `qwen2.5vl:7b` par QUESTIONS OUI/NON propres a la creature (les notes 0-10 d'un 7B sont trop genereuses) ; departage par paires a deux ordres ; vues de cote / dos par LoRA Qwen Multiple Angles ; TRELLIS.2 ; controle de maillage Blender ; garde-fous d'animation (`anim_qa.py`, `ue/qa_level.py`). Fiches d'animation ecrites avant les clips. Rigs v2 par skin auto Blender.
- **Ecarte** : UniRig (WSL2 absent, noeud ComfyUI experimental, noms d'os incompatibles avec les clips) ; CLIP / DINO comme juge (proxys faibles selon la litterature) ; Pixal3D (acces bloque dans l'UE).
- **Consequences** : toujours partir de l'image de reference ; un nouveau mob = un spec `specs/<nom>.json` + une fiche d'animation ; fermer UE avant ComfyUI (VRAM 12 Go) ; import FBX avec `bake_anim_use_all_actions=True` ; animation de mini-map via `SingleAnimationPlayData` (pas `play()`).

---

## PLANIFICATION C2 (17/12/2026)

### [17/12/2026] C2 = deux regions jouables : C2a village, C2b montagne de Gnome
**Contexte** : la roadmap C2 visait « une zone quasi complete » avec une vingtaine de jalons sans ordre.
**Decision** : C2a Sortie du village (2 zones de mobs + arene Boss1 : armes + radial, montee de niveau, objets) puis C2b Montagne de Gnome (2 zones + arene Boss2 : magie Gnome, forge, arc, ennemis de la montagne). Chaque region est un jalon jouable de bout en bout.
**Raison** : deux points de validation jouables au lieu d'un ; C2a reutilise le contenu C1 (Lapyn, Sporgnon, Dardelle, Mante) dans une vraie region.
**Consequences** : L_C1_Zone01 sert de base a MAP-VillageExit ; forge et arc absents de C2a ; Luna reportee en C3.

### [17/12/2026] Ennemis de la montagne -- loups sauvages, taupes, blobs
**Decision** : les loups de C2b sont des animaux sauvages, pas des membres de la Tribu Loup.
**Raison** : la Tribu Loup et son conflit avec les DragonFolk sont reserves a l'Acte 2 (SESSION-ZonesA2).

### [17/12/2026] Arbre de talents generique -- armes et magie
**Decision** : un seul systeme d'arbre (SYS-TalentTree : noeuds en DataTable, composant de deblocage, widget d'arbre) sert les arbres d'armes (forge) et les arbres de deites (MAGIC-TreeModule).
**Raison** : extensibilite par les donnees ; un nouvel arbre = un jeu de donnees, pas une nouvelle implementation.
**Consequences** : architecture detaillee en som-jalon-design de SYS-TalentTree, avant MAGIC-TreeModule et FORGE-Draft ; les bonus de coup parfait (variables du ComboManager) migrent vers les arbres d'armes.

### [17/12/2026] Consommables -- radial ET quickslots
**Decision** : les consommables sont utilisables en combat depuis le radial et depuis les quickslots.
**Consequences** : MagicComponent.Quickslots (sorts seuls, source unique) doit accueillir un emplacement generique sort-ou-objet, probablement dans un composant dedie -> a trancher en som-jalon-design de SYS-Consumables.

### [17/12/2026] Menu pause -- consultation et objets, depenses aux fontaines
**Contexte** : Nico veut un menu pause avec inventaire et objets des C2 ; la decision du 05/06/2026 reserve la gestion (niveau, magie) aux fontaines.
**Decision** : le menu pause (UI-PauseMenu, vraie pause) donne acces a l'inventaire, a l'equipement, aux stats et aux options ; les depenses (montee de niveau, talents, forge) restent aux fontaines et au forgeron. Le Menu Inventaire de la fontaine ouvre le meme ecran d'inventaire.
**Raison** : garder la tension Dark Souls (progression liee aux fontaines) tout en rendant les objets gerables hors fontaine.
**Consequences** : decision du 05/06/2026 precisee, pas annulee ; CommonUI ou UMG simple a trancher en som-jalon-design de UI-PauseMenu.

### [17/12/2026] XP des armes comptee des C2a
**Decision** : SYS-WeaponXP compte l'XP d'arme a l'usage des la Phase 1 ; la forge (C2b) l'exploite.
**Raison** : le joueur arrive a la forge avec des armes deja progressees, son temps de jeu en C2a compte.

### [17/12/2026] Animations du heros -- ANIM-Pass1 scinde
**Decision** : ANIM-Pass1-Tech (rename ABP_Hero, tete/col, DeathMontage) en Phase 1 ; ANIM-Pass1-Hero (nouvelles animations) quand la source est choisie ; COMBAT-ArmesTuning toujours apres ANIM-Pass1-Hero.
**Raison** : les reglages d'armes (fenetres coup parfait, collisions) dependent des animations ; les regler avant = travail jete.

---

## QA -- purge des dettes C1 (17/12/2026, QA-DettesC1)

### [17/12/2026] CanAttack supprime -- l'attaque se bloque sur l'etat reel du heros
**Contexte** : ComboManager.CanAttack valait toujours true (aucun SET false) ; l'intention d'origine etait d'empecher l'attaque pendant les esquives. Une attaque pendant la roulade coupait le montage de roulade avant OnCompleted (Is Rolling / bIsInvincible restaient a true).
**Decision** : variable supprimee ; HC.IA_Attack_Light/Heavy testent not (Is Rolling or Is Dashing).
**Raison** : un drapeau jamais tenu a jour ment ; l'etat d'esquive existe deja sur le heros.
**Consequences** : un futur etat bloquant (etourdi, cast...) s'ajoute a cette condition ou passe par un etat centralise (SYS-StatusEffects).

### [17/12/2026] Point de lock -> halo de la cible (HUD-LockOutline, VALIDE PIE)
**Contexte** : le point de lock (24 px bleu clair) est quasi invisible sur le Boss1 (tete verte et claire) ; un reglage par ennemi (LockDotOffset, couleur) ne tient pas pour les futurs designs.
**Decision** :
- Halo flou autour de la silhouette (pas un trait net) : M_PP_LockHalo / MI_PP_LockHalo (/Game/VFX/PostProcess), post-process apres tonemapping pose une fois sur FollowCamera ; r.CustomDepth=3 (stencil)
- La cible fournit ses meshes + une valeur de stencil : BPI_Lockable.GetLockMeshes ; **stencil 1 = ennemi (rouge sombre), 2 = autre lockable (autre couleur)**
- Le PC pilote (option B) : RefreshLockHighlight / ClearLockHighlight sur OnLockOnActivated / OnLockOnDeactivated, HighlightedTarget retient la cible allumee. Option A ecartee (chaque ennemi s'allume dans OnSelfLocked) : HandleTargetDeath n'envoie pas Deactivated -> halo reste sur la cible mourante, et chaque nouveau lockable devrait recabler
- **Masquage par profondeur** : le halo n'est pas dessine la ou la scene est plus proche de la camera que la cible (SceneDepth + DepthBias < CustomDepth de la cible). Tout ce qui est devant masque : heros, armes, sorts, PNJ, objets, **murs compris** (plus de halo a travers les murs)
- Point de lock garde masque (bShowLockDot)
**Raison** : se base sur la silhouette -> aucun reglage par ennemi et independant de l'echelle du mob/boss ; masquage automatique pour tout objet futur.
**Ecarte** : taguer les objets qui masquent (heros en stencil 3 essaye puis retire) -> chaque arme, sort, PNJ aurait du etre tague, oubli garanti.
**Consequences** : un nouveau lockable implemente GetLockMeshes, rien d'autre ; reglages a l'oeil dans MI_PP_LockHalo (EnemyColor, OtherColor, Radius, StepPx, Intensity, DepthBias 50 cm).

### [17/12/2026] Boss1 -- Eclats tete chercheuse puis ligne droite
**Decision** : BP_Boss1_Shard suit le heros pendant HomingDuration (0.5 s, acceleration 3000) puis file tout droit ; depart a la hauteur du centre du heros.
**Raison** : menace lisible a distance mais esquivable (pas de suivi permanent).

### [17/12/2026] GOTCHA -- DSL : (range stop) est exclusif
**Contexte** : SelectPattern ecrit (range (- Length 1)) -> ForLoop jusqu'a Length - 2 ; le dernier pattern (Eclats) n'etait jamais candidat.
**Regle** : parcourir un tableau = (range (Array_Length X)) ou (for item array) ; verifier le LastIndex reel (GetNodeInfos) en cas de doute.

---

## MONDE / ENNEMIS -- carte C1 (16/12/2026, MAP-C1Level)

### [16/12/2026] Fontaine = feu Dark Souls
- Premiere activation : point de reprise + save (ActivateFountain), sans soin ni reapparition
- Se reposer (menu) : soin, purge, reapparition des ennemis normaux, save (OnFountainRest)
- Mort et Reprendre rechargent la save et remettent aussi les ennemis a zero (ApplyLoadedSave -> OnWorldReset)

### [16/12/2026] Ennemis normaux poses via BP_EnemySpawnPoint
- Le point possede l'ennemi (EnemyClass, EnemyLevel) et le recree sur GameMode.OnWorldReset ; aucun etat d'ennemi normal dans la save
- Boss hors de ce systeme : etat dans WorldState.DefeatedBossIDs
- BP_Enemy_Base : AutoPossessAI = Placed in World or Spawned ; EnemyLevel Expose on Spawn

### [16/12/2026] Nouveau mob = parametrage de BP_Enemy_Base
- AttackMontage / HitMontage / DeathMontage + AN_EnemyContactHit (DoContactHit, cone 120 deg) ; table DT_Prog_<Mob> ; pas de logique dupliquee
- Sans AttackMontage : chemin historique a l'epee (Knight)

### [16/12/2026] Fontaine contextuelle par RequiredBossID
- Une fontaine posee peut dependre d'un boss (cachee tant qu'il n'est pas vaincu) ; WorldState.OnBossDefeated la reveille
- Sert de save post-boss (plus de save automatique a la mort du boss)

### [16/12/2026] GOTCHA -- Expose on Spawn avec une classe de base
- SpawnActor dont la classe est une variable de type BP_Enemy_Base passe la valeur de la BASE pour chaque variable Expose on Spawn -> ecrase les valeurs de l'enfant (AttackRadius 200 au lieu de 150). N'exposer que ce que le spawner fournit

### [16/12/2026] GOTCHA -- outils MCP
- DSL Edit qui ajoute une entree au graphe repasse par une reconstruction complete (avertissement "full-rebuild path") -> verifier les boites de commentaire du graphe apres coup
- Python : pas de spawn d'acteur dans le monde PIE depuis l'editeur ; poser l'acteur dans le niveau editeur puis lancer la PIE
- Python : les variables de composant non Instance Editable refusent set_editor_property sur une instance placee

## SAVE -- chargement au lancement (16/12/2026, SYS-LoadGame)

### [16/12/2026] Page d'accueil = niveau dedie L_MainMenu
- Option A retenue : L_MainMenu (BP_SoM_GameMode_Menu, enfant du GameMode : herite HasSave/DeleteSave) puis OpenLevel du niveau de jeu
- L'intention (Nouvelle partie / Reprendre) traverse OpenLevel dans BP_SoM_GameInstance.LaunchIntent ; la GameInstance ne porte aucune donnee de jeu
- Raison : le monde ne tourne pas derriere le menu ; evolue vers 3 emplacements et ecran titre sans refonte

### [16/12/2026] LoadData REMPLACE l'etat, un seul chemin de chargement
- LoadData de chaque BPI_Saveable remet le composant dans l'etat de la save (SET, Map_Clear avant reconstruction) -- jamais d'ajout sur l'etat courant
- GameMode.ApplyLoadedSave = seul chemin (lancement + mort) ; l'arme equipee est restituee par HC.EquipWeapon (spawn + posture), pas par ComboManager.EquipWeapon seul

### [16/12/2026] Acteurs du niveau dependants de la save -> OnGameLoaded
- La save de Reprendre est appliquee une image apres les BeginPlay : un acteur qui lit l'etat sauve a son BeginPlay (boss vaincu, pickup ramasse) s'abonne aussi a GameMode.OnGameLoaded et refait sa verification
- Futur : respawn des ennemis a la fontaine, coffres, portes -> meme abonnement

### [16/12/2026] GOTCHA -- DSL Write efface les commentaires des entrees non reecrites
- BlueprintDslToolset.Write (upsert) supprime les boites de commentaire des entrees du meme graphe absentes du texte ecrit
- Modification ciblee : Read du graphe + Edit (scope graphe) ; reserver Write aux graphes neufs ou reecrits en entier

## COMBAT / HUD -- file des coups et cible (15/12/2026)

### [15/12/2026] File des coups -- un seul appui, repere ComboWindow dans le montage
- Pendant un coup, HandleAttack memorise l'appui (BufferedInput, le dernier gagne) au lieu de relancer un montage
- Le coup suivant part au notify AN_ComboWindow (place dans chaque montage, 65 % par defaut, reglable a l'oeil) ; sans repere : a la fin du montage (ResetCombo)
- Seule l'esquive coupe un coup : IA_Dodge acceptee -> ComboManager.CancelCombo + DisableWeaponCollision
- Les notifies retrouvent leur composant par GetComponentByClass sur le porteur du mesh, jamais par cast sur le hero

### [15/12/2026] Degats du hero sur ses stats -- critique plafonne a 75 %
- Degats = Attaque x WeaponCoeff x critique x bonus coup parfait ; DT_Weapons.Stats.Damage n'est plus lu
- Chance de critique = stat du hero + chance de l'arme, plafond 75 % (eviter que le critique devienne systematique) ; multiplicateur propre a l'arme (DamageCrit)
- Tirage aleatoire stocke dans une variable (bLastHitCrit) : un noeud pur (RandomFloat) relie a plusieurs consommateurs peut etre re-evalue

### [15/12/2026] GOTCHA -- DSL : instruction apres des blocs de pins
- Dans un event Enhanced Input, une instruction ecrite apres (:`Started` ...) (:`Completed` ...) n'a pas de pin d'origine fiable : une reconstruction complete l'a recablee (le saut appelait StopJumping juste apres Jump)
- Toujours ecrire l'instruction dans chaque bloc de pin concerne

### [15/12/2026] Coup parfait -- fenetre dans le montage, bonus propre
- Fenetre = notify state ANS_PerfectWindow pose dans chaque montage (option A) : se regle a l'oeil, sans code
- Appui dans la fenetre -> coup suivant immediat ; appui deja en file avant la fenetre -> coup normal (anti-matraquage)
- Bonus propre au coup parfait, distinct du critique (le critique garde son interet) ; C1 = vitesse 1.4 + degats x1.3, extensible (vitesse+, soin...) en C2
- Etat porte par le ComboManager (bCurrentHitPerfect, source unique) ; l'arme le lit pour le bonus de degats

### [15/12/2026] Infos de cible via BPI_Lockable
- GetTargetInfo (nom, niveau, % PV) et GetLockDotLocation : le HUD et le PC ne castent plus vers BP_Enemy_Base
- Le point de lock est decale par ennemi (LockDotOffset) ; la camera continue de viser l'acteur

### [15/12/2026] GOTCHA -- un widget masque ne Tick pas
- Un UserWidget Collapsed/Hidden ne recoit plus Tick : masquer un conteneur interne (ex. VB_Target), jamais le widget lui-meme

### [15/12/2026] GOTCHA -- DSL Edit sur HeroCharacter : utiliser scope = "EventGraph"
- Un Edit sans scope reconstruit tout l'asset et peut casser une fonction voisine (EquipWeapon : pin Spawn Transform) ; avec scope "EventGraph" seul le graphe vise est reconstruit

## ENNEMIS -- stats et niveau (15/12/2026)

### [15/12/2026] Stats ennemies dans un composant dedie -- BP_EnemyStatsComponent
**Decision** : les stats d'un ennemi vivent dans BP_EnemyStatsComponent (TMap StatValues, GetStatValue / SetStatValue / OnStatChanged), pas dans des variables de BP_Enemy_Base ni dans BP_AttributeSet_Base.
**Pourquoi** : meme API que le hero sans embarquer la jauge stamina, la corruption ni la progression par usage ; les boss et les types C2 heritent du composant sans toucher a l'AttributeSet.
**Ne pas faire** : relire une variable CurrentHealth/MaxHealth sur l'ennemi (supprimees) ; ecrire StatValues hors de SetStatValue.

### [15/12/2026] Niveau par ennemi, table de progression par type
**Decision** : chaque ennemi a un niveau (EnemyLevel) ; InitStats(Level) lit la ligne correspondante de la table de progression de son type (DT_Prog_EnemyBase en C1, une table par type ensuite). Ligne absente -> repli sur le niveau inferieur existant.
**A venir** : le niveau sera fixe par la zone (range de niveaux) -> SYS-ZoneLevel. Le niveau fait varier l'Essence (colonne EssenceDrop) ; calibrage -> SESSION-Economie.
**Pas de table d'armes ennemies** : les ennemis ne changent jamais d'arme (lore) ; les degats de leur arme = stat Attaque du porteur.

### [15/12/2026] Fontaine -- soigner et purger AVANT d'ecrire la save
**Decision** : OnFountainRest = ApplyFountainEffects -> CollectSaveData -> CollectFountainTransform -> WriteSave.
**Pourquoi** : la save doit contenir l'etat apres repos (PV pleins, Corruption purgee), sinon un rechargement restaure la Corruption d'avant la purge.

### [15/12/2026] GOTCHA -- message d'interface sur un acteur pending kill
**Probleme** : envoyer un message BPI (IsDeadOrDestroyed) a une cible en cours de destruction leve "pending kill" a chaque frame.
**Regle** : IsValid(cible) imbrique AVANT tout message d'interface sur une reference d'acteur qui peut mourir.

### [15/12/2026] GOTCHA -- exclure le porteur par reference, jamais par DisplayName
**Probleme** : l'epee du hero a blesse le hero malgre un filtre GetDisplayName(OtherActor) != GetDisplayName(Owner).
**Regle** : comparer les references d'acteurs (OtherActor != GetOwner), et ne pas envoyer ReceiveDamage quand TryDealDamage n'a pas valide le coup (degats 0).

## ART PIPELINE -- conventions d'export Blender -> UE5.7 (14/12/2026)

Reference : Docs/Architecture/ART_Pipeline.md. Suivi : Docs/Architecture/ART_Pipeline_Session.md.

### [15/12/2026] Import UE manuel + assets de mobs versionnes
**Contexte** : T12 Lapyn -- le plugin Python Editor Script n'est pas active dans le projet, l'import ne peut pas etre scripte.
**Decision** : Claude Code exporte le FBX (rig + clips) et les textures ; Nico importe a la main dans `/Game/Art/<Categorie>/<NomAsset>/` (Normal : Flip Green Channel ; ORM : sRGB off + Masks). Les assets UE des vrais assets de jeu (`Content/Art/Mobs/Lapyn/`) sont versionnes ; `/Game/Art/Test/` reste hors repo.
**Raison** : pas de migration ni de nouveau plugin pendant le pilote ; l'import scripte sera reevalue avec UE5.9 (MCP officiel + Python etendu).
**Consequences** : l'import n'est valide qu'en posant l'acteur dans un niveau -- le sol de preview Persona suit les bounds (Physics Asset compris), pas z=0.

### [15/12/2026] Rig et animation par Claude Code -- squelette scripte + clips decrits en JSON
**Contexte** : T11 Lapyn -- tete seule, non humanoide : AccuRIG (humanoides) et SkinTokens (lourd) inadaptes ; Nico veut que Claude puisse rigger ET animer.
**Decision** : rig construit par script par creature (os places sur des mesures du mesh, skinning par chaleur puis corrections scriptees, root non deformant). Animations decrites dans `Art/Source/<NomAsset>/anims_<nom>.json` en canaux semantiques (haut, avant, tangage, roulis, ecrasement, pli/ecart d'oreilles, ouverture de machoire), construites par `Art/Pipeline/Blender/anim_build.py` (suivi d'inertie automatique des appendices, jamais sous le sol, une Action `A_<Nom>_<Clip>` par clip, 30 i/s, sur place). Apercus MP4 + planches par `anim_preview.py` ; Nico valide sur les videos.
**Raison** : canaux independants du roll des os, clips relisibles et modifiables en texte, chaine rejouable de bout en bout.
**Consequences** : animations de prototype stylisees (placeholders) ; pas de retarget Mannequin pour les creatures non humanoides ; frames d'evenements du JSON (`evenements`) a reporter en AnimNotify dans UE. Une bouche fermee doit etre ouverte au mesh avant d'ajouter une machoire (Lapyn : `t11_05_bouche.py`).
**Regle de rig (15/12/2026)** : l'os du mouvement (`body`) ne porte jamais d'echelle ; l'ecrasement est sur un os enfant dedie (`body_squash`) qui deforme seulement la masse. Les appendices (oreilles, machoire, queue) dependent de `body`, pas de l'os d'ecrasement : une echelle non uniforme heritee les cisaille et passe mal en FBX / UE. L'ecrasement est ancre au sol.

### [15/12/2026] Migration UE5.7.4 -> UE5.9 validee
**Contexte** : copie `SoM_250617_UE59` testee le 15/12/2026 : 66/66 BP compilent, import scripte et renommage via MCP officiel OK, PIE sans regression (seules erreurs = lock-on sur cible detruite, identiques en 5.7).
**Decision** : le projet principal passe en UE5.9. Le MCP officiel de l'editeur (serveur `unreal59`) remplace UnrealClaude pour Claude Code ; import des assets art scripte.
**Raison** : import et retouches d'assets sans intervention manuelle ; outils MCP (Blueprint, materiaux, PIE, logs) plus complets.
**Consequences** : un asset sauve en 5.9 ne s'ouvre plus en 5.7 -- migration en une fois, sauvegarde du projet sur D: avant. Role de l'agent UnrealClaude et regles « blueprint_query uniquement » a revoir pour le MCP officiel. Les assets de la copie (Lapyn_Import, M_Master_PBR) sont a reporter dans le projet migre (copie des .uasset ou rejeu des scripts).

### [15/12/2026] Materiau maitre PBR unique + import scripte (UE5.9)
**Contexte** : test UE5.9 sur copie -- l'import scripte par le MCP officiel reproduit l'import manuel a l'identique, et revele que les materiaux crees par Interchange derivent de `FBXLegacyPhongSurfaceMaterial` (BC + N seulement) : l'ORM de Lapyn n'est branche nulle part, y compris dans le projet 5.7.
**Decision** : un materiau maitre `/Game/Art/Materials/M_Master_PBR` (BaseColor / Normal / ORM en Masks, R=AO G=rugosite B=metal) ; une instance `MI_<NomAsset>` par asset, rangee avec lui. Les materiaux de l'import FBX ne sont pas gardes. En UE5.9, import + reglages textures + renommage des clips + MI faits par Claude Code via MCP (methode : ART_Pipeline.md, « Import scripte »).
**Raison** : rendu PBR complet (AO, rugosite) ; un seul graphe a maintenir ; chaine d'import rejouable sans intervention manuelle.
**Consequences** : l'import manuel 5.7 reste en vigueur tant que le projet principal n'est pas migre ; `Content/Art/Mobs/Lapyn/` (5.7) garde son materiau Phong jusqu'a la migration ou une correction manuelle. Textures par defaut des parametres : `DefaultDiffuse`, `FlatNormal`, `DefaultDiffuse_TC_Masks` (`DefaultTexture` / `DefaultWhite` n'existent pas en 5.9).

### [15/12/2026] Nettoyage mesh TRELLIS.2 -- rebake high -> low, jamais decimer le mesh texture
**Contexte** : T10 Lapyn -- decimer directement le mesh TRELLIS.2 texture (200K -> 8K tris) a casse son atlas UV (28,5 % de recouvrement) et laisse des defauts de topologie issus du bouchage des trous.
**Decision** : le mesh TRELLIS.2 soude et repare sert de high ; une copie decimee au budget sert de low, avec des UV neufs (depliage sur une copie lissee, recopie sur le low), puis bake Cycles high -> low (BC, N, ORM 2048). QA `qa_check --profile game` obligatoire avant export.
**Raison** : UV propres et sans recouvrement, detail de fourrure conserve dans la normal map, chaine rejouable par scripts (Art/Source/<NomAsset>/t10_*.py).
**Consequences** : le high reste dans le .blend de travail (masque, exclu de l'export) pour pouvoir rebaker ; meme methode pour les prochains assets generes.

### [14/12/2026] Art/Pipeline/ComfyUI/ -- workflows et scripts ComfyUI versionnes
**Contexte** : T05/T06 ont produit un workflow TRELLIS.2 seul et des scripts de pilotage par API, ranges seulement hors repo (C:\AI\ et scratchpad).
**Decision** : workflows (UI + API) et scripts ComfyUI versionnes dans Art/Pipeline/ComfyUI/. Modeles, sorties et installation ComfyUI restent dans C:\AI\ComfyUI\, hors repo.
**Raison** : rendre la generation reproductible et relisible ; les scripts deviennent la base de T07.
**Consequences** : toute modification de workflow passe par ce dossier ; regenerer SoM_TRELLIS2_api_12GB.json via ui_to_api.py apres changement du workflow UI.

### [14/12/2026] Art/Source/Test/ -- dossier commun des essais
**Contexte** : la convention range les sources par asset (Art/Source/<NomAsset>/) ; les essais du pipeline (cube T03/T04) n'ont pas d'asset propre.
**Decision** : Art/Source/Test/ regroupe tous les essais du pipeline, par exception a Art/Source/<NomAsset>/.
**Raison** : eviter un dossier par essai jetable.
**Consequences** : tout asset reel (ex : Lapyn) a son propre dossier Art/Source/<NomAsset>/.

### [14/12/2026] Dossiers UE -- /Game/Art/, sans dossier SoM
**Contexte** : la convention initiale (doc ART-Pipeline claude.ai) placait les assets dans /Game/SoM/Art/ ; le Content du projet n'a pas de dossier SoM a la racine.
**Decision** : assets art dans /Game/Art/<Categorie>/<NomAsset>/ ; essais du pipeline dans /Game/Art/Test/.
**Raison** : suivre la structure existante du Content, pas de dossier racine supplementaire.
**Consequences** : SM_TestCube reste dans /Game/Art/Test/ ; son .uasset reste hors du repo (asset de test).

### [14/12/2026] Collisions -- UCX_ seulement si la forme compte
**Contexte** : la convention initiale demandait des UCX_ sur tous les static meshes.
**Decision** : UCX_ uniquement pour les props dont la forme de collision compte ; sinon collision generee par Unreal a l'import.
**Raison** : eviter du travail de collision sur des props ou une boite/convexe auto suffit.
**Consequences** : decider au cas par cas lors du nettoyage Blender (etape 5 du flux).

### [14/12/2026] GOTCHA -- preset unreal de Blender Skills sans lissage
**Contexte** : export T03 de SM_TestCube -- le preset `unreal` d'export_asset (blender-agent-skills 2.0.0) ne regle pas mesh_smooth_type ; le defaut Blender (OFF) n'exporte pas de smoothing groups.
**Decision** : toujours exporter avec `--set mesh_smooth_type=FACE`.
**Raison** : convention "smoothing par face" et avertissement "no smoothing groups" a l'import UE.
**Consequences** : verifier la presence de LayerElementSmoothing dans le FBX exporte.

---

## LOCK-ON -- BPI_Lockable (08/06/2026)

### [08/06/2026] BPI_Lockable -- interface de ciblage universelle
**Contexte** : Refacto COMBAT-LockOnRefacto -- BP_CombatLockOnComponent avait 6 casts concrets sur BP_Enemy_Base, couplage fort.
**Decision** : Creer BPI_Lockable avec 3 elements :
- GetLockSocketName() -> FName : retourne le nom du socket de ciblage (ex: "HeadLock")
- IsDeadOrDestroyed() -> bool : retourne (bIsDead OR IsActorBeingDestroyed)
- OnLockableTargetDied (Event) : declenche quand l'ennemi meurt, notifie le composant lock-on
**Raison** : Le composant lock-on ne connait plus BP_Enemy_Base. Tout Actor futur (boss, piege, vehicule) peut etre lockable en implementant BPI_Lockable.
**Consequences** :
- BP_Enemy_Base implemente BPI_Lockable des C1
- ~~GetLockMesh() pour eliminer le Cast BP_Enemy_Base~~ : cast supprime le 15/12/2026 (GetLockDotLocation) ; GetLockMeshes ajoute le 17/12/2026 pour le halo (HUD-LockOutline)
- HandleTargetDeath doit etre declenche uniquement depuis OnLockableTargetDied (pas depuis SelectInitialTarget)

### [08/06/2026] GOTCHA -- SelectInitialTarget -- bIsDead doit etre inverse
**Contexte** : Lors du debug COMBAT-LockOnRefacto, SelectInitialTarget selectionnait uniquement les ennemis morts.
**Cause** : bIsDead output de Message IsDeadOrDestroyed connecte directement a AND.B sans NOT.
**Fix** : Inserer NOT Boolean entre bIsDead et AND.B. Condition correcte = AND(IsValid, NOT bIsDead) = vivants uniquement.
**Regle** : Dans tout contexte de filtrage de cibles lockables, toujours verifier que la condition "est vivant" = NOT bIsDead.

### [08/06/2026] GOTCHA -- HandleTargetDeath inconditionnel = infinite loop
**Contexte** : HandleTargetDeath appele apres ForEachLoop.Completed dans SelectInitialTarget -> infinite loop.
**Cause** : L'appel etait systematique, pas conditionnel a la mort d'une cible.
**Fix** : Supprimer l'appel inconditionnel. HandleTargetDeath doit etre appele uniquement depuis le callback OnLockableTargetDied.
**Regle** : Ne jamais appeler HandleTargetDeath directement depuis SelectInitialTarget.

### [08/06/2026] GetComponentByClass(BP_CombatLockOnComponent) -- sur Hero pas PlayerController
**Regle** : Le composant BP_CombatLockOnComponent est sur BP_SoM_HeroCharacter, pas sur BP_SoM_PlayerController.
Toujours utiliser GetPlayerCharacter(0) comme cible de GetComponentByClass, jamais GetPlayerController(0).

---

## INTERACTION -- BPI_Interactable (07/06/2026)

### [07/06/2026] BPI_Interactable -- interface d'interaction universelle
**Contexte** : Refacto BP_FountainComponent -- besoin d'un systeme d'interaction volontaire extensible (fontaines, vendeurs, PNJ, leviers...).
**Decision** : Creer BPI_Interactable avec une seule fonction Interact(Instigator: BP_SoM_PlayerController).
PC.OnInteract (IA_Interact) : GetOverlappingActors(HC) -> ForEachLoop -> DoesImplementInterface(BPI_Interactable) -> Message Interact.
**Raison** : Le PC ne connait jamais les types concrets des interactables. Ajouter un vendeur = implementer l'interface, zero modification du PC.
**Consequences** :
- BP_Fountain_Actor implemente BPI_Interactable des C1
- Vendeurs, PNJ, leviers implementeront BPI_Interactable en C2/C3
- Priorite entre interactables superposees -> UI-InteractPriority C2

### [07/06/2026] Input mode UI -- SetInputModeUIOnly obligatoire
**Contexte** : Swap IMC seul (RemoveIMC/AddIMC) ne bloque pas le mouvement du personnage a l'ouverture d'un menu UMG.
**Decision** : Toute ouverture de menu UMG doit utiliser SetInputModeUIOnly + SetShowMouseCursor=true. Fermeture : SetInputModeGameOnly + SetShowMouseCursor=false.
**Raison** : SetInputModeUIOnly capture la souris et bloque les inputs gameplay. Swap IMC seul est insuffisant.
**Consequences** : Pattern a appliquer a tous les futurs menus UMG (inventaire, forge, dialogue...).

### [07/06/2026] Feedback visuel Fontaine -- notification directe Component -> Actor
**Contexte** : Le PointLight ne se mettait pas a jour si le joueur restait dans la zone d'overlap lors de l'activation.
**Decision** : BP_FountainComponent pousse directement la mise a jour visuelle (SetIntensity + SetLightColor) sur FountainLight de BP_Fountain_Actor au moment de SET bIsActivated=true. Le BeginOverlap gere uniquement l'affichage a l'approche.
**Raison** : BeginOverlap ne se retrigger pas si le joueur ne quitte pas la zone. La notification directe garantit l'immediacy du feedback.

---

## FONTAINE DE FEE -- DESIGN (05/06/2026)

### [05/06/2026] Interaction Fontaine -- deux etats, un seul type d'interaction
**Contexte** : Discussion design systeme Fontaine -- trigger automatique overlap vs interaction volontaire + menu.
**Decision** :
- Toute interaction avec la Fontaine est volontaire (touche/bouton dedie, pas overlap automatique).
- bIsActivated=false (1ere fois) : animation activation + SET bIsActivated=true + regen HP/ST/MP + save spawn. Pas de menu, pas de respawn ennemis. Identique a l'allumage d'un feu de camp DS.
- bIsActivated=true (fois suivantes) : ouvre UI_FountainMenu.
**Raison** : Reproduire la tension DS -- la 1ere activation est gratuite, les suivantes ont un cout (respawn ennemis). Coherence avec l'identite du jeu.
**Consequences** : Refacto BP_FountainComponent -- supprimer le trigger overlap actuel, ajouter logique interaction + bIsActivated. Fait dans UI-FountainMenu (C1).

### [05/06/2026] UI_FountainMenu -- deux actions
**Decision** :
- **Se reposer** : regen HP/ST/MP + save + respawn ennemis zone + PurgeCorruption + restock objets.
- **Menu Inventaire** : quickslots + upgrade magie/deites + level up hero (depense Essence).
**Raison** : Separer l'action "dangereuse" (respawn + purge) du menu de gestion. Le joueur choisit consciemment.
**Consequences** : UI draft en C1 (listes texte, pas d'icones). Polish en C2 (UI-FountainMenu-Polish).

### [05/06/2026] Essence -- monnaie unique
**Decision** : L'Essence est la monnaie unique pour tout : montee de niveau hero, upgrade magie/deites, purge Corruption.
**Raison** : Tension intentionnelle -- chaque depense d'Essence exclut les autres (style DS souls). Simplicite economique en C1.
**Point ouvert** : Calibrage des couts -> SESSION-Economie.

### [05/06/2026] Acces au menu de gestion -- Fontaine uniquement
**Decision** : Le menu inventaire/magie/level n'est accessible qu'aux Fontaines. Pas de menu pause global pour ces fonctions.
**Raison** : Coherent avec l'identite DS. Les Fontaines ont un role fort (repos, gestion, progression). Cree de la tension en combat (pas de gestion a la volee).

---

## REPLANIFICATION C1 (05/06/2026)

### [05/06/2026] MAGIC-TreeModule -- reporte C2
**Decision** : MAGIC-TreeModule sort du scope C1 et passe en C2.

### [05/06/2026] ANIM-Pass1 -- reporte C2
**Decision** : ANIM-Pass1 (rename ABP + roll en lock-on) sort du scope C1 et passe en C2.

### [05/06/2026] ENEMY-DropSystem -- ajoute en C1
**Decision** : Nouveau jalon C1 -- mort ennemi spawn BP_EssenceDrop + chance objet simple.
**Architecture** : BP_Enemy_Base.OnDeath -> SpawnActor(BP_EssenceOrb) avec EssenceDropValue configurable.

---

## ARMES & INVENTAIRE

### [29/05/2026] Source de verite arme courante -- ComboManager
**Decision** : BP_ComboManagerComponent = source de verite unique pour l'arme courante et le niveau arme.
HC.ChoosenWeapon supprime. EquipWeapon vit sur ComboManager.

### [29/05/2026] DiscoveredWeapons -- migration vers InventoryComponent
**Decision** : DiscoveredWeapons migre vers BP_InventoryComponent.

### [29/05/2026] Switch arme en cours de combo -- reset combo (punition)
**Decision** : Switch arme = reset combo complet. ComboManager.EquipWeapon reinitialise l'etat combo.

---

## SYSTEME DE STATS & COMBAT

### [29/05/2026] TenaciteEtat heros -- valeur de base 25
**Decision** : TenaciteEtat heros = 25 en valeur de base.

---

## SAVE SYSTEM

### [03/06/2026] Architecture save -- BPI_Saveable (pattern interface)
**Decision** : Architecture interface BPI_Saveable. Chaque composant est responsable de ses propres donnees.

### [03/06/2026] LockedDeities vs UnlockedSpells -- sauvegarder le delta
**Decision** : Sauvegarder LockedDeities (Array<Name>) uniquement.

### [03/06/2026] HP/ST/MP -- non persistees
**Decision** : HealthCurrent, StaminaCurrent, ManaCurrent ne sont pas sauvegardees.

---

## COMBAT & FEEDBACK

### [21/05/2026] Hit Flash ennemi -- ABANDONNE
### [18/05/2026] Hitstop -- REPORTE C2
### [18/05/2026] Knockback ennemi -- LaunchCharacter 400.0

---

## ENNEMIS

### [23/05/2026] WeaponClass ennemi -- ABANDONNE

---

## LOCK-ON

### [21/05/2026] Cooldown switch cible -- source de verite = Component
**Decision** : SwitchCooldown dans BP_CombatLockOnComponent = source de verite unique.

### [15/05/2026] Strafe -- animations placeholder jusqu'a C2-ANIM-Pass1

---

## CAMERA & MOUVEMENT

### [18/05/2026] Roll en lock-on -- REPORTE ANIM-Pass1 (C2)
### [17/05/2026] IA_Look -- dans le PC (pas HC)
### [17/05/2026] UpdateLockOnRotation -- conditionnel V2

---

## INPUTS

### [07/06/2026] IA_Interact -- ajout UI-FountainMenu
**Decision** : Nouvelle InputAction IA_Interact (Digital/bool), binding touche E + Gamepad Face Button Bottom dans IMC_Gameplay.

### [23/05/2026] Architecture IMC -- 5 IMC distincts
| IMC | Contenu | Mode |
|---|---|---|
| IMC_Gameplay | Move, Look, Jump, Dodge, Sprint, LockOn, Attack, Block, RadialOpen, Quickslots, Interact | Exclusif |
| IMC_Radial | Rotate, Validate, Cancel, ChangeCat | Exclusif |
| IMC_Menu | Navigate, Confirm, Back | Exclusif |
| IMC_Dialogue | Confirm/Avance, Choix | Cumulatif avec Gameplay |
| IMC_Cutscene | IA_Skip | Exclusif |

### [07/05/2026] Source unique InputActions -- Content/Input/InputActions/ uniquement

---

## RADIAL MENU & MAGIE

### [25/05/2026] ValidateRadial -- fonction dediee PC + condition CurrentCategory
### [25/05/2026] ERadialMode -- 3 valeurs : Weapons / Deity / Spell
### [25/05/2026] UnlockDeity -- "Set Members in FSoM_DeitySpells" (pas Make)
### [21/05/2026] Architecture Radial Magie -- 2 niveaux imbriques N1=ecoles, N2=sorts
### [13/05/2026] Slow-mo radial -- Time Dilation 0.2

---

## MAGIE -- PROGRESSION

### [23/05/2026] Montee de niveau des magies -- jalon design dedie
### [23/05/2026] UnlockedSpells -- stub test BeginPlay (DETTE C1-MagicUnlockSystem)

---

## BOSS

### [16/12/2026] Patterns de boss -- composant + BT minimal
**Contexte** : ENEMY-Boss1, les boss suivants doivent reutiliser la logique.
**Decision** : BP_BossPatternComponent (Patterns S_BossPattern : portee, cooldown, poids, phase min, montage) choisit et joue les patterns ; le BT du boss se reduit a RunBossPattern sinon MoveTo. Les donnees des patterns vivent sur le CDO de l'enfant (BP_Enemy_Boss1.Patterns) et passent par Init.
**Raison** : un nouveau boss = un enfant + une liste de patterns + ses montages, aucun nouveau BT complexe.
**Consequences** : les templates de composants herites ne sont pas fiables pour porter des donnees d'enfant (Patterns vide au runtime) -> variables d'acteur.

### [16/12/2026] Degats de boss par AnimNotify -- AN_BossEvent + BPI_BossEvents
**Decision** : les montages portent des AN_BossEvent (EventName) ; le notify appelle BPI_BossEvents.HandleBossEvent sur le proprietaire, l'enfant aiguille (SweepHit, LeapImpact, SpawnShards...).
**Raison** : timing des degats regle dans le montage, sans collision d'arme ni cast vers un boss concret.

### [16/12/2026] Combat tutoriel sans mort -- SetStatBounds
**Decision** : bHeroCannotDie sur le boss -> SetStatBounds(HealthCurrent, 1, HealthMax) pendant la rencontre, (0, 0) a la fin. SetStatBounds = seul point d'ecriture des bornes.
**Raison** : ni ReceiveDamage ni la mort du heros ne sont modifies ; le soin de la Pretresse reste borne par HealthMax.

### [16/12/2026] Boss vaincus -- BP_WorldStateComponent sur HC
**Decision** : DefeatedBossIDs dans un composant BPI_Saveable sur HC (delta sauvegarde) ; un boss se detruit a son BeginPlay s'il est deja vaincu ; MarkBossDefeated a sa mort.
**Raison** : etat du monde hors HC (pattern « etat metier jamais dans HC ») et extensible (coffres, portes, flags).
**Consequences** : un boss tue sans save reapparait au rechargement (pas de save auto post-boss en C1).

### [16/12/2026] Rencontre de boss -- reset complet a la mort du heros
**Decision** : OnPlayerDied -> StopPattern, EndEncounter, PV au max, phase 1, retour a HomeTransform. Essence du boss en BP_EssenceOrb, loot au sol comme les autres ennemis.

---

### [16/12/2026] Rotations de combat -- Motion Warping (heros) / focus IA (ennemis)
**Decision** : plugin MotionWarping active. Heros en lock-on : rotation vers la cible pendant une piste Warp des montages d'attaque. Ennemis et boss : focus IA + RotationRate.
**Raison** : Motion Warping exige du root motion sur le Mesh du Character ; les ennemis animent un composant SkeletalMesh secondaire (heritage BP_Enemy_Base). Basculer les ennemis sur le Mesh natif = chantier a part.
**Consequences** : toute rotation d'ennemi se regle apres la possession (l'AIController force orient-to-movement 540).

---

## ASSETS & PIPELINE

### [15/12/2026] Hero : modele separe du squelette d'animation (Manny invisible + HeroVisual)
**Contexte** : le hero genere (TRELLIS.2, squelette aux noms UE Mannequin) n'a pas les proportions de Manny ; ABP_Manny_Platforming et les anims tournent sur SKM_Manny_Simple.
**Decision** : Mesh du HC = SKM_Manny_Simple invisible qui porte l'ABP et les anims (tick pose toujours) ; composant HeroVisual (SK_Hero) enfant de Mesh, anime par ABP_Hero_RetargetFromParent (RetargetPoseFromMesh, RTG_Manny_To_Hero). Armes attachees a HeroVisual (sockets HandGrip_R/L sur SK_Hero_Skeleton).
**Raison** : changer de modele sans toucher a l'ABP ni aux anims ; un futur modele n'exige que reimport + retarget.
**Consequences** : effets visuels sur Mesh (hit flash) invisibles ; GetAnimInstance reste sur Mesh ; tout attachement visuel va sur HeroVisual. Chaine art rejouable : Art/Source/Hero/chaine_hero.sh, placement tete via Outil_Greffe.bat.

### [15/12/2026] UnrealClaude retire -- Claude modifie les Blueprints, Nico valide
**Contexte** : depuis la migration UE5.9, le MCP officiel lit les graphes en texte (BlueprintDslToolset), les modifie de facon transactionnelle (un echec laisse l'asset intact), compile, lance la PIE et lit les logs. Le plugin UnrealClaude 1.4.5 n'existe qu'en 5.7.
**Decision** : plugin UnrealClaude, scripts Content/UnrealClaude et workflow « agent = audit uniquement » retires. Claude Code modifie les Blueprints : lecture du graphe reel, presentation du changement avant application, compilation, test PIE ; Nico valide en jeu avant tout commit. AnimBlueprints : essai sur copie d'abord.
**Raison** : supprimer l'aller-retour Claude -> instructions -> Nico qui pose les nœuds ; diagnostic sur le graphe reel au lieu des fiches.
**Consequences** : fiches Docs/Blueprints/ allegees (role, intentions, gotchas, dettes + liste variables/fonctions regeneree depuis le graphe par Claude Code en fin de jalon) ; elles restent la seule vue des BP pour claude.ai. Docs/Session_UnrealClaude.md archive dans Docs/Archives/. Skills som-session-start et som-commit-protocol mis a jour (copies dans Docs/Skills/).

### [11/05/2026] AnimGraph via MCP -- INTERDIT
### [14/05/2026] LevelMin DT_Combo -- valeur 0

---

### [19/12/2026] Zones C2 et Eveil d'Ombre en 2 etapes
**Contexte** : SESSION-ZonesA1.
**Decision** : 6 zones (3 C2a + 3 C2b) + hub Gnomes/forge entre la zone 5 et l'arene Boss2 ; fontaines de zone + fontaine d'arene apparaissant apres la victoire du boss ; Eveil d'Ombre etape 1 = mort face au Boss2, etape 2 (C3) = temple intermediaire d'Ombre sur l'ilot du trajet bateau.
**Raison** : progression lisible, forge/arc introduits avant Boss2, Eveil structure sur deux temps.
**Consequences** : detail dans Docs/Architecture/Zones_C2.md ; arc pose a cote de la forge pour les tests, provenance reelle a definir en lore.

### [19/12/2026] Progression d'armes : 9 niveaux, passives aux niveaux pairs, forge +1
**Contexte** : SESSION-ArmesMana.
**Decision** : 9 niveaux par arme ; carac a chaque niveau, choix de passive (2-3) aux niveaux pairs ; forge = niveau+1 si narration + composants ; XP = formule magie (9 - niveau %) ; lot de materiaux commun a toutes les armes, rares de mobs jusqu'au niveau 6, sanctuaires de deite pour 7-9 ; C2 : 5 armes, plafond niveau 3 (un niveau par boss).
**Raison** : forge comme vrai frein de progression, arbres simples (pas de grille), un seul lot d'objets a creer.
**Consequences** : detail dans Weapons_Progression.md section 5 ; SYS-WeaponXP et SYS-TalentTree s'y alignent ; noms/quantites de materiaux en SESSION-Economie.

### [19/12/2026] Inventaire : 5 par type, stockage de fontaine, refill auto
**Contexte** : DESIGN-Items.
**Decision** : 5 consommables max portes par type (remplace 9) ; surplus au stockage illimite accessible aux fontaines, refill auto a chaque fontaine ; materiaux pile 99 ; objets de quete = categorie sans limite ; quickslots generiques sort-ou-objet, Fl. Bas = changer de page (2 pages en C2).
**Raison** : tension de ressources sans perte d'objets, prepare les quetes secondaires.
**Consequences** : Items_Design.md ; DT_Item avec categorie et taille de pile ; SYS-Items/SYS-Consumables s'y alignent.

### [19/12/2026] Usage d'un emplacement -- BP_QuickUseComponent, point d'usage unique
**Contexte** : UI-RadialRefacto2, preparation de SYS-Consumables (radial ET quickslots, emplacement sort-ou-objet).
**Decision** : composant dedie sur le heros ; UseSlot(Kind, SlotID) route Weapon / Spell / Item ; quickslots = Map SlotKey -> FSoM_UseSlot{Kind, SlotID} (Name, pas d'enum) ; le radial n'a que 3 onglets (CurrentTab entier) separes du niveau Armes / Ecoles / Sorts (CurrentCategory) ; cooldown d'objet 1 s en temps reel.
**Raison** : un seul chemin d'usage pour radial, quickslots et menu, sans logique metier dans un widget ni dans HC ; une nouvelle categorie = un Populate + une ligne de routage.
**Consequences** : MagicComponent perd Quickslots / GetQuickslotSpell / SetQuickslotSpell ; BPI_Saveable sur le composant (delta : les assignations) ; UseItem = stub jusqu'a SYS-Consumables (effets via DT_Item.Effect, RemoveItem apres l'animation).

## Historique

- 17/12/2026 : section PLANIFICATION C2 (deux regions, arbre generique, consommables, menu pause, XP armes, ANIM-Pass1 scinde)
- 16/12/2026 : section BOSS (patterns, AN_BossEvent, SetStatBounds, WorldState, reset), source unique + interfaces mises a jour
- Creation : 21/05/2026
- 08/06/2026 : section LOCK-ON BPI_Lockable, gotchas SelectInitialTarget, HandleTargetDeath, GetComponentByClass
- 07/06/2026 : section INTERACTION BPI_Interactable, SetInputModeUIOnly, feedback PointLight
- 07/06/2026 : IA_Interact dans INPUTS, BPI_Interactable dans PATTERNS interfaces actuelles
- 05/06/2026 : section FONTAINE DE FEE, REPLANIFICATION C1
- 03/06/2026 : PATTERNS ETABLIS, decisions SYS-SaveGame
- 29/05/2026 : ComboManager, InventoryComponent, TenaciteEtat
- 23/05/2026 : IMC, dialogues, ennemis sans WeaponClass
- 25/05/2026 : ERadialMode, SwitchCategory, bug Make FSoM_DeitySpells

### [17/12/2026] Mobs inspires de Secret of Mana -- designs et noms originaux
**Contexte** : ART-Mobs -- Nico fournit des references Mushboom et Buzz Bee (sprites Secret of Mana).
**Decision** : on reprend l'archetype (champignon, guepe), jamais le design, le sprite ni le nom d'origine : Sporgnon et Dardelle. Meme regle que Lapyn.
**Raison** : SoM est un hommage, pas une copie ; les noms et designs de Square Enix ne doivent pas apparaitre dans le projet.
**Consequences** : prompts de concept decrits en propres termes (Art/Source/<Mob>/concept_prompt.txt), sans citer la licence.

### [17/12/2026] Rig des creatures simples -- poids par zones plutot que chaleur
**Contexte** : ART-Mobs -- Dardelle a des ailes fines, mal gerees par le skinning par chaleur (ARMATURE_AUTO).
**Decision** : pour une creature simple a pieces rigides, poids poses par rampes en hauteur/profondeur dans t11_02_rig.py (deterministes), rig_check unreal obligatoire.
**Raison** : resultat previsible, pas d'echec de chaleur sur les surfaces minces, rejouable.
**Consequences** : les seuils des rampes viennent de l'analyse par tranches du mesh ; la chaleur reste possible pour des formes organiques continues (Boss1).

### [17/12/2026] Attaques des mobs -- systeme de patterns du boss generalise (ENEMY-Types)
**Contexte** : ENEMY-Types -- Sporgnon (nuage de spores) et Dardelle (dard a tete chercheuse) ont besoin de plusieurs attaques ; le boss avait deja un systeme generique de patterns.
**Decision** : Option B -- BP_BossPatternComponent devient BP_EnemyPatternComponent (et S_EnemyPattern, BTTask_RunEnemyPattern, AN_EnemyEvent, BPI_EnemyEvents) ; le BTTask ne caste plus vers le boss, la rotation pendant l'attaque passe dans le composant (AttackTurnRate, -1 = inchange) ; mobs = composant + Patterns + BT_Enemy_Patterns ; acteurs d'attaque generiques (BP_SporeCloud, BP_EnemyProjectile_Homing) ; vrai vol par BP_FlyingComponent.
**Raison** : un seul systeme d'attaques pour boss et mobs, aucun code propre a un ennemi dans le composant ni dans le BT.
**Consequences** : les degats a effet (spores) passent par ApplyToTarget, futur point d'entree de SYS-StatusEffects ; HandleBossEvent garde son nom (renommage repousse) ; BP_Boss1_Shard a migrer vers BP_EnemyProjectile_Homing.

### [17/12/2026] Vol des ennemis -- altitude tenue par composant, pas par les clips
**Contexte** : Dardelle volait visuellement (canal haut des clips) mais marchait au sol cote moteur.
**Decision** : BP_FlyingComponent met le porteur en mode Flying avec contrainte de plan horizontal et tient l'altitude (rayon vers le sol + HoverHeight) ; les clips n'ont plus de vol stationnaire (HOVER = 0) ; a la mort Land -> Falling.
**Raison** : capsule et hitbox a la vraie hauteur, NavMesh conserve pour les chemins, altitude reglable en jeu (pas de pique, envol).
**Consequences** : capsule de Dardelle 40/45 ; tout futur volant reutilise le composant ; le corps tombe seul a la mort (bRunPhysicsWithNoController).

### [19/12/2026] Economie -- Essence rare, courbe 50*N^1.8, Fragments (SESSION-Economie)
**Contexte** : niveaux vises fin acte 1 = 9-10 (8 en sautant des mobs), acte 2 = 20, acte 3 = 40, fin de jeu = 55-60 sans grind ; fin acte 1 = Eveil complet a l'ilot (C3). Le cote difficile des Souls doit exister aussi dans l'evolution.
**Decision** : cout du niveau N->N+1 = 50*N^1.8 ; budget Essence par acte < depenses souhaitables (~85% en acte 1), le joueur choisit niveau / armes ; Fragments d'Essence (drop rare ~10% du budget + marchand 1 PO = 2 Essence, stock limite) ; forge a ~50% du cout du niveau hero, plafond d'arme 3/5/6/7-9 par acte ; purge proportionnelle au niveau hero ; Boss1 niveau 5.
**Raison** : tension DS cote progression, PO utiles (concurrence consommables/armures), coherence armes-actes.
**Consequences** : detail et tables dans Economy_Drops.md section 10 ; courbe de Stats_Progression remplacee ; budget magie/deites de l'acte 2 -> SESSION-LoreDeites ; valeurs a valider au playtest.

### [19/12/2026] Deites -- niveaux narratifs, noeuds payes en Essence (SESSION-LoreDeites)
**Decision** : 5 niveaux de deite gratuits, ouverts par la narration (N1 sorts de base, N2-3 paliers 1-2, N4 paliers 3-4, N5 ultime) ; l'Essence paie les noeuds (3 par palier, 1 ultime, 40% du cout du niveau hero attendu) ; communion = quetes liees aux gens du monde (pas de rituel fixe) ; Gnome apparait narrativement avec le Colosse (rien de jouable a l'acte 1) ; armes : toutes montent niveau 8 (composants rares), niveau 9 = Arme Mana, composants limites lies au lore.
**Raison** : la progression narrative gouverne l'acces, l'Essence garde sa rarete ; l'Arme Mana reste un choix rare.
**Consequences** : Magic_Progression.md, Weapons_Progression.md, Lore (ordre des deites) mis a jour ; sources des composants 7-9 et quetes de communion a definir plus tard.

### [20/12/2026] Raccourcis de niveau -- BP_Shortcut_Base + etat dans le WorldState (SYS-Shortcuts)
**Contexte** : Level_Design_DS.md pose les raccourcis a sens unique (porte a barre, echelle, ascenseur) ; l'etat doit survivre a la save et aux resets du monde.
**Decision** : classe de base BP_Shortcut_Base (BPI_Interactable) + enfants par variante qui surchargent PlayOpen ; etat = WorldState.OpenedShortcutIDs (MarkShortcutOpened seul point d'ecriture, comme les fontaines), sauvegarde dans BP_SaveGame_SoM.OpenedShortcuts ; l'acteur se rafraichit au BeginPlay et sur OnGameLoaded ; cote d'ouverture calcule par produit scalaire heros/forward (une seule boite d'interaction) ; un raccourci ouvert reste ouvert apres OnWorldReset.
**Raison** : une grammaire unique pour tous les raccourcis (y compris magiques v2 : un sort appelle MarkShortcutOpened avec le meme ID) ; aucun etat metier sur l'acteur du niveau.
**Consequences** : fiche BP_Shortcut.md ; IDs prevus dans Zones_C2a_Plans.md (Shortcut_C2a_Z1_Barre, Shortcut_C2a_Z2_Echelle) ; IA_Interact etant Triggered a chaque tick, toute interaction non idempotente doit etre gardee.

### [19/12/2026] Fontaines activees -- liste cumulative dans le WorldState (SYS-FixSaveFontaines)
**Contexte** : CollectSaveData recreait la save a chaque fontaine, donc ActivatedFountains ne gardait que la derniere ; BP_FountainComponent.LoadData n'etait jamais appele (le composant vit sur la fontaine, GetComponentsByInterface ne cherche que sur le heros), donc une fontaine activee se comportait comme neuve apres Continue ou mort.
**Decision** : la liste vit dans BP_WorldStateComponent.ActivatedFountainIDs (BPI_Saveable sur le heros, meme mecanisme que DefeatedBossIDs). BP_FountainComponent perd BPI_Saveable et se rafraichit depuis le WorldState au BeginPlay et sur GameMode.OnGameLoaded. Arme de depart (Sword_01 seule) donnee au BeginPlay de BP_InventoryComponent, plus par le Details panel de HC.
**Raison** : source de verite unique, robuste aux sauvegardes successives, un seul pattern pour l'etat du monde ; GetActivatedFountains prepare la teleportation entre fontaines.
**Consequences** : jalon SYS-FountainTravel a concevoir (zone, source des positions et noms, UI, regles) ; 2HSword_01 n'est plus donnee au depart ; tout nouvel acteur de niveau a etat persistant suit ce schema (etat dans un composant du heros, acteur en lecture).

### [19/12/2026] Level design -- cartes par region, raccourcis, teleportation regionale (MAP-DesignRules)
**Contexte** : Nico veut des cartes proches de Dark Souls (boucles, raccourcis, verticalite). Le saut du heros ne depasse pas ~25 cm : la verticalite ne passe pas par la plateforme.
**Decision** : une carte par region (C2a, C2b) ; verticalite par pentes, escaliers, echelles, ascenseurs ; raccourcis ouverts depuis le cote "sortie", etat dans le WorldState (OpenedShortcutIDs, meme schema que ActivatedFountainIDs) ; raccourcis nes de la magie (statut de deite : pont, couloir) prevus en v2 ; teleportation entre fontaines limitee a la region (voyage global reserve a Flammy) ; a chaque fontaine on voit la suite sans pouvoir y aller directement.
**Raison** : garder la tension et l'interet du voyage global tardif ; une grammaire unique pour tous les raccourcis.
**Consequences** : Level_Design_DS.md (principes, mesures, checklist) ; nouveaux jalons SESSION-ZonesA2, SYS-Shortcuts ; definition de "zone" de SYS-FountainTravel = region ; mesures a confirmer en PIE avant les arenes.

### [19/12/2026] Deplacements -- poids facon DS3 / Elden Ring, dash aerien reserve a l'Ombre (MAP-DesignRules)
**Contexte** : mesures du heros : vitesse 750 cm/s fixe, accel 2048, freinage 2500, controle en l'air 1.0, roulade 459 cm en 1.0 s, dash aerien 886 cm (gravite coupee, invincible), saut ~25 cm. Nico trouve les deplacements trop legers ; cible DS3 / Elden Ring (ni DS1 ni DS2, trop lourds).
**Decision** : le saut est garde ; le dash aerien sort du kit de depart (code conserve) et devient un pouvoir lie a l'Ombre (Eveil), via UnlockFeature, avec une version courte (~3-4 m) a designer ; double saut et saut mural ecartes ; poids a retuner dans COMBAT-MovementFeel (vitesse, accel/freinage, roulade ~3-3.5 m en ~0.7-0.8 s avec i-frames courts, controle en l'air reduit) AVANT le greybox des cartes.
**Raison** : coherence avec le ton DS, et les distances de level design en dependent ; le dash arcade est un reste du modele de plateforme.
**Consequences** : COMBAT-MovementFeel insere avant MAP-VillageExit ; valeurs de Level_Design_DS.md a mettre a jour apres le retuning ; ressenti final lie a ANIM-Pass1-Hero ; nettoyage du code de saut mural.

### [19/12/2026] Blocage (COMBAT-Block) -- bouclier narratif, garde simple a absorption partielle
**Contexte** : avec un combat rapproche facon DS, le blocage devient indispensable. IA_Block existe (molette / R1) mais n'est branchee nulle part ; HC.ReceiveDamage est le point d'entree unique des degats recus.
**Decision** : bouclier = objet narratif a evolutions, commun a toutes les armes 1M (pas reellement equipable) ; armes 2M = arme levee ; garde simple en debut de jeu, absorption PARTIELLE (pas 100 %) dependant du niveau du heros et du mob ; pose de garde provisoire jusqu'a ANIM-Pass1-Hero. Architecture : BP_BlockComponent (etat de garde hors HC), donnees de garde dans DT_Weapons, ReceiveDamage appelle une fonction ResolveBlock, attaques ennemies avec flag blocable / imparable (zone et nuages de spores non blocables).
**Raison** : patterns etablis (point d'entree unique, etat metier hors HC, source de verite unique) ; jalon separe pour ne pas retarder le greybox.
**Consequences** : jalon COMBAT-Block apres MovementFeel et avant les arenes / Boss1 ; Brise-garde de la hache, parry, garde parfaite et poise renvoyes a plus tard.
**Implementation (19/12/2026, valide PIE)** : imparable = tag d'acteur `Unblockable` lu sur le Causer (BPI_TakeDamage non modifiee) ; cout de stamina en pourcentage -- un coup qui aurait enleve X % des PV max coute X % x StaminaCostRatio de la stamina max (decision Nico : degats decideurs mais ratios en %, identique pour mob et boss) ; reglages de garde provisoirement en variables du composant (DT_Weapons plus tard, avec les armes 2M).

### [19/12/2026] COMBAT-MovementFeel -- valeurs retenues, sprint, roulade courte
**Decision** : course 550 cm/s, sprint maintenu 700 cm/s (8 stamina/s, coupe par attaque / roulade / dash / degats, pas par le lock-on), accel 1400, freinage 1800, controle en l'air 0.35 ; roulade ~0.95 s et ~3.3 m avec i-frames 0.3 s ; saut simple (double saut et saut mural supprimes) ; dash aerien derriere WorldState.IsFeatureUnlocked("ShadowDash").
**Raison** : cible DS3 / Elden Ring (decision MAP-DesignRules du 19/12/2026), validee en PIE par Nico.
**Consequences** : reglages exposes en variables du heros (RunSpeed, SprintSpeed, SprintStaminaPerSecond, RollPlayRate, RollIFrameDuration, RollMontageFraction) ; distances de Level_Design_DS.md a confirmer par mesure ; la distance de roulade vient de la coupe du montage (l'echelle de root motion n'est pas exposee en Blueprint).

### [19/12/2026] Menu de jeu (UI-GameMenu) -- sans pause, pages a features, UMG simple
**Contexte** : Nico veut un menu a la Dark Souls ; la decision du 17/12/2026 prevoyait un menu pause avec vraie pause (CommonUI ou UMG simple a trancher).
**Decision** : (1) le menu ne met PAS le jeu en pause (heros vulnerable, jeu visible en transparence) ; (2) UMG simple (option A), data-driven : DT_GameMenuPages (PageID, Label, Order, FeatureRequired), pages construites dans Construct, accueil = resume ; (3) pages Armes / Magie / Objets cachees tant que WorldState.IsFeatureUnlocked(Menu_Weapons / Menu_Magic / Menu_Items) est faux ; (4) la page Armes servira aux stats des armes ET a leurs arbres d'evolution (nuance la decision du 17/12 : depenses aux fontaines / forgeron -- a trancher a SYS-TalentTree) ; (5) input mode GameAndUIEx et IMC_GameMenu dedie (priorite 1, remplace IMC_Gameplay) au lieu de UIOnly.
**Raison** : esprit DS ; UIOnly (decisions 07/06 et 06/06) bloquerait les actions IMC (Retour, onglets) qui doivent atteindre le PlayerController ; IMC_Menu est un reste du template TPS (Jump / Move / Look) et n'est pas utilisable.
**Consequences** : decision du 17/12 (vraie pause) abandonnee pour le menu ; un futur jalon peut reutiliser le pattern pour d'autres ecrans ; le fond d'ecran du Menu Inventaire de la fontaine reste un stub -> UI-Inventory ; camera decalee par CameraBoom.SocketOffset.Y (CamBaseY memorise sur le PC) ; HUD principal masque pendant le menu.

## PROGRESSION / VOYAGE (22/12/2026, SYS-LevelUp + SYS-FountainTravel)
- Monter de niveau donne des gains automatiques sur toutes les stats ; les 2 points ne sont qu'un bonus de personnalisation. Ouvrir "Monter de niveau" vaut repos.
- Stats derivees recalculees (base + table + points), jamais sauvegardees.
- Voyage limite a la carte courante ; la save est chargee a chaque entree de carte.
- Menu : pas de page Resume, ouverture sur "Personnage".

## ITEMS -- objets et butin (19/12/2026, SYS-Items + UI-Inventory)
- Option A : tout dans BP_InventoryComponent (maps CarriedItems / StoredItems) ; source de verite des objets, UI en lecture + dispatcher OnInventoryChanged
- Butin par ennemi dans une DataTable separee (DT_EnemyDrops, une ligne par EnemyID x ItemID, cle BP_Enemy_Base.DropID) ; DT_Item = catalogue (StackSize 0 = sans limite)
- Le surplus de tout type va au stock de fontaine (y compris materiaux) ; refill au repos ; kit de depart 2 Bonbons + 1 Herbe (save sans bItemsInitialized -> kit)
- Page Objets visible des le depart (Menu_Items non requis)

## QUICKSLOTS -- attribution (19/12/2026, UI-QuickslotAssign)
- Jamais d'arme en raccourci : SetQuickslot refuse Kind = Weapon (les armes passent par le radial / UseSlot)
- Attribution depuis le menu de jeu : page Raccourcis (slot -> onglets Magie / Objets) ET bouton Assigner dans les pages Objets / Magie ; une seule ecriture : BP_QuickUseComponent.SetQuickslot ; les widgets relisent GetQuickslot / OnQuickslotChanged (aucune copie locale)

## CONSOMMABLES -- usage d'un objet (20/12/2026, SYS-Consumables)
- Option A : tout dans BP_QuickUseComponent (UseItem, FinishItemUse, ApplyItemEffect, CancelItemUse, IsBusy) ; extraire vers un composant dedie seulement si les effets (buffs, corruption) font grossir le switch
- Usage en deux temps : UseItem (gardes + timer ItemUseDuration 0.6 s) puis FinishItemUse (RemoveItem puis effet DT_Item.Effect / Value) ; l'objet n'est consomme qu'a la fin
- Un objet n'est jamais consomme s'il ne sert a rien (PV / mana pleins) ; PurgeStatus refuse tant que SYS-StatusEffects n'existe pas ; la magie reste consommee meme si inutile (decision Nico)
- Coup subi, esquive et attaque annulent l'usage (CancelItemUse appele dans ReceiveDamage, IA_Dodge, IA_Attack_Light / Heavy) ; pas de deplacement pendant l'usage (Move teste QuickUse.IsBusy) ; pas d'animation du heros, FX NS_Heal_Halo seul
- Magie : CastSpell est instantane (bIsCasting jamais tenu, CastTime inutilise) -> blocage du deplacement en cast reporte au refactor magie ; IsBusy y ajoutera bIsCasting
- Effets lus par nom dans DT_Item (HealHP, RestoreMana, PurgeStatus) : un nouvel objet = une ligne de table, un nouvel effet = un cas dans ApplyItemEffect

### ART -- props, mobs et sols generes en local (21/12/2026)
- Props / armes statiques : chaine `prop_chain.sh` ; meshes TRELLIS fins -> double face sur la MI (au lieu de corriger les normales). Un feuillage "en eclats" n'est pas rattrapable : regenerer avec un prompt de houppier lisse.
- Fleche de Chobin Hood = projectile separe (`SM_Arme_Fleche`), retiree du mesh ; tir branche plus tard via l'evenement `fleche_tir`.
- Sols : un seul materiau parametre `M_Ground_Tile` (UV monde) + une instance par sol ; Landscape a couches et splines repousses (decision Nico, 21/12).

### MAP -- Mesh Terrain + PCG pour l'habillage de niveau (21/12/2026)
- Plugins experimentaux UE 5.9 actives dans le projet (MeshPartition, MeshTerrainMode, PCGBiomeCore, PCGBiomeSample, PCGMeshPartitionInterop) pour un terrain et un dressing pilotes par Claude via MCP ; Mesh Terrain a la place de Landscape (la decision ART-Nuit Â« pas de Landscape a couches Â» reste vraie).
- Adopte pour la carte de test uniquement : a confirmer sur une copie de L_C2a_VillageExit avant de l'imposer au level design. Methode : Docs/Architecture/MeshTerrain_PCG.md.
- Garde-fous : ne jamais modifier les assets du plugin (copier MPD_Default dans /Game) ; un asset sauve avec ces plugins est illisible sans eux.

### MAP -- habillage d'un greybox par etiquettes + PCG (21/12/2026)
- Un greybox (blocs, murs bas) n'est pas un terrain : on habille par-dessus avec des etiquettes d'acteur (DressFloor / DressGrass / DressWall / KeepClear) lues par PCG (World Ray Hit Query avec filtre de tag) ; la geometrie validee en jeu ne bouge pas. Mesh Terrain reste pour les cartes sans greybox.
- Regles de coherence : gros props (arbres, roches) en lisiere seulement, au niveau du sol ; tas de petits props sur l'herbe, terre des couloirs degagee ; rien dans 4 m autour des spawns, fontaines, raccourcis et du depart.
- Travail sur une COPIE de la carte (L_C2a_VillageExit_Habille) tant que non valide en PIE.

### [21/12/2026] Poursuite limitee par zone = NavModifierVolume Null, pas de BP
- Un seul navmesh par agent : on ne le decoupe pas, on pose des NavModifierVolume (NavArea_Null) aux passages entre zones. Aucun BP touche ; marche avec MoveToActor.
- Murs gris du greybox caches mais gardes pour la collision (barrieres invisibles conservees) ; seuls arbres et roches des props PCG sont solides.
- Alternative non retenue : rayon de laisse depuis HomeLocation dans BP_AIController_Enemy_Base (a revoir si le test PIE montre des mobs qui s'etirent trop dans une zone).

### [22/12/2026] XP d'arme : sauvegarde differee + rechargement depuis le menu
- AutoSave au plus une fois toutes les 5 s apres une touche (pas d'ecriture disque a chaque coup ; les coups suivants ne repoussent pas l'echeance). Perte acceptee : quitter moins de 5 s apres une touche.
- "Charger la derniere sauvegarde" (page Reglages) reutilise le chemin de "Reprendre" (LoadGame + ApplyLoadedSave) : ajoute pour tester en PIE, sort dans le jeu final a decider.


### [22/12/2026] Fontaines : transition par dissolution entre deux meshes statiques
- Les maillages TRELLIS sont d'un seul bloc (pas de racines animables) : deux SM superposes, front par hauteur dans un materiau masque (`M_Fontaine`), pilote au Tick (pas de Timeline ni de Sequencer).
- Eau et eclats = meshes + materiaux (WPO), pas de Niagara.
- L'animation ne joue qu'a la 1re activation ; au chargement, etat sacre direct (persistance facon Dark Souls).

### [22/12/2026] Armes : DT_Weapons source unique du visuel et de la boite de frappe
**Decision** : FWeaponData porte VisualMesh (StaticMesh), GripOffset, HitBoxCenter, HitBoxExtent ; le Construction Script de BP_Weapon_Base les applique ; EquipWeapon lit Socket. Les BP enfants ne gardent que RowName.
**Raison** : le visuel etait fixe dans chaque BP, DT_Weapons.Mesh / Socket n'etaient pas lus, et la boite ne suivait pas le maillage.

### [23/12/2026] Forge d'arme, XP d'arme et orientation des talents
**Decision** : (1) la forge finale passe par un PNJ forgeron ; (2) les stats d'une arme forgee se lisent uniquement par BP_WeaponProgressComponent.GetEffectiveWeaponData ; pas de BP_ForgeComponent (la forge n'a pas d'etat) ; (3) barre d'XP pleine exigee pour forger ; (4) XP d'arme : 0,48 % par touche conserve ; (5) passives modifiables. Orientation a figer a SYS-TalentTree : niveaux pairs = actif (enchainement / attaque speciale), impairs = passif au choix.

### [23/12/2026] Arbre de talents d'arme a points
**Decision** : 1 point par niveau forge ; l'enchainement et les passives sont des noeuds achetables (le joueur peut ignorer l'enchainement) ; points rendus gratuitement ; depense dans la page Armes du menu. Remplace la regle du 19/12 (niveaux pairs = passive au choix) et l'idee pair = actif / impair = passif.

## 24/12/2026 -- MAP-Mantis
- Arene dans la meme carte, sous la zone : fondu + teleportation (BP_CollapseFloor.PlayCollapse, point d'entree unique pour la future cinematique)
- Verrou de boss = variable optionnelle RequiredBossID sur l'acteur existant (fontaine, raccourci, pickup), pas de nouvelle variante
- La partie a une sauvegarde des sa creation (LastFountainID None = reprise au PlayerStart) ; persistance facon Dark Souls
- Radial debloque des la nouvelle partie

## 25/12/2026 -- Cartes de l'acte 1 apres le Jewel
- Une seule fontaine par carte (C3, C4, C5), cote punitif facon DS ; pas de fontaine d'arene apres le capitaine
- La forge du garcon loup se fait a la fontaine, sans lieu dedie
- Air legerement epais sur C3 et C4a ; Arbre Mana revele au belvedere de C4a, il domine toute la carte du jeu

## 26/12/2026 -- Armes et ennemis de l'acte 1
- Niveau d'arme : 3 maximum en acte 1, pas pour toutes les armes (4 actes a tenir)
- Deblocages : Gardien = niveau 2 epee / hache ; Jewel = niveau 2 epee 2M / javelot ; Fauve = niveau 2 fouet / arc ; Artificier = niveau 3 epee / hache (materiaux volcan et desert)
- Boss imposants (taille de la Mante) ; boss humain a peine plus grand qu'un humain
- Tables d'ennemis generees par script, une par ennemi : ne pas les retoucher a la main

## 26/12/2026 -- Monde de l'acte 1
- Cartes organiques (grandes zones irregulieres, compactes) au lieu des couloirs ; souterrains refaits dans un second temps
- Un seul terrain continu calcule depuis les zones jouables, au lieu de morceaux decoupes et recolles ; un sous-niveau par region, sources intactes
- Volcan soude aux Monts au bord des cendres ; ascenseur dans la roche puis alcove ; desert et port reduits (on longe la cote)
- Editeur de retouche des cartes : apres toutes les cartes de l'acte 1

### [27/12/2026] COMBAT -- Ressenti des coups et protection contre l'enchainement
**Decision** (Nico) : un coup lourd (>= 20 % PV max) interrompt le heros, avec ~1 s de protection ensuite ; un coup leger n'interrompt pas. Reactions, a-coup, vibration et futurs effets passent par BP_HitFeedbackComponent.PlayHit, jamais attaque par attaque. Dash d'ombre et enveloppe de Corruption : lot 2. Scenes de l'acte 1 muettes pour le moment.

## 29/12/2026 -- ART : fiche de personnage comme standard PJ / PNJ
- **Decision** (Nico) : tout nouveau PJ / PNJ passe par la fiche (image de depart, vue 45 deg en T-pose, tour en argile du corps, buste en argile) avant la 3D. Detail : ART_Pipeline.md
- Adaptations : images generees en local (Qwen 2511 + LoRA multiple-angles) ; modele par TRELLIS.2 controle contre la fiche, pas sculpte par des agents ; pas de planche wireframe
- Statut : a valider sur un personnage pilote

## 30/12/2026 -- ANIM : un seul dash, et le dash d'ombre s'apprend en le voyant
- **Decision** (Nico) : la cinematique du Gardien montre le meme dash qu'en jeu, apres un saut bien visible (ralenti), en guise de tutoriel muet

## 01/01/2027 -- ANIM : Mesh2Motion comme banque d'animations pour les creatures
- **Decision** (Nico) : garder https://mesh2motion.org (code MIT, animations CC0) ; reprise au cas par cas, on ne garde que ce qui est meilleur que l'existant
- **Raison** : course et mort du renard nettement plus vivantes sur le Loup ; morsure moins lisible, non reprise
- **Limite** : n'apporte rien aux maillages ; inutile pour les humanoides (retarget Manny + Kimodo)
