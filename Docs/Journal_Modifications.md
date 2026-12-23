# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 23/12/2026 -- SYS-TalentTree : points de talent et arbre par arme (POC) -- VALIDE (Nico ; design de page a revoir)

#### Regles
- 1 point par niveau forge, par arme ; niveau 2 : Enchainement +1 ; niveau 3 : Attaque +5, Vitesse +5 % (1 point chacun, sans prerequis, rendu gratuitement)
- Acces : menu > Armes > clic sur l'arme ; la forge ne fait que forger

#### Implementation
- DT_Talents (FSoM_Talent) ; BP_TalentComponent (BPI_Saveable, SaveGame.TalentChoices) ; UI_WeaponTree + UI_TalentNode ; UI_WeaponRow cliquable
- Bonus : BP_Weapon_Base (attaque, crit), ComboManager (vitesse, 3e coup gate par le noeud) ; FComboStep + PlayRateMult ; DT_Combo_* + Light3 (LevelMin 2)
- Bug resolu : NextSteps vides apres ajout d'un membre a FComboStep -> retablis et compares
- Bug resolu : NextSteps vers un coup filtre = heros bloque -> Map_Contains dans HandleAttack
- Recette Sword_01_3 PROVISOIRE (Boss1, 10 Essence) pour tester

#### Etat final
Arbre jouable en POC, epee / hache / epee 2M ; seule l'epee courte a ete jouee.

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
