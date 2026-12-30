# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 29/12/2026 -- Performances de l'acte 1, PV bloques, Gardien, petits mobs -- VALIDE sauf petits mobs (PIE auto)

#### Performances (cible : milieu de gamme, 60 i/s en 1080p)
- Jeu seul, point de depart, RTX 3080 Ti : image 8 ms, GPU 7,1 ms en Epique / 5,5 ms en Eleve ; monde = 16 248 acteurs dont 9 730 cubes, tout charge
- Halo de lock : passe active seulement pendant le verrouillage (poids 0 sur FollowCamera, AddOrUpdateBlendable dans Refresh / ClearLockHighlight) -- VALIDE
- Reste : preregl. graphique par defaut (menu d'options), tri des cubes, streaming (acte 2), build packagee, vraie machine milieu de gamme

#### PV bloques a 1 / 135 -- VALIDE
- Cause (lue dans le code, non reproduite) : chargement a la fontaine de la Mante -> heros dans le declencheur avant le retrait du boss vaincu -> borne [1 ; PV max] jamais levee
- Fix (BP_Enemy_Boss_Base) : StartEncounter refuse un boss vaincu ; HandleGameLoaded appelle EndEncounter avant DestroyActor

#### Gardien : zones annoncees -- VALIDE
- Frappe / Tourbillon : disque au sol (BP_GroundAOE a 0 degat = visuel seul) via notifs AlerteFrappe / AlerteTourbillon et PoserAlerte

#### Petits mobs intouchables -- PIE auto, a valider
- BP_Weapon_Base.FrappeBasse : pendant la fenetre de frappe, lame projetee au sol, seule la hauteur est ignoree (cercle large ecarte : on ne pouvait presque plus rater)

#### Degats de chute et cages d ascenseur -- PIE auto, a valider
- Cause du bug : BP_Shortcut_Lift tuait tout heros eloigne de la nacelle en trajet, sans regarder la hauteur ; regle supprimee (FallDeath retiree)
- Nouveau BP_FallDamageComponent sur le heros : rien sous 5 m, degats lineaires en PV max jusqu a 12 m, mort au-dela (et apres 22 m sans atterrir : vide)
- Teleportation (> 10 m en une image) : remet la chute a zero
- Ascenseurs : bCageFermee (par instance, vrai partout) = 4 rails en collision pendant le trajet ; a decocher pour un futur raccourci
- PIE auto : 3 m = 0 degat, 8 m = 235 -> 134 PV, cage R2 bloque ; mort, vide et cages des autres ascenseurs non testes

#### Etat final
Commite et pousse a la demande de Nico ; degats de chute et cages pas encore testes en jeu.

### 28/12/2026 -- Coup parfait : recharge d'endurance et surbrillance de l'arme -- VALIDE ("c'est bon comme ca"), lot 3 CLOS

#### Recharge (BP_ComboManagerComponent, BP_SoM_HeroCharacter, UI_HUD_Main)
- 30 % du cout du coup (RecoveryRatio) reste en remanence jaune sur la barre ; coup parfait ou esquive dans la fenetre = rendu, sinon perdu a la fermeture
- Le parfait sauve a jauge vide (rendu avant le test > 0) ; seuil de 1 point pour eviter l'enchainement sans fin
- Flash de la jauge et son au gain

#### Signal sur l'arme (M_Eclat_Parfait)
- Toute l'arme en surbrillance + son a l'ouverture de la fenetre (0,16 s sur le 1er coup d'epee) ; pas d'eclat si appui trop tot
- Ecartes : eclat discret, lumiere montant le long de la lame (ne se voyait pas)

#### Dettes restantes
- Surbrillance un peu mate, comprise tard les premieres fois -> session design
- Bonus de coup parfait au choix par arme (vitesse, attaque, soin...) ; forge du Garcon Loup sortie du lot 3

#### Etat final
Recit lot 3 clos a la demande de Nico. Commite et pousse.
