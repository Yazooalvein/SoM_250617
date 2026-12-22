# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 23/12/2026 -- SYS-ShortcutRockfall : eboulis a la place de l'echelle (C2a habillee) -- VALIDE (Nico)
- BP_Shortcut_Rockfall (enfant de BP_Shortcut_Base) : DoorMesh = bloqueur invisible, 3 amas SM_Prop_AmasPierres ; PlayOpen / ApplyOpenedInstant surcharges ; base inchangee.
- L_C2a_VillageExit_Habille : echelle retiree, pente fixe (Pente_Eboulis, 34 deg), ShortcutID Shortcut_C2a_Z2_Rockfall ; L_C2a_VillageExit inchangee.
- Test PIE par script : ferme = bloque depuis le bas, pas d'ouverture de ce cote ; ouverture depuis le haut puis montee complete.
- Gotcha : PIE sur la map habillee charge Slot_1 ; un Interact de test y ecrit (AutoSave).
- Suite : UI-InteractPrompt (invite contextuelle standard, design valide 23/12).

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

