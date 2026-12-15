# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les ~5 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 15/12/2026 -- DESIGN-Lore : revue de coherence -- DESIGN

#### Lore_ShadowOfMana.md -- DESIGN
- Heros : soldat emerite du Hub avant la catastrophe ; l'arrivee au Hub (Acte 2) est un retour pour le personnage
- Ombre est venue chercher le heros dans son village natal ; l'eveil du lien (Corruption Phase 2, milieu A1) n'a plus lieu sur la presqu'ile d'Ombre (lieu a definir)
- Presqu'ile/Sanctuaire d'Ombre accessibles tard (pendant la reconstruction du Hub), avec impact narratif
- Principe "rencontre ≠ liaison" : Gnome/Colosse et Salamandre/Forgeron se lient via des arcs dedies (Salamandre : domaine du Volcan, arc forge)
- Mort de l'Oracle fixee en cloture d'Acte 3 ; l'Acte 4 s'ouvre sur ses consequences
- Erreur corrigee : lien Forgeron/"Garcon Loup (Gnome)" -> Forgeron (Salamandre) / Colosse (Gnome)
- Section Mapmonde marquee a refaire (ports, routes, Empire absent, trajet A1) -> SESSION-Mappemonde ; image source de la carte non versionnee (texture UE en LFS seulement)

#### Autres docs
- Combat_StatusEffects.md : Phase 2 declenchee par l'eveil du lien Ombre (plus "Sanctuaire d'Ombre")
- Roadmap_Gameplay.md : SESSION-Mappemonde ajoutee, points ouverts/resolus mis a jour, agent "lore_keeper" a concevoir

#### Etat final
Lore coherent sur les 9 points de la revue ; la mappemonde reste le prochain chantier lore.

---

### 15/12/2026 -- COMBAT-DegatsCritique + QA-NettoyagePreBoss1 -- VALIDE PIE (saut a confirmer)

#### Degats du hero et critique -- VALIDE PIE
- DT_StatList : nouvelles stats Attaque (base 10, max 999) et ChanceCritique (base 0.05, max 0.75) ; chargees par AttributeSet.InitStats
- BP_Weapon_Base.TryDealDamage : Degats = Attaque x WeaponCoeff x critique x bonus coup parfait (la defense reste appliquee par la cible)
- Critique : chance = ChanceCritique hero + ChanceCrit arme, plafond 75 % (decision Nico) ; multiplicateur 1 + DamageCrit/100 ; tirage une fois par touche (bLastHitCrit)
- DT_Weapons : Sword_01 coeff 1 / 20 % / +50 % (10 degats au lieu de 5) ; 2HSword_01 coeff 1.6 / 10 % / +50 % (etait tout a 0 : aucun degat)
- Retour "Critique !" (orange, 0.5 s) dans UI_PerfectHitCue via ComboManager.LastCritHitTime

