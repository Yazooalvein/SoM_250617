# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 02/01/2027 (2) -- ANIM-Pass1-Hero (etape B) : 3e coup, course a l'epee -- VALIDE ("c'est tres bien comme ca", Nico, pour la course)

#### Coups -- PIE auto ; 3e coup juge "on est pas mal"
- 3e coup leger = frappe verticale sautee (`Weapons/Animation/Poids/A_Epee_Vertical`, copie de slash_4, root motion active), meme duree et memes notifies
- BP_SoM_HeroCharacter.Move : ignore l'entree tant que ComboManager.CurrentAttackMontage joue (ni deplacement ni rotation, toutes armes)
- Bug resolu : les montages sans root motion (percee, tourbillon, hache) laissaient le heros marcher

#### Course a l'epee 1M -- VALIDE Nico
- `A_Course_Epee` / `A_Arret_Epee` (copies du jog / idle Manny) : bras poses par Nico, puis oscillations lissees (un aller-retour par foulee)
- Editeur de poses `Art/Pipeline/combat/editeur_course.py` (8 images cles) -> retouches json -> `lisser_course.py` -> `appliquer_course.py` (dans l'editeur UE)
- BS_1HSword_Walk_Run : jog / marche Manny, paliers de course pure a y = 550/750 et 700/750
- ABP_Hero : etat Idle epee = A_Arret_Epee ; en lock, bras droit = A_Arret_Epee (LayeredBoneBlend clavicle_r)
- Bug resolu : mini repetitions = melange marche / course (Y = vitesse / Max Ground Speed 750)
- Essais ecartes : bras idle en superposition (trop raide, puis trop faible a 85 %)

#### Dettes restantes
- Lock : BS_Unarmed_Strafe quelle que soit l'arme, Y = vitesse sans signe (recul joue en avant, lu dans le graphe, pas teste)
- Autres armes : posture et course non faites ; saut / chute : bras de l'epee non tenu

#### Etat final
Course et arret a l'epee retenus ; lock et autres armes a faire.

### 02/01/2027 -- ANIM-Pass1-Hero (etape A) + tenue 3 du heros -- PARTIEL (juge "beaucoup mieux", Nico)

#### Coups a l'epee 1M -- VALIDE PIE Nico ("meilleurs")
- Montages neufs `Weapons/Animation/Poids/AM_*_Poids` (rythme facon DS / ER : armement lent, frappe rapide, retour long) ; DT_Combo_Sword pointe dessus ; 3e coup leger (Light3, niveau 2)
- Vitesse de base 1.25 -> 1.0, coup parfait 1.4 -> 1.12 ; esquive engagee (DeferDodge / ReleaseDodge, DodgeLock par montage) ; timers des lourds dans BP_AttackFxComponent
- Effet de bord : hache et 2 mains ne sont plus accelerees et ont aussi l'esquive engagee
- Bug resolu : DataTableToolset.SetRows vidait NextSteps sur toute la table -> table restauree par git, ecriture par CSV

#### Tenue 3 (`Art/Characters/Hero_Tenue3`) -- VALIDE PIE Nico
- Retouche par scripts Blender (`Art/Pipeline/Blender/fiche_ajuste / fiche_dos / fiche_finitions.py`) : largeurs d'apres la planche, harnais, manchettes, col, doublure, cicatrice
- BP_SoM_HeroCharacter.HeroVisual -> SK_Hero_Tenue3 (squelette Hero/SK_Hero_Skeleton) ; retour arriere = remettre SK_Hero
- Bug resolu : une coupe "ceinture" avait supprime la ceinture -> toute coupe se controle en gros plan

#### Juges (`Art/Pipeline/juge`) -- prototype
- Image (silhouette / teintes / traits par zone, 4 vues), largeurs planche / rendu, ajustement en boucle, deformation des aretes ; juge de poses : rendus fiables, pourcentages non

#### Disque C:
- 19,7 Go d'intermediaires deplaces vers `D:\Archives_SoM\nettoyage_20270102` (25 Go libres)

#### Dettes restantes
- 3e coup = meme clip que le 2e ; course / marche a l'epee (pack epee et bouclier) jugee "vraiment pas belle", pieds qui glissent -> ANIM-Pass1-Hero, corrections proposees
- Tenue : trous sous les epaulieres, aplats gris en haut des manches, moucheture des blancs ; cinematiques non verifiees avec la tenue 3

#### Etat final
Nouveaux coups et tenue 3 en jeu ; 3e coup et deplacements a reprendre.

### 01/01/2027 -- ART : Mesh2Motion sur le Loup, essais Colosse et Garcon Loup -- PARTIEL (Loup juge "pas mal")

#### Loup : animations Mesh2Motion (CC0) -- VALIDE PIE AUTO
- A_Loup_Run et A_Loup_Death remplacees par celles du renard (report Blender : `Art/Source/Loup/essai_mesh2motion/`) ; morsure actuelle gardee
- ABP_Loup : PlayRate de la course 1.15 (essaye d'abord sur une copie) ; patinage a juger en jeu
- Bug resolu : import anim seul -> os root a l'echelle 1 -> `import_uniform_scale=100`, clip par clip sur l'asset existant
- Bug resolu : consolidate_assets laisse un redirecteur et bloque le renommage -> asset restaure par git, methode abandonnee

#### Colosse -- REFUSE par Nico ("pas grand chose qui va")
- `Art/Source/Colosse/` (scripts, notes) ; non importe dans UE ; process a renforcer avec des "juges", plus tard

#### Garcon Loup, version simple -- PARTIEL (pas juge, non importe)
- `Art/Source/GarconLoup/simple/` : SK_GarconLoup_V2.fbx (hors git), 60k tris, 1,45 m, 56 os

#### Dettes restantes
- Sources `C:\AI\Blender\Loup` : anciennes course et mort -> un reimport complet du mob les remettrait
- Scripts de fiche modifies (fiche_greffe, fiche_rig, fiche_rig_prep, t07_02_squelette) : hero non regenere depuis
- `L_MobsTest` : un Loup tombe dans le vide

#### Etat final
Nouvelle course et nouvelle mort du Loup en jeu ; Mesh2Motion retenu comme banque d'animations pour les creatures.
