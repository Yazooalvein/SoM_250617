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

### 16/12/2026 -- ENEMY-Boss1 -- VALIDE PIE

#### Boss Mante de quartz -- VALIDE PIE (carte L_Boss1Test, Nico)
- Import art : SK_Boss1 + 7 clips dans /Game/Art/Mobs/Boss1 ; ABP_Boss1 (Idle/Walk par vitesse + slot) ; 5 montages AM_Boss1_* avec AN_BossEvent (piste "Boss")
- BP_Enemy_Base parametre : KnockbackStrength, bUseOverheadHealthBar, BehaviorTree (lance par BP_AIController_Enemy_Base), EquipWeapon garde par IsValidClass
- BP_Enemy_Boss_Base : rencontre (StartEncounter/EndEncounter), phase 2 a 50 % PV, mort jouee jusqu'au bout, reset complet a la mort du heros, barre UI_BossBar
- BP_BossPatternComponent + S_BossPattern + BTTask_RunBossPattern + BT_Boss1 : choix de pattern par portee / phase / cooldown / poids
- BP_Enemy_Boss1 : Fauche (cone), Bond sismique (LaunchCharacter + impact), Eclats en phase 2 (3 BP_Boss1_Shard) ; degats par AnimNotify via BPI_BossEvents
- SetStatBounds (BP_AttributeSet_Base) : plancher de PV du heros a 1 pendant le combat tutoriel
- BP_NPC_Pretresse : soin a <= 10 % PV, 50 % de HealthMax via BP_Spell_Heal, applique a 20 % d'un montage placeholder, halo NS_Heal_Halo, cooldown 8 s
- BP_WorldStateComponent (HC, BPI_Saveable) + BP_SaveGame_SoM.DefeatedBossIDs : boss vaincu non respawn apres save
- BP_BossArenaTrigger ; carte de test /Game/Maps/Test/L_Boss1Test (NewMap non touchee)
- HC : epee une main (Sword_01) equipee au BeginPlay si aucune arme
- Bug resolu : tous les ennemis avaient le maillage / la table du boss -- cause : reglages de BP_Enemy_Boss1 ecrits sur les templates de BP_Enemy_Base (get_object au lieu de get_object_for_blueprint) ; fix : valeurs d'origine remises sur la base, surcharges propres a Boss1
- Bug resolu : Patterns vide au runtime -- cause : template de composant herite modifie sans effet ; fix : Patterns en variable d'acteur passee a Init
- Bug resolu : montage de mort coupe -- cause : abort tardif de la tache BT -> StopPattern -> Montage_Stop de tous les montages ; fix : garde bIsRunning dans StopPattern
- Bug resolu : Accessed None SpawnedWeapon a la mort du boss (sans arme) ; fix : IsValid avant DestroyActor dans BP_Enemy_Base
- Bug resolu : boss immobile -- navmesh de la carte de test incomplete ; fix : RebuildNavigation

#### Dettes restantes
- Rotation instantanee du boss vers le heros avant chaque pattern -> rotation progressive (ENEMY-Boss1 polish / C2)
- Placeholders : eclats (cone), animation + VFX de soin, modele de la Pretresse
- Equilibrage Fauche (heros immobile : 100 PV en ~15 s)
- Boss vaincu puis rechargement sans save : reapparait (pas de save auto post-boss en C1)

#### Etat final
Le combat Boss1 est jouable de bout en bout dans L_Boss1Test ; prochain jalon COMBAT-Hache1H (ramassage -> deblocage radial).

### 16/12/2026 -- ENEMY-Boss1 (design valide + art) + COMBAT-Hache1H (art) -- DESIGN / ART

#### ENEMY-Boss1 : fiche de design -- DESIGN valide par Nico
- Docs/Architecture/Boss1_Design.md : Mante de quartz (concept A), BP_Enemy_Boss_Base + BP_Enemy_Boss1 + BP_BossPatternComponent + BT_Boss1 minimal, Fauche / Bond sismique / Eclats (phase 2 a 50 % PV), UI_BossBar, BP_WorldStateComponent sur HC (BPI_Saveable, DefeatedBossIDs)
- Reponses Nico : Essence en BP_EssenceOrb + loot au sol ; reset complet a la mort du heros (boss suivants) ; decisions a ecrire dans Decisions.md a la validation du jalon
- Combat tutoriel : heros et Pretresse tombent dans une fosse (sans la Suivante), couloir, hache a une main pres d'un squelette, arene. Pas de mort possible (plancher de PV a 1 pendant la rencontre, a verifier dans le graphe) ; la Pretresse lance le sort de soin du heros (50 %) a 10 % PV, applique a 20 % d'une animation placeholder, halo ou pluie d'etoiles
- Roadmap : nouveau jalon COMBAT-Hache1H juste apres ENEMY-Boss1 ; MAP-C1Level inclut fosse + couloir ; boss = orbe (et non sol)
- Lore : scene fosse + gardienne ajoutee au parcours Acte 1

