# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 24/12/2026 -- SYS-Consumables : finitions -- VALIDE PIE (Nico)

#### Changements
- UI_QuickslotIcon : quantite (Text_Count), icone grisee a 0, rafraichie sur OnInventoryChanged / OnQuickslotChanged
- Voile sur le raccourci pendant l'usage puis le delai entre deux objets : BP_QuickUseComponent.GetItemLockPercent
- FinishItemUse appelle GameMode.AutoSave (objet consomme = sauvegarde immediate)
- Accueil du menu : nom lisible de l'arme (DisplayName de DT_Weapons)
- Deja presents avant ce jalon (notes perimees) : bouton Utiliser (22/12), purge par l'Herbe

#### Etat final
Consommables complets pour C2a ; Miel / Plante (C2b), animation d'usage (ANIM-Pass1-Hero) et 2e page de raccourcis restent.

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
