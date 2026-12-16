# ENEMY-Boss1 -- Fiche de design (validee par Nico le 16/12/2026 ; implementee et VALIDE PIE le 16/12/2026 -- etat reel : Docs/Blueprints/BP_Enemy_Boss_Base.md, BP_Enemy_Boss1.md, BP_BossPatternComponent.md)

Redigee le 16/12/2026 par Claude Code en autonomie (Nico absent, editeur UE ferme). Aucun Blueprint touche. A valider ou corriger avant tout code (protocole som-jalon-design, etape 4).

---

## 0. Le boss en une phrase

**Mante de quartz** (nom provisoire) : une mante trapue de 4 m, carapace jade et gres, lames-faux en quartz, cristaux roses sur le dos, veines violettes de corruption. Gardienne corrompue de l'entree des monts de Gnome, juste apres la sortie du village du heros (Acte 1). Combat tutoriel : le heros ne peut pas y mourir (voir 9). Concept retenu par Nico : `Art/Source/Boss1/concept_boss1_A.png` (lames de quartz) ; `concept_boss1_B.png` (faux en os) ecarte.

Design original : silhouette, palette et patterns ne reprennent aucun boss existant.

C1 = POC : 2 patterns + 1 sort placeholder, une phase 2 a 50 % PV. Le vrai boss de l'Acte 1 (eveil d'Ombre, heros mis a terre puis releve) est un autre combat, scripte, plus tard.

---

## 1. Systemes existants impactes

- **BP_Enemy_Base** : parent du boss. Deux points a rendre surchargeables sans changer le comportement des mobs :
  - knockback de ReceiveDamage (400 en dur) -> variable `KnockbackStrength` (defaut 400, boss 0) ;
  - mini barre de vie au-dessus de la tete -> `bUseOverheadHealthBar` (defaut true, boss false).
- **BP_EnemyStatsComponent** : reutilise tel quel, table `DT_Prog_Boss1` (meme struct S_EnemyStatsRow).
- **BP_AIController_Enemy_Base + Behavior Tree** : le boss utilise le meme controleur avec un BT dedie `BT_Boss1` (pas de retour au spawn, pas de perte d'aggro dans l'arene).
- **BPI_Lockable** : deja implemente par BP_Enemy_Base -> le lock-on, UI_TargetFrame et le point de lock marchent sans modification (LockDotOffset plus haut, ~180).
- **BP_Weapon_Base.TryDealDamage / BP_Spell_Attack** : touchent le boss via BPI_TakeDamage, rien a changer.
- **HUD** : nouvelle barre de boss en bas d'ecran (`UI_BossBar`), alimentee par `GetTargetInfo` + `OnStatChanged` du composant de stats (pas de polling).
- **Mort** : KillMeNow existant (Essence, lock-on, destruction). Le boss donne son Essence en BP_EssenceOrb, comme les mobs (decision Nico 16/12) ; le loot d'objet tombe au sol, comme pour tous les ennemis (drop garanti en C2).
- **Save** : un boss ne respawn jamais (SaveSystem.md) -> il faut persister "boss vaincu" (voir 4).
- **PC.OnHeroDied** : a la mort du heros, le boss doit se reinitialiser (PV pleins, retour a sa position, barre cachee) -- via le dispatcher HC.OnPlayerDeath deja ecoute par BP_Enemy_Base.

## 2. Systemes futurs concernes (ne pas bloquer)

- **Autres boss (C2+)** : la logique de patterns doit etre reutilisable -> composant, pas code en dur dans BP_Enemy_Boss1.
- **Boss de l'eveil d'Ombre (Acte 1, scripte)** : mort du heros interceptee par la Corruption. Ne rien construire maintenant, mais garder la mort du heros dans un point d'entree unique (HC.OnPlayerDeath) pour pouvoir l'intercepter plus tard.
- **SYS-StatusEffects (C2)** : le boss aura une TenaciteEtat elevee (resiste aux etats) -- deja une colonne de la table.
- **ANIM-Pass1 (C2)** : montages definitifs ; en C1 on vise des montages simples sur un rig scripte (voir 6).
- **SYS-ZoneLevel** : le boss garde un niveau fixe (pas de range).
- **MAP-C1Level** : arene, fontaine contextuelle post-boss, mur de brume.

