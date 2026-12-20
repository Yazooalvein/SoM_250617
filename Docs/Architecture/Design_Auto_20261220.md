# Fiches de design -- session autonome du 20/12/2026

Ecrit par Claude pendant l'absence de Nico. **Rien ici n'est valide** : chaque fiche est une proposition (som-jalon-design, etape 3). Les points "A VALIDER" attendent une reponse de Nico. Aucun BP existant n'a ete modifie.

---

## Design -- SYS-StatusEffects

### Systemes existants impactes
- **BP_SporeCloud.ApplyToTarget** : point d'entree actuel des degats a effet ; sera branche pour appliquer Poison.
- **BP_EnemyStatsComponent / BP_AttributeSet_Base** : portent deja `TenaciteEtat` (heros 25, ennemis 0.25 en table). Attention : l'echelle differe (25 contre 0.25), voir questions ouvertes.
- **BP_Enemy_Base.ReceiveDamage** et **HC.ReceiveDamage** : formule de degats ; il faudra y lire `ResistanceElementaire[Element]` (Stats_Progression.md l.143).
- **BP_QuickUseComponent.ApplyItemEffect** : l'effet `PurgeStatus` est aujourd'hui refuse ; il appellera `ClearEffects`.
- **BP_BlockComponent / IsBusy** : un etat bloquant (Sommeil, Fige) devra s'ajouter a la condition d'action (Decisions.md 17/12, "etat centralise").
- **BP_FountainComponent / OnFountainRest** : purge des effets au repos.

### Systemes futurs concernes
- **MAGIC-* (C2b, C3)** : chaque deite apporte son effet signature (Combat_StatusEffects.md) ; le systeme doit accepter de nouveaux effets par DataTable, sans nouveau code.
- **Corruption phase 2** : effet de statut toutes les 30 s a 100 de Corruption = appel de `ApplyEffect` sur le heros.
- **SYS-TalentTree / FORGE** : bonus de resistance aux effets, TenaciteEtat modifiee par equipement.
- **UI** : icones d'effets sur HUD et UI_TargetFrame (ecoute d'un dispatcher, jamais de poll).

