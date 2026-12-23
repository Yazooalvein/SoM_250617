# UI_WeaponRow -- Snapshot (22/12/2026, SYS-WeaponXP)

**Path :** /Game/UI/GameMenu/Pages/UI_WeaponRow
**Role** : ligne de la page Armes. Arbre : Row_Bg (Border) > Row_H > [Box_Icon > Img_Icon (M_UI_RoundIcon), Col_Info > [Txt_Name, Txt_Info, Box_Bar > Bar_XP, Txt_XP], Txt_Equipped].
**Fonction** : Setup(WeaponID) lit DT_Weapons (DisplayName, WeaponCoeff, AttackSpeed, Icons), WeaponProgressComponent (niveau, XP), DT_WeaponXP (barre), ComboManager.CurrentWeaponID (mention Equipee).
**Dette** : habillage a l'oeil, stats detaillees, manette.

## Ajouts 23/12/2026 -- FORGE-Draft

- Setup lit GetEffectiveWeaponData (puissance avec bonus de forge)

## Ajouts 23/12/2026 -- SYS-TalentTree

- Ligne cliquable (Btn_Row -> UI_Pg_Weapons.OpenTree) ; affiche les points de talent