## 3. Patterns etablis applicables

- **Source de verite unique** : PV du boss dans BP_EnemyStatsComponent uniquement ; la barre de boss lit, n'ecrit pas.
- **SetStatValue** : degats et reset passent par SetStatValue.
- **Extensibilite par interface** : barre de boss et cadre cible via BPI_Lockable.GetTargetInfo, aucun cast sur BP_Enemy_Boss1 depuis le HUD.
- **BPI_Saveable + sauvegarder le delta** : on sauve la liste des boss vaincus (Array<Name>), pas l'etat du boss.
- **Etat metier jamais dans HC** : la liste des boss vaincus vit dans un composant dedie.
- **Points d'entree uniques** : `Boss.StartEncounter()` (declenche par l'arene) et `Boss.ResetEncounter()` (mort du heros).

## 4. Perimetre C1 strict

On fait :
- `BP_Enemy_Boss_Base` (enfant de BP_Enemy_Base) : StartEncounter / ResetEncounter, phase 2 a 50 % PV, pas de knockback, pas de mini barre, BossID (Name).
- `BP_Enemy_Boss1` (enfant) : mesh, montages, liste des patterns.
- `BP_BossPatternComponent` : choisit et joue un pattern (voir 5).
- 3 patterns :
  1. **Fauche** (melee, 0-350 cm) : armee 0.8 s (telegraphe : recul + lueur des lames), balayage frontal 120°, collision des lames (comme Sword_Box du Knight). Esquivable par roulade.
  2. **Bond sismique** (350-1200 cm) : saut vers la position du heros (LaunchCharacter), impact = degats en zone (sphere 300 cm) + camera shake. Telegraphe : accroupissement 0.6 s + ombre au sol.
  3. **Eclats de quartz** (sort placeholder, phase 2 seulement) : 3 projectiles lents en eventail (Actor simple avec ProjectileMovement), degats a l'impact.
- Phase 2 (PV <= 50 %) : VitesseAttaque x1.2 (play rate des montages), ajout des Eclats, cooldown reduit.
- `UI_BossBar` : nom + barre en bas d'ecran, visible entre StartEncounter et la mort / le reset.
- `BP_WorldStateComponent` sur HC, BPI_Saveable : `DefeatedBossIDs` (Array<Name>), `MarkBossDefeated(ID)`, `IsBossDefeated(ID)`. Le boss se detruit a BeginPlay si deja vaincu.
- `BP_BossArenaTrigger` minimal : box d'overlap -> StartEncounter (necessaire pour tester ; l'arene definitive est dans MAP-C1Level).
- `DT_Prog_Boss1`, niveau 5 (valeurs de depart a caler en PIE) : HealthMax 400, Attaque 14, Defense 4, Resistance 10, Vitesse 1, VitesseAttaque 1, TenaciteEtat 0.9, EssenceDrop 500.
  Repere : epee niveau 1 = 10 - 4 x 0.5 = 8 degats par coup -> environ 50 coups, 2-3 min de combat avec les esquives.

On ne fait PAS :
- Mur de brume, cinematique d'entree, musique de boss -> MAP-C1Level / AUDIO.
- Drop d'objet garanti -> DT_Item C2.
- Posture / vulnerabilite / casse de lames -> C2.
- Data-table de patterns -> C2 (en C1 : tableau de structs dans le BP, meme format que la future table).

## 5. Proposition d'architecture (patterns)

**Option A -- tout dans le Behavior Tree** : un BT_Boss1 avec une branche par pattern (decorateurs distance + cooldown + phase).
- + Outil standard UE, visible dans l'editeur de BT.
- - Chaque boss = un BT a reconstruire ; poids aleatoires et cooldowns penibles en decorateurs Blueprint ; logique dispersee entre BT, tasks et boss.

