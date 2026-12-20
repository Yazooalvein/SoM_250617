# Bestiaire C2a/C2b -- fiches d'animation (20/12/2026)

Source de verite des clips des mobs du bestiaire. Chaque clip a une intention (anticipation -> action -> retombee), un timing non uniforme et du mouvement secondaire (queue, oreilles, crete, faux = os a ressort). Fichiers : `Art/Source/<Nom>/gen_anims_<nom>.py` -> `anims_<nom>.json` -> `Art/Pipeline/Blender/anim_build.py`. Controle auto : `anim_qa.py` + `ue/qa_level.py`.
Ecrit par Claude de facon autonome (nuit du 20/12) : a corriger par Nico, une ligne par clip suffit.

## Loup (Howler) -- meute, harcelement, 0,86 m
Caractere : nerveux, bondissant, ne reste jamais immobile ; le poil (crinière) et la queue reagissent au moindre mouvement.
- Idle : respire, tete qui balaie lentement, oreilles qui pivotent, queue basse qui balance.
- Walk / Run : trot en diagonale (pattes opposees), tete basse en course, queue tendue en arriere ; Run = galop groupe, corps qui s'allonge.
- Attack_Bite : recul de la tete (anticipation), coup de museau avec machoire grande ouverte, claque, secoue la tete 2 fois.
- Attack_Pounce : s'accroupit (ecrasement + arriere-train bas), bond long, griffes en avant, retombee ecrasee puis rebond.
- Howl : tete levee au ciel, machoire ouverte, poitrail qui gonfle, queue raide ; appelle la meute.
- Hit : tete projetee en arriere + glissade, oreilles plaquees, recuperation vive.
- **Death : couine, est projete en arriere, retombe sur le flanc, pattes qui tressaillent 2 fois, queue qui retombe, dernier soupir (machoire).**

## Taupe (Pebbler) -- creuse, embuscade, 0,9 m
Caractere : lente en marche, explosive en attaque ; grosses pattes pleines de griffes, crete qui s'agite.
- Idle : renifle (tete qui monte/descend), crete qui frissonne, bras qui pendent et balancent.
- Walk / Run : dandinement lourd d'un pied sur l'autre, bras qui balancent ; Run = course penchee en avant, bras en arriere.
- Attack_Claw : recul d'epaule, griffe en arc large, deuxieme griffe de retour (coup double).
- Attack_Dig : se penche, creuse 3 fois a deux mains vers le sol, projette de la terre (evenement), se redresse.
- Roll : se met en boule et roule (rotation complete en tangage), se deplie.
- Hit : sursaute, bras ramenes sur la tete, crete hérissee.
- **Death : se recroqueville, s'effondre en avant, puis s'enfonce dans le sol (le corps descend sous z = 0, volontairement, pour un fondu / une dissolution en jeu) ; la crete retombe en dernier.**

## Blob (Green Drop) -- gelatine, 0,6 m (valide par Nico, seule la finition change)
- Idle : respire (ecrasement doux) + dome qui ondule. Hop : saut en deux temps. Attack_Leap : s'aplatit, bondit, s'etale a l'atterrissage. Attack_Spit : gonfle, crache (evenement). Hit : ecrasement lateral. Death : s'affaisse en flaque (inchange).

## Chauvesouris (Blat) -- aerienne, 0,7 m
Caractere : erratique, plonge puis remonte ; les ailes battent en 2 segments (bras + membrane), les pattes pendent et traînent.
- Idle : vol stationnaire, battement lent, corps qui tangue. Fly : battement net avec decalage bras / pointe, corps qui monte au battement.
- Attack_Dive : se cabre, plonge en piqué, ailes repliées, remonte en arc. Attack_Screech : ailes largement ouvertes, machoire grande ouverte, onde (evenement), corps qui recule.
- Hit : bascule en arriere, battement desordonne. 
- **Death : cesse de battre, ailes qui se replient, chute en vrille (lacet + roulis), choc au sol (rebond), une aile qui tressaille.**

## Boss2 (Gardien cristal) -- crabe-araignee, 1,5 m
Caractere : lourd, patient, impressionnant ; 6 pattes qui s'articulent une a une, bras cristallins (faux) a 3 segments, face qui reagit.
- Idle : respire, face qui oscille, faux qui se croisent lentement, pattes qui se repositionnent. Walk : demarche alternee (tripode), corps stable. Charge : recule, puis fonce, faux en avant.
- Attack_Slash : faux droite levee haut, balayage large, faux gauche en suivi. Attack_Slam : les deux faux montent, s'abattent au sol (secousse, evenement), reste plante, se degage.
- Attack_Spin : se cabre, tourne sur place faux ecartees (360 deg), freine.
- Roar : se cabre, face tendue vers le haut, faux ecartees, vibrations.
- Hit : recule d'un pas, faux ramenees devant, tremble.
- **Death : cri, un bras cristallin se brise (il tombe en premier), les pattes cedent une a une (arriere puis milieu puis avant), le corps s'ecrase au sol, derniere secousse, faux qui retombent.**

## Regles communes
- 30 i/s, sur place (deplacement par le gameplay). Frame de debut et de fin identiques pour les boucles.
- Evenements (AnimNotify a poser dans UE) : listes dans la cle `evenements` de chaque clip du JSON.
- Pas de penetration du sol hors morts voulues (`sol`: false ou "air": true), etirement d'arete < 2,2 (p99,9).