### Patterns etablis applicables
- **Etat metier hors de HC** : un composant `BP_StatusEffectComponent` (heros ET ennemis), pas de variables sur HC.
- **SetStatValue unique** : les drains de PV passent par `SetStatValue("HealthCurrent", ...)` ; les malus de vitesse aussi (multiplicateurs, jamais d'ecriture directe sur le mouvement).
- **BPI_Saveable** : sur le heros, on sauvegarde le delta seulement (voir plus bas). Ennemis : rien (reset par OnWorldReset).
- **Interface** : `BPI_StatusEffectable` (annoncee dans Decisions.md) avec `ApplyEffect(EffectID, Source, Duration, Stacks)`, `HasEffect`, `ClearEffects`. Les appelants (spores, sorts, pieges) ne castent jamais vers un type concret.
- **Points d'entree uniques** : `ApplyEffect` pour poser, `ClearEffects` pour purger. A ajouter au tableau de Decisions.md.
- **Source de verite** : effets actifs = composant ; definitions (duree, tick, stacks max, modificateurs) = `DT_StatusEffect`.

### Perimetre C1/C2 strict
- Ce qu'on fait : Poison (Dryade/Sporgnon : drain lent, 3 stacks max), Brulure (drain periodique), un buff generique (a valider), `ResistanceElementaire`, `TenaciteEtat` sur la duree, purge de l'Herbe, branchement de BP_SporeCloud.
- Ce qu'on ne fait PAS : Sommeil, Gele/Fige, Malediction, Desequilibre, Alourdi, Eblouissement (arrivent avec leurs deites) ; icones d'UI definitives ; Corruption phase 2.

### Proposition d'architecture
Option A -- Composant + DataTable + interface :
- `DT_StatusEffect` (EffectID, Element, TickInterval, TickDamagePctOuFixe, MaxStacks, BaseDuration, ModificateursStat).
- `BP_StatusEffectComponent` : `Active` = Map<EffectID, FActiveEffect{Duration, Stacks, Source}> ; un timer de tick global (0.5 s) ; dispatchers `OnEffectApplied/OnEffectEnded`.
  + Nouvel effet = nouvelle ligne de table ; testable seul ; compatible heros et ennemis.
  - Le tick unique complique un peu la gestion des durees.
Option B -- un composant par effet :
  + Simple a ecrire au debut.
  - Explosion du nombre de composants avec les 8 deites, pas d'unification, sauvegarde et UI lourdes.

### Recommandation
**Option A.** Duree effective = `Duration x (1 - TenaciteEtat)` apres normalisation.

### Questions ouvertes (A VALIDER)
1. **Echelle de TenaciteEtat** : heros = 25, ennemi = 0.25, formule du doc = `(1 - Tenacite)` sur 0..1. Je propose de normaliser : valeur stockee en 0..100, formule `Duration x (1 - Tenacite/100)` (heros 25 % de reduction, ennemi a corriger de 0.25 a 25).
2. **Valeurs initiales** : Poison 3 PV/s par stack pendant 8 s ; Brulure 5 PV/s pendant 4 s (relancee a chaque touche). Valeurs provisoires.
3. **Le buff** : lequel ? Je propose "Hate" (+vitesse) pour tester l'infrastructure, a remplacer.
4. **Sauvegarde heros** : les effets actifs ne sont PAS sauves (purges au chargement et au repos) -- simple, pas de perte de joueur. A confirmer.
5. **Mort** : tous les effets sont effaces a la mort ou au repos.

---

## Design -- SYS-WeaponXP

### Systemes existants impactes
- **BP_Weapon_Base.TryDealDamage** : source naturelle de l'evenement "attaque portee" (une touche par cible et par coup).
- **BP_ComboManagerComponent** : porte `CurrentWeaponID` / `CurrentWeaponLevel` ; `UpgradeWeaponLevel(NewLevel)` existe ; `CurrentWeaponLevel` de la save n'est pas relu.
- **BP_InventoryComponent** : `DiscoveredWeapons` (armes connues).
- **DT_Weapons** : niveau et stats ; niveau actuel pris dans la table en C1.
- **UI_GameMenu** : page Armes cachee (`Menu_Weapons`) a debloquer.
- **SaveGame** : nouveaux champs.

### Systemes futurs concernes
- **FORGE-Draft (C2b)** : consomme niveau + XP (prerequis de la forge, "niveau + 1 a la fois").
- **SYS-TalentTree** : passives aux niveaux pairs (choix 2 ou 3).
- **COMBAT-BowPOC** : l'arc doit fournir le meme evenement ; **COMBAT-ArmesTuning** : aucun conflit.

### Patterns etablis applicables
- **Source de verite unique** : XP et niveau par arme = un seul proprietaire. Proposition : **`BP_WeaponProgressComponent`** (nouveau, sur le heros) avec `WeaponProgress = Map<WeaponID, {Level, XP}>`. `CurrentWeaponLevel` du ComboManager devient une lecture de ce composant (a migrer plus tard, pas dans ce jalon).
- **Etat metier hors de HC** : meme raison.
- **BPI_Saveable** : sauvegarde du delta (Level, XP par arme) ; la table des seuils vient d'une DataTable.
- **Points d'entree uniques** : `GrantWeaponXP(WeaponID, Amount)` ou `RegisterHit(WeaponID)` ; jamais d'ecriture directe.

### Perimetre
- Ce qu'on fait : compter l'XP par coup porte (formule Weapons_Progression.md : gain = (9 - niveau) % de la barre du niveau courant), stocker, sauvegarder, dispatcher `OnWeaponXPChanged` / `OnWeaponLevelReady`.
- Ce qu'on ne fait PAS : la montee de niveau reelle (c'est la forge, C2b), la passive, l'UI definitive. Le niveau reste a 1 ; l'XP s'accumule jusqu'a 100 % de la barre et bloque la.

### Proposition d'architecture
Option A -- nouveau composant `BP_WeaponProgressComponent` + `DT_WeaponXP` (barre par niveau, multiplicateur par arme) :
  + Propre, forge et UI s'y branchent sans toucher aux autres.
  - Un composant de plus sur le heros.
Option B -- champs dans ComboManager :
  + Pas de nouveau composant.
  - ComboManager grossit (arme + combat + progression), viole l'esprit "un composant = une responsabilite".

### Recommandation
**Option A.**

### Questions ouvertes (A VALIDER)
1. XP par coup **porte** (touche reussie) ou par coup lance ? Je propose touche reussie, par cible (un coup qui touche 3 ennemis = un seul gain).
2. L'XP continue-t-elle apres 100 % de la barre ? Je propose : elle plafonne (rien n'est perdu mais rien ne s'ajoute) jusqu'a la forge.
3. Le multiplicateur par arme se regle dans DT_WeaponXP.

---

## Design -- ANIM-Pass1-Tech

### Systemes existants impactes
- **ABP_Manny_Platforming** (porte par le Mesh invisible SKM_Manny_Simple) -> renommage en `ABP_Hero`.
- **BP_SoM_HeroCharacter** : reference a la classe d'anim, `DeathMontage`.
- **HeroVisual / retarget RTG_Manny_To_Hero** : decalage tete/col a regler.
- **BP_Enemy_Base** a deja un `DeathMontage` parametrable ; le heros n'en a pas.

