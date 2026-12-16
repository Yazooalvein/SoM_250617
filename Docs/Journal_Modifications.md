# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les ~5 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 16/12/2026 -- Fix materiau ennemis -- PIE

#### Materiaux ennemis -- corrige (Claude Code)
- Bug resolu : Boss1 (et Knight) gris sur L_Boss1Test (cause : BP_Enemy_Base.SkeletalMesh avait un override M_Mannequin herite par tous les enfants, masquant MI_Boss1) -> override supprime dans BP_Enemy_Base ; chaque ennemi affiche les materiaux de son modele
- Verifie : plus aucun override sur les BP ennemis ; instance du boss dans L_Boss1Test = MI_Boss1

### 16/12/2026 -- SYS-FixSaveMagie -- PIE

#### Sauvegarde de la magie -- PIE (Claude Code)
- Bug resolu : BP_MagicComponent.SaveData et LoadData etaient inverses (cause : evenements BPI_Saveable cables a l'envers) -> la save n'etait jamais ecrite et le chargement ecrasait la save avec l'etat courant
- Bug resolu : LoadData debloquait toutes les deites de DT_Deities non verrouillees (cause : pas de liste des deites debloquees dans la save) -> ajout de BP_SaveGame_SoM.UnlockedDeities
- Save completee : UnlockedDeities, SpellLevels, TalentPoints, Quickslots ; anciennes saves sans raccourcis -> defauts gardes
- PIE : save dans un emplacement de test, PIE neuve, load -> Lumina (4 sorts), 3 points de talent, raccourci Up modifie restaures ; emplacement de test supprime

#### Etat final
Progression magique sauvegardee correctement ; dette levee avant MAP-C1Level.

### 16/12/2026 -- UI-RadialRefacto (10 points de l audit du radial) -- VALIDE PIE

#### Radial -- PIE (Claude Code)
- Deblocage sauvegarde : BP_WorldStateComponent.UnlockedFeatures + UnlockFeature/IsFeatureUnlocked, BP_SaveGame_SoM.UnlockedFeatures ; HC.bRadialUnlocked supprime (PC.OpenRadial, BP_WeaponPickup, BP_Debug_UnlockDeity rebranches)
- Noms affichables : FWeaponData.DisplayName (Epee courte, Epee a deux mains, Hachette, Dague) ; description "Puissance x / Vitesse x" ; categorie en clair (Armes / Magie / Sorts)
- Nettoyage UI_Radial_Main : slots generes une fois (avant : a chaque arme dans la boucle + encore dans Construct), angle decimal unique (GetAnglePerSlot), SnapToSelected / RefreshSelection, DebugPrintVar retires, noms internes de RadialMode documentes
- Ralenti : existait deja (0.15) -> variable PC.RadialTimeDilation ; UI_TutorialMessage compte en temps reel (un Delay durait ~33 s sous ralenti)
- Decouplage : le PC passe HeroRef au widget (plus de GetPlayerPawn dans le radial)
- Manette : IMC_Radial un cran par appui (InputTriggerPressed sur stick, croix, boutons ; avant : le stick tournait a chaque image) + croix gauche/droite ; pas de selection par angle de stick (la roue tourne sous le stick)
- Souris recentree a l'ouverture ; raccourcis rapides = BP_MagicComponent.Quickslots (source unique, Get/SetQuickslotSpell) ; PC.QuickslotUp/Left/Right et MagicComponent.QuickslotSlots supprimes ; UI_QuickslotIcon lit la magie
- PIE : radial verrouille avant ramassage, debloque apres (UnlockedFeatures = Radial), ouvert en ralenti 0.15 sur l'arme equipee, noms et description corrects, D / stick / croix = 1 cran, validation -> arme equipee + vitesse 1.0 ; icones HUD Up/Left/Right = Lumina_Heal/Attack/Buff

#### Dettes restantes
- BP_MagicComponent : SaveData et LoadData inverses (constate, non corrige) ; Quickslots non sauvegardes
- Sauvegarde/rechargement de UnlockedFeatures non teste en jeu (code symetrique de DefeatedBossIDs)

#### Etat final
Radial nettoye et coherent ; valide en jeu par Nico.
