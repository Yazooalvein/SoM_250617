# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les ~5 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 16/12/2026 -- Motion Warping + rotations boss/heros -- VALIDE PIE

#### Rotations -- PIE
- Plugin MotionWarping active (.uproject) ; composant MotionWarping sur HC
- Heros : RotateTowardLockTarget -> cible Motion Warping AttackTarget + piste Warp (rotation seule, 30 % du montage) sur les 7 montages d'attaque ; camera non suivie pendant l'attaque, retablie par ResetCombo ; PIE : 90 -> 0 deg en ~0.4 s
- Boss : focus IA sur le heros (StartEncounter/EndEncounter) ; rotation 120 deg/s hors attaque, 25 deg/s pendant un pattern (SetAttackTurning, appele par BTTask_RunBossPattern) ; pattern lance seulement si le heros est a moins de 25 deg de sa face ; essais 150 (trop rapide) puis 90/15 (trop lent) sur retours de Nico ; PIE : demi-tour en ~1.2 s puis Fauche lancee a ~23 deg
- Essai abandonne : Motion Warping sur le boss -- cause : les anims ennemies tournent sur un composant SkeletalMesh secondaire (pas le Mesh du Character) donc aucun root motion ; changements annules (root motion des clips, pistes Warp, composant)
- Bug resolu : reglages de rotation du boss ignores -- cause : BP_AIController_Enemy_Base.OnPossess force orient-to-movement 540 deg/s ; fix : reglages poses dans StartEncounter

#### Dettes restantes
- Roulade en lock-on : part vers la camera au lieu de la direction d'input de deplacement -> ANIM-Pass1 (C2)

#### Etat final
Boss et heros pivotent progressivement, valide en jeu par Nico ; prochain : COMBAT-Hache1H.
