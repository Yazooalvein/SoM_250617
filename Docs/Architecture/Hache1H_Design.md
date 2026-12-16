# Design -- COMBAT-Hache1H (VALIDE par Nico le 16/12/2026 -- jalon VALIDE PIE 16/12/2026)

Prepare le 16/12/2026 par Claude Code, a partir de Boss1_Design.md (point 3), de DT_Weapons et des BP d'armes lus dans l'editeur.

## Etat constate (16/12/2026)
- Art importe : `/Game/Art/Weapons/Hache1H/SM_Hache1H` (StaticMesh, 3 000 tris, 70 cm, pivot a la poignee) + `MI_Hache1H`.
- DT_Weapons.Axe_01 existe mais quasi vide : Type Sword, Level 0, Stats a 0, Mesh/Socket/BP_Weapon/DT_Combo vides, IdleAnim Idle_Unarmed, icone de test.
- Le visuel des armes ne vient PAS de DT_Weapons.Mesh : chaque enfant (BP_Weapon_Sword, BP_Weapon_2HSword) regle le composant herite `WeaponMesh` (SkeletalMeshComponent) de BP_Weapon_Base. Le champ Mesh de la table semble informatif.
- HC.bRadialUnlocked a un espace a la fin de son nom (dette INDEX.md #1) -- a renommer en touchant HC.

## Systemes existants impactes
- BP_Weapon_Base : parent de la nouvelle arme (collision, degats, TouchedActors).
- DT_Weapons : ligne Axe_01 a remplir.
- HC.EquipWeapon(RowName) : spawn du BP_Weapon de la ligne, attache HandGrip_R, AddWeapon, ComboManager.EquipWeapon.
- BP_InventoryComponent.AddWeapon / DiscoveredWeapons (sauvegarde).
- UI_Radial_Main : GetWeapons pour les slots ; verrouille par bRadialUnlocked.
- BPI_Interactable + PC.OnInteract : ramassage.

## Systemes futurs concernes
- C2 combo propre a la hache (DT_Combo_Axe) : C1 reutilise DT_Combo_Sword.
- Forge / progression d'armes (Weapons_Progression.md) : la ligne doit avoir un Level et des Stats coherents.
- Autres armes en StaticMesh (pipeline art produit des SM_) : la solution choisie doit servir a toutes.
- MAP-C1Level : le pickup sera pose pres du squelette dans le couloir.

## Patterns etablis applicables
- Arme = ligne DT_Weapons + BP enfant de BP_Weapon_Base avec RowName (comme Sword / 2HSword).
- BPI_Interactable, jamais de cast sur un type concret depuis le PC.
- BPI_Saveable : le ramassage est memorise via DiscoveredWeapons (deja sauve) ; le pickup se detruit au BeginPlay si l'arme est deja decouverte.

## Perimetre C1 strict
- On fait : BP_Weapon_Axe, ligne Axe_01 complete, BP_WeaponPickup generique (RowName), deblocage radial + message tuto, test PIE dans L_Boss1Test.
- On ne fait PAS : combo/anims propres a la hache (C2), squelette en decor (MAP-C1Level), equilibrage fin.

## Proposition d'architecture -- visuel StaticMesh

Option A -- StaticMeshComponent dans BP_Weapon_Base (vide par defaut) :
  + toute arme future en SM_ se branche sans nouveau BP de base ; WeaponMesh (skeletal) reste pour les armes existantes
  - touche le parent de toutes les armes (recompile Sword/2HSword/ennemis non concernes)

Option B -- StaticMeshComponent seulement dans BP_Weapon_Axe :
  + zero impact sur les armes existantes
  - a refaire pour chaque arme statique

Option C -- reexporter la hache en SkeletalMesh a un os :
  + aucun changement de BP
  - contourne le pipeline (SM_ pour les armes) a chaque arme

## Recommandation
Option A : un composant `WeaponStaticMesh` vide dans BP_Weapon_Base, attache a la racine ; BP_Weapon_Axe le regle sur SM_Hache1H et laisse WeaponMesh vide. Collision box redimensionnee sur le fer de la hache.

## Valeurs proposees pour Axe_01 (a valider)
- Type Axe (si l'enum le permet, sinon Sword en C1), Level 1, Socket HandGrip_R, BP_Weapon = BP_Weapon_Axe, DT_Combo = DT_Combo_Sword, IdleAnim Idle_Sword_1H.
- WeaponCoeff 1.3, AttackSpeed 1.0 (plus lourde que l'epee 1.0/1.25, plus legere que la "Hache (futur)" 1.6/0.6 de Stats_Progression, prevue a deux mains).
- Stats : Damage 7, DamageCrit 60, ChanceCrit 0.15.

## Decisions de Nico (16/12/2026)
1. Visuel : choix laisse a Claude -> Option A (le plus coherent pour la suite).
2. Valeurs Axe_01 : OK, a affiner plus tard.
3. Tuto : message simple + ouverture du radial montrant epee et hache.

## Avancement (16/12/2026, Claude Code)
- [x] BP_Weapon_Base : composant `WeaponStaticMesh` (StaticMeshComponent vide, sans collision)
- [x] BP_Weapon_Axe (copie de BP_Weapon_Sword, RowName Axe_01) : WeaponMesh vide, WeaponStaticMesh = SM_Hache1H, WeaponCollisionBox 6x14x10 a Z -75 (sur le fer)
- [x] DT_Weapons.Axe_01 rempli (Type Axe, valeurs ci-dessus)
- [x] PIE : EquipWeapon("Axe_01") -> hache dans la main, meme direction que l'epee, boite de frappe a ~46 cm de la main
- [x] HC.bRadialUnlocked renomme (espace final retire ; PC.OpenRadial et BP_Debug_UnlockDeity suivent, compiles)
- [x] HC.InventoryComponent.DiscoveredWeapons par defaut = Sword_01, 2HSword_01 (Axe_01 et Dagger_01 retires)
- [x] UI_TutorialMessage (bandeau 5 s) + BP_WeaponPickup generique (BPI_Interactable) ; pose dans L_Boss1Test
- [x] PIE (IA_Interact simule) : pickup detruit, Axe_01 ajoute, radial debloque et ouvert en categorie Armes (Sword_01, 2HSword_01, Axe_01), message affiche
- [x] Retours Nico 1 : posture + attaques (Type Sword, DT_Combo_Axe), surbrillance radial (UI_Radial_Main.Construct) -- PIE OK
- [x] Validation de Nico en jeu (16/12/2026) -- reste a affiner : boite de frappe et position sur le socket
