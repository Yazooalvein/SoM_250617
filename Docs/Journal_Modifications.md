# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 24/12/2026 -- MAP-Mantis : effondrement, arene de la Mante, sortie -- VALIDE (Nico, "bien pour le moment")

#### Carte
- L_C2a_VillageExit = l'ancienne copie habillee (carte canonique) ; greybox -> Test/L_C2a_VillageExit_Greybox
- Menu : GameInstance.GameplayMap = L_C2a_VillageExit
- Plus de fontaine au depart : PlayerStart = point de respawn ; F2 = premiere fontaine
- F2 : BP_CollapseFloor "Activer" -> fondu, heros teleporte dans l'arene sous la zone (40 x 40 m, blocs), fontaine corrompue, Pretresse
- Sortie : porte verrouillee tant que la Mante vit ; squelette + hache 1H devant (ramassable apres la victoire)
- Mante x1.4 ; hache, epee 2M et forge de test retirees

#### Systemes
- BP_Fountain_Actor : bShowWhileLocked (corrompue, sans invite) ; BP_Shortcut_Base et BP_WeaponPickup : RequiredBossID
- Sauvegarde creee des la nouvelle partie (GameMode.CreateInitialSave), radial debloque a ce moment
- Bug resolu : mort a un coup du seuil (PV relus apres SetStatValue puis degats soustraits une 2e fois) -> HC.ReceiveDamage teste PV <= 0
- Bug resolu : effondrement non persiste avant la 1re fontaine (aucune save) -> CreateInitialSave

#### Tests
- PIE par script : chute, rechargement, mort en surface, combat (plancher 1 PV, soin), fontaine, porte, hache
- Non teste : message de la porte actionnee trop tot, "Reprendre" depuis le menu ; rendu de la sortie non controle a l'image

#### Etat final
Map Mante complete cote gameplay. A terme : toute la zone en caverne, le couloir de sortie remonte vers la surface (pas une rampe pure) par une sorte d'eboulement cote C2b.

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