**Option B -- composant de patterns + BT minimal** : `BP_BossPatternComponent` porte un tableau `Patterns` (struct `S_BossPattern` : Name, Montage, RangeMin, RangeMax, Cooldown, Weight, MinPhase, PlayRate). Fonction unique `SelectPattern(DistanceToTarget, Phase)` (filtre portee + phase + cooldown, tirage pondere) et `RunPattern` (joue le montage, notifie `OnPatternEnded`). Le BT_Boss1 se reduit a : MoveTo si aucun pattern a portee, sinon BTTask_RunBossPattern.
- + Reutilisable pour tous les boss ; un nouveau boss = un tableau de patterns ; passage en DataTable en C2 sans changer le code ; testable seul.
- - Un composant de plus a maintenir ; les effets propres (saut, projectiles) restent dans des AnimNotify / fonctions du boss.

## 6. Recommandation

**Option B.** Les effets specifiques (degats en zone du bond, spawn des eclats) sont declenches par des AnimNotify dans les montages (`AN_BossJumpImpact`, `AN_BossSpawnShards`) qui appellent des fonctions du boss -- meme principe que AN_ComboWindow et ANS_PerfectWindow cote heros.

Cote art (C1) : mesh TRELLIS.2 nettoye + rig scripte simple (corps, tete, 2 bras-lames, 4 pattes) comme Lapyn, clips Idle, Walk, Sweep, JumpCrouch/Leap/Land, Cast, Hit, Death. Si le rig n'est pas pret, repli possible : boss en placeholder (mesh du Knight a l'echelle x2) pour avancer sur le gameplay.

## 7. Incoherences documentaires relevees

- `Docs/Architecture/Enemy_AI_Behavior.md` (27/06/2025) dit "sans Behavior Tree", alors que les ennemis utilisent un BT (BTTask_PerformAttack, BTService_CheckAggroDistance, cles HasAggro / TargetActor / HomeLocation dans le snapshot du controleur). A regenerer depuis le graphe.
- `Docs/Blueprints/BP_AIController_Enemy_Base.md` date du 05/06/2026 (avant ENEMY-Base) : a relire depuis le graphe avant de toucher au BT.
- `Docs/Blueprints/INDEX.md` : BTTask_PerformAttack / BTService_CheckAggroDistance non documentes.
- `Docs/Architecture/ART_Pipeline.md` : budget "Boss (Mantis)" -> renommer en "Boss" (aucune "Mantis" dans le reste de la doc).

## 8. Questions pour Nico -- reponses du 16/12/2026

- 1 : concept A retenu ; lieu deplace a l'entree des monts de Gnome (voir 9).
- 2 : Essence en **BP_EssenceOrb** (pas de depot au sol) ; loot d'objet au sol comme tous les ennemis. La Roadmap ("boss = sol") est a corriger.
- 3 : oui, reset complet a la mort du heros -- dans BP_Enemy_Boss_Base pour les boss suivants ; Boss1 ne peut pas tuer le heros (voir 9).
- 4 : **BP_WorldStateComponent sur HC, confirme par Claude Code** : la sauvegarde collecte et charge via `HC -> GetComponentsByInterface(BPI_Saveable)` (SaveSystem.md), comme BP_InventoryComponent. Le placer ailleurs (GameInstance, GameState) obligerait a etendre CollectSaveData/LoadData pour un seul composant. A revoir seulement si un jour l'etat du monde doit vivre sans heros (plusieurs personnages jouables).
- 5 : oui -- a ecrire dans Decisions.md a la validation du jalon.

Questions d'origine :

1. Nom et lore : "Mante de quartz", gardienne corrompue des carrieres de Gnome -- ok ? Concept A (lames de quartz) ou B (faux en os) ?
2. Essence du boss : BP_EssenceOrb (comme les mobs) ou depot au sol ? Roadmap indique "boss = sol".
3. A la mort du heros : reset complet du boss (PV pleins) -- standard Souls -- ok ?
4. `BP_WorldStateComponent` sur HC (comme Inventory) ou ailleurs ?
5. Decisions a ajouter a Decisions.md apres validation : composant de patterns de boss ; liste des boss vaincus (delta).