#### Art Boss1 -- ART (hors UE, a importer)
- Concept Qwen sur toile blanche (NoobAI ecarte pour les creatures), TRELLIS.2, low 24 998 tris, textures 2048, QA game PASS
- Rig scripte 14 os + 7 clips (Idle, Walk, Sweep, Leap, Cast, Hit, Death) via anims_boss1.json, evenements pour les AnimNotify
- Export C:\AI\Blender\Boss1\export\SK_Boss1.fbx (reimport verifie) ; anim_preview.py : cle apercu_echelle
- Bug resolu : tangage arriere -> carapace dans le sol, corps souleve par la correction de sol ; fix = pencher le torse et relever la cape

#### Art Hache1H -- ART (hors UE, a importer)
- Concept Qwen (hachette a une lame), TRELLIS.2, 70 cm, low 3 000 tris, textures 1024, QA game PASS
- Pivot a la poignee (z 0,16 m) pour le socket HandGrip_R ; export C:\AI\Blender\Hache1H\export\SM_Hache1H.fbx (reimport verifie)

#### Dettes restantes
- Import UE de SK_Boss1 et SM_Hache1H (editeur ferme) -> ENEMY-Boss1 / COMBAT-Hache1H
- Fiches Enemy_AI_Behavior.md et BP_AIController_Enemy_Base.md perimees (BT reel) -> a regenerer en debut d'ENEMY-Boss1
- Couverture UV de la hache 21 % -> resserrer si floue en jeu

#### Etat final
Boss1 et la hache existent en FBX, la fiche du boss est validee : prochain jalon ENEMY-Boss1 dans l'editeur, puis COMBAT-Hache1H.

### 16/12/2026 -- SESSION-Mappemonde -- DESIGN

#### Nouvelle mappemonde -- DESIGN (validee par Nico, placeholder)
- Disposition tiree d'une ebauche de Nico, mise au propre en plan vectoriel par Claude Code (3 iterations), puis rendu peint par ChatGPT a partir du plan
- Continent central (Arbre au bord nord, Dryade, Sylphide, Lumina, Luna) ; iles d'Ombre et d'Ondine (bateau seulement) ; grande ile sud (desert occupe par l'Empire, Empire, volcan Athanor, monts de Gnome, village du heros a la pointe)
- Village du heros enclave : sorties par l'Empire ou par volcan + desert
- 5 ports, 3 routes : Lune <-> village du sable, sud-est <-> imperial, sud-est <-> Ondine ; Ombre sans port
- Falaises du vent accessibles seulement par les marais de Sylphide ; village de la Lune autour de la pierre demi-lune
- Fichiers versionnes dans Docs/Lore/ : carte avec noms, carte sans texte (legende externe), plan vectoriel, ebauche
- Textes de la carte ChatGPT effaces (montage : zones de texte reprises d'un rendu Qwen-Image-Edit, reste de l'image intact), noms reecrits et corriges (Sylphide, village du heros)

#### Pipeline art -- essais
- Qwen-Image-Edit 2511 en repeinture complete : beau rendu mais geographie inventee ; en debruitage partiel (0.55-0.85) : rendu plat et artefacts -> ecarte pour les cartes
- NoobAI-XL en img2img : rendu terne et aplati -> ecarte (workflow d'essai garde : Art/Pipeline/ComfyUI/SoM_NoobAI_img2img_api.json)
- Qwen-Image-Edit reste bon pour effacer du texte

#### Points restant ouverts
- Trajet Acte 1, lieu de l'eveil d'Ombre, itineraire Pretresse : a reprendre avec la nouvelle carte -> SESSION-ZonesA1
- Zone Dryade a retravailler

#### Etat final
Mappemonde de reference versionnee dans Docs/Lore/ et section Mapmonde du Lore reecrite.

---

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