### Systemes futurs
- **ANIM-Pass1-Hero** : de nouvelles animations arriveront ; le nom et la structure d'ABP_Hero doivent etre stables avant.

### Patterns / regles applicables
- **Regle CLAUDE.md n.6** : AnimBlueprints = essai sur copie avant l'original.
- Renommer un asset avec references : utiliser le renommage de l'editeur (redirecteurs) puis `fix up redirectors`.

### Perimetre
- Ce qu'on fait : (1) renommer ABP_Manny_Platforming -> ABP_Hero ; (2) reduire la rotation du cou dans les ops du retarget (decalage tete/col en posture epee) ; (3) `DeathMontage` du heros (un montage de mort, branche dans `HC.OnPlayerDeath` avant `PC.OnHeroDied`).
- Ce qu'on ne fait PAS : nouvelles animations (ANIM-Pass1-Hero).

### Proposition d'architecture
Option A -- renommage via l'editeur + test sur copie pour (2) :
  + Conforme a la regle 6 ; redirecteurs gardent les references.
  - Demande l'editeur ouvert, PIE pour verifier visuellement.
Option B -- tout en place :
  - Interdit par la regle 6.

### Recommandation
**Option A.** Pour le montage de mort : reutiliser une animation de mort existante du pack Manny si presente, sinon un montage placeholder (a valider par Nico : choix de l'animation).

### Questions ouvertes (A VALIDER)
1. Quelle animation de mort pour le heros (source) ? Dependance avec la piste ANIM-Pass1-Hero (Kimodo / HY-Motion / Mixamo).
2. Le decalage tete/col : valider visuellement apres reglage (rendu a juger par Nico).

---

## Design -- SYS-Shortcuts

### Systemes existants impactes
- **BP_WorldStateComponent** (HC, BPI_Saveable) : y ajouter `OpenedShortcutIDs` (comme `ActivatedFountainIDs`, rafraichi sur `OnGameLoaded`).
- **BPI_Interactable** : un raccourci est un interactable (porte a barre, levier, echelle, ascenseur).
- **UI_Shortcuts** existe deja : a verifier si ce widget est lie (doc `Blueprints/UI_Shortcuts.md`) ; sinon c'est un homonyme du menu des raccourcis (quickslots).
- **GameMode.OnWorldReset** : un raccourci ouvert reste ouvert (c'est son but) ; seule la porte ennemie se remet a zero.
- **Level_Design_DS.md** : regles de boucles et de raccourcis.

### Systemes futurs
- **MAP-VillageExit / MAP-Mountain** : posent les raccourcis dans chaque zone.
- **Raccourcis nes de la magie (v2)** : ponts/terre (Gnome), vent ; le meme composant avec une cle "ouvert par sort".
- **SYS-FountainTravel** : independant, mais les deux se lisent dans WorldState.

### Patterns etablis
- **BPI_Interactable** (jamais de cast sur le type concret).
- **Limite BPI_Saveable** : l'acteur du niveau lit son etat dans WorldState (comme BP_FountainComponent), s'abonne a `OnGameLoaded`.
- **ShortcutID par instance** (comme FountainID).
- **Source de verite** : `WorldState.OpenedShortcutIDs`.

### Perimetre
- Ce qu'on fait : `BP_Shortcut_Base` (acteur, `ShortcutID`, `bOpenedFromThisSide`, `OpenFromSide`) avec une variante porte a barre (un cote bloque, l'autre ouvre) ; `OpenedShortcutIDs` + `MarkShortcutOpened` / `IsShortcutOpened` ; etat conserve par la save.
- Ce qu'on ne fait PAS : echelles, ascenseurs, magie (v2).

### Proposition d'architecture
Option A -- classe de base + enfants (Door, Ladder, Lift) :
  + Chaque variante surcharge `PlayOpen` ; la logique save est commune.
  - Un peu de structure pour une seule variante au debut.
Option B -- une porte unique :
  - Refaire la structure pour l'echelle.

### Recommandation
**Option A**, avec uniquement la porte a barre implementee en premier.

### Questions ouvertes (A VALIDER)
1. L'ouverture se fait-elle seulement du "bon" cote (Dark Souls) ? Je propose oui, avec un message "Cette porte est verrouillee de ce cote" de l'autre.
2. Animation : simple rotation/translation par Timeline.

---

## Design -- SYS-FountainTravel

### Systemes existants impactes
- **BP_WorldStateComponent.ActivatedFountainIDs** + `GetActivatedFountains()` (pret).
- **BP_Fountain_Actor / BP_FountainComponent** : identifiants et positions des fontaines ; `RequiredBossID` pour les fontaines contextuelles.
- **UI_FountainMenu** : nouveau bouton "Voyager".
- **GameMode.OnFountainRest / OnWorldReset** : un voyage doit remettre le monde a zero comme un repos ? A decider.
- **Cartes** : un niveau par region ; fontaines d'une autre carte -> `OpenLevel` + position cible dans `BP_SoM_GameInstance.LaunchIntent`.

### Systemes futurs
- **Voyage global** (Flammy, fin de jeu) : meme systeme avec une portee elargie.
- **Quetes / boss** : fontaines cachees tant que le boss est en vie -> exclues de la liste.

### Patterns etablis
- **Points d'entree uniques** : un `TravelToFountain(FountainID)` dans GameMode ; jamais de teleportation directe depuis l'UI.
- **Source de verite** : `ActivatedFountainIDs` ; les noms / positions viennent d'une DataTable `DT_Fountains` (FountainID, RegionID, DisplayName, MapPath, SpawnTag).
- **LaunchIntent** (GameInstance) pour traverser un `OpenLevel`.

### Perimetre
- Ce qu'on fait : liste des fontaines activees de la REGION courante (filtre RegionID), UI dans UI_FountainMenu, teleportation sur la meme carte (SetActorLocation sur le point d'apparition de la fontaine), refus si ennemi en combat (`IsInCombat`, a definir), reset des ennemis normaux via OnWorldReset.
- Ce qu'on ne fait PAS : voyage entre cartes differentes, sauvegarde automatique a l'arrivee.