---

## 9. Contexte narratif et tutoriel (Nico, 16/12/2026) -- proposition de mise en oeuvre a valider

### Ce que Nico a decide
- Le boss garde l'entree des monts de Gnome, juste apres la sortie du village.
- Le heros et la Pretresse tombent dans une fosse profonde (la Suivante n'est pas avec eux) et remontent par un couloir.
- Dans le couloir, juste avant l'arene : la **hache a une main** pres d'un squelette (un aventurier mort avant eux). Introduit le menu radial et le changement d'arme a la volee.
- Pendant le combat, la Pretresse lance un soin si les PV du heros tombent a 10 % ou moins. **Pas de mort possible** dans ce combat (tutoriel de boss).

### Proposition
1. **Pas de mort : bornes de PV pendant la rencontre** (valide par Nico le 16/12, apres lecture du graphe).
   - Graphe reel : HC.ReceiveDamage fait SetStatValue(HealthCurrent, PV - degats), relit les PV et, si <= 0, bIsDead + AM_Death + OnPlayerDeath. SetStatValue borne une stat entre StatMinValues et StatMaxValues **seulement si son max est different de 0** ; HealthCurrent n'est pas dans DT_StatList (max 0) -> jamais bornee. Un min seul ne suffit donc pas.
   - Nouvelle fonction `BP_AttributeSet_Base.SetStatBounds(StatName, Min, Max)` : seul point d'ecriture des bornes (a noter dans Decisions.md).
   - `StartEncounter` (si `bHeroCannotDie`, true pour Boss1) : SetStatBounds(HealthCurrent, 1, HealthMax) -> le heros ne passe jamais sous 1 PV et un soin ne depasse pas HealthMax. Fin de rencontre : SetStatBounds(HealthCurrent, 0, 0) = retour a l'etat actuel. ReceiveDamage et la mort ne sont pas touches.
   - Reutilisable pour l'eveil d'Ombre (heros mis a terre puis releve).
2. **Soin de la Pretresse** : `BP_NPC_Pretresse` simple (pas encore d'IA de compagnon, prevue en NAR- plus tard). Placee au bord de l'arene, non ciblable, le boss l'ignore. Elle ecoute `OnStatChanged` du heros ; si HealthCurrent <= 10 % de HealthMax et soin pret : animation de sort (placeholder), effet visuel, `SetStatValue(HealthCurrent, +50 % HealthMax)`, temps de recharge 8 s. Active entre StartEncounter et la fin du combat.
   - **Valide par Nico (16/12)** : soin 50 % ; la Pretresse utilise **le sort de soin que le heros possede deja** (meme ligne DT_Spells, pas de sort a part). Animation placeholder sur la Pretresse, soin applique a **20 % de l'animation** (AnimNotify), effet visuel autour du heros : halo lumineux ou petite pluie d'etoiles (Niagara simple).
3. **Hache a une main** : elle n'existe pas encore (Stats_Progression.md : "Hache (futur)", coeff 1.6 / vitesse 0.6, valeurs a revoir pour une hache a une main). C1 :
   - ligne `1HAxe` dans DT_Weapons ; montages de l'epee a une main reutilises (combo propre a la hache en C2) ;
   - mesh : passe TRELLIS.2 (le test `Art/Source/Test/SoM_T07_axe.glb` est une hache viking a deux mains, a regenerer) ;
   - `BP_WeaponPickup` (BPI_Interactable) -> `Inventory.AddWeapon(1HAxe)` + message tuto "ouvre le radial pour changer d'arme" ; recupere une fois, sauvegarde via DiscoveredWeapons ;
   - squelette en decor (mesh statique TRELLIS).
4. **Decoupage (valide par Nico le 16/12)** : ENEMY-Boss1 prend le plancher de PV et le soin de la Pretresse (testables dans une arene de test). La hache a une main = **jalon a part COMBAT-Hache1H, juste apres ENEMY-Boss1**. La fosse, le couloir et le squelette vont dans MAP-C1Level (squelette pas encore modelise).
