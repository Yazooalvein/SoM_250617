# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 02/01/2027 (3) -- ART : traits nets du visage, heros v0.24 -- VALIDE PIE (Nico : "on va le garder en jeu")

#### Essai Face Lab (toyxyz/Anime-Character-AI-Guide) -- REJETE
- Tete refaite : "hyper moche" sauf la nettete des traits ; outil limite aux proportions anime (yeux-menton <= 1,4 x demi-largeur)

#### Hero_v0_24 (`Art/Characters/Hero_v0_24`)
- Tete Tenue 3 conservee ; yeux, sourcils, cicatrice, bouche = fines pieces (+3 264 triangles, materiau MI_Hero_v0_24_Traits)
- Cause du flou : 0,38 texel/mm sur le visage ; scripts `Art/Pipeline/visage/`
- BP_SoM_HeroCharacter.HeroVisual -> SK_Hero_v0_24 ; textures N / ORM de la Tenue 3 deplacees dans Hero_v0_24
- Bug resolu : iris mouchete = couches de l'oeil qui se traversaient -> surface lissee commune

#### Nettoyage anciens assets du heros (lot 1) -- VALIDE (lancement PIE)
- Supprimes : Hero_Test, Art/Characters/Hero_Fiche et Hero_Tenue, Art/_V2/Hero, _Tests/Kimodo/Hero et Pose ; archive D:/Archives_SoM/heros_20270102 (manifeste.csv)
- Reste : lot 2 (Hero_Tenue2 / Tenue3, LS_ChuteF2 -> v0_24), lot 3 (Model/Hero/V01)
- Bug resolu : delete_directory bloquait l'editeur (maillage Meshy en attente de compilation) -> suppression sur disque, editeur ferme

#### Lock et nettoyage lot 2 -- VALIDE (Nico)
- ABP_Hero : variable ForwardDir (produit scalaire avant / vitesse) sur l'axe Y du strafe ; avant, Y = vitesse, le recul jouait la marche avant
- BS_Unarmed_Strafe : echantillon droit = MF_Unarmed_Jog_Right (etait Jog_Left des deux cotes)
- LS_ChuteF2 : heros = SK_Hero_v0_24 ; MI / textures Tenue2 deplaces dans Art/Characters/Hero (Hero_Tenue) ; Hero_Tenue2 et Tenue3 supprimes (archive D:)
- Lot 3 (Model/Hero/V01) garde : utilise par le retargeter du chevalier et un essai SandBox

#### Dettes restantes
- Frange sombre entre menton et col ; LS_ChuteF2 montre encore SK_Hero ; course / combat / cinematiques non verifies avec les traits

#### Etat final
Heros v0.24 en jeu.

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

