# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 31/12/2026 -- MAP-Mines : greybox "La mine devoree", essences apres une chute -- PARTIEL (greybox juge "pas mal")

#### Design (Nico) -- DESIGN
- Acte 1 termine apres l'Artificier ; le Jewel = boss de la mine ; mines refaites autour d'un puits que le Jewel devore
- Le Forgeron attend le Colosse, vrombissement ; Colosse entendu du puits, refugie dans une faille de l'antre ; le fouet remplace le javelot

#### Greybox `/Game/Maps/Test/L_Test_Puits` (Outils/greybox_puits.py) -- joue par Nico
- Spirale 3 paliers, eboulis, antre au fond du puits, 12 mobs, porte-rampe R1, monte-charges R2 et R3 (R3 bloque sur Boss_Jewel)
- Bug resolu : aucun mob sur navmesh (carte neuve) -> RebuildNavigation dans le script
- Bug resolu : jours dans les murs (coude de la rampe R1, raccord a l'entree) -> pans ajoutes + controle par rayons dans le script

#### Essences apres une chute -- VALIDE PIE AUTO
- Bug resolu : mort en l'air apres 22 m, Essence posee flottante dans le vide -> BP_FallDamageComponent memorise le dernier sol (hors plateforme), GameMode.GetEssenceDropSpot l'utilise

#### Passages du Jewel et grande chute -- juge "pas mal" par Nico
- BP_JewelPassage (enfant de BP_Shortcut_Base) : mur crevé en A, passerelle arrachée en B, avancée qui cède en C ; une seule fois, persisté
- L'éboulis est remplacé par une chute de 22 m dans l'antre, sur un tas de sable ; BP_FallDamageComponent ignore la hauteur au-dessus d'un acteur étiqueté AmortiChute

- Bug resolu : la passerelle revenait au rechargement (bNePasSauver actif sur la carte de test) -> passages persistes ; VALIDE PIE AUTO

#### Version organique `/Game/Maps/Test/L_Puits_Organique` (Outils/organique_puits.py) -- galeries validees, puits "ca me va pour le moment"
- Meme gameplay que le greybox ; roche deformee par un bruit en coordonnees monde, sols plats ; etais, rails, torches, cristaux, sable
- Puits : une seule roche, piliers d'un seul tenant, encorbellements sous les balcons ; passerelle en planches
- Apres le script : relancer RebuildNavigation et sauvegarder (la premiere reconstruction finit trop tot)

#### Boss Jewel (ENEMY-Jewel) -- VALIDE PIE AUTO, pas joue
- Fiche Architecture/Boss_Jewel.md validee ; BP_Boss_Jewel, BP_JewelRock, DT_Prog_Jewel ; arene dans L_Puits_Organique
- Teste : entree, charges, eboulement, etourdissement, phases 2 et 3, mort du boss (R3 et fontaine ouverts), mort du heros
- Manque : sons, modele du Colosse, animations propres (balayage, ruade, jaillissement, etourdi), deite Gnome
- Reglage apres essai de Nico (trop rapide, coups trop larges) : marche 240, charge 1350, griffes / balayage 550 et 15 % plus lents ; juge "pas mal"

#### Integration dans le monde (Outils/monde_puits.py) -- VALIDE PIE AUTO, pas joue
- `SL_C2_Puits` (copie de L_Puits_Organique, assets dans Monde_Acte1/Puits) ajoute a L_Monde_Acte1, tourne de -167.5 deg ; identifiants C2 (raccourcis, passages, fontaine)
- Anciennes mines retirees de SL_C2_Souterrain ; rotonde de raccord a la descente du village ; sortie ouest ouverte par Boss_Jewel
- Teste : rayons (aucun jour), chemin navmesh village -> puits, boss en combat
- Attention : relancer organique_puits.py / jewel_arene.py ne met PAS a jour le monde
- Trous (retour Nico) : Outils/controle_trous.py (rayons depuis les points accessibles) puis plaques `Bouche_Trou` dans SL_C2_Puits, gardees seulement si elles ne depassent pas ; 50 plaques, 277 -> 1 rayon sortant (vers le village, hors mine) ; a relancer si SL_C2_Puits est regenere
- Farm (retour Nico) : 5 Sporgnon niveau 4 ajoutes dans SL_C2b (Spore sechee introuvable apres C2a ; necessaire aux 3 recettes N2) ; ajout direct dans le monde, pas dans les cartes sources ; pas teste en jeu

#### Dettes restantes
- Vus d'en bas, balcons et plateformes en carres plats ; rebords ocre sur roche sombre -> MAP-Mines
- Carte organique pas parcourue en entier par Claude ; combats et images/s non testes
- Boss, son et poussière des passages -> MAP-Mines / ENEMY-Jewel

#### Etat final
Greybox et version organique du puits sur cartes de test ; le monde (L_Monde_Acte1) n'est pas modifie.

### 31/12/2026 -- Tenue du heros par pieces, standard de fiche, essai PNJ V2 -- PARTIEL (heros VALIDE ; PNJ refuses)

#### Heros : tenue refaite par pieces
- Chemise, veste, epauliere generees une par une (images validees / choisies), ajustees sur le corps ; `Art/Pipeline/Blender/fiche_tenue_habille.py`
- SK_Hero reimporte avec cette version (MI_Hero_Tenue2, meme squelette) a la demande de Nico ; VALIDE ("le nouveau hero me convient")
- Defauts connus : revers taches, bord blanc a l'avant-bras, bas de chemise irregulier

#### Standard PJ / PNJ
- ART_Pipeline.md : 13 etapes avec portes de validation + lecons (plusieurs vues par piece, pieces generees pour ce corps)

#### PNJ V2 (Pretresse, Forgeron, Artificier) -- REFUSES
- Chaine sans intervention `Art/Pipeline/pnj_v2/` ; assets dans /Game/Art/Characters/*_V2, non branches en jeu
- Visages et bottes mauvais en gros plan : corps d'un seul bloc, dessin projete sur le visage, maillage decoupe par script
- Non refaits (personnages secondaires) ; erreurs consignees dans ART_Pipeline.md
- Bug resolu : couleur delavee a la generation -> profils gauche / droite du LoRA inverses par rapport a Pixal3D

#### Dettes restantes
- PNJ V2 a refaire selon le standard complet -> ART (quand ce sera prioritaire)
- Heros "Tenue2" : defauts connus acceptes pour le moment

#### Etat final
Commite et pousse a la demande de Nico : doc, scripts, tenue du heros ; assets `_V2` des PNJ gardes en local, non commites. Aucun PNJ en jeu n'a change.

### 30/12/2026 -- Heros "tenue", cinematiques du Gardien, de la chute et de la Mante, nouveau dash -- VALIDE ("ca me semble bien")

#### Heros : fiche de personnage et tenue
- Standard PJ / PNJ par fiche (ART_Pipeline.md) ; corps sans vetements puis objets separes ; SK_Hero remplace par la version "tenue" (MI_Hero_Tenue) -- VALIDE PIE ("tout semble ok"), prototype
- Deformations vues dans le retargeter : absentes en PIE, ni ABP ni animations en cause

#### Cinematiques
- Gardien (BP_CorruptionComponent) : mort, releve, saut, temps quasi fige au sommet, dash d'ombre (tuto muet : saut puis dash)
- Chute de la fontaine (LS_ChuteF2) : vraies animations de chute, d'impact et de releve
- Nouveau dash (accroupi, bond, fente) : dash d'ombre (AM_Cine_Dash) et dash aerien (MM_Dash, root motion inchange) ; dash aerien teste par script, pas a la manette
- Bug resolu : purification absente apres la Mante -> BP_CinePurification ne compilait plus (parametre ID en trop sur OnBossDefeated) -> evenement recree
- Bug resolu : sortie du boyau noire -> volume d'exposition recadre + 4 lumieres (SL_C2a_Mante ; Outils/organique_mante.py a les anciennes valeurs)
- Bug resolu : taille vrillee au releve -> BVH sans T-pose standard + Spine2 tournee sur elle-meme par Kimodo -> ART_Pipeline.md

#### Dettes restantes
- Bande brune au bas du dos quand le heros se penche (tenue) -> prochaine version du heros
- Pretresse en gris sombre dans la chute (cause non verifiee) -> ART

#### Etat final
Cinematiques et dash refaits ; prochaine etape : tests de l'acte 1 en PIE.

