# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les ~5 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 16/12/2026 -- COMBAT-Hache1H -- VALIDE PIE

#### Hache a une main -- PIE (Claude Code)
- Art : SM_Hache1H + T_Hache1H_BC/N/ORM + MI_Hache1H importes dans /Game/Art/Weapons/Hache1H (commit 'content: art Hache1H')
- BP_Weapon_Base : composant WeaponStaticMesh (vide, sans collision) pour les armes en StaticMesh (option A du design, Hache1H_Design.md)
- BP_Weapon_Axe (copie de Sword, RowName Axe_01) : SM_Hache1H, boite de frappe sur le fer (Z -75) ; PIE : hache en main dans l'axe de l'epee, boite a ~46 cm de la main
- DT_Weapons.Axe_01 rempli : Type Sword (posture epee en C1), Level 1, coeff 1.3, vitesse 1.0, Damage 7, crit 60 / 0.15, combo DT_Combo_Axe, Idle_Sword_1H
- DT_Combo_Axe : copie de DT_Combo_Sword (WeaponID Axe_01, memes montages et enchainements) -- base du combo propre a la hache en C2
- HC : bRadialUnlocked renomme (espace final retire, PC et BP_Debug_UnlockDeity suivent) ; DiscoveredWeapons par defaut = Sword_01, 2HSword_01
- BP_WeaponPickup generique (BPI_Interactable) + UI_TutorialMessage (bandeau 5 s) ; pose dans L_Boss1Test devant le depart
- PIE : IA_Interact simule -> pickup detruit, Axe_01 ajoute, radial debloque et ouvert en categorie Armes (epee, epee 2M, hache), message affiche
- Bug resolu (retour Nico) : hache sans attaque ni posture -- cause : InitComboTree ne garde que les etapes dont WeaponID = arme courante (DT_Combo_Sword = Sword_01) et ABP_Manny_Platforming.WeaponType ne gere pas Axe ; fix : DT_Combo_Axe + Type Sword ; PIE : attaque legere -> AM_Light_Sword_1, etape Light1
- Bug resolu (retour Nico, existait avant) : radial toujours en surbrillance sur la 1re arme -- cause : UI_Radial_Main.Construct refaisait SetSelected(index == 0) apres PopulateWeaponSlots ; fix : SetSelected(index == SelectedIndex) ; PIE : hache equipee -> seul le slot Axe_01 en surbrillance
- Piege : DataTable export/fill JSON perd les TMap a cle enum (NextSteps vides) -> utiliser DataTableToolset.SetRows (valeur = nom d'etape direct)
- Bug resolu : boite de frappe de la hache du mauvais cote -- cause : WeaponMesh herite (pitch 180, Z -30) sert de reference ; fix : mesure en PIE puis boite a Z -75

#### Dettes restantes
- Hache : boite de frappe et position sur le socket HandGrip_R a affiner a l'oeil
- Saves existantes : LoadData ajoute les armes deja sauvegardees (une vieille save peut contenir Axe_01) -> effacer la save de test si le pickup n'apparait pas

#### Etat final
Hache ramassable et utilisable (posture + combo epee), radial debloque au ramassage avec tutoriel, surbrillance du radial corrigee ; valide en jeu par Nico.
