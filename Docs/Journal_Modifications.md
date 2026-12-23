# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 23/12/2026 -- FORGE-Draft : forge et niveau d'arme 1 -> 2 -- VALIDE (Nico, POC)

#### Forge
- DT_ForgeRecipes (FSoM_ForgeRecipe) : Sword_01_2, Axe_01_2, 2HSword_01_2 = Boss1_Mante, 150 Essence, 2 x 3 materiaux, degats x1.1, mesh N2
- BP_WeaponProgressComponent : GetEffectiveWeaponData (source unique), CanUpgrade, UpgradeWeapon (paie, niveau +1, XP 0, reequipe, AutoSave) ; LoadData reequipe l'arme
- Consommateurs : HC.EquipWeapon (vrai niveau transmis au ComboManager), BP_Weapon_Base.TryDealDamage (self.WeaponData), UI_WeaponRow, UI_Radial_Main
- BP_Forge_Actor + UI_Forge / UI_ForgeRow ; acteur Forge_Test_F1 sur L_C2a_VillageExit_Habille ; ComboManager.UpgradeWeaponLevel supprimee
- Teste en PIE par script (niveau, cout, refus, rechargement) puis en jeu par Nico

#### Retours Nico / dettes
- Forge finale = PNJ forgeron (l'acteur brasero est un placeholder) ; ecran de forge a refaire avec l'art
- Placement des armes en main (rotation) et hache forgee decalee -> Dettes.md

#### Etat final
Forge jouable en POC ; suite : SYS-TalentTree.

### 23/12/2026 -- ART-V2 : props, vegetation, armes niveau 2 et sols -- VALIDE (Nico ; fontaine validee en jeu)

#### Contenu `/Game/Art/_V2/`
- 26 props (dont fontaines sacree / corrompue), 9 vegetaux en geometrie, 7 armes niveau 2 + fleche, 3 sols anti-repetition (`M_V2_Sol`, couleur seule)
- Carte de comparaison `L_Test_V2` ; scripts `Art/Pipeline/auto/v2/`, planches `Art/Source/_V2_planches/`
- Decision Nico : les V2 ne remplacent pas les V1 (V1 = intact, V2 = touche par le cataclysme mana)
- Heros V2 (vetements projetes sur corps de base) refuse : non committe, heros actuel garde

#### Dettes restantes
- Armes N2 non branchees -> avec la forge (FORGE-, C2b)
- Flammes des torches / brasero absentes ; sols sans normal map

#### Etat final
Fontaine V2 branchee dans BP_Fountain_Actor (maillages `/Game/Art/_V2/Fontaine/`, composants seuls, aucun graphe) : etats superposes, decalage au deblocage corrige. Autres V2 disponibles a cote des V1.

### 23/12/2026 -- ANIM-Pass1-Tech : mort du heros et ABP_Hero -- VALIDE PIE (Nico)
- Mort : deux chutes (A_Hero_Death_FallForward / FallBackward, clips Kimodo sans les 0.8 s d'immobilite) ; AM_Death_* sans blend out auto ; AM_Death supprime.
- HC : evenement Die(DamageSource) remplace les deux branches en double ; coup de face = chute arriere, coup de dos = chute avant, sans source = arriere ; FinishDeath = 1.8 s puis OnPlayerDeath. PC.OnHeroDied : StopAnimMontage apres le fondu.
- Bug resolu : le heros se relevait pendant le fondu (blend out auto a ~0.85 s, delai 0.2 s).
- ABP_Manny_Platforming renomme ABP_Hero. Decalage tete/col : aucun changement (os du cou alignes sur le torse au repos), juge OK en jeu.
- Gotcha : changer un segment de montage en Python ne recalcule pas sa duree -> raccourcir la sequence (controller.resize_number_of_frames) puis recreer le montage.

#### Dettes restantes
- Corps a travers les murs a la mort (capsule immobile) -> avant la premiere zone interieure.
