# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les ~5 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 17/12/2026 -- Planification C2 (session claude.ai) -- DESIGN

#### Structure du cycle -- DESIGN (valide par Nico)
- C2 = deux regions jouables enchainees : C2a Sortie du village (2 zones de mobs + arene Boss1 ; armes + radial) puis C2b Montagne de Gnome (2 zones + arene Boss2 ; magie + ennemis de la montagne)
- Deite de la montagne = Gnome ; ennemis de la montagne = loups sauvages (pas la Tribu Loup, reservee a l'Acte 2), taupes, blobs
- Forge des C2, cote montagne (C2b) : gestion des armes, arbres de talents d'armes, consommables ; arc (COMBAT-BowPOC) en C2b avec la forge
- Montee de niveau confirmee : depense d'Essence a la fontaine sur les 7 stats (SYS-LevelUp, C2a)
- Consommables utilisables en combat dans le radial ET dans les quickslots
- Menu pause + inventaire/objets poses des la Phase 1
- Animations du heros : source non choisie (Nico cherche un outil ou plugin pilotable par Claude) -> ANIM-Pass1 scinde en ANIM-Pass1-Tech (Phase 1) et ANIM-Pass1-Hero (Phase 4), COMBAT-ArmesTuning apres

#### Decisions d'architecture -- DESIGN
- SYS-TalentTree generique : un seul systeme d'arbre (donnees + composant + widget) pour les armes et la magie
- Emplacement generique sort-ou-objet pour radial et quickslots (aujourd'hui MagicComponent.Quickslots = sorts seuls) -> a trancher en som-jalon-design de SYS-Consumables
- Menu pause = inventaire, equipement, stats, options ; les depenses (niveau, talents, forge) restent aux fontaines / forgeron (decision du 05/06/2026 precisee, pas annulee)
- XP des armes comptee des C2a (SYS-WeaponXP), exploitee par la forge en C2b

#### Reports
- MAGIC-Luna -> C3 ; UI-FountainMenu-Polish -> C4 ; COMBAT-WeaponSwitching fusionne dans COMBAT-BowPOC ; ANIM-DeathMontage fusionne dans ANIM-Pass1-Tech ; ART-Enemies absorbe (mobs faits, Boss2 dans ENEMY-Boss2)

#### Etat final
Plan C2 en 6 phases dans Roadmap_Gameplay.md (C2a / C2b) ; prochain : SESSION-ZonesA1 (design) et Phase 1 cote Claude Code en parallele.

### 17/12/2026 -- ENEMY-Types (attaques specifiques des mobs + vrai vol de Dardelle) -- VALIDE PIE (Nico)

#### Systeme de patterns generalise (Option B validee par Nico)
- Renommes : BP_BossPatternComponent -> /Patterns/BP_EnemyPatternComponent, S_BossPattern -> S_EnemyPattern, BTTask_RunBossPattern -> /AI/BTTask_RunEnemyPattern, AN_BossEvent -> /Animations/AN_EnemyEvent, BPI_BossEvents -> /Patterns/BPI_EnemyEvents (redirecteurs corriges)
- BTTask_RunEnemyPattern : plus aucun cast vers BP_Enemy_Boss_Base ; pose le focus IA sur la cible ; rotation pendant l'attaque = PatternComp.SetAttackTurning (nouveau : AttackTurnRate -1 = inchange, 25 sur le composant du boss)
- BP_Enemy_Boss_Base : SetAttackTurning et AttackTurnRate retires (dans le composant)
- BT_Enemy_Patterns (copie de BT_Boss1) : aggro + BTService_CheckAggroDistance, RunEnemyPattern (face 60 deg) -> Wait 0.5, sinon MoveTo par pas de 0.8 s, retour au point d'apparition

#### Sporgnon -- nuage de spores
- Nouveau clip A_Sporgnon_Attack_Spores (48 i) + AM_Sporgnon_Spores (AN_EnemyEvent "Spores" f20)
- Patterns : Coup de tete 0-170 (cd 1.2), Spores 230-600 (cd 6) ; BP_SporeCloud : rayon 300, 4 s, tick 0.5 s, degats Attaque x 0.4 par tick, ApplyToTarget = point unique (futur Poison)

#### Dardelle -- dard tire + vrai vol
- Nouvel os stinger (re-rig) + clip A_Dardelle_Attack_Shoot (40 i) + AM_Dardelle_Shoot (AN_EnemyEvent "Shoot" f20) ; clips refaits sans vol stationnaire (HOVER 0)
- Patterns : Piqure 0-200 (cd 1.4), Dard 250-1000 (cd 5) ; BP_EnemyProjectile_Homing (copie generique de l'eclat du Boss1, tete chercheuse 0.6 s, degats Attaque x 0.8) ; os stinger masque au tir, repousse en 1.5 s
- BP_FlyingComponent : mode Flying + contrainte de plan horizontal, altitude = sol (rayon) + 80 + demi-capsule ; capsule 40/45 ; Dardelle fait face a sa cible (rotation par controleur) ; mort = Land -> chute au sol

#### PIE (Claude, sans joueur)
- Sporgnon : nuage pose a distance (degats 2/tick au niveau 1), puis coups de tete au contact
- Dardelle : vole a 125 cm (mode Flying), tire le dard a 650 cm (projectile, os masque puis visible), se rapproche et pique ; a la mort passe en chute et touche le sol
- Boss1 (L_Boss1Test) : Bond / Fauche joues, rotation 25 pendant les patterns et 120 hors attaque -> pas de regression
- Tous les BP ennemis compilent ; aucune erreur Blueprint au runtime

#### Bugs resolus
- RenameGraph HandleBossEvent -> HandleEnemyEvent sur l'interface : l'evenement de Boss1 devenait orphelin (Missing Event) -> renommage annule (dette)
- Reimport d'un SK existant (Interchange) : les nouveaux clips ne sont pas importes -> FBX complet importe dans un dossier temporaire puis consolidate_assets + rename (references des montages et de l'ABP conservees) ; piege note dans ART_Pipeline.md
- Dardelle invisible et Sporgnon qui disparait pendant les Spores (signale par Nico) : premier essai par import "animations seules" (FBXIT_ANIMATION) -> os root a l'echelle 1 au lieu de 100, mesh 100 fois trop petit ; clips reimportes avec le mesh, echelle 100 verifiee sur les 12 clips

#### Dettes restantes
- Renommer HandleBossEvent -> HandleEnemyEvent (recreer les evenements des 3 implementeurs) -> nettoyage opportuniste
- BP_Boss1_Shard a migrer vers BP_EnemyProjectile_Homing -> nettoyage opportuniste
- Focus IA garde sur le heros apres perte d'aggro (ClearFocus dans BTService_CheckAggroDistance) -> nettoyage opportuniste
- Placeholders : nuage = sphere translucide, dard = cone ; pas de VFX ni de son -> C2

#### Etat final
Sporgnon et Dardelle ont chacun deux attaques (contact + distance), Dardelle vole vraiment ; valide en jeu par Nico dans L_MobsTest.

### 17/12/2026 -- ART-Mobs Sporgnon + Dardelle (gen3d A a Z) -- VALIDE PIE (Nico)

#### Contexte
- Demande Nico : deux nouveaux mobs dans l'esprit des references Secret of Mana (champignon, abeille), pipeline Lapyn complet sans validation intermediaire
- Designs ORIGINAUX (pas de copie des sprites ni des noms SoM d'origine) : **Sporgnon** (champignon trapu, chapeau bleu-vert a pois creme, air grognon, 2 pieds-racines) et **Dardelle** (guepe dodue volante, yeux ambre, abdomen raye ocre/brun, dard ivoire, 4 ailes) -- noms renommables

#### Art (detail : ART_Pipeline_Session.md)
- Concepts Qwen-Image-Edit 2511 sur toile blanche (3 graines chacun, s42 retenue) -> TRELLIS.2 (155 s / 72 s) -> nettoyage high/low (8 000 / 9 000 tris), UV, bake OptiX 2048 (BC, N, ORM), QA game PASS
- Rigs par script, poids par zones (deterministes) : Sporgnon 6 os (body_squash, cap, foot_l/r), Dardelle 7 os (thorax, head, abdomen, wing_l/r) ; rig_check unreal PASS
- 5 clips chacun (anim_build.py) : Sporgnon Idle / Walk / Attack_Headbutt (impact f19) / Hit / Death ; Dardelle Idle / Fly / Attack_Sting (impact f22) / Hit / Death ; vol stationnaire de Dardelle dans les clips (canal haut 0,55 m), chute au sol a la mort

#### UE5.9 (par script MCP, sans validation intermediaire)
- /Game/Art/Mobs/Sporgnon/ et /Dardelle/ : SK, squelette, A_* (5), T_*_BC/N/ORM, MI_* (M_Master_PBR), ABP_* (copie d'ABP_Lapyn, squelette remplace, Idle/Walk ou Idle/Fly), AM_* (Headbutt/Sting avec AN_EnemyContactHit piste Enemy, Hit, Death sans auto blend out)
- DT_Prog_Sporgnon (PV 70/90/115, Attaque 5/6/8, Defense 1/2/3) ; DT_Prog_Dardelle (PV 40/52/68, Attaque 6/7/9, Defense 0/0/1)
- BP_Enemy_Sporgnon / BP_Enemy_Dardelle : copies de BP_Enemy_Lapyn (aucun BP existant modifie) ; reglages dans Docs/Blueprints/BP_Enemy_Sporgnon.md et BP_Enemy_Dardelle.md
- Carte de test /Game/Maps/Test/L_MobsTest (copie de L_C1_Zone01) + Spawn_Sporgnon_Test et Spawn_Dardelle_Test dans la salle de depart ; L_C1_Zone01 non modifiee

#### PIE (Claude, sans joueur)
- Les deux mobs apparaissent, poursuivent le heros et jouent leur montage d'attaque ; heros immobile tue puis reapparition (OnWorldReset) ; aucune erreur Blueprint dans le log

#### Bug resolu
- Textures absentes en jeu : la suppression du materiau cree par l'import avait remis le slot sur WorldGridMaterial ; MI_Sporgnon / MI_Dardelle reassignees par SkeletalMeshToolset.SetMaterial (piege note dans ART_Pipeline.md)

#### A faire (Nico)
- Valider en jeu dans L_MobsTest : orientation, taille, lisibilite, portee des coups (AttackRadius / ContactHitRange), vitesse, equilibrage
- Decider ou placer les mobs (MAP-Zone1, C2) ; pas de son ni de VFX

### 17/12/2026 -- HUD-LockOutline (halo de la cible verrouillee) -- VALIDE PIE

#### Halo de lock -- VALIDE PIE (Nico)
- Le point de lock (quasi invisible sur le Boss1) est remplace par un halo flou rouge sombre autour de la silhouette de la cible ; independant de la taille du mob/boss, aucun reglage par ennemi
- BPI_Lockable.GetLockMeshes -> Meshes + StencilValue ; convention stencil 1 = ennemi (rouge sombre), 2 = autre lockable (autre couleur, provisoire bleu)
- BP_Enemy_Base.GetLockMeshes : SkeletalMesh + StaticMesh visibles de l'ennemi et de son arme, stencil 1 (herite par Lapyn, Knight, Boss1)
- PC : SetLockHighlight (CustomDepth + stencil), RefreshLockHighlight / ClearLockHighlight branches sur OnLockOnActivated / OnLockOnDeactivated (InitializeSystems), HighlightedTarget retient la cible allumee
- Materiau M_PP_LockHalo + MI_PP_LockHalo (/Game/VFX/PostProcess), post-process apres tonemapping sur FollowCamera ; r.CustomDepth=3 dans DefaultEngine.ini
- Masquage par profondeur : le halo n'est pas dessine la ou la scene est plus proche que la cible (DepthBias 50) -> heros, armes, sorts, PNJ, objets et murs masquent le halo
- Point de lock masque (PC.bShowLockDot = false), widget conserve
- PIE (L_C1_Zone01) : lock, changement de cible gauche/droite, mort de la cible (re-selection) et delock -> seule la cible courante a le halo

#### Bugs resolus
- Halo visible par-dessus le heros : cause = le materiau ne connaissait que la silhouette de la cible (stencil) ; essai heros en stencil 3 puis abandon (chaque arme/sort/PNJ aurait du etre tague) ; fix = test de profondeur SceneDepth vs CustomDepth dans le materiau

#### Documentation
- Dette "cast BP_Enemy_Base dans UpdateLockOnUIIndicator / GetLockMesh" fermee dans 4 docs : le cast n'existait plus depuis le 15/12 (GetLockDotLocation)

#### Dettes restantes
- Widget du point de lock a supprimer : ReceiveTick (UpdateLockOnRotation) et IA_SwitchTarget testent IsValid(LockOnIndicatorWidgetRef) -> basculer sur bisLockOnActive d'abord -> nettoyage opportuniste
- Couleur OtherColor (lockables non ennemis) provisoire -> au premier lockable non ennemi

#### Etat final
Cible verrouillee lisible sur tous les ennemis (halo par silhouette, masque par ce qui est devant) ; prochain : planification C2.

### 17/12/2026 -- QA-DettesC1 (purge des dettes C1) -- VALIDE PIE

#### Combat heros -- VALIDE PIE (Nico)
- Saut confirme en jeu (simple, maintenu, double, mural) : dette du 15/12 close
- CanAttack supprime (toujours true, jamais mis a false) : variable retiree de BP_ComboManagerComponent (EquipWeapon, ResetCombo, HandleAttack) ; HC.IA_Attack_Light/Heavy bloquees si Is Rolling ou Is Dashing
- Bug resolu : une attaque pendant la roulade coupait le montage de roulade avant OnCompleted -> Is Rolling / bIsInvincible pouvaient rester a true ; fix = attaques bloquees pendant roulade/dash
- Bug resolu : roulade en lock-on vers la camera ; cause = condition inversee dans IA_Dodge (orientation vers l'input seulement si VSize < 0.1) ; fix = >= 0.1

#### Lock-on -- VALIDE PIE (Nico)
- Bug resolu : point de lock fige a l'ecran pendant la roulade puis revenant sur la cible ; cause = PC.ReceiveTick sautait UpdateLockOnUIIndicator pendant roulade/dash (meme condition que la rotation camera) ; fix = point mis a jour a chaque image, seule la rotation camera reste coupee pendant l'esquive
- Point de lock du Boss1 "invisible" : affiche et bien place (verifie en PIE), mais 3 x 4 px bleu clair sur la tete verte -> remplace par une surbrillance du contour (HUD-LockOutline, prochain jalon)

#### Boss1 -- VALIDE PIE (Nico)
- Fauche : cooldown 2.5 -> 3.2 s (essai a 4 s trop lent)
- Bug resolu : Eclats jamais lances ; cause = boucle de BP_BossPatternComponent.SelectPattern bornee a Length - 2 (DSL (range (- Length 1)) alors que range est exclusif) -> le dernier pattern n'etait jamais candidat ; fix = (range Length) ; PIE phase 2 : 300 -> Fauche, 500/800 -> Bond ou Eclats, 1300 -> Eclats
- Eclats a hauteur du heros : SpawnShard part devant le boss (+150) a la hauteur du centre du heros (avant : centre du boss + 50, au-dessus de la tete)
- Eclats tete chercheuse : BP_Boss1_Shard.HomingDuration 0.5 s / HomingAcceleration 3000, puis trajectoire droite (esquivable) ; PIE : eclat lance a +20 deg ramene de ~500 a ~125 du heros, z = 92

#### Decisions
- Nouvelles animations du heros : reportees, a rediscuter (Mixamo recommande)
- Affinage des armes (hache, timings) -> jalon dedie COMBAT-ArmesTuning ; equilibrage Lapyn -> SYS-ZoneLevel

#### Dettes restantes
- IA_Dodge : LastAxisX/Y non remis a zero au relachement du stick -> nettoyage opportuniste
- Montage de roulade sans OnInterrupted -> nettoyage opportuniste
- Eclats et Fauche a affiner a l'oeil

#### Etat final
Dettes C1 purgees ou reaffectees a des jalons ; prochain : HUD-LockOutline.

### 16/12/2026 -- MAP-C1Level + Lapyn jouable -- VALIDE PIE (C1 COMPLET)

#### Lapyn ennemi jouable -- VALIDE PIE (Nico)
- BP_Enemy_Base generalise : AttackMontage / HitMontage / DeathMontage (remonte de Boss_Base), DoContactHit (cone 120 deg, ContactHitRange 150, degats = Attaque x ContactDamageMul) declenche par AN_EnemyContactHit ; sans montage = comportement historique (Knight a l'epee)
- Mort avec DeathMontage : IA detachee, capsule ignore Pawn, montage joue en entier + 0.3 s, puis orbe d'Essence et destruction ; Boss_Base.KillMeNow ne joue plus le montage (le parent le fait)
- Debug du Tick retire (DrawDebugSphere + DrawDebugString)
- Lapyn : ABP_Lapyn (Idle/Hop par vitesse + DefaultSlot), AM_Lapyn_Bite (AN_EnemyContactHit f18), AM_Lapyn_Hit, AM_Lapyn_Death (sans blend out), DT_Prog_Lapyn (niv 1-3 : 50/65/85 PV), BP_Enemy_Lapyn (capsule 45x52, vitesse 300, AttackRadius 150, BT_Enemy_Base)

#### Carte L_C1_Zone01 -- VALIDE PIE (Nico)
- Blocs simples (sols + murs 5 m, WorldGridMaterial) : salle de depart 20x16 m (PlayerStart + Fountain_C1_Depart) -> couloir 18 m -> salle des Lapyn 24x24 m (3 BP_EnemySpawnPoint, hache au fond) -> couloir 18 m -> arene 40x40 m (BP_BossArenaTrigger, Boss1, Pretresse, Fountain_C1_Boss1 cachee)
- Construite par copie de L_Boss1Test (liens trigger -> boss conserves) ; NavMesh sur toute la carte ; BP_SoM_GameInstance.GameplayMap = L_C1_Zone01

#### Reapparition des ennemis et fontaines -- VALIDE PIE (Nico)
- GameMode.OnWorldReset (repos a la fontaine, ApplyLoadedSave = mort + Reprendre) ; BP_EnemySpawnPoint (EnemyClass, EnemyLevel) detruit et recree son ennemi
- Premiere activation d'une fontaine = GameMode.ActivateFountain (point de reprise + save, sans soin ni reapparition) ; repos (menu) = OnFountainRest (soin, purge, reapparition, save) -- logique des feux Dark Souls
- Fontaine contextuelle : BP_Fountain_Actor.RequiredBossID (cachee tant que le boss n'est pas vaincu) ; WorldState.OnBossDefeated ; Fountain_C1_Boss1 = save post-boss
- FountainID modifiable par instance ; CollectFountainTransform cherche la fontaine par FountainID ; UI_FountainMenu recoit FountainID a la creation (Expose on Spawn)
- BP_Enemy_Base : EnemyLevel Expose on Spawn, AutoPossessAI = Placed in World or Spawned

#### Bugs resolus
- Premiere activation soignait et faisait reapparaitre les ennemis : cause = activation via OnFountainRest ; fix = ActivateFountain (save seule)
- Repos a la fontaine de l'arene -> reprise a la fontaine de depart : cause = UI_FountainMenu passait FountainID None et CollectFountainTransform prenait l'index 0 ; fix = FountainID passe au menu + recherche par ID
- FountainID non modifiable par instance (toutes les fontaines = Fountain_A1_Default) : fix = Instance Editable
- Piege : Expose on Spawn expose aussi AttackRadius (valeur de la base 200 ecrasait les 150 de Lapyn) -> AttackRadius n'est plus expose

#### Dettes restantes
- Geometrie placeholder (rectangles) ; vraie zone -> MAP-Zone1 (C2)
- Lapyn : pas de son, pas de VFX ; equilibrage a l'oeil -> C2

#### Etat final
C1 jouable de bout en bout sur L_C1_Zone01 : depart, Lapyn, fontaine, hache, boss, fontaine post-boss, mort et reprise ; prochain : planification C2.

### 16/12/2026 -- SYS-LoadGame (page d'accueil, chargement au lancement) -- VALIDE PIE

#### Page d'accueil -- VALIDE PIE (Nico)
- L_MainMenu = carte de demarrage du jeu (GameDefaultMap ; l'editeur demarre toujours sur NewMap) ; GameMode BP_SoM_GameMode_Menu (enfant de BP_SoM_GameMode, pas de heros, PC moteur)
- UI_MainMenu : Nouvelle partie / Reprendre / Effacer la sauvegarde ; Reprendre et Effacer grises sans save ; focus clavier/manette
- UI_ConfirmDialog reutilisable (Oui/Non, focus sur Non, dispatcher OnAnswered) : Nouvelle partie avec save existante et Effacer demandent confirmation
- BP_SoM_GameInstance (GameInstanceClass du projet) + E_SoM_LaunchIntent : l'intention du menu traverse OpenLevel ; GameplayMap = L_Boss1Test en attendant MAP-C1Level

#### Chargement -- VALIDE PIE (Nico)
- BP_SoM_GameMode : HasSave / LoadGame / DeleteSave = points d'entree uniques ; ApplyLoadedSave = seul chemin de chargement (lancement + mort) ; dispatcher OnGameLoaded
- Reprendre : le GameMode charge une image apres le BeginPlay de tous les acteurs (fondu noir), applique la save, heros a la fontaine
- PC.OnHeroDied appelle GameMode.ApplyLoadedSave (plus de boucle LoadData en double)
- BP_Enemy_Boss_Base et BP_WeaponPickup se reverifient sur OnGameLoaded (boss vaincu / arme deja ramassee disparaissent)
- L_Boss1Test : fontaine Fountain_Test_Depart posee a cote du PlayerStart (la carte n'en avait pas)
- PIE Nico : ramassage de la hache et mort du boss sauvegardes et restitues par Reprendre ; arme equipee restituee

#### Bugs resolus
- Rechargement apres mort cumulatif : cause = Inventory.LoadData faisait Array_Add (doublons) et Magic.LoadData gardait les deites debloquees depuis la save ; fix = SET de DiscoveredWeapons, Map_Clear(UnlockedSpells) avant UnlockDeity ; PIE : deux chargements de suite -> Sword, 2HSword, Axe, Dagger sans doublon
- Reprise toujours avec l'epee : cause = ComboManager.LoadData n'appelait que ComboManager.EquipWeapon (combo seul, pas de spawn ni de posture) ; fix = GetOwner -> HC.EquipWeapon(CurrentWeaponID de la save) si != None
- Piege outil : BlueprintDslToolset.Write supprime les boites de commentaire des entrees non reecrites du meme graphe -> commentaires remis sur PC, Boss_Base, Magic ; utiliser Edit (scope graphe) pour les modifications ciblees

#### Dettes restantes
- Heros place exactement a la transform de la fontaine au chargement (pas de decalage) -> a surveiller en MAP-C1Level
- Saves anterieures au 16/12 sans UnlockedDeities -> heros sans deite au chargement (effacer la save)
- CollectSaveData recree la save a chaque fontaine : ActivatedFountains ne garde que la derniere -> C2

#### Etat final
Le jeu demarre sur une page d'accueil, Reprendre restitue la partie sauvee et la mort recharge l'etat sauve ; prochain : MAP-C1Level.