### Proposition d'architecture
Option A -- `DT_Fountains` + `GameMode.TravelToFountain(FountainID)` :
  + Donnees separees du niveau ; une seule fonction a tester.
  - La table est a tenir a jour a chaque nouvelle fontaine.
Option B -- recherche d'acteurs `BP_Fountain_Actor` par tag dans le niveau :
  + Pas de table.
  - Ne fonctionne pas pour une autre carte ; noms d'affichage portes par l'acteur.

### Recommandation
**Option A.** Le retour a la fontaine d'une autre region est hors perimetre.

### Questions ouvertes (A VALIDER)
1. **Interdit en combat** : comment definir "en combat" ? (ennemi aggro, ou degats recus dans les N dernieres secondes) -- je propose "au moins un ennemi en etat Aggro".
2. Le voyage donne-t-il le meme effet qu'un repos (soin, refill, reset ennemis, save) ? Je propose **reset ennemis + refill, sans soin ni save** (fontaine = repos reel seulement).
3. Doit-on pouvoir voyager depuis le menu de n'importe quelle fontaine, ou aussi depuis le menu de jeu ? Je propose depuis la fontaine uniquement (esprit Dark Souls).

---

# DECISIONS DE NICO (20/12/2026, apres lecture du rapport)

## SYS-StatusEffects
- Poison / Brulure / Hate : valeurs provisoires ; **les degats d'un effet dependront de la source** (niveau du sort ou de l'ennemi : poison nv 1 << poison nv 10 ; ennemi niv 2 << niv 20), a regler avec la defense et le niveau -> `ApplyEffect` recevra un parametre de puissance (SourceLevel / Power) au jalon, la ligne de DT donne la base.
- Degats d'effet : passage par la formule normale (ApplyDamage), pas de "degats vrais" pour l'instant.
- Tenacite : principe conserve (reduit la duree), echelle a normaliser en pourcentage 0-100 (laisse a Claude).
- Buff = Hate ; effets non sauvegardes, purges au repos et a la mort.

## SYS-WeaponXP
- XP par coup touchant (une fois par cible et par coup) ; plafonne a 100 % de la barre jusqu'a la forge.

## ANIM-Pass1-Tech
- Mort du heros : animations existantes `/Game/Characters/Mannequins/Anims/Death/MM_Death_*` (Front_01..03, Back_01, Left_01, Right_01). Aucune modification du cou faite a ce jour ; rendu a juger par Nico apres reglage.

## SYS-Shortcuts
- Ouverture seulement du bon cote ; raccourci B = echelle (v1).

## SYS-FountainTravel
- "En combat" = au moins un ennemi en aggro ; voyage depuis la fontaine uniquement ; **voyage = repos complet** (soin, refill, sauvegarde, reset des ennemis).

## Zones C2a
- IDs de fontaines renommes librement (`Fountain_C2a_*`, sauvegardes actuelles sans importance) ; village jouable reporte ; squelette en placeholder ; kit de depart inchange.
