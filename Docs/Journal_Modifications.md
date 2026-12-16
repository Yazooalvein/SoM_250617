# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les ~5 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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
