# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 22/12/2026 -- SYS-WeaponData : visuel et boite de frappe des armes dans DT_Weapons -- VALIDE (Nico)
- FWeaponData : colonnes ajoutees VisualMesh (StaticMesh), GripOffset, HitBoxCenter, HitBoxExtent.
- DT_Weapons : Sword_01 = SM_Arme_EpeeBronze1M, 2HSword_01 = SM_Arme_Epee2M, Axe_01 = SM_Hache1H (GripOffset 16) ; Dagger_01 vide.
- BP_Weapon_Base : Construction Script applique la ligne et remet a zero WeaponMesh (position / rotation heritees des BP enfants).
- BP_SoM_HeroCharacter.EquipWeapon : socket lu dans DT_Weapons.Socket.
- L_C2a_VillageExit_Habille : deux ramassages de test (2H, hache) devant PlayerStart_F1, dossier Outliner Test_Armes.
- Bug resolu : epee courte et hache decalees de 30 cm -> cause : position relative de WeaponMesh posee par le BP enfant -> fix : remise a zero dans la base.
- Allonge de l'epee courte : environ 168 cm -> 90 cm (boite calee sur le nouveau visuel).
- Positions des armes en main : a affiner avec le modele final du heros.

### 22/12/2026 -- Heros : doigts riggues et prise d'arme -- VALIDE (Nico, editeur)
- SK_Hero passe a 56 os (15 os de doigts par main, noms Manny) : t07_06_doigts.py (ajoute a chaine_hero.sh), chaines de doigts dans IK_SK_Hero et RTG_Manny_To_Hero.
- HandGrip_R regle a la main par Nico avec SM_Arme_EpeeBronze1M.
- Constat (armes) : visuel fixe dans chaque BP_Weapon_*, DT_Weapons.Mesh / Socket non utilises ; boite de l'epee calee sur le Knight Sword (62-168 cm) ; 2H et hache a revoir avec le nouveau HandGrip_R.
- Dettes restantes : annulaire / auriculaire soudes par endroits sur le maillage -> ANIM-Pass1-Hero.

### 22/12/2026 -- Heros : squelette et retargeter corriges -- VALIDE (Nico, apercu des animations) ; a tester en PIE
- Retour de Nico : decalage de la tete / des epaules sur les poses, corps deforme.
- Bug corrige : epaules a 27 cm (Manny 36) et colonne le long de l'avant du corps -> cause : mesures de t07_02_squelette.py -> fix : reperes `epaule_x` 0.18 et `axe_centre` (ajoutes par chaine_hero.sh), skin refait, SK_Hero reimporte.
- Bug corrige : bras vrilles de 11 a 17 deg -> RTG_Manny_To_Hero realigne (torsion 0 ; buste, cou et tete sans decalage).
- Modele Rodin v1 essaye puis retire (chaine_rodin.sh non commitee). Essai des doigts sur une copie dans Content/_Tests/Doigts (non commite).
- Dettes restantes : ecart de 6 deg sur la direction des bras ; RTG Kimodo -> Manny (test) garde une torsion d'environ 25 deg -> ANIM-Pass1-Hero.