#### Collisions et touches -- VALIDE PIE
- Anti multi-touche : TryDealDamage ignore une cible deja dans TouchedActors et l'y ajoute (le test Conv_IntToBool(Array_Find) etait faux et la liste jamais remplie)
- Reperes AN_EnableCollision / AN_DisableCollision a 35 % / 55 % : AM_Heavy_Sword_1, AM_2HSword_Heavy1, AM_2HSword_Light2, AM_2HSword_Light3 (n'infligeaient rien)
- BP_Enemy_Base.EquipWeapon : socket HandGrip_R lu sur SkeletalMesh (le modele visible) au lieu de Mesh (CharacterMesh0 vide) -> fin des warnings HandGrip_R (la map n'etait pas en cause)

#### Nettoyage
- Debug retire : DIAG HC.ReceiveDamage (0 occurrence depuis le fix de 20h35), prints HC (LockOn, SHAKE, InitAttributes), AttributeSet (SetStatValue called for, EssenceValue x2), BTTask_PerformAttack x2, UI_FountainMenu "Se Reposer", PC.InitializeSystems ; garde : alerte "GetStatValue key not find", DrawDebugString niveau/PV ennemis, "Menu Inventaire : WIP"
- BP_Enemy_Knight : Enable/DisableWeaponCollision fusionnes avec les doublons _0 (supprimes), prints retires
- ComboManager : NextStepID et AnimToPlay supprimees
- Dettes closes sans modif : ObjectTypeQuery3 = Pawn ; doublon SetStatValue OnHeroDied/AttributeSet.LoadData perime (l'AttributeSet n'a plus de LoadData)

#### Saut -- CORRIGE (a confirmer en jeu)
- Bug : le saut ne marchait plus apres le retrait des prints du HC. Cause : la reconstruction complete de l'EventGraph a recable StopJumping (instruction ecrite apres les blocs de pins de IA_Jump, sans pin d'origine fiable). Fix : StopJumping explicite dans Canceled et Completed

#### Dettes restantes
- Timings a affiner a l'oeil : fenetres ANS_PerfectWindow, reperes de collision des coups lourds / 2HSword, taux de critique
- CanAttack (ComboManager) jamais mis a false
- Bonus coup parfait en variables (pas en stats) -> talents C2

#### Etat final
Degats du hero branches sur ses stats avec critique plafonne, toutes les attaques touchent une seule fois, logs propres : ENEMY-Boss1 peut etre equilibre.

### 15/12/2026 -- COMBAT-PerfectHit -- VALIDE PIE

#### Coup parfait -- VALIDE PIE
- Nouveau notify state ANS_PerfectWindow (/Game/Weapons/Animation/) : Begin -> ComboManager.OpenPerfectWindow(TotalDuration), End -> ClosePerfectWindow (GetComponentByClass, sans cast)
- Fenetre de 0.2 s (temps montage, ~0.16 s reelles) qui finit sur ComboWindow, posee dans les 5 coups legers ; reglable a la main par montage
- ComboManager.HandleAttack : appui dans la fenetre sans appui deja en file (anti-matraquage, bBufferedBeforeWindow) -> le coup suivant part tout de suite, en coup parfait
- Coup parfait : vitesse PerfectHitPlayRate (1.4 au lieu de 1.25) + degats x PerfectHitDamageMultiplier (1.3) appliques dans BP_Weapon_Base.TryDealDamage via bCurrentHitPerfect
- Bonus propre au coup parfait, distinct du critique (decision Nico) : d'autres types de bonus (vitesse, soin...) pourront s'y brancher
- Nouveau widget UI_PerfectHitCue (/Game/UI/Widgets/PerfectHit/) dans UI_HUD_Main (centre, Y -120) : cercle blanc qui se retrecit sur un cercle dore pendant la fenetre + "Parfait !" 0.5 s ; texture T_UI_Ring (source Art/Source/UI/)

#### Dettes restantes
- Bonus du coup parfait en variables du ComboManager (pas encore en stats GetStatValue) -> talents C2
- Stat Attaque du hero absente des degats de l'arme (seul DT_Weapons.Damage compte) -> SESSION-Equilibrage / avant ENEMY-Boss1 si besoin
- Pas de son ni d'effet visuel de coup parfait (texte seul) -> AUDIO / VFX plus tard

#### Etat final
Le combat a son coup parfait : fenetre courte, cible visuelle, enchainement plus rapide et bonus de degats. Prochain jalon : ENEMY-Boss1.

### 15/12/2026 -- HUD-LockOnTarget + HUD-Quickslots + COMBAT-InputBuffer -- VALIDE PIE

#### Point de lock lumineux -- VALIDE PIE
- UI_LockOnIndicator : croix remplacee par T_UI_LockDot (point lumineux 24x24, teinte bleu clair)
- BPI_Lockable.GetLockDotLocation ; BP_Enemy_Base : centre capsule + LockDotOffset (Float, 30 cm, Instance Editable, cat. LockOn)
- PC.UpdateLockOnUIIndicator : cast BP_Enemy_Base + socket supprimes, projette GetLockDotLocation (dans IsValid + not dead) ; la camera vise toujours l'acteur (UpdateLockOnRotation inchange)

#### Cadre cible en haut au centre -- VALIDE PIE
- BPI_Lockable.GetTargetInfo (DisplayName, Level, HealthPercent) ; BP_Enemy_Base : EnemyName (Text, Instance Editable) ; Knight = "Chevalier"
- Nouveau widget UI_TargetFrame (/Game/UI/Widgets/Target/) : nom + "Nv X" + barre PV, Tick lit la cible du LockOn ; ajoute a UI_HUD_Main (ancre haut centre)
- Mini barre PV de l'ennemi masquee quand il est la cible verrouillee (UpdateHealthBarVisibility, appelee aussi par ReceiveDamage)

#### Icones quickslots avec cooldown -- VALIDE PIE
- FSoM_SpellData : champ Icon (Texture2D) ; DT_Spells : icones Lumina Heal/Attack/Buff/Debuff (T_Icon_Lumina_*, sources Art/Source/UI/)
- Nouveau widget UI_QuickslotIcon (/Game/UI/Widgets/Quickslot/) : SlotKey Up/Left/Right, icone + voile BottomToTop + secondes restantes (MagicComponent.SpellCooldowns)
- UI_HUD_Main : 3 quickslots en bas a droite ; lit PC.QuickslotUp/Left/Right

#### File des coups (style Dark Souls) -- VALIDE PIE
- ComboManager : bIsAttacking / bHasBufferedInput / BufferedInput ; HandleAttack met en file pendant un coup (1 appui, le dernier gagne)
- Nouveau notify AN_ComboWindow -> ComboManager.OnComboWindow (via GetComponentByClass sur le porteur, sans cast) : lance le coup en file
- Repere a 65 % des 5 coups legers (AM_Light_Sword_1/2, AM_2HSword_Light1/2/3) ; coups lourds sans repere : enchainement en fin de montage (ResetCombo)
- Fin de chaine : un appui relance un nouvel enchainement depuis Start
- Esquive (IA_Dodge acceptee) : CancelCombo + DisableWeaponCollision de l'arme
- Timer ResetCombo = longueur / 1.25 (vitesse reelle du montage) ; print "Reseting !" retire
- Bug resolu : erreurs "pending kill" / Accessed None sur BP_Enemy_Base.EnableWeaponCollision a la sortie de PIE. Cause : notify d'attaque ennemi apres destruction de SpawnedWeapon. Fix : IsValid(SpawnedWeapon) dans Enable/DisableWeaponCollision

#### Dettes restantes
- Quickslots en double : PC.QuickslotUp/Left/Right vs MagicComponent.QuickslotSlots (le HUD lit le PC) -> UI-RadialRefacto (C2)
- Coups lourds (AM_Heavy_Sword_1, AM_2HSword_Heavy1) et AM_2HSword_Light2/3 sans notify EnableCollision : pas de degats -> ANIM-Pass1 (C2)
- Position exacte de ComboWindow vs DisableCollision non verifiee par script : ajuster a l'oeil dans les montages

#### Etat final
Le lock affiche un point et un cadre cible, les sorts rapides montrent leur cooldown, les coups s'enchainent sans se couper : prochain jalon COMBAT-PerfectHit.

### 15/12/2026 -- ENEMY-Base -- VALIDE PIE

#### Lock-on a la mort de la cible -- VALIDE PIE
- PC.UpdateLockOnUIIndicator : IsValid(CurrentTarget) avant le message IsDeadOrDestroyed ; cible invalide ou morte -> indicateur Hidden
- LockOn Tick : cible invalide ou morte -> HandleTargetDeath ; hors portee -> DeactivateLockOn
- DetectAvailableTargets / SelectInitialTarget : IsValid avant chaque message BPI_Lockable
- DeactivateLockOn : appelle toujours OnLockOnDeactivated, puis CurrentTarget = null
- Bug resolu : 124 erreurs/s "pending kill" quand la cible verrouillee meurt, et lock qui reste actif sans ennemi. Cause : message BPI_Lockable envoye a un acteur pending kill (IsValid teste apres le message, ou pas du tout). Fix : IsValid imbrique AVANT chaque message.

#### Fontaine : purge avant la save -- VALIDE PIE
- GameMode : WriteSaveAndApplyFountainEffects scinde en ApplyFountainEffects (HP/MP/ST au max + PurgeCorruption(0)) et WriteSave (SaveGameToSlot)
- OnFountainRest : ApplyFountainEffects -> CollectSaveData -> CollectFountainTransform -> WriteSave : la save contient l'etat soigne et purge
- PurgeCorruption etait deja branche cote GameMode : la dette "UI_FountainMenu PurgeCorruption non branche" etait perimee

#### Stats ennemis par niveau -- VALIDE PIE
- Nouveau composant BP_EnemyStatsComponent (/Game/Characters/Enemies/Components/) : TMap StatValues, GetStatValue / SetStatValue / OnStatChanged, InitStats(Level) depuis ProgressionTable (repli sur le niveau inferieur existant, avec message)
- S_EnemyStatsRow + DT_Prog_EnemyBase (niveaux 1 a 3) dans /Game/Characters/Enemies/Data/
- BP_Enemy_Base : composant EnemyStats + variable EnemyLevel (Instance Editable) ; CurrentHealth et MaxHealth supprimes
- Degats recus = max(1, Degats - Defense x 0.5) ; la mort se declenche une seule fois dans ReceiveDamage (plus dans le Tick) ; SetLifeSpan 0.1 au lieu de DestroyActor
- EssenceDrop lu dans la table (15/20/27) ; BP_Enemy_Sword01 inflige l'Attaque de son porteur (au lieu de 5 fixe)
- Defense abaissee apres playtest : 2/4/6 (au lieu de 5/7/9)
- Debug : DrawDebugString "Nv X  PV a/b" au-dessus de chaque ennemi

#### Epee du hero qui blesse le hero -- CORRIGE (a confirmer en jeu)
- Diagnostic temporaire dans HC.ReceiveDamage : 5 coups de 5 degats avec causer=BP_Weapon_Sword0, instigator=PlayerController
- BP_Weapon_Base : l'overlap n'envoie ReceiveDamage que si OtherActor != Owner et Degats > 0 ; TryDealDamage compare les acteurs (plus les DisplayName)
- Cause exacte du passage du filtre par DisplayName non identifiee ; le diagnostic reste en place jusqu'a confirmation

#### Nettoyage debug
- DebugPrintVar retires : BP_Enemy_Base (EnableWeaponCollision, EquipWeapon, OnSelfUnlocked), BP_Weapon_Base (Enable/DisableWeaponCollision), BP_CombatLockOnComponent (DetectAvailableTargets)
- BP_EssenceOrb n'appelait deja plus de debug

#### Dettes restantes
- PrintString DIAG dans HC.ReceiveDamage : retirer quand plus aucun causer=BP_Weapon_Sword0 dans les logs
- Debug a retirer avant MAP-C1Level : DrawDebugString + DrawDebugSphere (BP_Enemy_Base), prints BTTask_PerformAttack (~870 lignes/min), "Se Reposer : Regen + Save" (UI_FountainMenu), "SetStatValue called for" (AttributeSet)
- Niveau ennemi fixe par la zone -> SYS-ZoneLevel
- Calibrage Essence par niveau -> SESSION-Economie
- Warnings HandGrip_R : instances BP_Enemy_Base posees sans SkeletalMesh
- ObjectTypeQuery3 dans DetectAvailableTargets : probablement Pawn et non PhysicsBody, a verifier

#### Etat final
Les ennemis ont un niveau et des stats en table, le lock-on survit a la mort de sa cible, la fontaine purge avant de sauvegarder : ENEMY-Boss1 est debloque.

### 15/12/2026 -- ART-Hero (modele provisoire) -- VALIDE PIE

#### Generation du hero -- OK (provisoire)
- Concept Nico -> Qwen-Image-Edit 2511 GGUF local (ComfyUI) : planche corps (col roule, tete mannequin) + planche tete separees
- TRELLIS.2 x2 (corps, tete) ; visage reprojete dans Blender ; tete greffee dans le col (t06_01) ; StdGEN essaye puis abandonne
- Nettoyage 30K tris + texture 2048 (t07_01), squelette aux noms UE Mannequin (t07_02), skin auto, export FBX scene en cm (t07_05)
- Scripts : Art/Source/Hero/ ; chaine complete en 1 commande : `bash Art/Source/Hero/chaine_hero.sh` (~1 min)

#### Outil Greffe Heros -- OK
- Art/Source/Hero/Outil_Greffe.bat : Blender avec panneau « Greffe » (hauteur/avance/lateral cm, echelle, inclinaisons, vues), Valider -> greffe_hero.json
- t06_01 relit greffe_hero.json ; reglage Nico : hauteur +5,4 / avance -4,5 / lateral +0,2 cm

#### Integration UE -- VALIDE PIE
- /Game/Art/Characters/Hero/ : SK_Hero, SK_Hero_Skeleton (sockets HandGrip_R/L), T_Hero_BC, MI_Hero (deux faces) ; Rig/ : IK_Manny_ForHero, IK_SK_Hero, RTG_Manny_To_Hero, ABP_Hero_RetargetFromParent
- BP_SoM_HeroCharacter : Mesh = SKM_Manny_Simple invisible (ABP_Manny_Platforming inchange, tick pose toujours) ; nouveau composant HeroVisual (SK_Hero, enfant de Mesh) retargete a l'execution ; EquipWeapon attache l'arme a HeroVisual / HandGrip_R
- PIE : arme en main, 0 erreur de log
- Bug resolu : hero a 76-91 m d'altitude -- cause : FBX exporte depuis une scene en metres -> os root a l'echelle 100 ; fix : scene passee en cm + apply_scale_options=FBX_SCALE_NONE (t07_05)
- Bug resolu : tete decalee / cou penche -- cause : auto-alignement du retarget penchait le cou de 23 deg ; fix : reset de la pose de retarget sur spine/neck/head/clavicules
- Bug resolu : os du cou trop bas -- cause : menton detecte par la couleur de peau, fausse par le cou cache dans le col ; fix : t06_01 ecrit SK_Hero_reperes.json, lu par t07_02
- Bug resolu : arme mal placee -- cause : arme attachee au Mesh Manny (mains a ~18 cm de celles du hero) ; fix : sockets HandGrip sur SK_Hero_Skeleton + attache a HeroVisual

#### Dettes restantes
- Decalage tete/col en posture epee une main (le cou plie, la tete sort du col) : reduire la rotation du cou dans les ops du retarget UE5.9 (les reglages par chaine sont obsoletes) -> ANIM-Pass1 (C2)
- Hit flash sur Mesh plus visible (Mesh invisible) -- deja abandonne
- Hero a refaire par des artistes en cas de vente (art IA non commercial)

#### Etat final
Nouveau hero provisoire en jeu, chaine art rejouable en une commande ; place a ENEMY-Base.

---

---

### Entrees anterieures (17/06/2025 -> 14/12/2026)
Archivees dans Docs/Archives/Journal_Modifications_2025-2026.md

---

## Rappel
Pour la roadmap detaillee : voir Docs/Roadmap_Gameplay.md
Pour les decisions architecturales : voir Docs/Architecture/Decisions.md
Pour les stats et progression : voir Docs/Architecture/Stats_Progression.md
Pour les effets de statut et corruption : voir Docs/Architecture/Combat_StatusEffects.md
Pour l'economie et les drops : voir Docs/Architecture/Economy_Drops.md
Pour le lore et la narrative : voir Docs/Lore_ShadowOfMana.md
Pour la progression armes : voir Docs/Architecture/Weapons_Progression.md
Pour le systeme de save : voir Docs/Architecture/SaveSystem.md
Pour le detail des systemes et les gotchas : voir Docs/Architecture/Systemes_Reference.md

## Historique
- Creation : 17/06/2025
- Derniere mise a jour : 15/12/2026
