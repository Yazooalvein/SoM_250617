# Journal des Modifications -- archive (2025 -> 16/12/2026)

Entrees archivees le 15/12/2026 pour alleger le journal lu en debut de session. Contenu inchange.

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

### 01/01/2027 -- NAR-Colosse : accroche des mines -- VALIDE ("ok pour le moment", Nico)

- BP_StoryTrigger (nouveau, reutilisable) : texte, secousse BP_CS_Grondement + poussiere, une fois (WorldState.UnlockFeature EventID), annule si BossInterdit vaincu, AutoSave
- 4 zones dans le monde : grondement a l'arrivee au village, 3 appels du Colosse aux paliers du puits
- BP_NPC_Forgeron : replique a l'ouverture de la forge (avant / apres le Jewel) ; statue du Colosse (tag ColosseVillage) visible apres le Jewel
- Outils/recit_colosse.py (repliques provisoires en tete de script)
- Manque : sons, modele du Colosse
- Outil d'edition de carte demande par Nico (plus tard)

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

### 28/12/2026 -- Recit lot 3 : cinematiques de la fontaine, endurance des attaques -- VALIDE (chute "ca marche bien", endurance "nickel")

#### Chute de la premiere fontaine (cine_chute.py, LS_ChuteF2)
- ~13 s, passable (Espace / bouton bas) ; heros + Pretresse ; BP_CollapseFloor joue la sequence au 1er effondrement, fondu simple ensuite
- F2_Effondrement deplace a l'aplomb de la fontaine du bas ; Pretresse = modele du projet (SK_Pretresse_Cm + retarget), y compris en combat
- Bug resolu : Pretresse invisible une fois retargetee -> cause : os racine a l'echelle 100 -> fix : reexport en cm (pretresse_echelle.py)

#### Purification apres la Mante (cine_purif.py, LS_PurifMante, BP_CinePurification)
- Lancee seule a la mort de la Mante : fee, tour de la fontaine, activation + autosave ; lumiere permanente qui tombe du trou
- Bug resolu : F2_Arene se purifiait au lancement -> cause : instance enregistree avec bTransition = true -> fix : remise a zero
- Pas teste : apres un vrai combat (Mante tuee par script), passage de la scene

#### Endurance des attaques
- Coup leger 10, lourd 20, chaque coup d'un enchainement paie ; attaque / esquive / saut partent tant qu'il reste de l'endurance (regle Dark Souls)

#### Dettes restantes
- Zone d'interaction des fontaines visible en jeu (dome rouge) : laissee a la demande de Nico
- Scenes muettes et sans son ; placements faits dans le monde continu seulement

#### Etat final
Commite et pousse a la demande de Nico.

### 28/12/2026 -- Recit lot 3 : fee et forgeron nain -- PARTIEL (PIE auto, "on est bon" Nico)

#### Modeles (Art/Pipeline/auto/lot3_*.py, ue/import_lot3.py)
- Fee (0,40 m, A_Fee_Vol / Purifie) et forgeron nain (1,00 m, A_Nain_Attente / Forge), riges et importes
- Bug resolu : bras soudes aux vetements -> cause : pose bras le long du corps -> fix : concept en pose T ; textures TRELLIS d'origine gardees (le rebake tachait)

#### Purification d'une fontaine
- 1re activation : BP_Fee apparait a cote du heros, joue la purification, PlayActivation a 2,2 s ; fontaine verrouillee pendant la scene (animation validee par Nico)

#### Forgeron a la forge du village
- BP_NPC_Forgeron (enfant de BP_Forge_Actor) : forge en boucle avec etincelles ; menu ouvert -> attente, tourne vers le heros ; pose dans SL_C2_Souterrain, enclume descendue de 1 m

#### Corrections de menus
- Bug resolu : menus de forge et de repos empiles (jusqu'a 22) -> cause : Interact repete tant que la touche est enfoncee -> fix : n'ouvrir que si le widget n'est pas affiche (BP_Forge_Actor, BP_FountainComponent)
- Menu principal : GameInstance.GameplayMap = L_Monde_Acte1 (Continuer teste ; Nouvelle partie non testee)

#### Dettes restantes
- Cutscene Mante (camera, jeu en pause) et forge a la fontaine suivante par le Garcon Loup : a faire

#### Etat final
Commite et pousse a la demande de Nico.

### 28/12/2026 -- COMBAT-HitFeel lot 2 : Corruption (eveil, dash d'ombre) + nacelle R3 -- PARTIEL (PIE auto, commite a la demande de Nico)

#### Eveil par la Corruption
- Gardien a 50 % : onde puis coup inevitable ; le heros tombe, se releve (ShadowDash debloque, sauvegarde), voile violet (M_CorruptionOverlay)
- Au relevement : dash d'ombre automatique au ralenti a travers le Gardien (10 % de sa vie max)

#### Dash d'ombre
- Sprint ou saut + esquive : traverse les ennemis, degats = Attaque (une fois par ennemi et par dash), invincible 0.22 s, +2 Corruption ; a l'arret = roulade

#### Nacelle R3 et ascenseurs -- "ok pas mal" (Nico), derniere version non rejouee par lui
- Bug resolu : barrieres de station embarquees sur la plateforme -> cause : TopBlock / BottomBlock enfants de Rail_W -> fix : rattachees a la racine
- Bug resolu : station basse sous le terrain -> deplacee contre la fontaine F1 (recompense du deblocage), decollage LiftOff 3 m
- Heros libre pendant le trajet (pas de rambarde) ; murs tagues PassageNacelle ignores a bord ; tomber loin des stations = mort

#### Dettes restantes
- Station R3 deplacee dans SL_C2b seulement (pas dans la carte source)

#### Etat final
Lot 2 et nacelle verifies en PIE automatique ; reste le test en jeu de l'eveil et de la mort a la chute.

### 28/12/2026 -- COMBAT-HitFeel-Full 1d : coups forts, crochet, hachette -- PARTIEL (PIE auto, non valide)

#### Coups forts et effets
- BP_AttackFxComponent (heros) : percee (epee), tourbillon + onde (2 mains), accroche (hachette) ; zones de frappe en plus de la boite de l'arme ; trainees NS_Weapon_Trail
- BP_HookTargetComponent (BP_Enemy_Base) : le crochet ramene le mob derriere le heros (Pull), l'interrompt (Stagger) ou echoue (Resist, boss)
- Hachette : 3 coups rapides + crochet (A_Hache_*), poses cles Blender retouchees par Nico (Art/Pipeline/combat/)
- Bug resolu : le crochet infligeait 3 fois les degats -> cause : TryDealDamage ne renvoyait rien sur un refus, l'EventGraph gardait l'ancienne valeur -> fix : return 0

#### Dettes restantes
- Animations de combat mises de cote (28/12, "trop rapide") : pipeline a ameliorer avant de reprendre ; epee / 2 mains non refaites

#### Etat final
Commite a la demande de Nico sans validation en jeu des coups.

### 27/12/2026 -- COMBAT-HitFeel-Full 1c : gestes de soin / objet et d'incantation -- VALIDE (Nico, "ca me va")

#### Objets et sorts
- Objet : AM_Item_Use (Kimodo, A_Hero_Boire), arme cachee, boule coloree en main (ItemProp), effet a 0,9 s ; coup recu = annule, objet conserve
- Sorts : AM_Cast (spellcast_UE) 1 s, depart a 0,5 s, immobile, lueur main gauche (NS_Cast_Glow) ; esquive / attaque / garde / coup fort annulent sans cout de mana
- Saut bloque pendant les deux gestes (QuickUse.IsBusy couvre bIsCasting)
- PIE auto : soin et ses annulations, objet pris / coupe, saut, garde, attaque ; marche / sprint et 3 autres sorts non testes

#### Etat final
Commite ; suite : 1d coups speciaux des armes actuelles.

### 27/12/2026 -- COMBAT-HitFeel-Full 1b : effets de coups, ondes de choc, disparition -- VALIDE (Nico, "ca me semble bien")

#### VFX (/Game/VFX/Hit/) et BP_HitFeedbackComponent
- 5 effets de coup (chair, carapace, pierre, heros, garde) joues par PlayHit ; matiere reglee par ennemi (Surface) ; x1.7 si lourd / critique / parfait
- Onde au sol (saut des boss, BP_GroundAOE) et arc 120 degres (balayage) via BPFL_CombatFX
- Pouf de disparition des mobs / boss a leur taille (BP_Enemy_Base.KillMeNow)
- PIE auto : coups, garde, saut / zones / balayage du Gardien, mort Lapyn et Gardien ; saut de la Mante et du Grand Lapyn non testes

#### Etat final
Commite ; suite : 1c gestes de soin / objet.

### 27/12/2026 -- COMBAT-HitFeel-Full 1a : reculs, a-coup, vibration -- VALIDE PIE (Nico)

#### BP_HitFeedbackComponent (heros + BP_Enemy_Base)
- A-coup 0,06 s / 0,10 s (lourd) sur l'attaquant et la cible, chacun gele par son propre composant ; vibration manette
- Heros : coup leger (reaction, recul 300, attaque conservee) ; lourd >= 20 % PV max (recul 700, attaque / objet / sorts interrompus 0,7 s) ; 1 s de protection ensuite ; coup bloque (impact sur la garde, recul 400)
- Montages AM_Hit_Light / AM_Hit_Heavy / AM_Hit_Block
- Bug resolu : erreurs Accessed None quand le heros tape -> cause : BP_Weapon_Base envoie le Controller comme Instigator -> fix : Controller converti en Pawn dans PlayHit

#### Dettes restantes
- Reaction lourde issue du pack epee et bouclier : a verifier avec la hache / l'epee 2 mains ; pas de reaction selon la direction du coup

#### Etat final
Commite ; suite : 1b effets de coups, 1c gestes de soin / objet, 1d coups speciaux ; puis lot 2 (Corruption) et lot 3 (recit, scenes muettes).

### 27/12/2026 -- Niveaux 25 et equilibrage de l'Essence acte 1 -- PIE AUTO OK ; a tester par Nico

#### Montee de niveau
- Bug resolu : plus de texte des gains a partir du niveau 10 -> cause : GetNextLevelGains limite a `HeroLevel < 10` -> fix : `< 25`
- PIE auto : niveaux 1 a 25 (53 686 Essence), refus au 25, 48 points repartis, stats identiques apres SaveData / LoadData ; sauvegarde restauree

#### Essence et niveaux ennemis -- NON TESTE en jeu
- Constat : un passage complet sans forge ne menait qu'au niveau 17, face a un Artificier 23
- Essence x1.7 a partir du niveau 9 (Gardien et apres) ; GrandLapyn et Mante inchanges (Outils/tables_mobs.py, 20 tables)
- C3 : 14-17 -> 12-14 ; C4b : 20-22 -> 17-19 ; drones de l'Artificier 22 -> 19 ; Fauve 19 -> 17 ; Artificier 23 -> 20 (scripts de placement et de boss a jour)
- Calcul (tout tuer une fois) : niveau 20 devant l'Artificier, 22 apres ; un 2e passage de C4b = 22 devant, 24 apres

#### Etat final
Commite et pousse a la demande de Nico ; rythme et difficulte a juger en jeu.

### 27/12/2026 -- MAP-Acte1 : salle de la Mante et sortie vers C2b en organique -- VALIDE (Nico, "ca me semble bien pour maintenant")

#### Carte
- Outils/organique_mante.py : nouveau sous-niveau SL_C2a_Mante (caverne de quartz 45 x 45 m, boyau de ~150 m de z -30 a +6) ; blocs de l'ancienne arene retires de SL_C2a, gameplay inchange
- Outils/sortie_mante.py (retour Nico : "c'est un tas") : massif en terrasses (22 m) remplace par une butte arrondie, bouche entre deux avancees rocheuses (SM_Cont_5_3 et 6_3), vide du terrain comble
- Outils/habillage_sortie_mante.py : blocs encastres autour de l'arche, arbres / buissons sur la butte, murs invisibles au pied
- Outils/reposer_props.py : decors en l'air reposes sur toute la carte (~170) et ~40 retires (plus de sol)
- Verifie : porte -> fontaine F1_C2b navigable (153 m), sol partout, aucun jour a la bouche ; non verifie : PIE, combat, aspect en jeu
- Sauvegarde avant : D:/Sauvegardes_SoM/Monde_Acte1_avant_mante_2026-12-27

#### Dettes restantes
- Falaises et terrasses autour de la bouche : textures etirees, plateaux anguleux (avec les pentes de la sortie de montagne)

### 27/12/2026 -- MAP-Acte1 : souterrains organiques dans le monde -- VERIF SCRIPT ; test en jeu a faire

#### Souterrains (tunnel, village gnome, Mines, Jewel) -- PIE AUTO PARTIEL
- Plan redessine (Architecture/Souterrains_v2_Plan.svg), grotte generee par Geometry Script (plugin active) ; Outils/organique_souterrain.py + _decor.py (CIBLE 'test' ou 'monde')
- Remplace le greybox de SL_C2_Souterrain ; raccords arene du Gardien et ascenseur des cendres ; relief releve (Outils/releve_souterrain.py)
- Porte de sortie ouest non scellee (Jewel sans BP)

#### Sortie de la montagne -- accepte par Nico "pour le moment"
- Montagne refermee, seule la bouche de l'alcove reste (Outils/sortie_montagne.py : ne pas relancer sur une dalle deja taillee)
- Bug resolu : editeur plante (NumUVs > 0) -> GeometryScript : poser un canal UV avant copy_mesh_to_static_mesh

#### C4a reduit au belvedere -- VERIF SCRIPT ; "ca me semble bien" (Nico)
- C4a = halte (fontaine F_C4a, visible) + belvedere (Boss_Fauve) ; 12 ennemis et raccourci C4a_R1 retires ; sous-niveau SL_C4a_Belvedere
- C4b, C5 et vallees decales de 314 m au sud ; dalles de relief n >= 1024 refaites ; Outils/reduction_c4a.py (usage unique), continent.py mis a jour
- Bug resolu : dalles devenues jouables sans collision (ancien reglage de dalle lointaine garde)
- Gotcha : save_map n'ecrase pas une carte existante ; apres git checkout d'une carte, l'editeur peut garder l'ancienne en memoire

#### Dettes restantes
- Voir Dettes.md, section Acte 1

#### Etat final
Parcours C3 -> belvedere -> C4b -> C5 navigable (script) ; commite. Suite : salle de la Mante + chemin vers C2b en organique.

### 26/12/2026 (nuit) -- ENEMY-Acte1 : mobs, tables, boss -- PIE AUTO OK ; a tester par Nico

#### Placement -- PIE AUTO OK
- C3 / C4a / C4b : bouche-trous remplaces par les mobs cendre / sable (niveaux 14-17, 18-19, 20-22) ; Outils/placement_acte1.py
- 110 points d'apparition controles : tous ont leur ennemi au sol

#### Tables et butin -- PIE AUTO OK
- Bug resolu : InitStats donnait les stats du niveau 1 a tout ennemi au-dessus de sa table (test d'existence de ligne fait une seule fois) -> noms de lignes lus puis testes a chaque tour
- 22 tables DT_Prog_* niveaux 1-25, une par ennemi (Outils/tables_mobs.py) ; lignes deja jouees conservees
- DropID propre a chaque nouveau mob (consommables + fragment, pas de materiau de forge)

#### Boss -- PIE AUTO OK
- BP_Boss_Fauve (niv. 19, C4a, verrouille la fontaine F_C4a), BP_Boss_Artificier (niv. 23, C4b), BP_Boss_Gardien (niv. 9, C2b) : copies de la Mante, declencheur d'arene
- BP_GroundAOE : zone au sol annoncee (bombe facultative), reutilisable
- Fontaine qui reapparait a la mort du Fauve verifiee ; sauvegarde restauree apres les tests

#### Forge -- DONNEES POSEES, non jouees
- Deblocages par boss (Nico) : Gardien = niveau 2 epee / hache ; Jewel = niveau 2 epee 2M / javelot ; Fauve = niveau 2 fouet / arc ; Artificier = niveau 3 epee / hache
- 6 materiaux C3 / C4 ajoutes (drop 20 %), recettes a designer ; Outils/forge_acte1.py

#### Dettes restantes
- Voir Dettes.md, section ENEMY-Acte1

#### Etat final
Tout commite et pousse a la demande de Nico ; test en jeu a faire.

### 26/12/2026 (soir) -- ART bestiaire cendre / sable -- PIE AUTO OK ; placeholders acceptes (Nico)

#### Creatures
- 11 ennemis (BP_Enemy_*) : Braisillon, Calebrasille, Cuirasablon, Dardecendre, Faucharde, FauveObsidienne (boss), GobelinCendre, Grondver, PiafPillard, Artificier (boss), DroneBraise ; sabre et bombe
- Style Seiken vif et chibi ; Artificier en adulte humain ; assets dans Content/Art/Mobs ; carte de test Content/Maps/Test/L_Test_CendreSable
- Bug resolu : Faucharde en miettes (fourrure + pattes fines detruites par la decimation) -> corps lisse, 4 pattes epaisses, rig spider4
- Bug resolu : Piaf a trois becs (TRELLIS) -> casque releve, bec court, sans sac
- Bug resolu : objets avec visage / membres (style creature applique au sabre, a la bombe, au drone) -> consigne objet dediee

#### Dettes restantes
- Placeholders, non verifies en jeu : degats, reaction aux coups, mort, butin (voir Dettes.md)

#### Etat final
Les 11 apparaissent, approchent et attaquent au test automatique.

### 26/12/2026 -- MAP-Acte1 : versions organiques + monde continu -- VERIF SCRIPT ; test en jeu a faire

#### Cartes
- Acte 1 complet en blocs habilles puis refait en versions organiques : C2a, C2b, C3, C4a, desert reduit (C4bR), port reduit (C5) sous Content/Maps/Test
- Monde unique `/Game/Maps/L_Monde_Acte1` + `Monde_Acte1/SL_*` (Outils/continent.py) : un seul terrain, cote decoupee, volcan soude aux Monts, ascenseur interieur puis alcove sur les cendres
- Retours Nico : C3 organique approuve ; bordures, volcan, sortie de montagne, tailles desert / port -> traites dans le monde continu (non revus en jeu)

#### Bugs resolus
- 22 points d'apparition de C3 dupliques dans C4a / C4b / C5 : le script extrayait aussi les appels de mobs ; fix : extraire la fonction seule, acteurs retires
- Tranchees en travers du continent : relief de fond avec une marche de 8 m ; fix : fond lisse, transition continue a l'ouest

#### Dettes restantes
- Souterrains (tunnel, village, Mines) a refaire en organique -> MAP-VillageGnome
- Biomes en bandes, textures repetitives, lumiere unique -> jalon design ; streaming par region + sauvegarde -> SYS
- Test en jeu : ascenseur de l'alcove, navigation ennemie, fluidite

#### Etat final
Monde de l'acte 1 assemble, passages a pied verifies par script ; session de test plus tard.

----

### 25/12/2026 -- MAP-VillageGnome : greybox tunnel / village / Mines + niveau 25 -- VALIDE PIE (lieux et ascenseurs)

#### Greybox L_C2_Region (Outils/greybox_village.py) -- VALIDE PIE
- Arene du Gardien ouverte -> tunnel -> village troglodyte (F5, maisons, forge / arc) -> sortie ouest scellee (Boss_Jewel)
- Mines en 3 etages (-12 / -24 / -36 m) ; salle d'entree = descente + porte R1 (depuis l'etage B) + grand monte-charge (24 m)
- Ascenseur qui descend -> salle du Jewel (-58 m, Jewel Eater x3 sans BP, Fountain_C2_Jewel corrompue) ; pas de fontaine dans les Mines
- Montagne SM_Montagne_C2 regeneree au-dessus des interieurs ; navigation verifiee de l'arene a la salle du Jewel
- Retours Nico traites : rien a ciel ouvert ; raccourcis de meme niveau sans interet ; monte-charge dans la salle d'entree
- Retouche a la main sur la carte apres la derniere reconstruction de navigation : murs au bord du grand monte-charge

#### BP_Shortcut_Lift -- VALIDE PIE
- Bug resolu : heros a travers la plateforme -- cause : acteur sans tick, MoveComponentTo applique apres le mouvement du heros ; fix : Event Tick (2 cm d'ecart max sur les 4 ascenseurs)
- Bug resolu : grand monte-charge bloque -- cause : sol et plafond de la salle d'entree dans le puits ; fix : monte-charge hors de l'emprise
- Invites Monter / Descendre selon le sens reel du trajet

#### Niveau 25 (acte 1) -- NON TESTE
- BP_ProgressionComponent : plafond 25 ; DT_HeroLevel : lignes 11-25 (~54 000 Essence au total)

#### Design
- Plan des cartes de l'acte 1 (Docs/Architecture/Continent_Sud_Plan.md) ; decisions : magie acte 1 reservee a la Pretresse, garcon loup forgeron de fortune, PNJ accompagnateurs mis de cote

#### Dettes restantes
- Alerte VSM non-Nanite ; passage de niveau 11+ a verifier ; materiaux / habillage ; Gardien et Jewel sans BP

#### Etat final
Tout C2 existe en blocs sur L_C2_Region, parcours et ascenseurs valides par Nico.

### Greybox (Outils/greybox_village.py)
- L_C2_Region : fond de l'arene du Gardien ouvert, tunnel, village (F5, maisons, emplacements forge / arc / Gnome), Mines (boucle, F4, coffre provisoire, monte-charge, porte a sens unique, taupes / blobs / loups)
- Montagne SM_Montagne_C2 regeneree (cuvette du village) ; fusion_c2.py non relancee, retouches a la main conservees
- Chemins de navigation verifies de l'arene jusqu'a F4 et aux stations du monte-charge
- Bugs resolus : montagne supprimee en memoire par le filtre d'ouverture (carte non enregistree) -> filtre restreint ; navigation verrouillee apres chargement -> voir Regles_BP ; centre de l'arene hors zone de navigation -> boite elargie
- L_C2_Region (version precedente) validee en jeu par Nico comme suffisante

#### Reprise : tout en souterrain + niveau 25
- Village troglodyte, ascenseur et salle du Jewel (Jewel Eater x3, sans BP), sortie ouest scellee ; montagne recouvrant tout l'interieur ; navigation verifiee jusqu'a la salle du Jewel
- BP_ProgressionComponent : plafond 25 ; DT_HeroLevel : lignes 11-25 ; compile OK, PIE non teste
- Plan des cartes de l'acte 1 : Docs/Architecture/Continent_Sud_Plan.md

#### Mines refaites (retour Nico : raccourcis sans interet, tout au meme niveau)
- 3 etages + salle du Jewel dessous ; porte a mi-parcours et grand monte-charge de 36 m vers le village ; fontaine des Mines retiree
- Navigation verifiee de bout en bout, PIE non teste ; invites du grand monte-charge inversees (acteur en bas)

- Retour Nico : grand monte-charge deplace dans la salle d'entree (plus de 2e entree au village) ; fontaine Fountain_C2_Jewel (RequiredBossID Boss_Jewel) ; navigation verifiee, PIE non teste

- Bug resolu : heros a travers les ascenseurs -- cause 1 : acteur BP_Shortcut_Lift sans tick (fix : Event Tick) ; cause 2 : sol/plafond de la salle d'entree en travers du puits du grand monte-charge (fix : monte-charge hors de la salle) ; invites Monter/Descendre selon le sens reel ; PIE scripte 4 ascenseurs, a valider par Nico

#### Dettes restantes
- Carte de test L_C2c_Greybox sans navigation ; materiaux / habillage

#### Etat final
Tout C2 existe en blocs sur L_C2_Region ; a parcourir en jeu.

### 25/12/2026 -- ENEMY-Mountain + fusion C2a / C2b (L_C2_Region) -- PIE AUTO OK ; validation en jeu a faire

#### Mobs de la montagne -- PIE AUTO OK
- BP_Enemy_Loup (morsure, bond, hurlement de meute), BP_Enemy_Blob (saut, crachat, dedoublement a 50 % PV ; clone sans essence ni butin), BP_Enemy_Taupe (double griffe, jet de terre, roulade, poise)
- BP_AttackMoveComponent (bond et charge reutilisables), ABP / montages dans Art/Mobs, DT_Prog_Loup / Blob / Taupe, materiaux Mat_CrocLoup / GeleeBlob / GriffeTaupe + lignes DT_EnemyDrops
- Spawners de test dans L_MobsTest ; butin non verifie en jeu

#### Greybox C2b
- Trous du chemin combles (raccords plats), props au sol en bosquets, falaises sans blocs suspendus, props V2 par petites touches, vrais mobs
- Bug resolu : trous au bord des paliers (bout de pan carre contre disque) ; blocs suspendus (tranche sautee puis empilement repris)

#### Carte fusionnee /Game/Maps/L_C2_Region (Outils/fusion_c2.py ; la relancer ecrase les retouches a la main)
- Tunnel en lacets de la sortie de la Mante (-30 m) au pre de C2b (+6 m) ; plaine SM_Plaine_C2 ; montagne SM_Montagne_C2 generee autour du trace
- Retour Nico (1er essai) : C2b en contrebas, montagne 2 km derriere -> corrige ; "pas mal"
- Bug resolu : navmesh absent apres generation par script -> recharger la carte, RebuildNavigation, verifier les chemins avant d'enregistrer
- Scripts : sols, passages, chemin de navigation sortie Mante -> pre OK ; montee non parcourue en jeu

#### Dettes restantes
- Materiaux montagne / falaises / prairie (session design), porte apres la Mante, sauvegarde / mort sur la nouvelle carte, Loup alpha (voir Dettes.md)

#### Etat final
C2a et C2b reunis sur une carte, mobs de C2b jouables ; a valider en jeu.

### 25/12/2026 -- MAP-Mountain : greybox de test C2b + SYS-ShortcutLift -- PIE AUTO OK ; premier draft VALIDE (Nico)

#### Carte /Game/Maps/Test/L_C2b_Greybox (autonome, pas encore dans la carte C2 globale)
- Generee par Outils/greybox_c2b.py (relancer = carte refaite de zero, retouches a la main perdues)
- ~1030 m de chemin : approche a plat en prairie (~290 m), gorge, ravin, pont-levis, corniches, carriere, parvis, arene de boss de 36 m a l'entree de la grotte
- F1 au debut de la prairie ; 31 ennemis (Lapyn / Dardelle au depart, ensuite Lapyn et Sporgnon provisoires avec le modele fige du loup / blob / taupe) ; Boss2 = modele fige
- R1 pont-levis ; R2 monte-charge vertical rive haute <-> balcon de la carriere ; R3 nacelle parvis <-> clairiere de la prairie
- Falaises provisoires : Outils/mesh_falaise.py -> /Game/Art/Greybox (SM_Greybox_Falaise_A/B, M_Greybox_Falaise)

#### SYS-ShortcutLift (BP_Shortcut_Lift, enfant de BP_Shortcut_Base)
- Active depuis le haut, puis plateforme utilisable des deux stations (partir / appeler) ; bloqueurs invisibles quand la plateforme est absente
- R2 ~6 s ; R3 a 22 m/s (~9 s)
- Retours Nico : camera OK globalement, vitesse R3 bonne

#### Tests
- PIE par script : chemins (sol, marches, obstacles), apparition des ennemis, activation + trajets + appel des ascenseurs
- Non rejoue apres le passage de R3 a 22 m/s ; mort pendant un trajet et "Reprendre" non testes

#### Dettes restantes
- Barrieres de station visibles, props a affiner, mobs C2b jouables (voir Dettes.md)

#### Etat final
Premier draft de C2b jouable ; a affiner avant integration a la carte C2 globale.

### 24/12/2026 -- MAP-Mountain : plan du pied des monts (C2b) -- DESIGN (valide Nico)

#### Carte (Architecture/Zones_C2b_Plans.md + Zones_C2b_Plan.svg)
- Plus grande que C2a, +60 m : pres, gorge sinueuse, ravin + pont-levis, corniches, carriere, grotte
- Une seule fontaine (F1, arrivee) ; F2 supprimee
- R1 pont-levis ; R2 monte-charge tete du pont <-> debut de carriere ; R3 nacelle gorge <-> fin de carriere (manivelle)
- Loup alpha facultatif : mort definitive, lache la manivelle et un croc pour la Hache
- Niche des corniches : coffre d'equipement -> nouveau jalon SYS-Equipment (a designer)

#### Dettes restantes (si applicable)
- Destination de la grotte (Mines ou village) : a decider

#### Etat final
Plan pret pour le greybox ; aucun asset modifie.

### 24/12/2026 -- ENEMY-MiniBoss : Grand Lapyn (facultatif, haut de L_C2a_VillageExit) -- VALIDE (Nico, "ca me semble bien")

#### Ennemi
- BP_Enemy_GrandLapyn (enfant de BP_Enemy_Lapyn, x3) + BP_EnemyPatternComponent / BT_Enemy_Patterns ; DT_Prog_GrandLapyn niveau 5 (140 PV, Attaque 12, 150 Essence)
- Croc (0-300) : degats au contact reduits par la garde, poison applique meme si bloque ; l'invincibilite de la roulade l'evite
- Saut (250-1200) : bond sur le heros, onde a l'atterrissage, imblocable, a esquiver
- Mort definitive sauvegardee (MiniBoss_GrandLapyn), "Croc venimeux" (Mat_CrocVenimeux, epee niveau 5) direct dans l'inventaire
- Remplace Spawn_MiniBossFacultatif_PLACEHOLDER (qui faisait apparaitre un Sporgnon niveau 4)
- Bug resolu : saut trop court -> GravityScale 2.5 et freinage en l'air herites ; montee calculee avec GetGravityZ, freinage mis a 0 sur cet ennemi

#### Tests
- PIE par script : morsure avec / sans garde, poison, saut 4 directions + esquive, mort + butin, remise a zero (appel direct), enchainement par l'IA

#### Dettes restantes
- Le mini-boss reste parfois fige -> jalon reactions mobs / boss
- Saut du Boss1 probablement trop court (meme calcul, non mesure) -> ENEMY-

#### Etat final
C2a a son mini-boss facultatif ; pas de son ni d'effet visuel dedie.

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

### 23/12/2026 -- UI-InteractPrompt : invite contextuelle standard -- VALIDE (Nico)
- BPI_Interactable : + GetInteractPrompt(Instigator) -> Prompt (Text ; vide = non interactif).
- BP_InteractionComponent (nouveau, sur le heros) : cible unique (la plus proche, bonus devant), invite "[E]  verbe" au-dessus (UI_PickupPrompt), masquee si curseur visible ou pause.
- PC : IA_Interact Started -> TryInteract (avant : Triggered sur tous les overlaps).
- Verbes : Ramasser, Activer / Se reposer, Ouvrir, Faire ebouler, Examiner (raccourci cote bloque), rien si deja ouvert.
- BP_ItemDrop : composant Prompt et overlaps retires.
- Absorbe UI-InteractPriority.

### 23/12/2026 -- SYS-ShortcutRockfall : eboulis a la place de l'echelle (C2a habillee) -- VALIDE (Nico)
- BP_Shortcut_Rockfall (enfant de BP_Shortcut_Base) : DoorMesh = bloqueur invisible, 3 amas SM_Prop_AmasPierres ; PlayOpen / ApplyOpenedInstant surcharges ; base inchangee.
- L_C2a_VillageExit_Habille : echelle retiree, pente fixe (Pente_Eboulis, 34 deg), ShortcutID Shortcut_C2a_Z2_Rockfall ; L_C2a_VillageExit inchangee.
- Test PIE par script : ferme = bloque depuis le bas, pas d'ouverture de ce cote ; ouverture depuis le haut puis montee complete.
- Gotcha : PIE sur la map habillee charge Slot_1 ; un Interact de test y ecrit (AutoSave).
- Suite : UI-InteractPrompt (invite contextuelle standard, design valide 23/12).

### 22/12/2026 -- SYS-WeaponData : visuel et boite de frappe des armes dans DT_Weapons -- VALIDE (Nico)
- FWeaponData : colonnes ajoutees VisualMesh (StaticMesh), GripOffset, HitBoxCenter, HitBoxExtent.
- DT_Weapons : Sword_01 = SM_Arme_EpeeBronze1M, 2HSword_01 = SM_Arme_Epee2M, Axe_01 = SM_Hache1H (GripOffset 16) ; Dagger_01 vide.
- BP_Weapon_Base : Construction Script applique la ligne et remet a zero WeaponMesh (position / rotation heritees des BP enfants).
- BP_SoM_HeroCharacter.EquipWeapon : socket lu dans DT_Weapons.Socket.
- L_C2a_VillageExit_Habille : deux ramassages de test (2H, hache) devant PlayerStart_F1, dossier Outliner Test_Armes.
- Bug resolu : epee courte et hache decalees de 30 cm -> cause : position relative de WeaponMesh posee par le BP enfant -> fix : remise a zero dans la base.
- Allonge de l'epee courte : environ 168 cm -> 90 cm (boite calee sur le nouveau visuel).
- Positions des armes en main : a affiner avec le modele final du heros.

### 22/12/2026 -- Heros : doigts riggues et prise d'arme -- VALIDE (Nico, editeur)
- SK_Hero passe a 56 os (15 os de doigts par main, noms Manny) : t07_06_doigts.py (ajoute a chaine_hero.sh), chaines de doigts dans IK_SK_Hero et RTG_Manny_To_Hero.
- HandGrip_R regle a la main par Nico avec SM_Arme_EpeeBronze1M.
- Constat (armes) : visuel fixe dans chaque BP_Weapon_*, DT_Weapons.Mesh / Socket non utilises ; boite de l'epee calee sur le Knight Sword (62-168 cm) ; 2H et hache a revoir avec le nouveau HandGrip_R.
- Dettes restantes : annulaire / auriculaire soudes par endroits sur le maillage -> ANIM-Pass1-Hero.

### 22/12/2026 -- Heros : squelette et retargeter corriges -- VALIDE (Nico, apercu des animations) ; a tester en PIE
- Retour de Nico : decalage de la tete / des epaules sur les poses, corps deforme.
- Bug corrige : epaules a 27 cm (Manny 36) et colonne le long de l'avant du corps -> cause : mesures de t07_02_squelette.py -> fix : reperes `epaule_x` 0.18 et `axe_centre` (ajoutes par chaine_hero.sh), skin refait, SK_Hero reimporte.
- Bug corrige : bras vrilles de 11 a 17 deg -> RTG_Manny_To_Hero realigne (torsion 0 ; buste, cou et tete sans decalage).
- Modele Rodin v1 essaye puis retire (chaine_rodin.sh non commitee). Essai des doigts sur une copie dans Content/_Tests/Doigts (non commite).
- Dettes restantes : ecart de 6 deg sur la direction des bras ; RTG Kimodo -> Manny (test) garde une torsion d'environ 25 deg -> ANIM-Pass1-Hero.

### 22/12/2026 -- MAP-VillageExit-Plaine : habillage "plaine aeree" de la copie Habille -- TESTE (Nico) ; report dans l'original reporte a plus tard
- Retour de Nico sur l'habillage du 21/12 : trop charge (surtout le chemin principal), vide hors zone ; demande : terrain visible inaccessible, montagne de Gnome a l'horizon, chemin continu, bordure discrete, pas de chute hors limites.
- L_C2a_VillageExit_Habille : PCG desactive ; terrain vallonne + montagne (GeometryScript, sans collision, /Game/Art/Horizon), brume ; decor clairseme ; chemin en terre F1 -> F2 (tous les Greybox/Sols en herbe) ; bordure le long des murs ; 13 barrieres invisibles ajoutees (controle par balayage, pas de test PIE).
- Bug resolu : plantage editeur (assert NumUVs > 0) -> mesh GeometryScript cree sans UV -> uv0 ajoutes.
- Scripts relancables : Art/Pipeline/auto/ue/mk_plaine.py puis mk_chemin.py. Original L_C2a_VillageExit intact.

### 22/12/2026 -- Bouton "Utiliser" dans la page Objets -- VALIDE (Nico)
- UI_ItemRow : Btn_Use (consommables portes) -> OnUse ; UI_Pg_Items : BP_QuickUseComponent.UseItem (meme point d'usage que le radial), message Txt_Msg.
- Bug corrige : Fragment d'Essence consomme sans effet -> cause : EssenceGain absent d'ApplyItemEffect -> fix : ajoute (radial et menu).

### 22/12/2026 -- Lisibilite page Objets et radial Objets -- VALIDE (Nico, commit demande)
- Page Objets : noms et quantites fonces.
- Radial : quantite sur chaque case (onglet Objets) ; texte central agrandi (Roboto, police propre au radial, DT_HUD_RichTextStyle inchange) ; "Quantite" retiree du centre.

### 22/12/2026 -- Retours de playtest : butin, ramassage, onglets Objets, spores -- VALIDE (Nico)
- Butin : un seul tirage par ennemi (RollDrops), chaque ligne de DT_EnemyDrops garde sa chance.
- Ramassage : BP_ItemDrop implemente BPI_Interactable ; texte "Ramasser" (UI_PickupPrompt) a portee ; plus de ramassage au contact.
- Page Objets : onglets Tous / Consommables / Composants / Quete (filtre sur DT_Item.Category), "Aucun objet" si vide.
- Sporgnon : spores cooldown 6 -> 12 s, portee 230-600 -> 230-450.
- Page Objets : descriptions foncees (UI_ItemRow).

### 22/12/2026 -- SYS-LevelUp + SYS-FountainTravel + SYS-ZoneLevel (reste) + menu Personnage -- VALIDE (Nico)

#### SYS-LevelUp
- BP_ProgressionComponent (heros, BPI_Saveable) : LevelUp (point d'entree unique), RefreshStats (stats derivees), ApplyDefense ; DT_HeroLevel 1-10 (cout 50 x N^1.8) ; 2 points par niveau (+5 PV / Endurance / Mana, +1 Attaque / Defense).
- Nouvelle stat Defense (base 5) : seule la part au-dessus de 5 reduit les degats recus. Magie / Resistance / Vitesse non proposees (aucun effet).
- Menu de fontaine -> UI_LevelUp, en deux temps (retour de Nico) : "Monter au niveau N" (LevelUp : Essence, gains automatiques affiches, +2 points en reserve, repos) puis repartition (SpendPoints, "Valider les points") ; UnspentPoints sauvegarde. Le bouton "Monter de niveau" du menu de fontaine vaut repos des le clic (retour de Nico).
- Page Statistiques du menu : ajout Niveau (+ points en reserve), Attaque, Defense, Critique.
- Menu : page Resume (UI_Pg_Home) supprimee, ouverture sur l'onglet "Personnage" qui reprend tout (arme, deite) ; LB / RB actifs des l'ouverture.
- Bug corrige : Retour depuis un onglet fermait le menu (et ne faisait rien depuis la liste) -> cause : fermeture branchee dans la meme condition que ShowHome (HandleBack) -> fix : branche else.
- Bug corrige : Essence du heros jamais sauvegardee -> cause : SaveData / LoadData sur l'AttributeSet (pas un composant) -> fix : ecriture / lecture par BP_ProgressionComponent.

#### SYS-FountainTravel
- DT_Fountains (region, nom) ; GameMode.TravelToFountain (refus si un ennemi a HasAggro ; voyage = repos) ; UI_FountainTravel + UI_TravelRow.
- Save chargee a chaque entree de carte ; SaveGame.LastFountainMap : le heros n'est deplace que si sa fontaine est sur la carte, et une autosave ne remplace plus le point de reprise par une fontaine d'une autre carte.
- Arrivee (voyage, mort, chargement) : heros et camera tournes vers la fontaine (avant : camera ecrasee contre le heros).

#### SYS-ZoneLevel (reste)
- EssenceDrop = cout du niveau / 12 : standard 4 / 15 / 30, Lapyn (x0.55) 2 / 8 / 17. Boss1 inchange (500).
- Garde : absorption selon niveau heros - niveau attaquant (BP_BlockComponent.GetLevelDelta ; HeroLevel provisoire supprime).

#### Tests PIE auto (L_C2a_VillageExit_Habille, save restauree)
- Niveaux achetes, refus sans Essence, rechargement identique ; voyage, refus en combat, entree de carte (meme / autre carte) ; delta de niveau et degats.
- Non testes : mort puis reapparition, Reprendre depuis le menu principal, manette.

### 22/12/2026 -- ART-Fontaines : fontaine corrompue / sacree + transition d'activation -- VALIDE (Nico)

#### Assets
- `SM_Prop_FontaineCorrompue` / `SM_Prop_FontaineSacree` (images de Nico, Qwen + TRELLIS essai 100, 12 000 tris, 1,50 m), vasques alignees ; `SM_FontaineJets`, `SM_FontaineEclats` ; `M_Fontaine`, `M_FontaineEau`, `M_FontaineEclats` (/Game/Art/Props).
- Bug resolu : corrompue noire -> cause : normales du bake a l'envers (37 %, faces retournees du maillage TRELLIS) -> fix : normale plate + AO relevee (retouche hors `prop_chain.sh`).

#### En jeu -- BP_Fountain_Actor / BP_FountainComponent
- 1re activation : transition 2,5 s (4,5 s jugee trop lente, avance du temps x1,8 au Tick ; veines, front dore, eau, eclats, lumiere violette -> doree) ; rechargement : etat sacre direct (`ShowSacred`).
- Overlap ne change plus la lumiere (dette "remise a 500 bleu" resolue).
- PIE auto L_Boss1Test (interaction par script, save restauree ensuite) : transition complete, fontaine activee. Valide par Nico.

#### Dettes restantes
- Rechargement teste en jeu par Nico (la fontaine reste activee) ; liseret et lumiere discrets en plein jour ; eau stylisee -> Dettes.md

#### Etat final
Toutes les fontaines du jeu ont leur mesh et leur animation d'activation.

### 22/12/2026 -- SYS-WeaponXP : sauvegarde de l'XP + bouton "Charger la derniere sauvegarde" -- VALIDE EN JEU (Nico)

#### Test de Nico
- XP d'arme (anneau HUD + page Armes) : montee OK a l'oeil ; test de sauvegarde / rechargement confirme.

#### Correctif -- XP non ecrite apres un combat
- Bug resolu : un coup ne declenchait aucune sauvegarde (XP perdue en quittant) -> cause : GrantWeaponXP n'appelait pas AutoSave -> fix : timer "FlushSave" de 5 s (pose s'il n'est pas actif) -> GameMode.AutoSave (BP_WeaponProgressComponent).
- PIE auto : fichier .sav inchange juste apres la touche, reecrit 7 s apres.

#### Outil de test -- page Reglages du menu
- UI_Pg_Settings : bouton "Charger la derniere sauvegarde" -> GameMode.LoadGame + ApplyLoadedSave + fermeture du menu ("Aucune sauvegarde" sinon). En PIE direct la save n'est PAS chargee au lancement (seulement via Reprendre au menu principal).

#### Dettes restantes
- Charger avant tout repos en PIE direct : sinon la fontaine ecrase la save avec un etat vierge -> SYS-FountainTravel (chargement a l'entree de carte)
- Bouton a garder ou retirer du jeu final ; navigation manette non testee -> UI-GameMenu

#### Etat final
L'XP d'arme s'ecrit sur disque au plus 5 s apres une touche et se recharge depuis le menu.

### 22/12/2026 -- SYS-WeaponXP + SYS-ZoneLevel (lot SYS de C2a) -- COMPILE, PIE AUTO PARTIEL ; A VALIDER EN JEU PAR NICO

#### SYS-WeaponXP -- PIE AUTO OK (composant) ; coup reel et save NON TESTES
- Nouveau BP_WeaponProgressComponent (sur BP_SoM_HeroCharacter, BPI_Saveable) : WeaponProgress = Map<String WeaponID, FSoM_WeaponProgress{Level, XP}> ; GrantWeaponXP(WeaponID) = unique point d'entree ; GetWeaponXP / GetWeaponLevel ; dispatchers OnWeaponXPChanged / OnWeaponLevelReady ; SaveData / LoadData (champ WeaponProgress ajoute a BP_SaveGame_SoM, LoadData remplace l'etat).
- DT_WeaponXP (niveaux 1-9 : XPBar = 100 x niveau, GainPercent = 9 - niveau) et DT_WeaponXPMult (multiplicateur par arme, 1.0 pour Sword_01, 2HSword_01, Axe_01, Dagger_01) dans /Game/Systems/WeaponProgress/.
- BP_Weapon_Base.WeaponCollisionBox.OnComponentBeginOverlap : GrantWeaponXP(CurrentWeaponID) apres ReceiveDamage (cible qui encaisse seulement ; une fois par cible et par coup grace a TouchedActors).
- Regle : XP plafonnee a 100 % de la barre ; le niveau reste a 1 (la montee est la forge, C2b) ; CurrentWeaponLevel du ComboManager non migre.
- Test PIE auto sur L_C2a_VillageExit_Habille : 3 appels = 8 / 16 / 24 XP (8 % de la barre niveau 1), plafond 100 apres 40 appels, Axe_01 = 8.
- Piege : les appels MCP en parallele se bloquent entre eux (editeur en tache lente) : les enchainer dans un seul execute_python. Piege : AddStructVariable avec conteneur Map donne une cle String.

#### SYS-ZoneLevel -- applique sur L_C2a_VillageExit_Habille (carte sauvegardee)
- DT_ZoneLevels (/Game/Systems/Zones/, struct FSoM_ZoneLevelRow{MinLevel, MaxLevel}) : ZoneA 1-2, ZoneB 2-3, ZoneC 3-3.
- Script Outils/zone_level.py : EnemyLevel de chaque BP_EnemySpawnPoint = round(Min + t x (Max - Min)), t = distance au point d'entree de la zone / distance du spawn le plus lointain ; tag de zone pose sur chaque spawn ; mini-boss non touche (reste a 4). Relancable apres deplacement de spawns.
- Resultat : Lapyn 00-02 = 1, Lapyn 03 = 2 ; Lapyn 04 / 05 + Sporgnon 06 = 2, Sporgnon 07-09 = 3 ; zone C = 3.

#### HUD : essence deplacee, arme ronde + anneau d'XP a 10 segments -- COMPILE, PIE AUTO OK ; A VALIDER A L'OEIL PAR NICO
- UI_HUD_Main : Row_Essence (point lumineux Img_EssenceDot + TextBlock_Essence a sa droite) sous les icones d'etat, dans HUD_Main_VertBox ; a l'ancien emplacement (SizeBox_Weapon 64x64) : Overlay_Weapon = Image_XPRing (anneau) + Image_WeaponIcon (arme ronde).
- Materiaux UI /Game/UI/Materials : M_UI_XPRing10 (parametre Progress 0..1, 10 arcs separes, dore / gris) et M_UI_RoundIcon (parametre Icon, masque circulaire).
- RefreshWeaponWidget : icone = DT_Weapons.Icons de l'arme equipee (images deja utilisees par le radial) ; Progress = GetWeaponXP / XPBar du niveau ; appele au Construct, sur BP_WeaponProgressComponent.OnWeaponXPChanged et sur le nouveau dispatcher BP_ComboManagerComponent.OnWeaponChanged (fin de EquipWeapon).
- Test PIE auto : 5 appels a GrantWeaponXP = Progress 0.40 sur l'anneau, texture Sword_test_icon sur l'icone. Rendu visuel des materiaux non verifie.

#### Page Armes du menu + recalibrage de l'XP d'arme -- COMPILE, PIE AUTO OK ; A VALIDER EN JEU
- Retour de Nico : 3 mobs = 100 % d'XP epee -> DT_WeaponXP.GainPercent divise par ~16 (niveau 1 : 0,48 % de la barre par touche, ~210 touches ; niveau n : (9-n) x 0,06). Valeurs provisoires a regler au playtest.
- DT_GameMenuPages : Weapons FeatureRequired = None (page debloquee des le depart).
- UI_WeaponRow (nouveau, /Game/UI/GameMenu/Pages/) : icone ronde (M_UI_RoundIcon), nom, "Niv. / Puissance / Vitesse", barre d'XP + pourcentage, mention "Equipee". Setup(WeaponID).
- UI_Pg_Weapons : ScrollBox Box_Weapons ; Refresh = une ligne par arme de InventoryComponent.GetWeapons (armes disponibles a cet instant) ; rafraichie sur OnWeaponXPChanged et OnWeaponChanged.
- PIE auto : menu ouvert, 10 touches -> 1 ligne "Epee courte, Niv. 1, XP 4 %, Equipee".
- Non fait : detail des stats par arme, habillage (polices / couleurs a l'oeil), navigation manette dans la liste.

#### Dettes restantes
- Coup reel (arme sur Lapyn) et aller-retour sauvegarde / chargement de WeaponProgress a tester -> SYS-WeaponXP
- Nouvelle arme = nouvelle ligne dans DT_WeaponXPMult -> chaque jalon d'arme
- HeroLevel provisoire de BP_BlockComponent, table EssenceDrop par niveau (Economy_Drops 10.2) -> SYS-LevelUp / SYS-ZoneLevel
- Comportement des mobs aux nouveaux niveaux : non joue -> MAP-

#### Etat final
L'XP d'arme s'accumule et se sauvegarde ; les ennemis de la carte habillee ont des niveaux 1 a 3 par zone.

### 21/12/2026 -- MAP-VillageExit-Test : collisions des props, murs invisibles, navmesh et coupures par zone sur L_C2a_VillageExit_Habille -- VALIDE EN JEU (Nico, 22/12/2026) ; chemins navmesh verifies par script

#### Carte /Game/Maps/Test/L_C2a_VillageExit_Habille (copie ; l'original est intact) -- OK
- Murs gris du greybox (379, tag DressWall) : caches en jeu (set_actor_hidden_in_game), collision BlockAll gardee ; visibles dans l'editeur. Les 379 barrieres invisibles restent. Le tag DressWall est conserve car le PCG s'en sert pour poser la lisiere.
- NavMeshBoundsVolume NavBounds_Map (dossier Navigation) sur toute la carte (environ 198 x 137 m) ; RecastNavMesh-Default, agent par defaut. Chemins verifies avec NavMeshToolset.FindPath : spawns du sol tous relies.
- Rampe Rampe_est_5 : pente 17,4 -> 23 degres, longueur 1334 -> 1024, pied inchange, sommet a (1818, 10669, 398) = dessus de la plateforme ronde. Avant : marche de 93 cm entre la rampe et la plateforme, donc niveau haut hors navmesh (Lapyn_11, mini-boss, Sporgnon 15 / 16).
- Coupures de poursuite par zone : 2 NavModifierVolume en zone NavArea_Null (dossier Navigation) : NavCut_A_B (couloir y = 7000, zone A = Lapyn 00 a 03, zone B = Lapyn 04 / 05 + Sporgnon 06 a 09) et NavCut_B_C_Rampe (milieu de la rampe, zone C = niveau haut). Le heros passe (pas de collision) ; un ennemi ne peut plus calculer de chemin vers une cible de l'autre zone. Verifie : A3 -> B4 et B9 -> C en echec, A -> A3 et B4 -> B9 en succes.
- Spawn de Lapyn deplace par Nico (Spawn_Lapyn_00 en -7050 / 1250) : un seul mob au depart, deux ensuite.

#### PCG /Game/PCG/PCG_SoM_Level -- OK
- Collision BlockAll (body_instance.collision_profile_name + use_default_collision = False + can_ever_affect_navigation) sur SpawnerBig (ArbreVivantA / B : 93) et WRock (RocheGrosse, AmasPierres, Souche : 198) ; buissons, fougeres, herbes, fleurs restent NoCollision (franchissables).
- Il faut cleanup_local(True) puis ExecuteGraphInstance pour que le changement de descripteur soit applique aux instances (une simple regeneration les laisse en NoCollision).

#### Pieges (detail dans MeshTerrain_PCG.md)
- Un NavMeshBoundsVolume neuf ne construit rien tant qu'on n'a pas lance la console RebuildNavigation (0 tuile active sinon).
- spawn_actor_from_class d'EditorLevelLibrary renvoie None pour NavModifierVolume : utiliser EditorActorSubsystem.spawn_actor_from_class.
- Brosse du NavModifierVolume = 200 cm a l'echelle 1 ; l'axe X local suit le yaw : un yaw de 94 sur un couloir qui suit Y rend la coupure parallele au couloir (inefficace), il faut yaw 0 et la fine epaisseur sur Y.
- FindPath renvoie Error pour un point hors navmesh (spawns des Dardelle a z 750) et Fail / partiel pour une ile non reliee.

#### Dettes restantes
- PIE non teste : comportement reel des groupes (poursuite, retour a HomeLocation a la frontiere de zone), collisions des arbres a hauteur du heros -> MAP-
- Zone C : atteinte par la rampe (coupee) et l'echelle ; a ajuster si les mobs du haut doivent pouvoir redescendre -> MAP-
- Rayon d'agent du navmesh = defaut, a comparer a la capsule des ennemis (Lapyn, Sporgnon) -> ENEMY-
- Copie a reporter dans l'original (volumes de navigation inclus) -> MAP-

#### Validation 22/12/2026
- Nico a valide la map en jeu (test PIE) ; la dette PIE est soldee.

#### Etat final
La copie habillee est jouable pour un vrai test : props solides, murs gris invisibles, navmesh construit et 3 zones de poursuite.

### 21/12/2026 -- MAP-VillageExit-Habillage : methode appliquee a une copie du greybox C2a (carte de test) -- VALIDE A L'OEIL (Nico, "pas mal pour du test") ; PIE NON TESTE

#### Carte /Game/Maps/Test/L_C2a_VillageExit_Habille (copie de L_C2a_VillageExit, l'original est intact) -- OK
- Le greybox n'est pas un terrain (98 blocs de sol, 379 murs de 1 m, 379 barrieres invisibles) : PAS de Mesh Terrain, habillage par-dessus sans deplacer la geometrie validee. Reste hors de l'habillage : vide noir derriere les murs, transitions herbe / terre nettes.
- Etiquettes d'acteur (copie seulement) : DressFloor (sols, salles, rampe), DressGrass (sols d'herbe), DressWall (murs de 1 m), KeepClear (19 spawns, 2 fontaines, porte, echelle, PlayerStart).
- Materiaux : sols de moins de 8 m de large (couloirs) = MI_Ground_TerreChemin (60), salles et rampe = MI_Ground_Herbe (38).
- Bug resolu : le sol de terre clignotait au depart (z-fighting) -> cause : 224 paires de blocs de sol coplanaires et superposes, de materiaux differents -> fix : les 60 blocs de terre abaisses de 2 cm (tag DressLowered), l'herbe passe au-dessus dans les salles.
- Arche : Arche_Raccourci1 (SM_Prop_ArcheRuine, echelle 1,4, yaw de la porte + 90, sans collision) encadre BP_Shortcut_Door (porte 3 x 3 m) ; ouverture ajustee a l'oeil sur capture.

#### PCG /Game/PCG/PCG_SoM_Level (volume PCGVolume_Habillage, echelle 103 x 73 x 6) -- OK
- Source des points : World Ray Hit Query avec filtre de tag (Require) : les rayons ne touchent que les blocs etiquetes, donc hauteur = sol reel (niveaux 0 et 4 m), jamais un mur ni une barriere.
- Lisiere : arbres (ArbreVivantA / B) et rochers (RocheGrosse, AmasPierres, Souche) sur le sommet des murs (DressWall), abaisses de 100 cm = au niveau du sol, cachent le mur ; 93 arbres, 198 pierres / souches.
- Tas sur l'herbe seulement (DressGrass), un bruit FBM par type : buissons + fougeres (315), herbes hautes (1 209), fleurs (447) ; filler clairseme sur tous les sols. Total 2 262 instances.
- Exclusion : Get Actor Data (tag KeepClear, GetSinglePoint) -> Extents Modifier 400 / 400 / 2000 -> Difference ; distance mini mesuree a un point KeepClear : 363 cm.
- Hauteur mesuree : les 345 petits props du premier essai etaient exactement au niveau du sol ; les gros, enfonces de 1 m dans la ligne des murs (voulu).

#### Pieges (detail dans MeshTerrain_PCG.md et Regles_BP.md)
- unreal.Rotator(a, b, c) = (roll, pitch, yaw) : Rotator(0, yaw, 0) couche l'objet ; affecter .roll / .pitch / .yaw par champs.
- Les barrieres invisibles se voient dans l'editeur : set_is_temporarily_hidden_in_editor pour les captures (non sauvegarde).
- Surface Sampler : la grille suit les extents des points (extents 250 = un point tous les 5 m) ; un seuil de bruit eleve donne peu de tas (0,62 -> 39 buissons, 0,45 -> 234).
- Lire GetNodeDataView relance la generation du graphe (inspection activee).

#### Dettes restantes
- Taille des arbres de lisiere a verifier a hauteur du heros (PIE) ; vide derriere les murs, jonctions herbe / terre, vue F1 -> F2 masquee par la lisiere ? -> MAP- habillage
- Copie de la carte : a reporter dans l'original une fois l'habillage valide ; marquages et abaissement de 2 cm a rejouer -> MAP-
- Navmesh et collision des props non testes (PIE) -> MAP-

#### Etat final
Copie habillee du greybox C2a (sols herbe / terre, lisiere d'arbres et de pierres, tas de buissons, d'herbes et de fleurs, arche du raccourci 1) ; aucun BP touche ; l'original intact.

### 21/12/2026 -- MAP-MeshTerrainTest : Mesh Terrain + dressing PCG + chemin en terre (carte de test) -- VALIDE A L'OEIL (Nico, editeur) ; PIE NON TESTE

#### Plugins experimentaux -- OK
- SoM_250617.uproject : MeshPartition, MeshTerrainMode, PCGBiomeCore, PCGBiomeSample, PCGMeshPartitionInterop (Engine/Plugins/Experimental, 5.9) ; PCG, PCGToolset, Landmass deja actifs. Un asset sauve avec eux reste illisible en 5.7 (deja vrai depuis la migration 5.9).
- Avertissement editeur « MeshPartition: the transformer pipeline is temporarily disabled » : cause non trouvee dans le log, sans effet visible.

#### Carte /Game/Maps/Test/L_Test_MeshTerrain -- OK
- Terrain MeshPartition 60 x 60 m (MPD_SoM, copie de MPD_Default) + relief NoiseModifier FBM (800 cm) + chemin SplineModifier (71 m, creuse et ecrit le canal Red).
- Materiau /Game/Art/Ground/M_Ground_Blend : herbe / terre melangees par le canal Red (ChannelSample) ; UV monde comme M_Ground_Tile.
- PCG /Game/PCG/PCG_SoM_Scatter : 2 branches (gros : arbres, souche, roche, amas ; petits : buisson, fougere, fleurs, herbe haute), bosquets par bruit FBM, anti-chevauchement, rotation / echelle aleatoires, couloir d'exclusion autour du chemin. Resultat : 187 instances, 0 dans le couloir, ecart prop / sol de -6 a +8 cm. PCG_SoM_Test = premier essai, a supprimer.
- Recette complete, acteurs et gotchas : Docs/Architecture/MeshTerrain_PCG.md.

#### Bugs resolus / pieges (detail dans MeshTerrain_PCG.md)
- Props dans le chemin malgre l'exclusion (32 sur 219) : la Difference PCG ne retirait que les points a +-50 cm de z = 0 (plan de la surface) -> extents z allonges avant la difference, restaures apres.
- Dressing sans clairieres : Spatial Noise Perlin2D renvoyait une constante (0,518) -> FractionalBrownian2D.

#### Dettes restantes
- Herbe repetitive (damier), bords francs, relief et taille des arbres a calibrer (PIE avec le heros) -> ART- sols / MAP-
- Methode non appliquee a une vraie map (L_C2a_VillageExit, en copie) ; navmesh et collision non testes -> MAP-

#### Etat final
Carte de test avec terrain sculpte, chemin en terre et props poses par PCG hors du chemin ; methode documentee ; aucun BP ni systeme de gameplay touche.

### 21/12/2026 -- ART-Nuit : props C2, armes, 3 mobs + boss, sols (generation locale, import UE, 2 cartes de test) -- A VALIDER EN JEU PAR NICO

#### Generation de nuit (ComfyUI Qwen-Image-Edit + TRELLIS.2 + juge Ollama) -- OK
- 41 specs (`Art/Pipeline/auto/night/make_specs.py`, runner reprenable `run_night.sh`) : 32 props C2, 6 armes (epee bronze 1M, epee 2M, fouet, arc, javelot abime, hache 2M), mobs Chobin Hood et Lullabud, boss Jewel Eater. 40/41 jugees OK (Dalle gravee "a regarder"). Refs mobs = les 3 captures du 21/12.
- Garde-fous : `auto_gen.py` juge les objets (`kind` != creature : plus de comptage de pattes) ; le script a ete tue une fois par manque de memoire Windows -> relance (reprise par done.flag).

#### Chaine statique props / armes -- OK
- `prop_chain.sh Nom H tris [res] [minv]` : glb -> nettoyage high/low -> UV -> bake 1024 -> materiau -> `SM_<Nom>.fbx` + T_BC/N/ORM ; `batch_static.py` : 37/37 OK ; import UE `ue/import_static.py` (props -> /Game/Art/Props, armes -> /Game/Art/Weapons, MI sous M_Master_PBR).
- Fleche projectile separee : `SM_Arme_Fleche` (22 polys, 0,56 m, `Source/Arme_Fleche/`).

#### Mobs : nettoyage + rig + animations + import UE -- OK (BP / ABP non faits)
- Chobin Hood (1 m, 9000 tris, 7 clips dont Attack_Shoot, evenement `fleche_tir` f25) ; Lullabud (0,9 m, 4 clips, `morsure_impact` f25, `impact_sol`) ; Jewel Eater (1,6 m, 14000 tris, 6 clips, `griffe_impact` f27 ; Walk/Run non juges visuellement).
- Nouveau canal `gonfle` (echelle uniforme d'os) dans `Art/Pipeline/Blender/anim_build.py` : la tete du Lullabud grossit a l'attaque.
- Chobin Hood : la fleche etait cuite dans le mesh -> `t02b_retirer_fleche.py` (ajustement RANSAC de la hampe, suppression dans high ET low) puis projectile separe.
- Assets : `/Game/Art/Mobs/{ChobinHood,Lullabud,JewelEater}/`.

#### Cartes de test -- A VALIDER EN JEU
- `L_Test_Bestiaire` : zones 7 (Chobin Hood), 8 (Lullabud), 9 (Jewel Eater) ajoutees sans rien detruire (`ue/mk_level_add.py`).
- `L_Test_Props_C2` (/Game/Maps/Test/) : 32 props en 4 rangees avec etiquettes, collision complexe, PlayerStart (-700,-300,100) (`ue/mk_level_props.py`) ; sol herbe, chemin de terre, place pavee, zone d'herbe fleurie.

#### Sols C2 -- OK (rendu vu en editeur)
- 4 textures seamless (Qwen vue de dessus + raccord des bords par fondu 2 passes, `night/ground_gen.py`) : Herbe, HerbeFleurie, TerreChemin, Pierre ; `/Game/Art/Ground/` : `M_Ground_Tile` (UV alignees sur le monde, parametres TileSize / Tint / Roughness) + `MI_Ground_*` (`ue/mk_ground.py`).
- Landscape a couches et chemins en spline : non faits (decision Nico : pas pour l'instant).

#### Bugs resolus
- Pilier brise et Arbre vivant B "casses" : mesh TRELLIS a faces fines / retournees, Blender les affiche des 2 cotes, UE cachait l'envers -> materiau en double face (`two_sided` sur la MI).
- Arbre vivant A (feuillage en eclats sombres, non reparable par normales radiales ni double face) : regenere avec un prompt "houppier rond lisse" (ancienne version dans `Art/Source/Prop_ArbreVivantA_old/`) ; `canopy_normals.py` reste comme outil.
- execute_python : `exec(src)` donne un SyntaxError -> lire en utf-8-sig, remplacer CRLF par LF et passer par `exec(compile(src, nom, "exec"), g)`.

#### Dettes restantes
- Defauts connus : Dalle gravee 2,2 m (H applique a un objet plat), RocheMousse / RocheMoyenne trop grosses et plates, BuissonB 13k tris, museau en bec du Jewel Eater, flammes Brasero / TorchePied = carte noire (-> effet Niagara), ArbreVivantB pale ; sol herbe vif et un peu repetitif, bords nets sans transition.
- Mobs sans BP / ABP / AnimNotify (fleche_tir, morsure_impact, griffe_impact, impact_sol) -> ENEMY-Mountain, ENEMY-Boss2 ; fouet et arc (jalon dedie) a decider.

#### Etat final
Props, armes (importees, non placees), 3 mobs animes et 4 sols sont dans le projet et visibles sur deux cartes de test ; rien n'est branche cote gameplay.

### 21/12/2026 -- SYS-EssenceDrop (Essence lachee a la mort persistee) + correctif respawn a la fontaine -- PIE AUTO OK, VALIDE EN JEU (Nico, 21/12/2026)

#### Persistance du drop d'Essence -- VALIDE EN JEU
- BP_WorldStateComponent : PendingEssenceAmount (int64), PendingEssenceMap (Name), PendingEssenceLocation (Vector) ; SetEssenceDrop(Amount, MapName, DropLocation) = seul point d'ecriture (remplace TOUJOURS le drop precedent, meme a 0) ; ClearEssenceDrop ; SaveData / LoadData vers BP_SaveGame_SoM.DroppedEssenceAmount / DroppedEssenceMap (champ Name CREE) / DroppedEssenceLocation (champs Amount et Location existaient, jamais ecrits).
- BP_SoM_GameMode : GetEssenceDropSpot(HeroLocation) -> DropSpot (line trace vers le bas sur 50 m, canal Visibility ; pas de sol -> LastFountainTransform) ; RespawnPendingEssenceDrop (detruit les BP_EssenceDrop existants puis recree celui de la carte courante si montant > 0) appelee par OnHeroDied et en fin d'ApplyLoadedSave (Continue).
- BP_SoM_PlayerController.OnHeroDied : plus de SpawnActor direct ; SetEssenceDrop(Essence, GetCurrentLevelName, spot + 100 en Z), Essence a 0, RespawnPendingEssenceDrop ; l'AutoSave de RespawnAtLastFountain persiste le tout.
- BP_EssenceDrop : a la recuperation, WorldState.ClearEssenceDrop + GameMode.AutoSave + destruction ; 3 PrintString de debug retires.
- Mort dans l'arene d'un boss : le drop reste a l'endroit de la mort (decision Nico : comme Dark Souls, pas de repli a l'entree ; l'arene n'a ni porte ni verrou).

#### Bug trouve par Nico et corrige : heros bloque apres le respawn a la fontaine
- Symptome : a la 2e mort le heros reapparait et ne bouge plus. Cause : RespawnAtLastFountain et ApplyLoadedSave posaient le heros a l'ORIGINE de l'acteur fontaine, au niveau du sol (z = 0 sur L_C2a_VillageExit) -> capsule a moitie enfoncee. Code d'avant le jalon, revele par la nouvelle carte. Sans save (respawn au PlayerStart, z = 92) le bug n'apparait pas.
- Fix : position de la fontaine + demi-hauteur de la capsule + 5 (valable quel que soit le z de la fontaine : F2 est a z = 400).

#### Tests PIE auto (L_C2a_VillageExit)
- Mort via OnHeroDied : drop de 750 a l'endroit de la mort, Essence heros 0, WorldState rempli (carte L_C2a_VillageExit). 2e mort ailleurs (40) : UN seul drop, de 40, au nouvel endroit. SaveData -> LoadData sur un SaveGame en memoire : drop recree au meme endroit. Recuperation : Essence 40, WorldState vide, aucun drop.
- Mort par le vrai chemin (BPI_TakeDamage.ReceiveDamage) avec fontaine activee : avant le fix heros a z = 0 et immobile (IA_Move sans effet) ; apres le fix z = 92, il avance apres chaque mort.
- Pieges de test : ActivateFountain et les AutoSave ecrasent Saved/SaveGames/Slot_1.sav -> copie avant, restauration apres (sha256 identique) ; un ApplyInput lance pendant un execute_python long fausse la mesure.

#### Dettes restantes
- Changement de carte : CurrentSaveGame vit dans le GameMode (perdu au changement de niveau) -> SYS-FountainTravel doit recharger la save a l'entree de carte puis appeler RespawnPendingEssenceDrop.
- Une mort avec 0 Essence remplace quand meme le drop (comme Dark Souls) ; mort dans le vide (repli sur la fontaine) non testee en jeu.

#### Etat final
SYS-EssenceDrop complet : l'Essence lachee survit a la mort suivante (remplacee), a la sortie du jeu et au Continue ; le respawn a la fontaine ne bloque plus le heros.

### 20/12/2026 -- MAP-VillageExit (greybox C2a) + SYS-ShortcutLadder -- PIE AUTO OK, A VALIDER EN JEU PAR NICO

#### Schema de Nico (schema_c2a.png) -> niveau /Game/Maps/L_C2a_VillageExit
- Le schema de Nico remplace les plans papier de Zones_C2a_Plans.md (une seule map, 2 fontaines, pas d'arene) : F1 = depart (equivalent sortie du village), F2 = sortie en haut a gauche (deviendra la F1 de la zone Mantis : fontaine qui s'ecroule avec le heros et la Pretresse). Hache 1H : dans le couloir de la Mante, pas ici. Mini-boss facultatif = ennemi dedie a creer (ENEMY-), placeholder = spawn Sporgnon niv 4.
- Boucle autour d'un massif : F1 -> sud (salle Lapyn) -> couloir bas -> salle sud-est -> flanc est (rampe 17 deg, +4 m) -> mob / mini-boss -> couloir nord -> pack de mobs -> F2. Raccourci 1 (porte, Shortcut_C2a_Z1_Barre) : couloir F1 -> flanc est, s'ouvre cote est. Raccourci 2 (echelle, Shortcut_C2a_Z2_Echelle) : falaise de 4 m entre F1 et le couloir nord, s'ouvre cote haut. Aucun ne s'ouvre depuis F1.
- Mobs (19 BP_EnemySpawnPoint) : Lapyn au sud (niv 1-2), Sporgnon au milieu (niv 2), Dardelle + moins de Lapyn en hauteur (niv 3), pack Sporgnon/Dardelle devant F2.
- Geometrie generee par script Python (echelle 9 cm/pixel du schema, couloirs 6,5 m, salles 20-36 m, murs de 4 m x 19 m) : 98 sols/rampes/salles + 369 murs, dossiers Greybox/* ; acteurs de jeu dans Gameplay/*. IDs : Fountain_C2a_Depart, Fountain_C2a_Fosse (provisoire).

#### SYS-ShortcutLadder
- BP_Shortcut_Base : + OpenedOffset (Vector) et OpenedRotation (Rotator), appliques dans PlayOpen et ApplyOpenedInstant (defauts nuls : la porte est inchangee). BP_Shortcut_Ladder (enfant) : plan 6,2 x 4 m replie contre la falaise (pose dans UserConstructionScript), se deplie en rampe de 40 deg ; OpenedOffset (-238, 0, -350), OpenedRotation pitch 40. Evenements par defaut du Blueprint (BeginPlay, Tick, overlap) supprimes de l'enfant : ils masquaient ceux de la base. Fiche : Docs/Blueprints/BP_Shortcut.md.

#### Tests PIE auto (niveau L_C2a_VillageExit)
- Heros a F1, 19 ennemis crees. Porte : cote ouest reste fermee, cote est s'ouvre (Z 150 -> 470). Echelle : cote bas reste fermee, cote haut s'ouvre (plan -238/-200, pitch 40).
- Bug trouve et corrige : modifier le DoorMesh du BP enfant via SubobjectDataSubsystem a ecrit dans le template de la BASE (la porte a pris la pose de l'echelle) ; base restauree (0,0,150 ; scale 0.2/3/3), pose de l'echelle deplacee dans son UserConstructionScript.
- Retour de Nico (20/12/2026) : tout ok sauf l'echelle non praticable une fois depliee -> cause : PlayOpen / ApplyOpenedInstant coupaient la collision (logique de la porte) ; ajout de BP_Shortcut_Base.bKeepCollisionWhenOpen (vrai sur l'echelle). Murs abaisses (4 m x 19 m -> sol local + 2,5 m puis + 1 m (2e retour de Nico : voir au-dessus sans pouvoir sauter par-dessus, saut ~25 cm), 379 blocs, hauteur adaptee au niveau du sol) pour voir ou on va.
- 3e retour : le heros sautait par-dessus les murs de 1 m : saut reel = impulsion (~25 cm) + JumpMaxHoldTime 0.4 s (touche maintenue) = environ 1,6 m. Solution : murs visibles de 1 m + 379 barrieres INVISIBLES (cachees en jeu, collision, ~5,5 m) dans Greybox/BarrieresInvisibles ; a corriger dans Level_Design_DS.md (hauteur de saut reelle).
- Save des raccourcis (question de Nico) : trou trouve : OpenedShortcutIDs n'etait ecrit que par la prochaine save de fontaine, et la MORT passe par ApplyLoadedSave (relecture de la save) -> un raccourci ouvert puis mort etait referme. Correctif : BP_SoM_GameMode.SaveWorldState (nouveau, point d'entree unique de la save "monde" : WorldState.SaveData dans la save courante + WriteSave ; PV, objets et respawn inchanges ; sans save courante rien) appele par BP_Shortcut_Base.Interact a l'ouverture. Les raccourcis magiques v2 devront l'appeler aussi.
- DECISION DE NICO (20/12/2026) : coller a Dark Souls : tout changement durable est sauvegarde tout de suite et la mort n'annule rien (sauf ennemis normaux ; Essence lachee au sol). Audit : la mort rechargeait la save de la fontaine (annulait armes, raccourcis, boss) et l'Essence lachee etait aussi restauree par la save (doublon). Fait : GameMode.AutoSave (remplace SaveWorldState, supprime) et GameMode.RespawnAtLastFountain (mort : fontaine, statuts purges, OnWorldReset, AutoSave, SANS rechargement) ; PC.OnHeroDied appelle RespawnAtLastFountain au lieu de ApplyLoadedSave ; ApplyLoadedSave (lancement / Continue) remet PV, endurance, mana au max ; AutoSave branche sur BP_Shortcut_Base.Interact, BP_Enemy_Boss_Base.KillMeNow, BP_WeaponPickup.Interact. Detail et dettes : Decisions.md (Persistance du monde facon Dark Souls). Test PIE auto : mort -> retour a la derniere fontaine, 1 BP_EssenceDrop, porte reste ouverte, liste de raccourcis intacte dans la save ; NON teste : AutoSave via boss et ramassage d'arme (compiles), ni Continue apres AutoSave (PV max).
- LIMITE NOTEE (Nico, 20/12/2026) : l'Essence lachee a la mort (BP_EssenceDrop) n'est PAS conservee si on quitte le jeu ou change de carte avant de la reprendre ; mecanique principale -> dette prioritaire SYS-EssenceDrop (Dettes.md).
- Idee de Nico : systeme de minimap pour se reperer (jalon HUD- a planifier, voir Dettes).
- NON teste : marche reelle sur la rampe de l'echelle, camera dans les couloirs, enchainement complet F1 -> F2, lisibilite du schema (vue vers F2 depuis F1 : a ajouter).

### 20/12/2026 -- SYS-Shortcuts (raccourcis de niveau : porte a barre v1) -- PIE AUTO OK, VALIDE EN JEU (Nico, 20/12/2026)

#### Etat du monde
- BP_WorldStateComponent : OpenedShortcutIDs (Array Name) ; MarkShortcutOpened (seul point d'ecriture) / IsShortcutOpened / GetOpenedShortcuts ; SaveData / LoadData branches sur BP_SaveGame_SoM.OpenedShortcuts (champ cree). Compile OK.

#### Acteurs
- /Game/Systems/World/BP_Shortcut_Base (BPI_Interactable ; InteractRange + DoorMesh ; ShortcutID, bOpenFromFront, OpenedHeight, OpenDuration, LockedMessage, bOpened, LastLockedMsgTime) et BP_Shortcut_Door (enfant, v1 identique). Fiche : Docs/Blueprints/BP_Shortcut.md.
- Cote d'ouverture par produit scalaire (heros - acteur) . forward ; mauvais cote -> UI_TutorialMessage « Cette porte est verrouillee de ce cote. » (1 fois / 2 s).

#### Tests PIE auto (niveau /Game/Maps/Test/L_ShortcutTest, cree ; GameMode BP_SoM_GameMode)
- Porte A (cote avant) : E ouvre, ID dans WorldState, mesh monte (Z 150 -> 470), collision coupee. Porte B (cote arriere) : reste fermee, message affiche.
- Nouvelle porte au meme ID -> naissance ouverte ; ID inconnu -> fermee (RefreshFromWorldState).
- Bug trouve et corrige : IA_Interact est Triggered a chaque tick -> le message s'empilait (21 widgets) ; garde de 2 s (LastLockedMsgTime).
- NON teste : cycle complet SaveData -> disque -> LoadGame (evite d'ecraser la save de Nico) ; la lecture BP est calquee sur les fontaines.

#### Dettes / suite
- Valide en jeu par Nico (20/12/2026) : ressenti, cote avant/arriere, message. Niveau de test eclaire (soleil + skylight + atmosphere Movable, ajoutes apres coup : le niveau neuf etait vide).
- Echelle et ascenseur : enfants de BP_Shortcut_Base (surcharge de PlayOpen) au greybox MAP-VillageExit ; art de la grille a remplacer (cube greybox).
- Reste a verifier a l'usage : cycle complet Continue (save disque) sur une vraie zone.

### 20/12/2026 -- MUS-Eval (ACE-Step 1.5 : evaluation basique de la generation musicale) -- OUTIL ADOPTE POUR MAQUETTES

#### ACE-Step 1.5 turbo via ComfyUI -- TESTE (ecoute par Nico)
- Checkpoint `ace_step_1.5_turbo_aio.safetensors` (9,34 Gio) dans `C:\AI\ComfyUI\ComfyUI\models\checkpoints\` ; script `Art/Pipeline/ComfyUI/ace_step_gen.py` (API ComfyUI, sans UI, arguments tags / seed / BPM / tonalite / duree / temperature).
- Perf RTX 3080 Ti 12 Go : 60 s d'audio en 6 a 15 s, sans depassement de VRAM (modele de texte ~4,7 Go puis modele audio ~4,6 Go). UE5.9 ferme pendant les tests.
- Pistes generees (hors repo, `C:\AI\ComfyUI\ComfyUI\output\audio\`) : theme de plaine C2a clair (Re majeur) puis 3 variantes sombres « monde ravage par la catastrophe de mana » (Re mineur, 96 BPM, toutes retenues pour des moments differents), theme de menu sombre original (La mineur, 76 BPM ; la graine 41 preferee).
- Verdict : style et melodie bons ; **mixage irregulier** (basses tantot au premier plan tantot inaudibles, trous, notes parfois inadaptees) -> maquettes / pistes de travail, pas de master final.
- Decision : themes originaux uniquement (le derive d'une melodie existante a ete refuse, meme hors produit final).
- Reglage utile : temperature 0,7 au lieu de 0,85 pour un arrangement moins chaotique ; percussions a demander explicitement dans le prompt (sinon trop discretes).

#### Dettes restantes
- Leitmotif sombre -> « paix retrouvee » : tester le template `audio_ace_step_1_m2m_editing` (melodie de reference) sinon ecrire le motif a la main (MIDI) -> jalon MUS-
- Mixage / boucles : montage et normalisation a la main ou outil externe avant integration ; formats et boucles UE (Sound Wave, MetaSounds) -> AUDIO-

#### Etat final
Chaine de generation musicale locale operationnelle (maquettes) ; pas d'integration UE ni de jalon MUS- ouvert.

### 20/12/2026 -- SYS-StatusEffects (Poison, Brulure, Hate ; composant branche heros + ennemis) + Kid Goblin -- COMPILE, PIE auto OK, a valider en jeu

#### SYS-StatusEffects -- VALIDE (test PIE automatique)
- Nouveaux assets `Content/Systems/StatusEffects/` : `FSoM_StatusEffect`, `DT_StatusEffect` (Poison / Burn / Haste, valeurs provisoires), `BP_StatusEffectComponent`, `BP_Test_StatusEffect` (banc d'essai isole).
- `ApplyEffect(EffectID, Power)` = point d'entree unique : duree = BaseDuration x (1 - tenacite), +1 stack (plafond MaxStacks), relance la duree, garde la plus forte Power (niveau du sort / de l'ennemi, decision Nico). Drain = TickDamage x stacks x Power x pas. `ClearEffects`, `HasAnyEffect`, dispatchers OnEffectApplied / OnEffectEnded.
- `DrainOwnerHealth` : ecriture directe des PV a chaque tick (pas de flash ni d'annulation d'action) ; tick mortel -> BPI_TakeDamage.ReceiveDamage pour declencher la mort normalement.
- Branchements : composant `StatusEffects` ajoute a BP_SoM_HeroCharacter (+ tag Unblockable) et a BP_Enemy_Base ; BP_SporeCloud.ApplyToTarget pose le Poison une fois par nuage (Power = 1 + 0,1 x (niveau du lanceur - 1), provisoire) ; BP_QuickUseComponent : Herbe (PurgeStatus) = ClearEffects, refusee sans effet actif ; GameMode.ApplyFountainEffects (repos / voyage) et ApplyLoadedSave (mort / chargement) purgent les effets.
- Tenacite ennemie normalisee en pourcentage (0-100) dans DT_Prog_* : 0,25 -> 25, 0,2 -> 20, boss 0,9 -> 90.
- Tests PIE : banc d'essai 12 ticks de 3,0 PV (puissance 1) puis 6,0 PV (puissance 2) ; heros : 100 -> 91 PV en 3 s, purge = drain arrete.
- Bugs resolus : parentheses non equilibrees du DSL (verifier le compte avant envoi) ; Map_Find retourne (valeur, bool) ; ReceiveTick sans DeltaSeconds (utiliser GetWorldDeltaSeconds).

#### Indices visuels des etats -- VALIDE (test PIE automatique)
- Teinte verte emissive (poison) via `M_Master_PBR` (StatusTint / StatusColor), icones d'etat dans le HUD (`T_StatusIcon_Poison/Burn/Haste`, `SetStatusIcons`), pastille "POISON" sous le nom de l'ennemi (`SetStatusPip`). Bug resolu : GetComponentByClass renvoyait le mesh vide des ennemis (CharacterMesh0) -> boucle sur tous les meshes.
- Pas encore : particules (NS_Status_Poison), pulsation de la teinte, icone des ennemis autres que le poison.

#### Kid Goblin -- IMPORTE UE (a juger par Nico)
- Boucle auto (concept 20/20, TRELLIS, mesh OK), rig 17 os, 8 clips (Idle, Walk, Run, Attack_Stab, Attack_Sweep, Taunt, Hit, Death), QA anim OK ; assets dans `Content/Art/Mobs/KidGoblin/`, zone 6 de `L_Test_Bestiaire` (45 acteurs, QA OK).
- Design : `Architecture/Design_Auto_20261220.md` (StatusEffects, WeaponXP, ANIM-Pass1-Tech, Shortcuts, FountainTravel), `Architecture/Zones_C2a_Plans.md` (boucles zones 1-3).

#### Dettes restantes
- Valeurs de degats / duree du Poison a calibrer (defense, niveau, magie) ; cast `BPI_StatusEffectable` a la place des casts du composant ; effets Burn / Haste non branches (pas de source) ; FX / icone HUD des etats
- Kid Goblin : pas de BP / ABP ennemi, mesh decentre (pivot), lance sans os, material a assigner a la main apres import_mob.py

#### Etat final
SYS-StatusEffects fonctionne de bout en bout (poison de spores, purge Herbe / repos / mort) ; reste la validation en jeu par Nico.

### 20/12/2026 -- ART-Bestiaire (Loup, Taupe, Blob, Chauvesouris, Boss2 + Pretresse : creation, process automatique, rigs v2, clips, import UE, mini-map) -- IMPORTE, a valider en jeu (PIE)

#### Creation et process -- IMPORTE UE
- Nuit (Nico absent) : 5 creatures de bout en bout ; 4 rates (loup a 5 pattes, blob laid, taupe obese, Boss2 sans rapport avec la reference) -> **boucle automatique** `Art/Pipeline/auto/` : concept Qwen-Image-Edit PARTANT de la capture de Nico, juge VLM local Ollama `qwen2.5vl:7b` par questions oui/non (les notes 0-10 etaient trop genereuses), TRELLIS.2, controle de maillage Blender, juge sur 4 rendus, retries. Loup, Blob, Taupe, Boss2 regeneres ; Chauvesouris regeneree avec la boucle complete (juge par paires + vues LoRA Qwen Multiple Angles, Apache-2.0).
- Rigs v2 (skin auto Blender `ARMATURE_AUTO`) : cou/machoire/queue 3 segments/pattes 2 segments (Loup), crete + bras 2 segments (Taupe), face + 6 pattes 2 segments + faux 3 segments (Boss2), ailes 2 segments + membrane (Chauvesouris). Blob inchange (valide par Nico).
- Fiches d'animation `Docs/Architecture/Bestiaire_Fiches_Anim.md` (ecrites par Claude, a corriger par Nico) ; clips reecrits (anticipation, tenues, ressorts) dont des morts propres a chaque creature. 37 clips au total.
- Mini-map `/Game/Maps/Test/L_Test_Bestiaire` : 5 zones, un acteur par clip, sol solide, lecture en boucle reglee sur le composant, chauves-souris a 70 cm. Generee par `Art/Pipeline/auto/ue/mk_level.py`.
- Pretresse (humanoide, sans animation) dans /Game/Art/Characters/Pretresse/ ; baton non fait. UniRig etudie et ecarte (WSL2 absent, noeud ComfyUI experimental, noms d'os incompatibles avec les clips).

#### Garde-fous -- VALIDE (automatique)
- `anim_qa.py` (Blender, branche dans rest.sh) : etirement d'arete, clip fige, penetration du sol. A trouve le bras-ruban de la taupe et la mort du Boss2 sous le sol (corriges). `ue/qa_level.py` : 37 acteurs OK (mesh, materiau, animation en boucle, pose qui change).
- Bugs resolus : lumiere noire dans la map = `unreal.Rotator(roll, pitch, yaw)` (ordre des arguments) ; pas de sol = plans sans collision, ajout d'un cube `Sol_Collision` ; "aucune animation" au PIE = `set_animation/play` non persistes, il faut `SingleAnimationPlayData` sur le composant ; un seul clip importe = FBX sans `bake_anim_use_all_actions=True`.

#### Dettes restantes
- Pas de BP d'ennemi ni d'ABP pour ces mobs ; AnimNotify a poser (cle `evenements` des JSON) -> ENEMY-Mountain / ENEMY-Boss2
- Mort de la Chauvesouris : l'acteur doit tomber (gravite) via BP_FlyingComponent ; mort de la Taupe : passe sous z = 0 volontairement (dissolution) -> ENEMY-Mountain
- Kid Goblin, baton et animations de la Pretresse, validation visuelle de Nico (fiches d'animation, echelles, poids des faux) -> prochaine session art

#### Etat final
Bestiaire importe dans UE et teste automatiquement ; seul le jugement en PIE de Nico manque.

### 20/12/2026 -- SYS-Consumables (usage des objets : soin / mana, annulation, icones HUD) -- COMPILE, a valider PIE

#### BP_QuickUseComponent -- usage d'un objet (valide en jeu par Nico pour le coeur)
- UseItem (etait un stub) : refuse si bUsingItem, cooldown (ItemCooldownEnd, temps reel 1 s) ou quantite 0 ; lit DT_Item (FSoM_Item) ; refuse HealHP si PV pleins et RestoreMana si mana plein (objet non consomme) ; PurgeStatus refuse + log (pas de StatusEffects, objet conserve) ; sinon bUsingItem = true, PendingItemID, timer K2_SetTimer "FinishItemUse" (ItemUseDuration 0.6 s)
- FinishItemUse : RemoveItem(ID, 1) puis ApplyItemEffect(Effect, Value), cooldown, bUsingItem = false
- ApplyItemEffect(Effect, Value) : HealHP / RestoreMana -> SetStatValue(HealthCurrent / ManaCurrent, min(cur + Value, max)) + NS_Heal_Halo sur le heros (meme FX que la Pretresse) ; autre -> PrintString
- CancelItemUse : K2_ClearTimer "FinishItemUse", bUsingItem = false (rien consomme, pas de cooldown)
- IsBusy (pure) : renvoie bUsingItem (le blocage du lancer de sort viendra avec le refactor magie)
- Variables ajoutees : bUsingItem, PendingItemID, ItemUseDuration

#### BP_SoM_HeroCharacter
- Move : sort sans rien faire si QuickUseComponent.IsBusy() (pas de deplacement pendant l'usage)
- CancelItemUse appele dans ReceiveDamage (avant ResolveBlock : coup subi, pare ou non), IA_Dodge (apres l'acceptation, avec StopSprint / CancelCombo), IA_Attack_Light et IA_Attack_Heavy (attaque acceptee)

#### UI_QuickslotIcon -- icones d'objets
- Tick : si le slot est de type Item, icone depuis DT_Item (FSoM_Item.Icon) et voile vide ; sinon comportement des sorts inchange

#### Decisions de design (Nico)
- Un objet n'est jamais consomme s'il ne sert a rien (PV / mana pleins) ; la magie, elle, est consommee meme a PV pleins
- Coup subi, esquive et attaque annulent l'usage ; pas de deplacement pendant l'usage ; pas d'animation heros -> FX visuel seul
- Blocage du deplacement pendant un sort : reporte au refactor magie (CastSpell ne tient jamais bIsCasting, instantane, CastTime inutilise)

#### Pieges
- DSL : les noms de liaison (bind) sont uniques dans tout l'evenement, y compris entre branches (_category deja pris) -> prefixer (_i_)
- DSL : dans un composant, Actor.K2_GetActorLocation avec la cible (self.K2_GetActorLocation n'existe pas)
- DSL : une entree de graphe qui partage des noeuds avec d'autres (IA_Dodge) ne se lit que par EventGraph entier ; segment avec "/" entre accents graves ; l'ordre des champs du break de FSoM_Item = displayname, effect, stacksize, description, questid, category, value, pricepo, droppable, icon
- MCP : les modifications BP ne sont ecrites sur disque qu'apres save_asset (git status reste propre sinon)

#### Dettes restantes
- Bouton Utiliser (UI_ItemRow / page Objets) : non fait, decision Nico (plus tard)
- Quantite dans le HUD des quickslots ; FX des le debut de l'usage (le halo n'apparait qu'a la fin des 0.6 s) ; 2e page de raccourcis (Fl. Bas) ; Miel / Plante (lignes DT_Item) ; purge de l'Herbe -> SYS-StatusEffects ; blocage du deplacement en magie -> refactor magie ; animation d'usage -> ANIM-Pass1-Hero
- Edition de l'EventGraph du heros : le serveur a reconstruit les evenements Started (compile OK) ; surveiller roulade / dash / attaques

#### Etat final
Les consommables (Bonbon, Noix : soin ; Plante : mana a venir) s'utilisent via le radial et les raccourcis : 0.6 s, annulable par coup / esquive / attaque, objet consomme a la fin ; icones d'objets dans le HUD.


### 19/12/2026 -- UI-QuickslotAssign (attribution des raccourcis depuis le menu de jeu) -- VALIDE PIE (Nico)

#### Page Raccourcis (nouvel onglet, avant Reglages) -- VALIDE PIE
- UI_Pg_Shortcuts (/Game/UI/GameMenu/Pages/) : vue par defaut = les 3 slots (Up / Left / Right) via UI_QuickslotRow ; clic sur un slot -> panneau de choix a 2 onglets Magie / Objets (UI_SpellRow / UI_ItemRow, bouton Assigner), Retirer ce raccourci, Retour ; apres choix on revient aux slots
- Ligne Shortcuts ajoutee dans DT_GameMenuPages (visible des le depart) ; Settings recree apres pour rester en dernier ; UI_GameMenu.Construct : cas Shortcuts du switch
- Variable Tab (Magic / Items), SelectedKey ; Refresh remplit Box_Choices selon Tab ; BindRows abonne chaque ligne (OnAssign) ; CloseChooser / SelectSlot gerent visibilite et focus manette

#### Widgets partages (nouveaux, /Game/UI/GameMenu/Pages/ sauf le selecteur)
- UI_QuickslotRow : bouton Btn > Txt_Key + Txt_Content ; Setup(InKey), Refresh (GetQuickslot -> nom DT_Item / DT_Spells, "(vide)" sinon) ; s'abonne a OnQuickslotChanged ; dispatcher OnSlotClicked(SlotKey)
- UI_SpellRow : icone, nom, Mana / Recharge (DT_Spells), Btn_Assign ; dispatcher OnAssign(SpellID)
- UI_ItemRow (existant) : + Btn_Assign (visible si Consumable et porte > 0), variable ItemID, dispatcher OnAssign(ItemID)
- UI_QuickslotPicker (/Game/UI/GameMenu/) : popup 3 slots + Annuler, Open(Kind, SlotID) / Assign(SlotKey) / Close ; utilise par les pages Objets et Magie

#### Pages Objets / Magie
- UI_Pg_Items : + Picker, BindRows, PgOnAssign -> Picker.Open("Item", id)
- UI_Pg_Magic (etait un titre) : Box_Spells liste les sorts des deites accessibles (UnlockedSpells + IsDeityAccessible), Assigner -> Picker.Open("Spell", id) ; cachee tant que Menu_Magic est faux

#### Regles et debug
- BP_QuickUseComponent.SetQuickslot refuse Kind = Weapon (PrintString) : jamais d'arme en raccourci (decision Nico) ; UseSlot(Weapon) reste pour le radial
- BP_Debug_UnlockDeity (cube de la carte NewMap) : + BeginPlay qui debloque Lumina et Menu_Magic (tests ; a retirer plus tard)

#### Pieges
- Un delegue (delegate X) ne traverse pas les graphes : l'abonnement se fait dans un evenement de l'EventGraph (BindRows, Construct), pas dans une fonction ; une fonction l'appelle ensuite
- Pas de :!signature vers le dispatcher d'une AUTRE classe : ecrire un evenement personnalise avec les memes params
- Python editeur : BlueprintToolset n'expose pas add_event_dispatcher (AddEventDispatcher par call_tool) ; les paths d'objet widget demandent Asset.Asset ; print non renvoye -> ecrire dans un fichier du scratchpad ; widget_name est un Name (str())
- Un widget supprime laisse son evenement lie : tombstone (event `self.X.OnClicked` :!delete) AVANT RemoveWidget, sinon compile en erreur

#### Dettes restantes
- Icones d'objets dans le HUD des quickslots et UseItem (stub) -> SYS-Consumables ; 2e page (Fl. Bas) : ajouter des lignes UI_QuickslotRow a UI_Pg_Shortcuts
- Retour manette (B) dans le panneau de choix ferme tout le menu ; libelles bruts (Up / Left / Right), habillage -> UI-HUDPolish

#### Etat final
Les raccourcis (sorts et objets, jamais d'armes) s'assignent depuis le menu de jeu (page Raccourcis, ou Assigner dans Objets / Magie) ; valide en jeu par Nico, y compris la migration des quickslots de UI-RadialRefacto2.

### 19/12/2026 -- UI-RadialRefacto2 (radial a 3 onglets, point d'usage unique, quickslots generiques) -- VALIDE PIE (Nico, migration des quickslots validee avec UI-QuickslotAssign)

#### Radial -- VALIDE PIE (Nico)
- UI_Radial_Main : CurrentTab (0 Armes / 1 Magie / 2 Objets, entier documente ; CurrentCategory reste le niveau Armes / Ecoles / Sorts) ; SwitchCategory(Direction) cycle a 3 onglets dans les deux sens, saute Magie sans ecole debloquee
- PopulateItemSlots (nouvelle) : consommables portes (DT_Item.Category = Consumable), nom / icone / description, quantite dans la description et StatA, slot "Aucun objet" si vide (evite la division par zero de GetAnglePerSlot)
- PopulateMagicSpells : nom, description (Mana / Recharge) et icone lus dans DT_Spells ; categorie des slots corrigee (NewEnumerator2) ; CurrentMagicSchool memorise l'ecole (avant : remis a "None")
- UpdateCenterInfo : Armes / Magie / Magie - [Ecole] / Objets
- PC.ValidateRadial : tout passe par QuickUseComponent.UseSlot (Item / Spell / Weapon) ; un objet qui echoue (cooldown, quantite 0) laisse le radial ouvert
- PC Cancel : Sorts -> Ecoles (remet CurrentCategory), ailleurs -> ferme (avant : inverse, Ecoles ne fermait jamais) ; PC ChangeCat transmet le signe de l'axe
- ValidateSelectedWeapon (widget) n'est plus appelee (conservee)

#### BP_QuickUseComponent (nouveau, /Game/Systems/QuickUse/, sur le heros : QuickUseComponent) -- compile, PIE charge sans erreur, A VALIDER EN JEU
- UseSlot(Kind, SlotID) : Weapon -> HC.EquipWeapon, Spell -> MagicComponent.CastSpell, Item -> UseItem ; UseItem = STUB (quantite + cooldown 1 s en temps reel, journalise, ne consomme rien) -> SYS-Consumables
- Quickslots (Map String -> FSoM_UseSlot{Kind, SlotID}) = source UNIQUE des raccourcis ; GetQuickslot / SetQuickslot (seul point d'ecriture) / UseQuickslot / ApplyDefaultQuickslots (Up Lumina_Heal, Left Lumina_Attack, Right Lumina_Buff) ; dispatcher OnQuickslotChanged
- BPI_Saveable : SaveData ecrit BP_SaveGame_SoM.QuickUseSlots ; LoadData : QuickUseSlots si present, sinon conversion de l'ancien champ Quickslots (sorts), sinon defauts
- MagicComponent : Quickslots, GetQuickslotSpell, SetQuickslotSpell supprimes ; PC.IA_Quickslot_* -> UseQuickslot ; UI_QuickslotIcon.GetSlotSpellID lit le composant (icones d'objets : SYS-Consumables)
- FSoM_UseSlot : Kind et SlotID en Name (pas d'enum a noms internes figes)

#### Pieges
- AddVariable ne sait pas typer une Map vers une struct utilisateur ("Map of Name to /Game/..." refuse) : utiliser AddStructVariable avec options.containerType = Map (cle String)
- execute_python : le parametre s'appelle script ({language, content}), pas code ; RemoveFunctionGraph prend graphName
- Edit DSL sur une entree de l'EventGraph : scope EventGraph/`EnhancedInput|/Game/Input/InputActions/IA_X` (Read puis Edit avec cette revision)
- Les fichiers .uasset ne sont a jour sur disque qu'apres save_asset : un grep sur Content/ avant sauvegarde lit l'ancien etat

#### Dettes restantes
- Icones d'objets dans le HUD des quickslots, assignation depuis le radial, 2e page (Fl. Bas) -> SYS-Consumables / C2
- ValidateSelectedWeapon inutilisee ; ancien champ SaveGame.Quickslots en lecture seule (a retirer apres quelques saves) ; icones d'ecoles / sorts -> ART-MagicIcons
- Sens de Z/S dans IMC_Radial non verifie (ChangeCat lit le signe)

#### Etat final
Le radial a 3 onglets et le point d'usage unique sont en place et valides par Nico ; la migration des quickslots est compilee et sans erreur au chargement, a valider en jeu (Fl. Haut / Gauche / Droite, ancienne et nouvelle save).

### 19/12/2026 -- SYS-Items + UI-Inventory (objets, inventaire, butin, page Objets) -- VALIDE PIE (Nico)

#### Donnees -- VALIDE PIE
- /Game/Systems/Items/ : FSoM_Item + DT_Item (DisplayName, Category, Icon, Effect, Value, StackSize, PricePO, Description, Droppable, QuestId) ; 7 lignes : Bonbon, Noix, Herbe, Fragment_S, Mat_PoilLapyn, Mat_SporeSeche, Mat_DardDardelle (valeurs de soin / prix provisoires)
- FSoM_EnemyDrop + DT_EnemyDrops : une ligne par (EnemyID, ItemID) avec Chance, QtyMin, QtyMax ; EnemyID = Default / Lapyn / Sporgnon / Dardelle ; tirage independant par ligne
- Icones placeholder (carre colore + lettre) : /Game/UI/Icons/Items/T_Item_*

#### Inventaire -- VALIDE PIE (option A : tout dans BP_InventoryComponent)
- Variables CarriedItems / StoredItems (Map Name->Integer) + dispatcher OnInventoryChanged
- AddItem(ItemID, Qty) -> Surplus = UNIQUE point d'entree des gains ; plafond = DT_Item.StackSize (0 = sans limite), le surplus va au stock de fontaine (aussi pour les materiaux : rien n'est perdu)
- RemoveItem, GetCount, GetStorageCount, GetStackLimit, RefillFromStorage, GetCarriedItemIDs, GetStoredItemIDs, StartingKit (2 Bonbons + 1 Herbe)
- Save : BP_SaveGame_SoM.CarriedItems / StoredItems / bItemsInitialized ; une save sans bItemsInitialized recoit le kit de depart (LoadData)
- Refill auto : BP_SoM_GameMode.ApplyFountainEffects appelle RefillFromStorage (avant la save, via OnFountainRest)

#### Butin et ramassage -- VALIDE PIE
- BP_Enemy_Base : variable DropID (Default ; Lapyn / Sporgnon / Dardelle sur les enfants) + fonction RollDrops (parcourt DT_EnemyDrops) appelee en fin de KillMeNow ; le stub `ItemDropChance 0.5` est supprime
- BP_ItemDrop (/Game/Systems/Items/) : copie de BP_EssenceDrop ; ItemID + Qty, ramassage apres 1,5 s -> AddItem -> destroy ; ItemID / Qty se posent apres SpawnActor (pas exposees au spawn)

#### UI -- VALIDE PIE
- UI_ItemRow (icone, nom, description, quantite + "stock : N") et UI_Pg_Items (ScrollBox Box_Items, Refresh a la construction et sur OnInventoryChanged)
- DT_GameMenuPages : Items.FeatureRequired = None (page visible des le depart)
- UI_FountainMenu.Btn_MenuInventaire : restaure IMC_Gameplay puis ouvre le menu de jeu sur la page Objets (OpenGameMenu + SelectPage + EnterPage)

#### Pieges
- MCP : des appels call_tool en parallele sont refuses ("slow task") -> les enchainer dans un execute_python avec await call_tool
- DataTable SetRows : les noms de colonne sont les noms de variable en camelCase (displayName, stackSize), une reference d'asset s'ecrit "/Script/Engine.Texture2D'/Game/...'"
- DSL : les champs d'un struct utilisateur se lisent en `(.StackSize (break /Game/.../FSoM_Item _row))` (nom court accepte) ; le premier champ d'un struct s'affiche comme le break seul
- Python PIE : EditorLevelLibrary.spawn_actor_from_class spawne dans le monde de l'editeur, pas celui du PIE (utiliser `summon BP_X_C`) ; une variable non "Instance Editable" refuse set_editor_property
- Test UI en PIE : WidgetFinder.StartService puis Query sur le texte, WidgetExecutor.Click sur la ref (InputToolset / PressKey ne naviguent pas dans l'UI)

#### Dettes restantes
- Mort : les consommables reviennent a l'etat de la derniere save (pas de save a la mort ; design = ils restent sur le heros) -> a trancher avec SYS-Consumables
- Usage des objets (radial, quickslots, effets Effect / Value) -> SYS-Consumables ; achats -> marchand ; fabrication -> FORGE
- Refill seulement sur "Se reposer" (pas a la 1re activation) ; refill / bouton Inventaire fontaine / plafond 5 non testes en PIE
- Tableaux de valeurs a calibrer (SESSION-Economie) : soin, prix, taux de drop ; noms definitifs (Lore) ; vraies icones (ART)

#### Etat final
Les objets sont ramassables, portes (5 par type), sauvegardes et visibles dans la page Objets ; le butin des ennemis passe par des tables de donnees.

### 19/12/2026 -- UI-GameMenu (menu de jeu a pages, sans pause) -- VALIDE PIE (Nico)

#### Menu -- VALIDE PIE
- UI-PauseMenu renomme UI-GameMenu : le jeu ne se met PAS en pause (esprit DS, heros vulnerable, jeu visible en transparence) ; touche T / Start (IA_GameMenu), Retour = BackSpace / Rond (IA_UI_Back), page precedente / suivante = A / E ou L1 / R1 (IA_UI_TabPrev / IA_UI_TabNext)
- Inputs : IMC_GameMenu (nouveau, priorite 1, remplace IMC_Gameplay a l'ouverture) ; IA_GameMenu ajoutee aussi a IMC_Gameplay (Escape retire : il sort du PIE) ; IMC_Menu (reste du template TPS) non touche
- Assets /Game/UI/GameMenu/ : UI_GameMenu, UI_GameMenuTab, FSoM_GameMenuPage + DT_GameMenuPages (PageID, Label, Order, FeatureRequired), Pages/UI_Pg_Home, Stats, Settings, Weapons / Magic / Items (placeholders) ; Weapons / Magic / Items masquees tant que WorldState.IsFeatureUnlocked(Menu_Weapons / Menu_Magic / Menu_Items) est faux
- Mise en page : voile noir 60 % plein ecran, parchemin 80 % a gauche (marge 40), bande libre 20 % a droite ; colonne d'onglets (20 %) toujours visible, onglet actif surligne, page a droite (80 %)
- Navigation a 2 niveaux : accueil (liste + resume : stats, arme equipee, deite du jour provisoire) -> page ; Retour = page -> accueil -> fermeture (UI_GameMenu.HandleBack)
- Camera decalee (CameraBoom.SocketOffset.Y de CamTargetY -280, CamSpeed 8, retour x2.5) pour montrer le heros dans la bande de droite ; HUD principal masque pendant le menu
- PlayerController : GameMenuRef, CamBaseY, bCamBaseSet ; OpenGameMenu / CloseGameMenu / ToggleGameMenu ; input mode GameAndUIEx (pas UIOnly : les actions IMC doivent atteindre le PC)
- Page Reglages : plein ecran (console fullscreen), Quitter avec confirmation (retour L_MainMenu)
- Bugs resolus : menu minuscule (slots Overlay / HorizontalBox centres a la taille du contenu -> alignement Fill) ; camera qui ne revenait pas (un widget Hidden ne tick plus -> fermeture = RenderOpacity 0 + HitTestInvisible, le Tick ramene la camera puis RemoveFromParent) ; contenu invisible apres ReplaceWidgetWithTemplate Col -> HorizontalBox (largeur nulle -> nouvelle HorizontalBox + MoveWidget des enfants) ; T sans effet (mappe seulement dans IMC_GameMenu)

#### Dettes restantes
- Volume : pas de mix audio dans le projet, option non faite ; deite du jour : lore a fixer ; nom d'arme affiche = nom de ligne (Sword_01), pas de nom d'affichage
- Pages Armes / Magie / Objets vides -> SYS-WeaponXP / SYS-TalentTree / SYS-Items + UI-Inventory ; page Stats = doublon de l'accueil (a detailler)
- Habillage (texture de parchemin, onglets plus grands, separateur) ; focus manette (stick + A) et retour de camera dans un couloir etroit non testes

#### Etat final
Menu de jeu a pages fonctionnel et valide en jeu par Nico ; les pages se remplissent avec les systemes (objets, armes, magie) qui arrivent.

### 19/12/2026 -- COMBAT-Block (garde simple a absorption partielle) -- VALIDE PIE (Nico)

#### Blocage -- VALIDE PIE
- Nouveau composant BP_BlockComponent (/Game/Systems/Combat/, sur le heros : BlockComponent) : StartBlock / StopBlock / ResolveBlock(Damage, Causer, Instigator) -> FinalDamage, bBlocked, bBroken ; ClearGuardBreak (timer)
- IA_Block (Started / Canceled / Completed) -> StartBlock / StopBlock ; refuse en roulade / dash ; marche lente 220 pendant la garde ; lock-on independant de la garde
- HC.ReceiveDamage : apres bIsInvincible / bIsDead, ResolveBlock puis SetStatValue(HealthCurrent, PV - FinalDamage) ; coup pare = son d'impact seul (pas de flash ni de camera shake)
- ResolveBlock : garde levee ET Causer sans tag Unblockable ET Instigator dans l'arc frontal (120 deg) ; absorption = clamp(AbsorptionBase1H 0.6 + 0.03 x (HeroLevel - 1), 0.2, 0.9)
- Cout stamina en POURCENTAGE (retour Nico) : (Damage / HealthMax) x StaminaMax x StaminaCostRatio (1.5) ; stamina insuffisante -> garde brisee (degats complets, StopBlock, indisponible GuardBreakDuration 1 s)
- Sprint, attaques legeres / lourdes impossibles pendant la garde ; IA_Dodge appelle StopBlock avant StopSprint
- Tag Unblockable pose sur le CDO de BP_SporeCloud (les autres sources restent blocables)
- Bug resolu : mort du heros un coup trop tard -- cause : le test PV <= 0 lisait les PV AVANT le SetStatValue ; fix : test sur PV - FinalDamage (dans les deux branches de ReceiveDamage)

#### Dettes restantes
- HeroLevel (variable provisoire du composant) et niveau du mob fixe a 1 -> SYS-ZoneLevel / stat de niveau
- AbsorptionBase2H non lue (pas d'arme 2M) ; reglages de garde dans le composant, pas dans DT_Weapons -> avec les armes 2M / evolutions du bouclier
- Regeneration de stamina non suspendue pendant la garde ; PlayGuardPose absente (pas de pose de garde) -> ANIM-Pass1-Hero
- Strafe du lock-on = BS_Unarmed_Strafe (placeholder, anim sans arme) -> ANIM-Pass1-Hero

#### Etat final
Garde fonctionnelle et validee en jeu par Nico ; valeurs (ratio 1.5, absorption 60 %) a reajuster a l'usage.


### 19/12/2026 -- COMBAT-MovementFeel (deplacements facon DS3) + design COMBAT-Block -- VALIDE PIE (Nico)

#### Deplacements -- VALIDE PIE
- CharacterMovement : vitesse 750 -> 550 (RunSpeed), accel 2048 -> 1400, freinage 2500 -> 1800, controle en l'air 1.0 -> 0.35
- Sprint branche (IA_Sprint etait mappee mais sans evenement) : maintenu, 700 cm/s (SprintSpeed), 8 stamina/s (SprintStaminaPerSecond) via timer SprintTick 0.1 s ; coupe au relachement, stamina vide, arret, attaque, roulade/dash, degats recus ; PAS coupe par le lock-on
- Roulade : play rate 1.25 -> 1.28 (variable RollPlayRate, 20 % plus lente que le 1.6 initial), i-frames 0.3 s (RollIFrameDuration, avant : tout le montage), distance via RollMontageFraction 0.72 (montage coupe par StopAnimMontage dans RollTimers, ~3.3 m estimes, a mesurer)
- Evenement RollReset (fin / coupe / interruption du montage) : regle la dette « montage interrompu -> Is Rolling et bIsInvincible bloques »
- Saut : Try Multi Jump = saut simple au sol (saut mural et double saut supprimes) ; plus de stamina consommee pour un saut en l'air
- Dash aerien : conserve mais derriere WorldState.IsFeatureUnlocked("ShadowDash") (fonction pas encore debloquee) ; stamina non prelevee quand verrouille
- Bugs / gotchas : voir Regles_BP.md (revision stale apres compile, goto partage aplati, timer Object null, root motion scale non expose)

#### COMBAT-Block -- DESIGN valide Nico (pas encore code)
- IA_Block existe et est mappee (molette / R1) mais aucun evenement ne l'ecoute ; ReceiveDamage du heros = point de branchement
- Bouclier = objet narratif a evolutions, commun a toutes les armes 1M, pas reellement equipable ; 2M = arme levee
- Garde simple (pas de parry), absorption partielle dependante du niveau (heros et mob), pose de garde provisoire en attendant ANIM-Pass1-Hero ; apres MovementFeel, avant les arenes / Boss1

#### Dettes restantes
- Variables du saut mural / double saut inutilisees sur le heros (Wall Jump *, Has Wall Jumped, Has Double Jumped, Delay Between Wall Jumps) -> nettoyage
- Distances reelles (roulade, vitesses) a mesurer en PIE -> Level_Design_DS.md section 4
- StaminaRegenRate 10 / interval 0.1 s lu comme ~100/s : a verifier si la stamina doit peser plus (DT_StatList)

#### Etat final
Deplacements retunes et valides en jeu par Nico ; COMBAT-Block designe, a coder ensuite.
### 19/12/2026 -- MAP-DesignRules (cadre de level design, mesures du heros) -- DESIGN

#### Level design facon Dark Souls -- DESIGN valide Nico
- Une carte par region (C2a, C2b) ; verticalite par pentes, escaliers, echelles, ascenseurs ; raccourcis nes de la magie prevus en v2 ; teleportation entre fontaines limitee a la region (voyage global = Flammy) ; a chaque fontaine on voit la suite sans pouvoir y aller directement
- Docs : Level_Design_DS.md (nouveau), Zones_C2, Roadmap (MAP-DesignRules, SESSION-ZonesA2, SYS-Shortcuts, SYS-FountainTravel regional, COMBAT-MovementFeel), Dettes, Decisions

#### Mesures du heros
- Capsule 35 x 90, vitesse 750 cm/s fixe, saut ~25 cm (350 / gravite 2.5), marche 45 cm, pente 44.8 degres, camera bras 350 / FOV 90, lock-on 1200
- Roulade 459 cm en 1.0 s ; dash aerien 886 cm en 0.97 s (gravite coupee, invincible) ; double saut / saut mural = restes du modele de plateforme
- Decisions : deplacements trop legers (cible DS3 / Elden Ring), saut garde, dash aerien retire du kit de depart (futur pouvoir d'Ombre), double saut et saut mural ecartes

#### Dettes restantes
- COMBAT-MovementFeel avant le greybox ; SESSION-ZonesA2, SYS-Shortcuts, SYS-FountainTravel ; nettoyage du saut mural ; mecanisme des raccourcis magiques

#### Etat final
Cadre de level design pose et mesures relevees ; aucun Blueprint modifie dans cette partie de la session.

### 19/12/2026 -- SYS-FixSaveFontaines -- VALIDE PIE

#### Fontaines activees -- VALIDE PIE (Nico, 19/12/2026)
- BP_WorldStateComponent : ActivatedFountainIDs + MarkFountainActivated / IsFountainActivated / GetActivatedFountains, sauvegarde cumulative dans SaveGame.ActivatedFountains
- GameMode : ActivateFountain appelle MarkFountainActivated avant CollectSaveData ; CollectSaveData n'ajoute plus rien a ActivatedFountains
- BP_FountainComponent : BPI_Saveable retire, RefreshFromWorldState (BeginPlay + OnGameLoaded), LightUp factorise
- Bug resolu : BP_FountainComponent.LoadData n'etait jamais appele (composant sur la fontaine, GetComponentsByInterface cherche sur le heros) -> fontaine activee comme neuve apres Continue ; cause = interface hors perimetre, fix = etat lu dans le WorldState
- Bug resolu : la save ne gardait que la derniere fontaine (CollectSaveData recree la save) ; fix = liste cumulative dans le WorldState

#### Armes de depart -- VALIDE PIE
- BP_InventoryComponent.ReceiveBeginPlay : AddWeapon("Sword_01") ; liste du Details panel de HC videe ; 2HSword_01 retiree du depart (a debloquer plus tard)

#### Dettes restantes
- SYS-FountainTravel : teleportation entre fontaines d'une meme zone, a concevoir (zone, positions, UI, regles) -> avant MAP-VillageExit si plusieurs fontaines
- Mecanisme de deblocage de 2HSword_01 ; lumiere de BP_Fountain_Actor remise a 500 bleu par EndOverlap ; CurrentSlotName = SaveSlotName fragile (voir Dettes.md)

#### Etat final
Les fontaines activees se cumulent et survivent a Continue et a la mort ; la nouvelle partie demarre avec Sword_01 seule. Fiches, SaveSystem, Decisions, Dettes, Roadmap mises a jour.

### 19/12/2026 -- SESSION-Economie + SESSION-LoreDeites -- DESIGN

#### Economie -- DESIGN valide Nico (Economy_Drops.md section 10)
- Courbe de niveau hero 50 x N^1.8 (remplace 100 x 1.5^(N-1)) : niveau 10 fin acte 1 (8 en sautant des mobs), 20 acte 2, 40 acte 3, 55-60 fin de jeu ; fin acte 1 = Eveil complet a l'ilot (C3), Boss2 ~ niveau 7-8
- Essence rare par construction : budget acte 1 ~9 500 pour ~11 200 de depenses (niveau / forge / Lumina-Luna) ; Fragments d'Essence (drop rare ~10% + marchand 1 PO = 2 Essence, stock limite)
- Forge a ~50% du cout du niveau hero, plafond d'arme 3/5/6/7-9 par acte ; lot C2 = 2 de chaque, drop 20% ; purge 25% / 100% du cout du niveau hero ; Boss1 niveau 5
- Docs : Economy_Drops, Items_Design, Zones_C2, SaveSystem, Stats_Progression, Decisions, Dettes

#### Deites -- DESIGN valide Nico (Magic_Progression.md)
- 5 niveaux de deite narratifs et gratuits ; l'Essence paie les noeuds (3 par palier, 1 ultime, 40% du cout du niveau hero attendu)
- Communion = quetes liees aux gens du monde (pas de rituels fixes) ; Gnome apparait narrativement avec le Colosse, rien de jouable a l'acte 1
- Armes : toutes montent niveau 8 (composants rares) ; niveau 9 = Arme Mana, composants limites lies au lore
- Docs : Magic_Progression, Weapons_Progression, Lore_ShadowOfMana, Roadmap, Decisions, Dettes

#### Dettes restantes
- Appliquer le calibrage (level-up, purge, Fragments, DT_Prog_*) -> SYS-Items / SYS-ZoneLevel ; composants armes 7-9 et quetes de communion -> sessions lore / ZonesA2+

#### Etat final
Phase 0 design terminee ; prochain : SYS-FixSaveFontaines puis greybox MAP-VillageExit.

### 19/12/2026 -- DESIGN-Items (objets, inventaire, consommables) -- DESIGN

#### Inventaire -- DESIGN valide Nico
- Consommables : 5 par type portes ; surplus au stockage de fontaine, refill auto ; materiaux pile 99 ; objets de quete sans limite (quetes secondaires prevues)
- Consommables C2 : Bonbon, Noix, Herbe (C2a) ; Miel, Plante (C2b) ; materiaux placeholders par palier
- Quickslots sort-ou-objet, Fl. Bas = changer de page (2 pages) ; usage interrompu par un coup, cooldown 1 s
- Docs : Items_Design.md (nouveau), Economy_Drops.md (5 au lieu de 9), Input_Architecture.md, Decisions, Roadmap, Index

#### Dettes restantes
- Noms definitifs -> session Lore ; quantites forge et prix -> SESSION-Economie

#### Etat final
DESIGN-Items termine ; design restant : SESSION-Economie, SESSION-LoreDeites.

### 19/12/2026 -- SESSION-ArmesMana (progression des armes) -- DESIGN

#### Progression -- DESIGN valide Nico
- 9 niveaux, carac a chaque niveau, passive au choix (2-3) aux niveaux pairs ; forge = niveau+1 (narration + composants)
- C2 : 5 armes (epee, hache, arc, fouet, javelot), plafond niveau 3 (Boss1 -> 1->2, Boss2 -> 2->3) ; fouet en coffre zone 4, javelot en coffre zone 5
- XP = formule magie (9 - niveau % par coup) ; materiaux : lot commun, rares de mobs jusqu'au niveau 6, sanctuaires de deite pour 7-9
- Docs : Weapons_Progression.md section 5, Zones_C2.md, Decisions.md, Roadmap, Index

#### Dettes restantes
- Liste complete des 7-10 armes -> session dediee ; noms/quantites de materiaux -> SESSION-Economie

#### Etat final
SESSION-ArmesMana terminee ; design restant : DESIGN-Items, SESSION-Economie, SESSION-LoreDeites.

### 19/12/2026 -- SESSION-ZonesA1 (design des 6 zones C2) -- DESIGN

#### Zones et fontaines -- DESIGN valide Nico
- 6 zones : C2a (sortie du village, fosse/couloir, arene Mante), C2b (pied des monts, mines, arene Boss2) ; hub village des Gnomes (forge) entre mines et arene Boss2
- Fontaines de zone F1-F5 + fontaine d'arene qui apparait apres la victoire du boss
- Hache en zone 2 ; arc pose a cote de la forge pour les tests (provenance reelle = lore)
- Detail : Docs/Architecture/Zones_C2.md ; decision dans Decisions.md

#### Eveil d'Ombre -- DESIGN
- Etape 1 : mort face au Boss2, ramene par la Corruption ; etape 2 (C3) : temple intermediaire d'Ombre sur l'ilot du trajet bateau village du sable <-> village de la Lune
- Lore, Roadmap et Index mis a jour

#### Etat final
SESSION-ZonesA1 terminee ; prochain : greybox MAP-VillageExit apres SYS-FixSaveFontaines, puis SESSION-ArmesMana.
### 19/12/2026 -- INFRA-EconomieTokens (reduction de la consommation Claude) -- APPLIQUE, a valider a l'usage

#### Configuration Claude Code -- APPLIQUE
- `.claude/settings.json` : model opusplan (Opus en mode plan, Sonnet en execution), effortLevel medium, sous-agents Haiku (CLAUDE_CODE_SUBAGENT_MODEL)
- Plugins blender-agent-skills et mattpocock-skills desactives par defaut ; session art = `Outils/claude_art.bat` (`--settings .claude/settings.art.json`)
- Connecteurs claude.ai coupes (disableClaudeAiConnectors) ; ~20 skills hors sujet en off (skillOverrides)
- MCP mort unrealclaude retire (`.mcp.json` supprime, settings nettoyes)

#### Contexte de demarrage -- APPLIQUE
- CLAUDE.md 24 Ko -> ~4 Ko : carte -> `Docs/Architecture/Carte_Architecture.md`, regles transverses -> `Docs/Architecture/Regles_BP.md`, dettes -> `Docs/Dettes.md`, jalons -> Roadmap seulement, maintenance doc + snapshots BP -> som-commit-protocol
- Journal limite a 3 entrees ; journal d'ART_Pipeline_Session limite a 5 lignes (archive `Docs/Archives/ART_Pipeline_Session_Journal_2026-12.md`)
- Skills som-* versionnes dans `.claude/skills/` (synchro claude.ai coupee pour ce projet via settings.local.json) ; `Docs/Skills/` supprime ; session-start ne relit plus CLAUDE.md et lit seulement l'entree du haut du Journal ; jalon-design lit Decisions.md par section
- Tout le travail passe par Claude Code (claude.ai ne relit plus le repo)

#### Etat final
Demarrage de session estime de ~30k a moins de 8k tokens ; a mesurer avec /context a la prochaine session.

### 17/12/2026 -- Planification C2 (session claude.ai) -- DESIGN

#### Structure du cycle -- DESIGN (valide par Nico)
- C2 = deux regions jouables enchainees : C2a Sortie du village (2 zones de mobs + arene Boss1 ; armes + radial) puis C2b Montagne de Gnome (2 zones + arene Boss2 ; magie + ennemis de la montagne)
- Deite de la montagne = Gnome ; ennemis de la montagne = loups sauvages (pas la Tribu Loup, reservee a l'Acte 2), taupes, blobs
- Forge des C2, cote montagne (C2b) : gestion des armes, arbres de talents d'armes, consommables ; arc (COMBAT-BowPOC) en C2b avec la forge
- Montee de niveau confirmee : depense d'Essence a la fontaine sur les 7 stats (SYS-LevelUp, C2a)
- Consommables utilisables en combat dans le radial ET dans les quickslots
- Menu pause + inventaire/objets poses des la Phase 1
- Animations du heros : source non choisie (Nico cherche un outil ou plugin pilotable par Claude) -> ANIM-Pass1 scinde en ANIM-Pass1-Tech (Phase 1) et ANIM-Pass1-Hero (Phase 4), COMBAT-ArmesTuning apres

#### Decisions d'architecture -- DESIGN
- SYS-TalentTree generique : un seul systeme d'arbre (donnees + composant + widget) pour les armes et la magie
- Emplacement generique sort-ou-objet pour radial et quickslots (aujourd'hui MagicComponent.Quickslots = sorts seuls) -> a trancher en som-jalon-design de SYS-Consumables
- Menu pause = inventaire, equipement, stats, options ; les depenses (niveau, talents, forge) restent aux fontaines / forgeron (decision du 05/06/2026 precisee, pas annulee)
- XP des armes comptee des C2a (SYS-WeaponXP), exploitee par la forge en C2b

#### Reports
- MAGIC-Luna -> C3 ; UI-FountainMenu-Polish -> C4 ; COMBAT-WeaponSwitching fusionne dans COMBAT-BowPOC ; ANIM-DeathMontage fusionne dans ANIM-Pass1-Tech ; ART-Enemies absorbe (mobs faits, Boss2 dans ENEMY-Boss2)

#### Etat final
Plan C2 en 6 phases dans Roadmap_Gameplay.md (C2a / C2b) ; prochain : SESSION-ZonesA1 (design) et Phase 1 cote Claude Code en parallele.

### 17/12/2026 -- ENEMY-Types (attaques specifiques des mobs + vrai vol de Dardelle) -- VALIDE PIE (Nico)

#### Systeme de patterns generalise (Option B validee par Nico)
- Renommes : BP_BossPatternComponent -> /Patterns/BP_EnemyPatternComponent, S_BossPattern -> S_EnemyPattern, BTTask_RunBossPattern -> /AI/BTTask_RunEnemyPattern, AN_BossEvent -> /Animations/AN_EnemyEvent, BPI_BossEvents -> /Patterns/BPI_EnemyEvents (redirecteurs corriges)
- BTTask_RunEnemyPattern : plus aucun cast vers BP_Enemy_Boss_Base ; pose le focus IA sur la cible ; rotation pendant l'attaque = PatternComp.SetAttackTurning (nouveau : AttackTurnRate -1 = inchange, 25 sur le composant du boss)
- BP_Enemy_Boss_Base : SetAttackTurning et AttackTurnRate retires (dans le composant)
- BT_Enemy_Patterns (copie de BT_Boss1) : aggro + BTService_CheckAggroDistance, RunEnemyPattern (face 60 deg) -> Wait 0.5, sinon MoveTo par pas de 0.8 s, retour au point d'apparition

#### Sporgnon -- nuage de spores
- Nouveau clip A_Sporgnon_Attack_Spores (48 i) + AM_Sporgnon_Spores (AN_EnemyEvent "Spores" f20)
- Patterns : Coup de tete 0-170 (cd 1.2), Spores 230-600 (cd 6) ; BP_SporeCloud : rayon 300, 4 s, tick 0.5 s, degats Attaque x 0.4 par tick, ApplyToTarget = point unique (futur Poison)

#### Dardelle -- dard tire + vrai vol
- Nouvel os stinger (re-rig) + clip A_Dardelle_Attack_Shoot (40 i) + AM_Dardelle_Shoot (AN_EnemyEvent "Shoot" f20) ; clips refaits sans vol stationnaire (HOVER 0)
- Patterns : Piqure 0-200 (cd 1.4), Dard 250-1000 (cd 5) ; BP_EnemyProjectile_Homing (copie generique de l'eclat du Boss1, tete chercheuse 0.6 s, degats Attaque x 0.8) ; os stinger masque au tir, repousse en 1.5 s
- BP_FlyingComponent : mode Flying + contrainte de plan horizontal, altitude = sol (rayon) + 80 + demi-capsule ; capsule 40/45 ; Dardelle fait face a sa cible (rotation par controleur) ; mort = Land -> chute au sol

#### PIE (Claude, sans joueur)
- Sporgnon : nuage pose a distance (degats 2/tick au niveau 1), puis coups de tete au contact
- Dardelle : vole a 125 cm (mode Flying), tire le dard a 650 cm (projectile, os masque puis visible), se rapproche et pique ; a la mort passe en chute et touche le sol
- Boss1 (L_Boss1Test) : Bond / Fauche joues, rotation 25 pendant les patterns et 120 hors attaque -> pas de regression
- Tous les BP ennemis compilent ; aucune erreur Blueprint au runtime

#### Bugs resolus
- RenameGraph HandleBossEvent -> HandleEnemyEvent sur l'interface : l'evenement de Boss1 devenait orphelin (Missing Event) -> renommage annule (dette)
- Reimport d'un SK existant (Interchange) : les nouveaux clips ne sont pas importes -> FBX complet importe dans un dossier temporaire puis consolidate_assets + rename (references des montages et de l'ABP conservees) ; piege note dans ART_Pipeline.md
- Dardelle invisible et Sporgnon qui disparait pendant les Spores (signale par Nico) : premier essai par import "animations seules" (FBXIT_ANIMATION) -> os root a l'echelle 1 au lieu de 100, mesh 100 fois trop petit ; clips reimportes avec le mesh, echelle 100 verifiee sur les 12 clips

#### Dettes restantes
- Renommer HandleBossEvent -> HandleEnemyEvent (recreer les evenements des 3 implementeurs) -> nettoyage opportuniste
- BP_Boss1_Shard a migrer vers BP_EnemyProjectile_Homing -> nettoyage opportuniste
- Focus IA garde sur le heros apres perte d'aggro (ClearFocus dans BTService_CheckAggroDistance) -> nettoyage opportuniste
- Placeholders : nuage = sphere translucide, dard = cone ; pas de VFX ni de son -> C2

#### Etat final
Sporgnon et Dardelle ont chacun deux attaques (contact + distance), Dardelle vole vraiment ; valide en jeu par Nico dans L_MobsTest.

### 17/12/2026 -- ART-Mobs Sporgnon + Dardelle (gen3d A a Z) -- VALIDE PIE (Nico)

#### Contexte
- Demande Nico : deux nouveaux mobs dans l'esprit des references Secret of Mana (champignon, abeille), pipeline Lapyn complet sans validation intermediaire
- Designs ORIGINAUX (pas de copie des sprites ni des noms SoM d'origine) : **Sporgnon** (champignon trapu, chapeau bleu-vert a pois creme, air grognon, 2 pieds-racines) et **Dardelle** (guepe dodue volante, yeux ambre, abdomen raye ocre/brun, dard ivoire, 4 ailes) -- noms renommables

#### Art (detail : ART_Pipeline_Session.md)
- Concepts Qwen-Image-Edit 2511 sur toile blanche (3 graines chacun, s42 retenue) -> TRELLIS.2 (155 s / 72 s) -> nettoyage high/low (8 000 / 9 000 tris), UV, bake OptiX 2048 (BC, N, ORM), QA game PASS
- Rigs par script, poids par zones (deterministes) : Sporgnon 6 os (body_squash, cap, foot_l/r), Dardelle 7 os (thorax, head, abdomen, wing_l/r) ; rig_check unreal PASS
- 5 clips chacun (anim_build.py) : Sporgnon Idle / Walk / Attack_Headbutt (impact f19) / Hit / Death ; Dardelle Idle / Fly / Attack_Sting (impact f22) / Hit / Death ; vol stationnaire de Dardelle dans les clips (canal haut 0,55 m), chute au sol a la mort

#### UE5.9 (par script MCP, sans validation intermediaire)
- /Game/Art/Mobs/Sporgnon/ et /Dardelle/ : SK, squelette, A_* (5), T_*_BC/N/ORM, MI_* (M_Master_PBR), ABP_* (copie d'ABP_Lapyn, squelette remplace, Idle/Walk ou Idle/Fly), AM_* (Headbutt/Sting avec AN_EnemyContactHit piste Enemy, Hit, Death sans auto blend out)
- DT_Prog_Sporgnon (PV 70/90/115, Attaque 5/6/8, Defense 1/2/3) ; DT_Prog_Dardelle (PV 40/52/68, Attaque 6/7/9, Defense 0/0/1)
- BP_Enemy_Sporgnon / BP_Enemy_Dardelle : copies de BP_Enemy_Lapyn (aucun BP existant modifie) ; reglages dans Docs/Blueprints/BP_Enemy_Sporgnon.md et BP_Enemy_Dardelle.md
- Carte de test /Game/Maps/Test/L_MobsTest (copie de L_C1_Zone01) + Spawn_Sporgnon_Test et Spawn_Dardelle_Test dans la salle de depart ; L_C1_Zone01 non modifiee

#### PIE (Claude, sans joueur)
- Les deux mobs apparaissent, poursuivent le heros et jouent leur montage d'attaque ; heros immobile tue puis reapparition (OnWorldReset) ; aucune erreur Blueprint dans le log

#### Bug resolu
- Textures absentes en jeu : la suppression du materiau cree par l'import avait remis le slot sur WorldGridMaterial ; MI_Sporgnon / MI_Dardelle reassignees par SkeletalMeshToolset.SetMaterial (piege note dans ART_Pipeline.md)

#### A faire (Nico)
- Valider en jeu dans L_MobsTest : orientation, taille, lisibilite, portee des coups (AttackRadius / ContactHitRange), vitesse, equilibrage
- Decider ou placer les mobs (MAP-Zone1, C2) ; pas de son ni de VFX

### 17/12/2026 -- HUD-LockOutline (halo de la cible verrouillee) -- VALIDE PIE

#### Halo de lock -- VALIDE PIE (Nico)
- Le point de lock (quasi invisible sur le Boss1) est remplace par un halo flou rouge sombre autour de la silhouette de la cible ; independant de la taille du mob/boss, aucun reglage par ennemi
- BPI_Lockable.GetLockMeshes -> Meshes + StencilValue ; convention stencil 1 = ennemi (rouge sombre), 2 = autre lockable (autre couleur, provisoire bleu)
- BP_Enemy_Base.GetLockMeshes : SkeletalMesh + StaticMesh visibles de l'ennemi et de son arme, stencil 1 (herite par Lapyn, Knight, Boss1)
- PC : SetLockHighlight (CustomDepth + stencil), RefreshLockHighlight / ClearLockHighlight branches sur OnLockOnActivated / OnLockOnDeactivated (InitializeSystems), HighlightedTarget retient la cible allumee
- Materiau M_PP_LockHalo + MI_PP_LockHalo (/Game/VFX/PostProcess), post-process apres tonemapping sur FollowCamera ; r.CustomDepth=3 dans DefaultEngine.ini
- Masquage par profondeur : le halo n'est pas dessine la ou la scene est plus proche que la cible (DepthBias 50) -> heros, armes, sorts, PNJ, objets et murs masquent le halo
- Point de lock masque (PC.bShowLockDot = false), widget conserve
- PIE (L_C1_Zone01) : lock, changement de cible gauche/droite, mort de la cible (re-selection) et delock -> seule la cible courante a le halo

#### Bugs resolus
- Halo visible par-dessus le heros : cause = le materiau ne connaissait que la silhouette de la cible (stencil) ; essai heros en stencil 3 puis abandon (chaque arme/sort/PNJ aurait du etre tague) ; fix = test de profondeur SceneDepth vs CustomDepth dans le materiau

#### Documentation
- Dette "cast BP_Enemy_Base dans UpdateLockOnUIIndicator / GetLockMesh" fermee dans 4 docs : le cast n'existait plus depuis le 15/12 (GetLockDotLocation)

#### Dettes restantes
- Widget du point de lock a supprimer : ReceiveTick (UpdateLockOnRotation) et IA_SwitchTarget testent IsValid(LockOnIndicatorWidgetRef) -> basculer sur bisLockOnActive d'abord -> nettoyage opportuniste
- Couleur OtherColor (lockables non ennemis) provisoire -> au premier lockable non ennemi

#### Etat final
Cible verrouillee lisible sur tous les ennemis (halo par silhouette, masque par ce qui est devant) ; prochain : planification C2.

### 17/12/2026 -- QA-DettesC1 (purge des dettes C1) -- VALIDE PIE

#### Combat heros -- VALIDE PIE (Nico)
- Saut confirme en jeu (simple, maintenu, double, mural) : dette du 15/12 close
- CanAttack supprime (toujours true, jamais mis a false) : variable retiree de BP_ComboManagerComponent (EquipWeapon, ResetCombo, HandleAttack) ; HC.IA_Attack_Light/Heavy bloquees si Is Rolling ou Is Dashing
- Bug resolu : une attaque pendant la roulade coupait le montage de roulade avant OnCompleted -> Is Rolling / bIsInvincible pouvaient rester a true ; fix = attaques bloquees pendant roulade/dash
- Bug resolu : roulade en lock-on vers la camera ; cause = condition inversee dans IA_Dodge (orientation vers l'input seulement si VSize < 0.1) ; fix = >= 0.1

#### Lock-on -- VALIDE PIE (Nico)
- Bug resolu : point de lock fige a l'ecran pendant la roulade puis revenant sur la cible ; cause = PC.ReceiveTick sautait UpdateLockOnUIIndicator pendant roulade/dash (meme condition que la rotation camera) ; fix = point mis a jour a chaque image, seule la rotation camera reste coupee pendant l'esquive
- Point de lock du Boss1 "invisible" : affiche et bien place (verifie en PIE), mais 3 x 4 px bleu clair sur la tete verte -> remplace par une surbrillance du contour (HUD-LockOutline, prochain jalon)

#### Boss1 -- VALIDE PIE (Nico)
- Fauche : cooldown 2.5 -> 3.2 s (essai a 4 s trop lent)
- Bug resolu : Eclats jamais lances ; cause = boucle de BP_BossPatternComponent.SelectPattern bornee a Length - 2 (DSL (range (- Length 1)) alors que range est exclusif) -> le dernier pattern n'etait jamais candidat ; fix = (range Length) ; PIE phase 2 : 300 -> Fauche, 500/800 -> Bond ou Eclats, 1300 -> Eclats
- Eclats a hauteur du heros : SpawnShard part devant le boss (+150) a la hauteur du centre du heros (avant : centre du boss + 50, au-dessus de la tete)
- Eclats tete chercheuse : BP_Boss1_Shard.HomingDuration 0.5 s / HomingAcceleration 3000, puis trajectoire droite (esquivable) ; PIE : eclat lance a +20 deg ramene de ~500 a ~125 du heros, z = 92

#### Decisions
- Nouvelles animations du heros : reportees, a rediscuter (Mixamo recommande)
- Affinage des armes (hache, timings) -> jalon dedie COMBAT-ArmesTuning ; equilibrage Lapyn -> SYS-ZoneLevel

#### Dettes restantes
- IA_Dodge : LastAxisX/Y non remis a zero au relachement du stick -> nettoyage opportuniste
- Montage de roulade sans OnInterrupted -> nettoyage opportuniste
- Eclats et Fauche a affiner a l'oeil

#### Etat final
Dettes C1 purgees ou reaffectees a des jalons ; prochain : HUD-LockOutline.

### 16/12/2026 -- MAP-C1Level + Lapyn jouable -- VALIDE PIE (C1 COMPLET)

#### Lapyn ennemi jouable -- VALIDE PIE (Nico)
- BP_Enemy_Base generalise : AttackMontage / HitMontage / DeathMontage (remonte de Boss_Base), DoContactHit (cone 120 deg, ContactHitRange 150, degats = Attaque x ContactDamageMul) declenche par AN_EnemyContactHit ; sans montage = comportement historique (Knight a l'epee)
- Mort avec DeathMontage : IA detachee, capsule ignore Pawn, montage joue en entier + 0.3 s, puis orbe d'Essence et destruction ; Boss_Base.KillMeNow ne joue plus le montage (le parent le fait)
- Debug du Tick retire (DrawDebugSphere + DrawDebugString)
- Lapyn : ABP_Lapyn (Idle/Hop par vitesse + DefaultSlot), AM_Lapyn_Bite (AN_EnemyContactHit f18), AM_Lapyn_Hit, AM_Lapyn_Death (sans blend out), DT_Prog_Lapyn (niv 1-3 : 50/65/85 PV), BP_Enemy_Lapyn (capsule 45x52, vitesse 300, AttackRadius 150, BT_Enemy_Base)

#### Carte L_C1_Zone01 -- VALIDE PIE (Nico)
- Blocs simples (sols + murs 5 m, WorldGridMaterial) : salle de depart 20x16 m (PlayerStart + Fountain_C1_Depart) -> couloir 18 m -> salle des Lapyn 24x24 m (3 BP_EnemySpawnPoint, hache au fond) -> couloir 18 m -> arene 40x40 m (BP_BossArenaTrigger, Boss1, Pretresse, Fountain_C1_Boss1 cachee)
- Construite par copie de L_Boss1Test (liens trigger -> boss conserves) ; NavMesh sur toute la carte ; BP_SoM_GameInstance.GameplayMap = L_C1_Zone01

#### Reapparition des ennemis et fontaines -- VALIDE PIE (Nico)
- GameMode.OnWorldReset (repos a la fontaine, ApplyLoadedSave = mort + Reprendre) ; BP_EnemySpawnPoint (EnemyClass, EnemyLevel) detruit et recree son ennemi
- Premiere activation d'une fontaine = GameMode.ActivateFountain (point de reprise + save, sans soin ni reapparition) ; repos (menu) = OnFountainRest (soin, purge, reapparition, save) -- logique des feux Dark Souls
- Fontaine contextuelle : BP_Fountain_Actor.RequiredBossID (cachee tant que le boss n'est pas vaincu) ; WorldState.OnBossDefeated ; Fountain_C1_Boss1 = save post-boss
- FountainID modifiable par instance ; CollectFountainTransform cherche la fontaine par FountainID ; UI_FountainMenu recoit FountainID a la creation (Expose on Spawn)
- BP_Enemy_Base : EnemyLevel Expose on Spawn, AutoPossessAI = Placed in World or Spawned

#### Bugs resolus
- Premiere activation soignait et faisait reapparaitre les ennemis : cause = activation via OnFountainRest ; fix = ActivateFountain (save seule)
- Repos a la fontaine de l'arene -> reprise a la fontaine de depart : cause = UI_FountainMenu passait FountainID None et CollectFountainTransform prenait l'index 0 ; fix = FountainID passe au menu + recherche par ID
- FountainID non modifiable par instance (toutes les fontaines = Fountain_A1_Default) : fix = Instance Editable
- Piege : Expose on Spawn expose aussi AttackRadius (valeur de la base 200 ecrasait les 150 de Lapyn) -> AttackRadius n'est plus expose

#### Dettes restantes
- Geometrie placeholder (rectangles) ; vraie zone -> MAP-Zone1 (C2)
- Lapyn : pas de son, pas de VFX ; equilibrage a l'oeil -> C2

#### Etat final
C1 jouable de bout en bout sur L_C1_Zone01 : depart, Lapyn, fontaine, hache, boss, fontaine post-boss, mort et reprise ; prochain : planification C2.

### 16/12/2026 -- SYS-LoadGame (page d'accueil, chargement au lancement) -- VALIDE PIE

#### Page d'accueil -- VALIDE PIE (Nico)
- L_MainMenu = carte de demarrage du jeu (GameDefaultMap ; l'editeur demarre toujours sur NewMap) ; GameMode BP_SoM_GameMode_Menu (enfant de BP_SoM_GameMode, pas de heros, PC moteur)
- UI_MainMenu : Nouvelle partie / Reprendre / Effacer la sauvegarde ; Reprendre et Effacer grises sans save ; focus clavier/manette
- UI_ConfirmDialog reutilisable (Oui/Non, focus sur Non, dispatcher OnAnswered) : Nouvelle partie avec save existante et Effacer demandent confirmation
- BP_SoM_GameInstance (GameInstanceClass du projet) + E_SoM_LaunchIntent : l'intention du menu traverse OpenLevel ; GameplayMap = L_Boss1Test en attendant MAP-C1Level

#### Chargement -- VALIDE PIE (Nico)
- BP_SoM_GameMode : HasSave / LoadGame / DeleteSave = points d'entree uniques ; ApplyLoadedSave = seul chemin de chargement (lancement + mort) ; dispatcher OnGameLoaded
- Reprendre : le GameMode charge une image apres le BeginPlay de tous les acteurs (fondu noir), applique la save, heros a la fontaine
- PC.OnHeroDied appelle GameMode.ApplyLoadedSave (plus de boucle LoadData en double)
- BP_Enemy_Boss_Base et BP_WeaponPickup se reverifient sur OnGameLoaded (boss vaincu / arme deja ramassee disparaissent)
- L_Boss1Test : fontaine Fountain_Test_Depart posee a cote du PlayerStart (la carte n'en avait pas)
- PIE Nico : ramassage de la hache et mort du boss sauvegardes et restitues par Reprendre ; arme equipee restituee

#### Bugs resolus
- Rechargement apres mort cumulatif : cause = Inventory.LoadData faisait Array_Add (doublons) et Magic.LoadData gardait les deites debloquees depuis la save ; fix = SET de DiscoveredWeapons, Map_Clear(UnlockedSpells) avant UnlockDeity ; PIE : deux chargements de suite -> Sword, 2HSword, Axe, Dagger sans doublon
- Reprise toujours avec l'epee : cause = ComboManager.LoadData n'appelait que ComboManager.EquipWeapon (combo seul, pas de spawn ni de posture) ; fix = GetOwner -> HC.EquipWeapon(CurrentWeaponID de la save) si != None
- Piege outil : BlueprintDslToolset.Write supprime les boites de commentaire des entrees non reecrites du meme graphe -> commentaires remis sur PC, Boss_Base, Magic ; utiliser Edit (scope graphe) pour les modifications ciblees

#### Dettes restantes
- Heros place exactement a la transform de la fontaine au chargement (pas de decalage) -> a surveiller en MAP-C1Level
- Saves anterieures au 16/12 sans UnlockedDeities -> heros sans deite au chargement (effacer la save)
- CollectSaveData recree la save a chaque fontaine : ActivatedFountains ne garde que la derniere -> C2

#### Etat final
Le jeu demarre sur une page d'accueil, Reprendre restitue la partie sauvee et la mort recharge l'etat sauve ; prochain : MAP-C1Level.

### 16/12/2026 -- Fix materiau ennemis -- PIE

#### Materiaux ennemis -- corrige (Claude Code)
- Bug resolu : Boss1 (et Knight) gris sur L_Boss1Test (cause : BP_Enemy_Base.SkeletalMesh avait un override M_Mannequin herite par tous les enfants, masquant MI_Boss1) -> override supprime dans BP_Enemy_Base ; chaque ennemi affiche les materiaux de son modele
- Verifie : plus aucun override sur les BP ennemis ; instance du boss dans L_Boss1Test = MI_Boss1

### 16/12/2026 -- SYS-FixSaveMagie -- PIE

#### Sauvegarde de la magie -- PIE (Claude Code)
- Bug resolu : BP_MagicComponent.SaveData et LoadData etaient inverses (cause : evenements BPI_Saveable cables a l'envers) -> la save n'etait jamais ecrite et le chargement ecrasait la save avec l'etat courant
- Bug resolu : LoadData debloquait toutes les deites de DT_Deities non verrouillees (cause : pas de liste des deites debloquees dans la save) -> ajout de BP_SaveGame_SoM.UnlockedDeities
- Save completee : UnlockedDeities, SpellLevels, TalentPoints, Quickslots ; anciennes saves sans raccourcis -> defauts gardes
- PIE : save dans un emplacement de test, PIE neuve, load -> Lumina (4 sorts), 3 points de talent, raccourci Up modifie restaures ; emplacement de test supprime

#### Etat final
Progression magique sauvegardee correctement ; dette levee avant MAP-C1Level.

### 16/12/2026 -- UI-RadialRefacto (10 points de l audit du radial) -- VALIDE PIE

#### Radial -- PIE (Claude Code)
- Deblocage sauvegarde : BP_WorldStateComponent.UnlockedFeatures + UnlockFeature/IsFeatureUnlocked, BP_SaveGame_SoM.UnlockedFeatures ; HC.bRadialUnlocked supprime (PC.OpenRadial, BP_WeaponPickup, BP_Debug_UnlockDeity rebranches)
- Noms affichables : FWeaponData.DisplayName (Epee courte, Epee a deux mains, Hachette, Dague) ; description "Puissance x / Vitesse x" ; categorie en clair (Armes / Magie / Sorts)
- Nettoyage UI_Radial_Main : slots generes une fois (avant : a chaque arme dans la boucle + encore dans Construct), angle decimal unique (GetAnglePerSlot), SnapToSelected / RefreshSelection, DebugPrintVar retires, noms internes de RadialMode documentes
- Ralenti : existait deja (0.15) -> variable PC.RadialTimeDilation ; UI_TutorialMessage compte en temps reel (un Delay durait ~33 s sous ralenti)
- Decouplage : le PC passe HeroRef au widget (plus de GetPlayerPawn dans le radial)
- Manette : IMC_Radial un cran par appui (InputTriggerPressed sur stick, croix, boutons ; avant : le stick tournait a chaque image) + croix gauche/droite ; pas de selection par angle de stick (la roue tourne sous le stick)
- Souris recentree a l'ouverture ; raccourcis rapides = BP_MagicComponent.Quickslots (source unique, Get/SetQuickslotSpell) ; PC.QuickslotUp/Left/Right et MagicComponent.QuickslotSlots supprimes ; UI_QuickslotIcon lit la magie
- PIE : radial verrouille avant ramassage, debloque apres (UnlockedFeatures = Radial), ouvert en ralenti 0.15 sur l'arme equipee, noms et description corrects, D / stick / croix = 1 cran, validation -> arme equipee + vitesse 1.0 ; icones HUD Up/Left/Right = Lumina_Heal/Attack/Buff

#### Dettes restantes
- BP_MagicComponent : SaveData et LoadData inverses (constate, non corrige) ; Quickslots non sauvegardes
- Sauvegarde/rechargement de UnlockedFeatures non teste en jeu (code symetrique de DefeatedBossIDs)

#### Etat final
Radial nettoye et coherent ; valide en jeu par Nico.

### 16/12/2026 -- COMBAT-Hache1H -- VALIDE PIE

#### Hache a une main -- PIE (Claude Code)
- Art : SM_Hache1H + T_Hache1H_BC/N/ORM + MI_Hache1H importes dans /Game/Art/Weapons/Hache1H (commit 'content: art Hache1H')
- BP_Weapon_Base : composant WeaponStaticMesh (vide, sans collision) pour les armes en StaticMesh (option A du design, Hache1H_Design.md)
- BP_Weapon_Axe (copie de Sword, RowName Axe_01) : SM_Hache1H, boite de frappe sur le fer (Z -75) ; PIE : hache en main dans l'axe de l'epee, boite a ~46 cm de la main
- DT_Weapons.Axe_01 rempli : Type Sword (posture epee en C1), Level 1, coeff 1.3, vitesse 1.0, Damage 7, crit 60 / 0.15, combo DT_Combo_Axe, Idle_Sword_1H
- DT_Combo_Axe : copie de DT_Combo_Sword (WeaponID Axe_01, memes montages et enchainements) -- base du combo propre a la hache en C2
- HC : bRadialUnlocked renomme (espace final retire, PC et BP_Debug_UnlockDeity suivent) ; DiscoveredWeapons par defaut = Sword_01, 2HSword_01
- BP_WeaponPickup generique (BPI_Interactable) + UI_TutorialMessage (bandeau 5 s) ; pose dans L_Boss1Test devant le depart
- PIE : IA_Interact simule -> pickup detruit, Axe_01 ajoute, radial debloque et ouvert en categorie Armes (epee, epee 2M, hache), message affiche
- Bug resolu (retour Nico) : hache sans attaque ni posture -- cause : InitComboTree ne garde que les etapes dont WeaponID = arme courante (DT_Combo_Sword = Sword_01) et ABP_Manny_Platforming.WeaponType ne gere pas Axe ; fix : DT_Combo_Axe + Type Sword ; PIE : attaque legere -> AM_Light_Sword_1, etape Light1
- Bug resolu (retour Nico, existait avant) : radial toujours en surbrillance sur la 1re arme -- cause : UI_Radial_Main.Construct refaisait SetSelected(index == 0) apres PopulateWeaponSlots ; fix : SetSelected(index == SelectedIndex) ; PIE : hache equipee -> seul le slot Axe_01 en surbrillance
- Piege : DataTable export/fill JSON perd les TMap a cle enum (NextSteps vides) -> utiliser DataTableToolset.SetRows (valeur = nom d'etape direct)
- Bug resolu : boite de frappe de la hache du mauvais cote -- cause : WeaponMesh herite (pitch 180, Z -30) sert de reference ; fix : mesure en PIE puis boite a Z -75

#### Dettes restantes
- Hache : boite de frappe et position sur le socket HandGrip_R a affiner a l'oeil
- Saves existantes : LoadData ajoute les armes deja sauvegardees (une vieille save peut contenir Axe_01) -> effacer la save de test si le pickup n'apparait pas

#### Etat final
Hache ramassable et utilisable (posture + combo epee), radial debloque au ramassage avec tutoriel, surbrillance du radial corrigee ; valide en jeu par Nico.

### 16/12/2026 -- Motion Warping + rotations boss/heros -- VALIDE PIE

#### Rotations -- PIE
- Plugin MotionWarping active (.uproject) ; composant MotionWarping sur HC
- Heros : RotateTowardLockTarget -> cible Motion Warping AttackTarget + piste Warp (rotation seule, 30 % du montage) sur les 7 montages d'attaque ; camera non suivie pendant l'attaque, retablie par ResetCombo ; PIE : 90 -> 0 deg en ~0.4 s
- Boss : focus IA sur le heros (StartEncounter/EndEncounter) ; rotation 120 deg/s hors attaque, 25 deg/s pendant un pattern (SetAttackTurning, appele par BTTask_RunBossPattern) ; pattern lance seulement si le heros est a moins de 25 deg de sa face ; essais 150 (trop rapide) puis 90/15 (trop lent) sur retours de Nico ; PIE : demi-tour en ~1.2 s puis Fauche lancee a ~23 deg
- Essai abandonne : Motion Warping sur le boss -- cause : les anims ennemies tournent sur un composant SkeletalMesh secondaire (pas le Mesh du Character) donc aucun root motion ; changements annules (root motion des clips, pistes Warp, composant)
- Bug resolu : reglages de rotation du boss ignores -- cause : BP_AIController_Enemy_Base.OnPossess force orient-to-movement 540 deg/s ; fix : reglages poses dans StartEncounter

#### Dettes restantes
- Roulade en lock-on : part vers la camera au lieu de la direction d'input de deplacement -> ANIM-Pass1 (C2)

#### Etat final
Boss et heros pivotent progressivement, valide en jeu par Nico ; prochain : COMBAT-Hache1H.

### 16/12/2026 -- ENEMY-Boss1 -- VALIDE PIE

#### Boss Mante de quartz -- VALIDE PIE (carte L_Boss1Test, Nico)
- Import art : SK_Boss1 + 7 clips dans /Game/Art/Mobs/Boss1 ; ABP_Boss1 (Idle/Walk par vitesse + slot) ; 5 montages AM_Boss1_* avec AN_BossEvent (piste "Boss")
- BP_Enemy_Base parametre : KnockbackStrength, bUseOverheadHealthBar, BehaviorTree (lance par BP_AIController_Enemy_Base), EquipWeapon garde par IsValidClass
- BP_Enemy_Boss_Base : rencontre (StartEncounter/EndEncounter), phase 2 a 50 % PV, mort jouee jusqu'au bout, reset complet a la mort du heros, barre UI_BossBar
- BP_BossPatternComponent + S_BossPattern + BTTask_RunBossPattern + BT_Boss1 : choix de pattern par portee / phase / cooldown / poids
- BP_Enemy_Boss1 : Fauche (cone), Bond sismique (LaunchCharacter + impact), Eclats en phase 2 (3 BP_Boss1_Shard) ; degats par AnimNotify via BPI_BossEvents
- SetStatBounds (BP_AttributeSet_Base) : plancher de PV du heros a 1 pendant le combat tutoriel
- BP_NPC_Pretresse : soin a <= 10 % PV, 50 % de HealthMax via BP_Spell_Heal, applique a 20 % d'un montage placeholder, halo NS_Heal_Halo, cooldown 8 s
- BP_WorldStateComponent (HC, BPI_Saveable) + BP_SaveGame_SoM.DefeatedBossIDs : boss vaincu non respawn apres save
- BP_BossArenaTrigger ; carte de test /Game/Maps/Test/L_Boss1Test (NewMap non touchee)
- HC : epee une main (Sword_01) equipee au BeginPlay si aucune arme
- Bug resolu : tous les ennemis avaient le maillage / la table du boss -- cause : reglages de BP_Enemy_Boss1 ecrits sur les templates de BP_Enemy_Base (get_object au lieu de get_object_for_blueprint) ; fix : valeurs d'origine remises sur la base, surcharges propres a Boss1
- Bug resolu : Patterns vide au runtime -- cause : template de composant herite modifie sans effet ; fix : Patterns en variable d'acteur passee a Init
- Bug resolu : montage de mort coupe -- cause : abort tardif de la tache BT -> StopPattern -> Montage_Stop de tous les montages ; fix : garde bIsRunning dans StopPattern
- Bug resolu : Accessed None SpawnedWeapon a la mort du boss (sans arme) ; fix : IsValid avant DestroyActor dans BP_Enemy_Base
- Bug resolu : boss immobile -- navmesh de la carte de test incomplete ; fix : RebuildNavigation

#### Dettes restantes
- Rotation instantanee du boss vers le heros avant chaque pattern -> rotation progressive (ENEMY-Boss1 polish / C2)
- Placeholders : eclats (cone), animation + VFX de soin, modele de la Pretresse
- Equilibrage Fauche (heros immobile : 100 PV en ~15 s)
- Boss vaincu puis rechargement sans save : reapparait (pas de save auto post-boss en C1)

#### Etat final
Le combat Boss1 est jouable de bout en bout dans L_Boss1Test ; prochain jalon COMBAT-Hache1H (ramassage -> deblocage radial).

### 16/12/2026 -- ENEMY-Boss1 (design valide + art) + COMBAT-Hache1H (art) -- DESIGN / ART

#### ENEMY-Boss1 : fiche de design -- DESIGN valide par Nico
- Docs/Architecture/Boss1_Design.md : Mante de quartz (concept A), BP_Enemy_Boss_Base + BP_Enemy_Boss1 + BP_BossPatternComponent + BT_Boss1 minimal, Fauche / Bond sismique / Eclats (phase 2 a 50 % PV), UI_BossBar, BP_WorldStateComponent sur HC (BPI_Saveable, DefeatedBossIDs)
- Reponses Nico : Essence en BP_EssenceOrb + loot au sol ; reset complet a la mort du heros (boss suivants) ; decisions a ecrire dans Decisions.md a la validation du jalon
- Combat tutoriel : heros et Pretresse tombent dans une fosse (sans la Suivante), couloir, hache a une main pres d'un squelette, arene. Pas de mort possible (plancher de PV a 1 pendant la rencontre, a verifier dans le graphe) ; la Pretresse lance le sort de soin du heros (50 %) a 10 % PV, applique a 20 % d'une animation placeholder, halo ou pluie d'etoiles
- Roadmap : nouveau jalon COMBAT-Hache1H juste apres ENEMY-Boss1 ; MAP-C1Level inclut fosse + couloir ; boss = orbe (et non sol)
- Lore : scene fosse + gardienne ajoutee au parcours Acte 1

#### Art Boss1 -- ART (hors UE, a importer)
- Concept Qwen sur toile blanche (NoobAI ecarte pour les creatures), TRELLIS.2, low 24 998 tris, textures 2048, QA game PASS
- Rig scripte 14 os + 7 clips (Idle, Walk, Sweep, Leap, Cast, Hit, Death) via anims_boss1.json, evenements pour les AnimNotify
- Export C:\AI\Blender\Boss1\export\SK_Boss1.fbx (reimport verifie) ; anim_preview.py : cle apercu_echelle
- Bug resolu : tangage arriere -> carapace dans le sol, corps souleve par la correction de sol ; fix = pencher le torse et relever la cape

#### Art Hache1H -- ART (hors UE, a importer)
- Concept Qwen (hachette a une lame), TRELLIS.2, 70 cm, low 3 000 tris, textures 1024, QA game PASS
- Pivot a la poignee (z 0,16 m) pour le socket HandGrip_R ; export C:\AI\Blender\Hache1H\export\SM_Hache1H.fbx (reimport verifie)

#### Dettes restantes
- Import UE de SK_Boss1 et SM_Hache1H (editeur ferme) -> ENEMY-Boss1 / COMBAT-Hache1H
- Fiches Enemy_AI_Behavior.md et BP_AIController_Enemy_Base.md perimees (BT reel) -> a regenerer en debut d'ENEMY-Boss1
- Couverture UV de la hache 21 % -> resserrer si floue en jeu

#### Etat final
Boss1 et la hache existent en FBX, la fiche du boss est validee : prochain jalon ENEMY-Boss1 dans l'editeur, puis COMBAT-Hache1H.

### 16/12/2026 -- SESSION-Mappemonde -- DESIGN

#### Nouvelle mappemonde -- DESIGN (validee par Nico, placeholder)
- Disposition tiree d'une ebauche de Nico, mise au propre en plan vectoriel par Claude Code (3 iterations), puis rendu peint par ChatGPT a partir du plan
- Continent central (Arbre au bord nord, Dryade, Sylphide, Lumina, Luna) ; iles d'Ombre et d'Ondine (bateau seulement) ; grande ile sud (desert occupe par l'Empire, Empire, volcan Athanor, monts de Gnome, village du heros a la pointe)
- Village du heros enclave : sorties par l'Empire ou par volcan + desert
- 5 ports, 3 routes : Lune <-> village du sable, sud-est <-> imperial, sud-est <-> Ondine ; Ombre sans port
- Falaises du vent accessibles seulement par les marais de Sylphide ; village de la Lune autour de la pierre demi-lune
- Fichiers versionnes dans Docs/Lore/ : carte avec noms, carte sans texte (legende externe), plan vectoriel, ebauche
- Textes de la carte ChatGPT effaces (montage : zones de texte reprises d'un rendu Qwen-Image-Edit, reste de l'image intact), noms reecrits et corriges (Sylphide, village du heros)

#### Pipeline art -- essais
- Qwen-Image-Edit 2511 en repeinture complete : beau rendu mais geographie inventee ; en debruitage partiel (0.55-0.85) : rendu plat et artefacts -> ecarte pour les cartes
- NoobAI-XL en img2img : rendu terne et aplati -> ecarte (workflow d'essai garde : Art/Pipeline/ComfyUI/SoM_NoobAI_img2img_api.json)
- Qwen-Image-Edit reste bon pour effacer du texte

#### Points restant ouverts
- Trajet Acte 1, lieu de l'eveil d'Ombre, itineraire Pretresse : a reprendre avec la nouvelle carte -> SESSION-ZonesA1
- Zone Dryade a retravailler

#### Etat final
Mappemonde de reference versionnee dans Docs/Lore/ et section Mapmonde du Lore reecrite.

---

### 15/12/2026 -- DESIGN-Lore : revue de coherence -- DESIGN

#### Lore_ShadowOfMana.md -- DESIGN
- Heros : soldat emerite du Hub avant la catastrophe ; l'arrivee au Hub (Acte 2) est un retour pour le personnage
- Ombre est venue chercher le heros dans son village natal ; l'eveil du lien (Corruption Phase 2, milieu A1) n'a plus lieu sur la presqu'ile d'Ombre (lieu a definir)
- Presqu'ile/Sanctuaire d'Ombre accessibles tard (pendant la reconstruction du Hub), avec impact narratif
- Principe "rencontre ≠ liaison" : Gnome/Colosse et Salamandre/Forgeron se lient via des arcs dedies (Salamandre : domaine du Volcan, arc forge)
- Mort de l'Oracle fixee en cloture d'Acte 3 ; l'Acte 4 s'ouvre sur ses consequences
- Erreur corrigee : lien Forgeron/"Garcon Loup (Gnome)" -> Forgeron (Salamandre) / Colosse (Gnome)
- Section Mapmonde marquee a refaire (ports, routes, Empire absent, trajet A1) -> SESSION-Mappemonde ; image source de la carte non versionnee (texture UE en LFS seulement)

#### Autres docs
- Combat_StatusEffects.md : Phase 2 declenchee par l'eveil du lien Ombre (plus "Sanctuaire d'Ombre")
- Roadmap_Gameplay.md : SESSION-Mappemonde ajoutee, points ouverts/resolus mis a jour, agent "lore_keeper" a concevoir

#### Etat final
Lore coherent sur les 9 points de la revue ; la mappemonde reste le prochain chantier lore.

---

### 15/12/2026 -- COMBAT-DegatsCritique + QA-NettoyagePreBoss1 -- VALIDE PIE (saut a confirmer)

#### Degats du hero et critique -- VALIDE PIE
- DT_StatList : nouvelles stats Attaque (base 10, max 999) et ChanceCritique (base 0.05, max 0.75) ; chargees par AttributeSet.InitStats
- BP_Weapon_Base.TryDealDamage : Degats = Attaque x WeaponCoeff x critique x bonus coup parfait (la defense reste appliquee par la cible)
- Critique : chance = ChanceCritique hero + ChanceCrit arme, plafond 75 % (decision Nico) ; multiplicateur 1 + DamageCrit/100 ; tirage une fois par touche (bLastHitCrit)
- DT_Weapons : Sword_01 coeff 1 / 20 % / +50 % (10 degats au lieu de 5) ; 2HSword_01 coeff 1.6 / 10 % / +50 % (etait tout a 0 : aucun degat)
- Retour "Critique !" (orange, 0.5 s) dans UI_PerfectHitCue via ComboManager.LastCritHitTime

#### Collisions et touches -- VALIDE PIE
- Anti multi-touche : TryDealDamage ignore une cible deja dans TouchedActors et l'y ajoute (le test Conv_IntToBool(Array_Find) etait faux et la liste jamais remplie)
- Reperes AN_EnableCollision / AN_DisableCollision a 35 % / 55 % : AM_Heavy_Sword_1, AM_2HSword_Heavy1, AM_2HSword_Light2, AM_2HSword_Light3 (n'infligeaient rien)
- BP_Enemy_Base.EquipWeapon : socket HandGrip_R lu sur SkeletalMesh (le modele visible) au lieu de Mesh (CharacterMesh0 vide) -> fin des warnings HandGrip_R (la map n'etait pas en cause)

#### Nettoyage
- Debug retire : DIAG HC.ReceiveDamage (0 occurrence depuis le fix de 20h35), prints HC (LockOn, SHAKE, InitAttributes), AttributeSet (SetStatValue called for, EssenceValue x2), BTTask_PerformAttack x2, UI_FountainMenu "Se Reposer", PC.InitializeSystems ; garde : alerte "GetStatValue key not find", DrawDebugString niveau/PV ennemis, "Menu Inventaire : WIP"
- BP_Enemy_Knight : Enable/DisableWeaponCollision fusionnes avec les doublons _0 (supprimes), prints retires
- ComboManager : NextStepID et AnimToPlay supprimees
- Dettes closes sans modif : ObjectTypeQuery3 = Pawn ; doublon SetStatValue OnHeroDied/AttributeSet.LoadData perime (l'AttributeSet n'a plus de LoadData)

#### Saut -- CORRIGE (a confirmer en jeu)
- Bug : le saut ne marchait plus apres le retrait des prints du HC. Cause : la reconstruction complete de l'EventGraph a recable StopJumping (instruction ecrite apres les blocs de pins de IA_Jump, sans pin d'origine fiable). Fix : StopJumping explicite dans Canceled et Completed

#### Dettes restantes
- Timings a affiner a l'oeil : fenetres ANS_PerfectWindow, reperes de collision des coups lourds / 2HSword, taux de critique
- CanAttack (ComboManager) jamais mis a false
- Bonus coup parfait en variables (pas en stats) -> talents C2

#### Etat final
Degats du hero branches sur ses stats avec critique plafonne, toutes les attaques touchent une seule fois, logs propres : ENEMY-Boss1 peut etre equilibre.

### 15/12/2026 -- COMBAT-PerfectHit -- VALIDE PIE

#### Coup parfait -- VALIDE PIE
- Nouveau notify state ANS_PerfectWindow (/Game/Weapons/Animation/) : Begin -> ComboManager.OpenPerfectWindow(TotalDuration), End -> ClosePerfectWindow (GetComponentByClass, sans cast)
- Fenetre de 0.2 s (temps montage, ~0.16 s reelles) qui finit sur ComboWindow, posee dans les 5 coups legers ; reglable a la main par montage
- ComboManager.HandleAttack : appui dans la fenetre sans appui deja en file (anti-matraquage, bBufferedBeforeWindow) -> le coup suivant part tout de suite, en coup parfait
- Coup parfait : vitesse PerfectHitPlayRate (1.4 au lieu de 1.25) + degats x PerfectHitDamageMultiplier (1.3) appliques dans BP_Weapon_Base.TryDealDamage via bCurrentHitPerfect
- Bonus propre au coup parfait, distinct du critique (decision Nico) : d'autres types de bonus (vitesse, soin...) pourront s'y brancher
- Nouveau widget UI_PerfectHitCue (/Game/UI/Widgets/PerfectHit/) dans UI_HUD_Main (centre, Y -120) : cercle blanc qui se retrecit sur un cercle dore pendant la fenetre + "Parfait !" 0.5 s ; texture T_UI_Ring (source Art/Source/UI/)

#### Dettes restantes
- Bonus du coup parfait en variables du ComboManager (pas encore en stats GetStatValue) -> talents C2
- Stat Attaque du hero absente des degats de l'arme (seul DT_Weapons.Damage compte) -> SESSION-Equilibrage / avant ENEMY-Boss1 si besoin
- Pas de son ni d'effet visuel de coup parfait (texte seul) -> AUDIO / VFX plus tard

#### Etat final
Le combat a son coup parfait : fenetre courte, cible visuelle, enchainement plus rapide et bonus de degats. Prochain jalon : ENEMY-Boss1.

### 15/12/2026 -- HUD-LockOnTarget + HUD-Quickslots + COMBAT-InputBuffer -- VALIDE PIE

#### Point de lock lumineux -- VALIDE PIE
- UI_LockOnIndicator : croix remplacee par T_UI_LockDot (point lumineux 24x24, teinte bleu clair)
- BPI_Lockable.GetLockDotLocation ; BP_Enemy_Base : centre capsule + LockDotOffset (Float, 30 cm, Instance Editable, cat. LockOn)
- PC.UpdateLockOnUIIndicator : cast BP_Enemy_Base + socket supprimes, projette GetLockDotLocation (dans IsValid + not dead) ; la camera vise toujours l'acteur (UpdateLockOnRotation inchange)

#### Cadre cible en haut au centre -- VALIDE PIE
- BPI_Lockable.GetTargetInfo (DisplayName, Level, HealthPercent) ; BP_Enemy_Base : EnemyName (Text, Instance Editable) ; Knight = "Chevalier"
- Nouveau widget UI_TargetFrame (/Game/UI/Widgets/Target/) : nom + "Nv X" + barre PV, Tick lit la cible du LockOn ; ajoute a UI_HUD_Main (ancre haut centre)
- Mini barre PV de l'ennemi masquee quand il est la cible verrouillee (UpdateHealthBarVisibility, appelee aussi par ReceiveDamage)

#### Icones quickslots avec cooldown -- VALIDE PIE
- FSoM_SpellData : champ Icon (Texture2D) ; DT_Spells : icones Lumina Heal/Attack/Buff/Debuff (T_Icon_Lumina_*, sources Art/Source/UI/)
- Nouveau widget UI_QuickslotIcon (/Game/UI/Widgets/Quickslot/) : SlotKey Up/Left/Right, icone + voile BottomToTop + secondes restantes (MagicComponent.SpellCooldowns)
- UI_HUD_Main : 3 quickslots en bas a droite ; lit PC.QuickslotUp/Left/Right

#### File des coups (style Dark Souls) -- VALIDE PIE
- ComboManager : bIsAttacking / bHasBufferedInput / BufferedInput ; HandleAttack met en file pendant un coup (1 appui, le dernier gagne)
- Nouveau notify AN_ComboWindow -> ComboManager.OnComboWindow (via GetComponentByClass sur le porteur, sans cast) : lance le coup en file
- Repere a 65 % des 5 coups legers (AM_Light_Sword_1/2, AM_2HSword_Light1/2/3) ; coups lourds sans repere : enchainement en fin de montage (ResetCombo)
- Fin de chaine : un appui relance un nouvel enchainement depuis Start
- Esquive (IA_Dodge acceptee) : CancelCombo + DisableWeaponCollision de l'arme
- Timer ResetCombo = longueur / 1.25 (vitesse reelle du montage) ; print "Reseting !" retire
- Bug resolu : erreurs "pending kill" / Accessed None sur BP_Enemy_Base.EnableWeaponCollision a la sortie de PIE. Cause : notify d'attaque ennemi apres destruction de SpawnedWeapon. Fix : IsValid(SpawnedWeapon) dans Enable/DisableWeaponCollision

#### Dettes restantes
- Quickslots en double : PC.QuickslotUp/Left/Right vs MagicComponent.QuickslotSlots (le HUD lit le PC) -> UI-RadialRefacto (C2)
- Coups lourds (AM_Heavy_Sword_1, AM_2HSword_Heavy1) et AM_2HSword_Light2/3 sans notify EnableCollision : pas de degats -> ANIM-Pass1 (C2)
- Position exacte de ComboWindow vs DisableCollision non verifiee par script : ajuster a l'oeil dans les montages

#### Etat final
Le lock affiche un point et un cadre cible, les sorts rapides montrent leur cooldown, les coups s'enchainent sans se couper : prochain jalon COMBAT-PerfectHit.

---

### 15/12/2026 -- ENEMY-Base -- VALIDE PIE

#### Lock-on a la mort de la cible -- VALIDE PIE
- PC.UpdateLockOnUIIndicator : IsValid(CurrentTarget) avant le message IsDeadOrDestroyed ; cible invalide ou morte -> indicateur Hidden
- LockOn Tick : cible invalide ou morte -> HandleTargetDeath ; hors portee -> DeactivateLockOn
- DetectAvailableTargets / SelectInitialTarget : IsValid avant chaque message BPI_Lockable
- DeactivateLockOn : appelle toujours OnLockOnDeactivated, puis CurrentTarget = null
- Bug resolu : 124 erreurs/s "pending kill" quand la cible verrouillee meurt, et lock qui reste actif sans ennemi. Cause : message BPI_Lockable envoye a un acteur pending kill (IsValid teste apres le message, ou pas du tout). Fix : IsValid imbrique AVANT chaque message.

#### Fontaine : purge avant la save -- VALIDE PIE
- GameMode : WriteSaveAndApplyFountainEffects scinde en ApplyFountainEffects (HP/MP/ST au max + PurgeCorruption(0)) et WriteSave (SaveGameToSlot)
- OnFountainRest : ApplyFountainEffects -> CollectSaveData -> CollectFountainTransform -> WriteSave : la save contient l'etat soigne et purge
- PurgeCorruption etait deja branche cote GameMode : la dette "UI_FountainMenu PurgeCorruption non branche" etait perimee

#### Stats ennemis par niveau -- VALIDE PIE
- Nouveau composant BP_EnemyStatsComponent (/Game/Characters/Enemies/Components/) : TMap StatValues, GetStatValue / SetStatValue / OnStatChanged, InitStats(Level) depuis ProgressionTable (repli sur le niveau inferieur existant, avec message)
- S_EnemyStatsRow + DT_Prog_EnemyBase (niveaux 1 a 3) dans /Game/Characters/Enemies/Data/
- BP_Enemy_Base : composant EnemyStats + variable EnemyLevel (Instance Editable) ; CurrentHealth et MaxHealth supprimes
- Degats recus = max(1, Degats - Defense x 0.5) ; la mort se declenche une seule fois dans ReceiveDamage (plus dans le Tick) ; SetLifeSpan 0.1 au lieu de DestroyActor
- EssenceDrop lu dans la table (15/20/27) ; BP_Enemy_Sword01 inflige l'Attaque de son porteur (au lieu de 5 fixe)
- Defense abaissee apres playtest : 2/4/6 (au lieu de 5/7/9)
- Debug : DrawDebugString "Nv X  PV a/b" au-dessus de chaque ennemi

#### Epee du hero qui blesse le hero -- CORRIGE (a confirmer en jeu)
- Diagnostic temporaire dans HC.ReceiveDamage : 5 coups de 5 degats avec causer=BP_Weapon_Sword0, instigator=PlayerController
- BP_Weapon_Base : l'overlap n'envoie ReceiveDamage que si OtherActor != Owner et Degats > 0 ; TryDealDamage compare les acteurs (plus les DisplayName)
- Cause exacte du passage du filtre par DisplayName non identifiee ; le diagnostic reste en place jusqu'a confirmation

#### Nettoyage debug
- DebugPrintVar retires : BP_Enemy_Base (EnableWeaponCollision, EquipWeapon, OnSelfUnlocked), BP_Weapon_Base (Enable/DisableWeaponCollision), BP_CombatLockOnComponent (DetectAvailableTargets)
- BP_EssenceOrb n'appelait deja plus de debug

#### Dettes restantes
- PrintString DIAG dans HC.ReceiveDamage : retirer quand plus aucun causer=BP_Weapon_Sword0 dans les logs
- Debug a retirer avant MAP-C1Level : DrawDebugString + DrawDebugSphere (BP_Enemy_Base), prints BTTask_PerformAttack (~870 lignes/min), "Se Reposer : Regen + Save" (UI_FountainMenu), "SetStatValue called for" (AttributeSet)
- Niveau ennemi fixe par la zone -> SYS-ZoneLevel
- Calibrage Essence par niveau -> SESSION-Economie
- Warnings HandGrip_R : instances BP_Enemy_Base posees sans SkeletalMesh
- ObjectTypeQuery3 dans DetectAvailableTargets : probablement Pawn et non PhysicsBody, a verifier

#### Etat final
Les ennemis ont un niveau et des stats en table, le lock-on survit a la mort de sa cible, la fontaine purge avant de sauvegarder : ENEMY-Boss1 est debloque.

### 15/12/2026 -- ART-Hero (modele provisoire) -- VALIDE PIE

#### Generation du hero -- OK (provisoire)
- Concept Nico -> Qwen-Image-Edit 2511 GGUF local (ComfyUI) : planche corps (col roule, tete mannequin) + planche tete separees
- TRELLIS.2 x2 (corps, tete) ; visage reprojete dans Blender ; tete greffee dans le col (t06_01) ; StdGEN essaye puis abandonne
- Nettoyage 30K tris + texture 2048 (t07_01), squelette aux noms UE Mannequin (t07_02), skin auto, export FBX scene en cm (t07_05)
- Scripts : Art/Source/Hero/ ; chaine complete en 1 commande : `bash Art/Source/Hero/chaine_hero.sh` (~1 min)

#### Outil Greffe Heros -- OK
- Art/Source/Hero/Outil_Greffe.bat : Blender avec panneau « Greffe » (hauteur/avance/lateral cm, echelle, inclinaisons, vues), Valider -> greffe_hero.json
- t06_01 relit greffe_hero.json ; reglage Nico : hauteur +5,4 / avance -4,5 / lateral +0,2 cm

#### Integration UE -- VALIDE PIE
- /Game/Art/Characters/Hero/ : SK_Hero, SK_Hero_Skeleton (sockets HandGrip_R/L), T_Hero_BC, MI_Hero (deux faces) ; Rig/ : IK_Manny_ForHero, IK_SK_Hero, RTG_Manny_To_Hero, ABP_Hero_RetargetFromParent
- BP_SoM_HeroCharacter : Mesh = SKM_Manny_Simple invisible (ABP_Manny_Platforming inchange, tick pose toujours) ; nouveau composant HeroVisual (SK_Hero, enfant de Mesh) retargete a l'execution ; EquipWeapon attache l'arme a HeroVisual / HandGrip_R
- PIE : arme en main, 0 erreur de log
- Bug resolu : hero a 76-91 m d'altitude -- cause : FBX exporte depuis une scene en metres -> os root a l'echelle 100 ; fix : scene passee en cm + apply_scale_options=FBX_SCALE_NONE (t07_05)
- Bug resolu : tete decalee / cou penche -- cause : auto-alignement du retarget penchait le cou de 23 deg ; fix : reset de la pose de retarget sur spine/neck/head/clavicules
- Bug resolu : os du cou trop bas -- cause : menton detecte par la couleur de peau, fausse par le cou cache dans le col ; fix : t06_01 ecrit SK_Hero_reperes.json, lu par t07_02
- Bug resolu : arme mal placee -- cause : arme attachee au Mesh Manny (mains a ~18 cm de celles du hero) ; fix : sockets HandGrip sur SK_Hero_Skeleton + attache a HeroVisual

#### Dettes restantes
- Decalage tete/col en posture epee une main (le cou plie, la tete sort du col) : reduire la rotation du cou dans les ops du retarget UE5.9 (les reglages par chaine sont obsoletes) -> ANIM-Pass1 (C2)
- Hit flash sur Mesh plus visible (Mesh invisible) -- deja abandonne
- Hero a refaire par des artistes en cas de vente (art IA non commercial)

#### Etat final
Nouveau hero provisoire en jeu, chaine art rejouable en une commande ; place a ENEMY-Base.

---

---

### Entrees anterieures (17/06/2025 -> 14/12/2026)
Archivees dans Docs/Archives/Journal_Modifications_2025-2026.md

---

## Rappel
Pour la roadmap detaillee : voir Docs/Roadmap_Gameplay.md
Pour les decisions architecturales : voir Docs/Architecture/Decisions.md
Pour les stats et progression : voir Docs/Architecture/Stats_Progression.md
Pour les effets de statut et corruption : voir Docs/Architecture/Combat_StatusEffects.md
Pour l'economie et les drops : voir Docs/Architecture/Economy_Drops.md
Pour le lore et la narrative : voir Docs/Lore_ShadowOfMana.md
Pour la progression armes : voir Docs/Architecture/Weapons_Progression.md
Pour le systeme de save : voir Docs/Architecture/SaveSystem.md
Pour le detail des systemes et les gotchas : voir Docs/Architecture/Systemes_Reference.md

## Historique
- Creation : 17/06/2025
- Derniere mise a jour : 15/12/2026

---

### 15/12/2026 -- INFRA-RetraitUnrealClaude -- COMPLET

#### Retrait de l'agent UnrealClaude -- OK
- Plugins/UnrealClaude/ (169 fichiers, 138 Mo) et Content/UnrealClaude/Scripts/ (10 scripts) supprimes ; entree du plugin retiree du .uproject
- Docs/Session_UnrealClaude.md archive dans Docs/Archives/ (fige)
- CLAUDE.md : « Workflow dual-agent » remplace par « Workflow Claude » (regles de modification Blueprint), protocole des fiches Blueprint allege, sections agent supprimees, demarrage de session Claude Code
- Docs/Blueprints/INDEX.md, Project_Architecture_Index.md : references a l'audit agent remplacees par la regeneration depuis le graphe reel
- Skills som-session-start et som-commit-protocol : regles Blueprint « Claude Code modifie, Nico valide », plus d'audit agent ; copies dans Docs/Skills/

#### Allegement de la doc lue en debut de session -- OK
- CLAUDE.md 30 Ko -> 13 Ko : detail des systemes et gotchas deplaces tels quels dans Docs/Architecture/Systemes_Reference.md ; CLAUDE.md garde une carte, les regles transverses, les dettes
- Journal 28 Ko -> 11 Ko : entrees jusqu'au 14/12/2026 archivees dans Docs/Archives/Journal_Modifications_2025-2026.md
- Skill som-commit-protocol adapte (carte + Systemes_Reference.md, ~5 entrees de journal)

- .gitignore : Docs/Registry/ (essai de dashboard abandonne) et Content/Art/Test/ (essais pipeline art)

#### Decision (Decisions.md)
- Claude modifie les Blueprints via MCP UE5.9 (lecture, presentation, compilation, PIE) ; Nico valide avant commit

#### Dettes restantes
- Skills som-session-start / som-commit-protocol : versions locales mises a jour ; a re-uploader sur claude.ai par Nico (sinon la synchro les ecrase)
- Fiches Docs/Blueprints/ au format allege : a regenerer au fil des jalons (BP_SoM_HeroCharacter deja PERIME)

#### Etat final
Plus d'agent UnrealClaude : Claude Code travaille directement sur les Blueprints du projet UE5.9.

---

### 15/12/2026 -- INFRA-MigrationUE59 -- COMPLET

#### Migration du projet principal -- OK
- Sauvegarde complete du projet 5.7 (git compris, sans caches) : D:\Sauvegardes_SoM\SoM_250617_UE574_2026-12-15 (12 710 fichiers, 1,67 Go)
- SoM_250617.uproject : EngineAssociation 5.9, UnrealClaude desactive (binaires 5.7 seulement), PythonScriptPlugin active, dossier de plugins Reallusion (vide) retire -- commit 8d4a507
- Ouverture en UE 5.9.0 : 66/66 Blueprints compilent sans erreur ni avertissement ; log de chargement identique a la copie testee
- Assets non resauves en masse : chaque asset passe au format 5.9 a sa prochaine sauvegarde

#### Lapyn remplace dans le projet -- OK
- M_Master_PBR + assets Lapyn copies depuis la copie 5.9 ; ancien SK_Lapyn consolide dans le nouveau (l'acteur de NewMap suit), anciens assets supprimes (dont M_Lapyn Phong et SK_Lapyn_PhysicsAsset), nouveaux deplaces dans /Game/Art/Mobs/Lapyn/, redirecteur corrige -- commit 4ca68ee
- /Game/Art/Mobs/Lapyn/ : SK_Lapyn, SK_Lapyn_Skeleton, A_Lapyn_* (5), MI_Lapyn, M_Lapyn_Bouche, T_Lapyn_BC/N/ORM/E

#### Dettes restantes
- Role de l'agent UnrealClaude (desactive en 5.9) et workflow dual-agent a transposer au MCP officiel -> a trancher
- Acteur Lapyn de NewMap (Content/__ExternalActors__/Maps/NewMap/8/N4/) jamais versionne -> a trancher avec Nico
- Copie SoM_250617_UE59 : supprimee le 15/12/2026

#### Etat final
Projet en UE5.9, pilotable par Claude Code via le MCP officiel ; Lapyn PBR avec veines dans le jeu.

---

### 15/12/2026 -- Migration UE5.9 VALIDEE + veines Lapyn

#### Test PIE copie 5.9 -- OK (pas de regression)
- Erreurs PIE : 3 x 124 Blueprint Runtime Errors dans BP_SoM_PlayerController.UpdateLockOnUIIndicator (Cast BPI_Lockable / GetLockSocketName, Cast BP_Enemy_Base, Branch) + avertissement HandGrip_R (BP_Enemy_Base sans Skeletal Mesh)
- Memes erreurs reproduites en 5.7 par Nico -> independantes de la migration
- Cause : cible verrouillee tuee puis detruite, CurrentTarget garde l'acteur detruit -- OnLockableTargetDied -> HandleTargetDeath non branche (dette ENEMY-Base), UpdateLockOnUIIndicator sans garde IsValid(CurrentTarget)
- Migration UE5.7.4 -> UE5.9 validee par Nico

#### Veines violettes + croc blanc Lapyn -- VALIDE (copie 5.9)
- Cause de l'absence : TRELLIS.2 n'a pas genere les veines fines du concept (texture brute : violet aux yeux seulement) ; croc peint mauve
- Art/Source/Lapyn/t12_02_veines.py : bake EMIT d'un masque procedural en espace objet (veines Voronoi cassees par zones + ellipse du croc), composition BC / ORM + nouveau masque T_Lapyn_E
- Bug resolu : grillage de veines sur toute la tete -- cause : aretes de Voronoi fermees + plaques trop larges -- fix : aretes cassees par un bruit, plaques resserrees (couverture 7,7 % -> 0,94 %)
- Bug resolu : barres blanches autour du croc -- cause : boite de selection englobant les levres (aussi avancees que le croc) -- fix : ellipse X/Z
- M_Master_PBR : emission optionnelle (switch statique UseEmissive=false par defaut, Emissive R x EmissiveColor x EmissiveStrength) ; MI_Lapyn l'active (force 8)

#### Dettes restantes
- Migration effective du projet principal (depot) vers UE5.9 + sauvegarde sur D: avant
- Garde IsValid(CurrentTarget) dans UpdateLockOnUIIndicator + binding OnLockableTargetDied -> HandleTargetDeath -> ENEMY-Base
- Reporter Lapyn (veines, MI_Lapyn) et M_Master_PBR dans le projet migre

#### Etat final
Migration UE5.9 validee sur copie ; Lapyn conforme au concept (veines, croc) dans la copie 5.9.

---

### 15/12/2026 -- Test migration UE5.9 (copie SoM_250617_UE59) -- PARTIEL (PIE a faire)

#### Audit de la copie -- OK
- Copie `C:\Users\nmarc\Documents\Unreal Projects\SoM_250617_UE59` ouverte en UE5.9 (hors git, UnrealClaude desactive, PythonScriptPlugin active)
- MCP officiel UE5.9 joignable par Claude Code (serveur `unreal59`, http://127.0.0.1:8000/mcp), Python editeur executable
- 66/66 Blueprints (BP, widgets, AnimBP) compilent sans erreur ni avertissement
- Log de chargement : avertissement FSoM_SpellData sur BP_Spell_Base deja present en 5.7 ; M_LP_RPGWepons_01 (Dev/SandBox) non compile en SM6 ; navmesh recree

#### Renommage clips Lapyn par script -- OK (copie)
- SK_LapynArmature_A_Lapyn_* -> A_Lapyn_* via AssetTools.rename_assets : squelette conserve, 0 redirecteur, sauvegarde

#### Import scripte Lapyn -- OK (copie, /Game/Art/Test/Lapyn_Import/)
- SkeletalMeshToolset.ImportFile (sans Physics Asset) + TextureToolset.ImportFile + reglages N/ORM + renommage clips, enchaines en Python
- Identique a l'import manuel : 11 os, 5 934 sommets, bounds, 2 slots, 5 clips (memes durees/images)

#### Materiau maitre PBR -- OK (copie)
- /Game/Art/Materials/M_Master_PBR (BaseColor, Normal, ORM Masks -> AO/rugosite/metal) + MI_Lapyn assignee au SK_Lapyn de test ; capture : fourrure mate avec AO
- Bug resolu : M_Lapyn de l'import n'utilisait pas l'ORM -- cause : Interchange cree des instances de FBXLegacyPhongSurfaceMaterial (BC + N) -- fix : materiau maitre PBR + MI par asset
- Bug resolu : M_Master_PBR ne compilait pas -- cause : DefaultTexture/DefaultWhite absents en 5.9 -- fix : DefaultDiffuse, FlatNormal, DefaultDiffuse_TC_Masks

#### Decisions (Decisions.md + ART_Pipeline.md)
- Materiau maitre PBR unique + MI_<NomAsset> par asset ; materiaux d'import FBX non gardes
- Import scripte via MCP UE5.9 documente (ART_Pipeline.md, « Import scripte (UE5.9) »)

#### Dettes restantes
- Lapyn du projet 5.7 : ORM non branche (materiau Phong) -> corrige a la migration, ou MI a la main en 5.7
- Test PIE de la map C1 dans la copie 5.9 -> avant de trancher la migration
- Assets de la copie (sauves en 5.9) non reportables dans le repo tant que le projet principal reste en 5.7

#### Etat final
UE5.9 + MCP officiel valides sur copie pour le pipeline art (renommage, import, materiau) ; migration du projet principal suspendue au test PIE.

---

### 15/12/2026 -- ART-Pipeline Phase 3 (pilote Lapyn) -- COMPLET

#### Lapyn, du concept au mob anime dans UE5.7 -- VALIDE (pose en niveau)
- T09 : generation TRELLIS.2 depuis le concept, silhouette validee par Nico
- T10 : nettoyage Blender (echelle 1,05 m, origine au sol, decimation, queue, PBR, bake depuis SK_Lapyn_high) -- QA game OK
- T11 : bouche decoupee par script (t11_05_bouche.py), rig 11 os par script (t11_02_rig.py) -- root/body non-deform, body_squash porte l'ecrasement, 2 chaines d'oreilles, queue, machoire ; rig_check PASS
- T11 : 5 clips (Idle, Hop, Attack_Bite, Hit, Death) generes depuis anims_lapyn.json par Art/Pipeline/Blender/anim_build.py, valides sur video par Nico
- T12 : export FBX (t12_01_preparer_export.py + preset unreal_skeletal), import manuel dans /Game/Art/Mobs/Lapyn/ (8 554 tris, 11 os), 5 clips joues, acteur pose au sol en niveau
- Bug resolu : machoire fermait la bouche en rotation positive -- cause : roll de l'os -- fix : align_roll((0,0,-1))
- Bug resolu : pics dans la bouche ouverte -- cause : sommets de la levre basse sans poids machoire -- fix : groupe levre_bas marque au moment de la decoupe
- Bug resolu : oreilles etirees en ailes a l'ecrasement -- cause : heritage de l'echelle non uniforme de body -- fix : ecrasement porte par body_squash, appendices decales sur la surface
- Bug resolu (faux) : Lapyn flotte dans l'editeur d'animation -- cause : sol de preview Persona au bas des bounds gonflees par le Physics Asset -- en niveau a Z=0 il est au sol

#### Decisions (Decisions.md + ART_Pipeline_Session.md)
- Rig et animation faits par Claude Code (script + JSON) pour les mobs simples ; SkinTokens non retenu pour Lapyn
- Import UE manuel tant que le plugin Python Editor Script n'est pas active
- Assets UE de Lapyn versionnes (Content/Art/Mobs/Lapyn/) ; /Game/Art/Test/ reste hors repo

#### Dettes restantes
- Sequences importees sous le nom SK_LapynArmature_A_Lapyn_* -> renommer en A_Lapyn_* apres migration UE5.9, par Claude Code (test MCP/Python)
- SK_Lapyn_PhysicsAsset auto surdimensionne -> alleger ou supprimer -> ENEMY-Base
- Notifies Attack_Bite (14/18/21) et Death (22) a brancher sur la logique ennemie -> ENEMY-Base
- Migration UE5.9 (MCP officiel, import scripte) a tester sur copie -> a trancher

#### Etat final
Pipeline art valide de bout en bout sur Lapyn : concept -> TRELLIS.2 -> Blender -> rig/anim par script -> UE5.7. Reste la Phase 4 (delegation Ollama, T13-T14).

### 14/12/2026 -- ART-Pipeline Phase 2 (generation locale TRELLIS.2) -- COMPLET

#### ComfyUI + TRELLIS.2 -- COMPLET
- ComfyUI portable v0.48.0 (build NVIDIA) installe dans C:\AI\ComfyUI\ : Python 3.13.14 embarque, PyTorch 2.14.1+cu130
- Pilote NVIDIA garde en 616.56 (CUDA 13.4, suffisant) ; 621.47 ecarte (ecritures SSD non voulues signalees)
- TRELLIS.2 natif dans ComfyUI (pas de node communautaire ni de wheel compilee) ; modeles int8 + 2 VAE + DINOv3 vit_l + BiRefNet (8,5 Go, SHA-256 verifies)
- Workflow TRELLIS.2 seul derive du template officiel (Pixal3D et MoGe retires) + prompt API 12 Go + scripts dans Art/Pipeline/ComfyUI/

#### Tests Phase 2 -- T05 a T08 OK
- T05 : workflow charge, 40 types de nodes presents, 5 modeles detectes (verifie via l'API)
- T06 : hache du template generee sans erreur memoire -- 76,5 s, pic VRAM 11,1 Go (upsample 1024, texture 2048) ; 699 746 tris, 3 textures, UV
- T07 : run_prompt.py autonome (demarre ComfyUI, genere, copie le .glb dans Art/Source/Test/, arrete le serveur) -- 64,5 s
- T08 : controle VRAM libre avant generation (seuil 9,5 Go, liste UE/Blender/Ollama a fermer) ; refus et cas nominal testes
- Bug resolu : Save3DAdvanced/Preview3DAdvanced bloquent l'execution sans interface -- cause : viewport_state fourni par le navigateur -- fix : remplaces par SaveGLB dans le prompt API
- Bug resolu : prompt rejete (ImageCropToMask, RemeshMesh) -- cause : convertisseur UI -> API ignorait les widgets COLOR et COMFY_DYNAMICCOMBO_V3 -- fix : gestion des deux types (sous-parametres `sign_mode.fill`)

#### Decisions (Decisions.md + ART_Pipeline_Session.md)
- ComfyUI en version portable (pilotage par script, environnement fige)
- Pixal3D ecarte : acces bloque dans l'UE par Tencent sur Hugging Face (meme motif que Hunyuan3D)
- Workflows et scripts ComfyUI versionnes dans Art/Pipeline/ComfyUI/
- .glb generes hors git pendant le pilote (`*.glb` dans .gitignore)

#### Dettes restantes
- Maillage TRELLIS.2 a ~700K tris : reduction au budget (prop 500-3 000, mob 5-10K) a faire dans Blender -> T10
- Orientation des .glb generes a recaler dans Blender -> T10
- Marge VRAM faible (pic 10,6-11,4 Go / 12) : UE, Blender et Ollama fermes pendant une generation

#### Etat final
Phase 2 du pipeline art terminee : generation image -> 3D locale et pilotee par Claude Code. Prochaine etape : Phase 3, pilote Lapyn (T09-T12), en attente de l'image de concept.

---

### 14/12/2026 -- ART-Pipeline Phase 1 (orchestrateur + Blender) -- COMPLET

#### Bascule pipeline art vers Claude Code -- COMPLET
- Pipeline art 3D pilote desormais par Claude Code seul ; claude.ai reserve aux revues, archi et veille
- Docs/Architecture/ART_Pipeline.md : conventions export Blender -> UE5.7 (extrait du doc ART-Pipeline claude.ai)
- Docs/Architecture/ART_Pipeline_Session.md : suivi de mise en place (tests T01-T14, decisions, questions, journal), tenu par Claude Code
- Outils : Claude Code + Blender 5.3.1 pilote sans fenetre par blender-agent-skills 2.0.0 (preset export `unreal`)

#### Tests Phase 1 -- T01, T03, T04 OK (T02 optionnel)
- T01 : Claude Code lit CLAUDE.md + Journal et resume jalons C1 / dettes
- T03 : SM_TestCube (1 m) cree, transforms appliques, exporte en FBX -> Art/Source/Test/SM_TestCube.fbx (+ scripts make_cube.py, pivot_floor.py)
- T04 : import Interchange dans UE, aucun avertissement, 100 x 100 x 100 cm, 12 tris / 24 verts, ombrage plat, collision boite auto, pose au sol
- Bug resolu : pivot au centre geometrique (cube de -50 a +50 cm en Z) -- cause : pivot par defaut Blender -- fix : geometrie decalee pour origine au sol, au centre en X/Y
- Bug resolu : FBX sans smoothing groups -- cause : le preset `unreal` de Blender Skills ne regle pas mesh_smooth_type (defaut OFF) -- fix : export avec `--set mesh_smooth_type=FACE`

#### Conventions ajoutees (Decisions.md, section ART PIPELINE)
- Art/Source/Test/ = dossier commun des essais du pipeline (exception a Art/Source/<NomAsset>/)
- UCX_ seulement pour les props dont la forme compte ; sinon collision generee par Unreal
- GOTCHA : toujours forcer mesh_smooth_type=FACE avec le preset `unreal`
- Dossiers UE : /Game/Art/<Categorie>/<NomAsset>/ (pas de /Game/SoM/) ; essais dans /Game/Art/Test/, .uasset de test hors repo

#### Dettes restantes
- Docs/Registry/ : versionner ou ajouter au .gitignore -> a trancher
- Migration UE5.7.4 -> 5.8 / 5.9 : avant ou apres le pilote Lapyn -> a trancher (voir ART_Pipeline_Session.md)

#### Etat final
Phase 1 du pipeline art terminee : export Blender -> UE5.7 conforme aux conventions et verifie a l'import. Prochaine etape : Phase 2 (ComfyUI + TRELLIS.2, tests T05-T08).

---

### 09/06/2026 -- COMBAT-LockOnRefacto -- VALIDE PIE

#### BP_CombatLockOnComponent + BP_Enemy_Base -- lock-on PIE complet
- SwitchLockOnTarget : suppression doublon K2Node_CallDelegate_2 (OnLockOnDeactivated x2)
- SwitchLockOnTarget : ajout K2Node_CallDelegate_3 (OnLockOnActivated) apres OnLockOnDeactivated
- SwitchLockOnTarget : reordonnancement -- OnLockOnDeactivated desormais AVANT Set CurrentTarget = BestTargetTemp
- BP_Enemy_Base.BeginPlay : OnSelfUnlocked bind sur OnLockOnDeactivated mis en serie avec OnSelfLocked dans branche .then (etait dans .else -> jamais execute)

#### Bugs resolus
- Bug 1 : doublon OnLockOnDeactivated dans SwitchLockOnTarget -> ancienne cible recevait OnSelfUnlocked x2, nouvelle jamais OnSelfLocked -> HP bar ne s'affichait pas au switch
- Bug 2 : OnLockOnDeactivated appele apres Set CurrentTarget -> l'ancienne cible recevait OnSelfUnlocked alors que CurrentTarget pointait deja sur la nouvelle -> HP bar ancienne cible ne disparaissait pas
- Bug 3 : OnSelfUnlocked bind dans .else de Branch(IsValid(LockOnComp)) -> jamais execute si le composant est valide -> HP bar ne disparaissait jamais a l'unlock ni au switch

#### Dettes restantes COMBAT-LockOnRefacto -> ENEMY-Base
- OnLockableTargetDied binding HandleTargetDeath : callback mort cible non implemente -> ENEMY-Base
- Cast BP_Enemy_Base dans UpdateLockOnUIIndicator pour SkeletalMesh -> migrer vers GetLockMesh() dans BPI_Lockable -> C2
- DebugPrintVar actifs dans BP_CombatLockOnComponent -> supprimer avant MAP-C1Level
- ObjectTypeQuery3 (PhysicsBody) dans DetectAvailableTargets -> peut rater des ennemis

#### Etat final
COMBAT-LockOnRefacto VALIDE PIE complet. Lock, switch, unlock, HP bars hide/show, plus d'erreurs pending kill.

---

### 08/06/2026 -- COMBAT-LockOnRefacto -- DEBUGGING (PIE en cours)

#### BPI_Lockable + BP_CombatLockOnComponent + BP_Enemy_Base -- refacto lock-on
- Creation BPI_Lockable (GetLockSocketName, IsDeadOrDestroyed, OnLockableTargetDied) -- Content/Systems/BPI/
- BP_CombatLockOnComponent : refacto complete (nettoyage code mort, DetectAvailableTargets via BPI_Lockable, SelectInitialTarget, SwitchLockOnTarget, ActivateLockOn, DeactivateLockOn, Tick distance)
- BP_Enemy_Base : implemente BPI_Lockable, BeginPlay bind OnLockOnActivated->OnSelfLocked + OnLockOnDeactivated->OnSelfUnlocked
- BP_SoM_PlayerController : UpdateLockOnUIIndicator via Message GetLockSocketName, UpdateLockOnRotation via DoesImplementInterface

#### Bugs resolus pendant la session
- Bug 1 : GetComponentByClass(BP_CombatLockOnComponent) appele sur GetPlayerController au lieu de GetPlayerCharacter -> Accessed None -> correction GetPlayerCharacter(0)
- Bug 2 : SelectInitialTarget -- bIsDead non inverse dans AND Boolean -> ennemi mort selectionnable, vivant ignore -> insertion NOT Boolean
- Bug 3 : HandleTargetDeath appele inconditionnellement apres ForEachLoop.Completed dans SelectInitialTarget -> infinite loop -> suppression appel inconditionnel
- Diagnostic bugs 2+3 par audit agent UnrealClaude (blueprint_query, 67+142 noeuds analyses)

#### Dettes restantes COMBAT-LockOnRefacto
- OnLockableTargetDied binding HandleTargetDeath : a implementer proprement (callback mort cible, actuellement non branche)
- Cast BP_Enemy_Base dans UpdateLockOnUIIndicator pour GET SkeletalMesh : reste en C1, migrer vers GetLockMesh() dans BPI_Lockable en C2
- DebugPrintVar a supprimer dans BP_CombatLockOnComponent avant MAP-C1Level

#### Etat final
COMBAT-LockOnRefacto : lock-on refonctionne en PIE apres Fix 2+3. Checklist PIE complete en cours dans session suivante.

---

### 07/06/2026 -- UI-FountainMenu -- VALIDE PIE

#### Architecture interaction -- BPI_Interactable
- Creation de BPI_Interactable (Interact(Instigator: BP_SoM_PlayerController)) -- Content/Systems/
- PC.OnInteract : GetOverlappingActors(HC) -> ForEachLoop -> DoesImplementInterface(BPI_Interactable) -> Message Interact(Target=ArrayElement, Instigator=Self)
- Architecture extensible : vendeurs, PNJ, leviers implementeront BPI_Interactable en C2/C3 sans modifier le PC
- BP_Fountain_Actor implemente BPI_Interactable -- Interact() -> GetComponentByClass(BP_FountainComponent) -> OnPlayerInteract

#### IA_Interact -- nouvel input
- Creation IA_Interact (Digital/bool) dans Content/Input/InputActions/
- Ajout dans IMC_Gameplay : touche E (clavier) + Gamepad Face Button Bottom

#### BP_Fountain_Actor -- refacto
- InteractionZone : remplacement StaticMesh sphere par SphereComponent (radius 150, OverlapAllDynamic)
- Ajout FountainLight (PointLight) : feedback visuel etat fontaine
- OnBeginOverlap : Cast HC -> Branch(bIsActivated) -> True : couleur chaude (R=1.0,G=0.8,B=0.3, intensite 2000) / False : couleur froide (R=0.3,G=0.5,B=1.0, intensite 500)
- OnEndOverlap : retour couleur froide dans tous les cas
- Feedback activation immediate : BP_FountainComponent pousse SetIntensity+SetLightColor sur FountainLight a l'activation (sans attendre EndOverlap/BeginOverlap)

#### BP_FountainComponent -- refacto majeure -- VALIDE PIE
- Suppression overlap automatique -- interaction volontaire via BPI_Interactable.Interact
- OnPlayerInteract : Branch(bIsActivated)
  - False (1ere activation) : SET bIsActivated=true -> GetOwner -> FountainLight couleur chaude -> Cast GameMode -> OnFountainRest(FountainID)
  - True (suivantes) : GetPlayerController -> Cast PC -> CreateWidget(UI_FountainMenu, OwningPlayer=PC) -> AddToViewport -> GetSubsystem -> RemoveIMC(IMC_Gameplay) -> AddIMC(IMC_Menu) + SetShowMouseCursor=true + SetInputModeUIOnly
- BPI_Saveable implemente : SaveData -> Array_Add(FountainID) dans SaveGame.ActivatedFountains / LoadData -> Array_Contains(FountainID) -> SET bIsActivated

#### BP_SaveGame_SoM -- ajout variable
- Ajout ActivatedFountains (TArray<FName>) -- liste des fontaines activees entre sessions

#### UI_FountainMenu -- VALIDE PIE
- Path UE5 : /Game/UI/Widgets/FountainMenu/UI_FountainMenu
- Structure : Canvas Panel -> Vertical Box -> Text "FONTAINE DE FEE" + Btn_SeReposer + Btn_MenuInventaire
- Btn_SeReposer : GetOwningPlayer -> Cast PC -> GetGameMode -> Cast GameMode -> OnFountainRest(FountainID=None C1) -> Print stub -> RemoveFromParent -> SetInputModeGameOnly + SetShowMouseCursor=false -> RemoveIMC(IMC_Menu) -> AddIMC(IMC_Gameplay)
- Btn_MenuInventaire : Print "WIP" -> RemoveFromParent -> swap IMC identique
- FountainID stub (None) en C1 -- passer le vrai FountainID via variable sur le widget en C2

#### Bugs resolus
- IMC swap seul insuffisant pour bloquer le mouvement : remplacement par SetInputModeUIOnly/SetInputModeGameOnly + SetShowMouseCursor
- Feedback visuel PointLight ne se mettait pas a jour si activation en restant dans la zone d'overlap : ajout notification directe FountainComponent -> FountainLight au moment SET bIsActivated=true

#### Dettes C1 restantes
- UI_FountainMenu.FountainID hardcode None -- passer le vrai ID via variable widget en C2
- Btn_MenuInventaire stub vide -- contenu a ENEMY-Base + jalon dedie
- Se reposer : respawn ennemis zone non implemente (stub log) -- a MAP-C1Level
- Se reposer : PurgeCorruption non branche -- a connecter (oubli C1, corriger avant ENEMY-Base)
- BPI_Interactable : priorite entre interactables superposees non geree -- a UI-InteractPriority C2

#### Etat final
UI-FountainMenu VALIDE PIE. Interaction volontaire fontaine, feedback PointLight bIsActivated, menu deux boutons fonctionnel, persistance bIsActivated via BPI_Saveable.

---

### 06/06/2026 -- ENEMY-DropSystem -- VALIDE PIE

#### Architecture drops -- decisions de design
- Essence ennemi : comportement actif DS-like (vole vers le hero automatiquement) -- distinct de BP_EssenceDrop (passif, mort hero)
- BP_EssenceDrop : inchange -- drop passif au sol, mort hero uniquement, overlap joueur
- BP_EssenceOrb : nouvel Actor -- drop actif, mort ennemi, vol automatique vers hero via VInterpTo
- BP_ItemDrop : stub visuel C1, x% chance, overlap -> DestroyActor uniquement (pas d'inventaire)
- Separation explicite : deux Actors distincts plutot qu'un bool bAutoFly -> architecture propre
- Calibrage C2 : DataTable drops (type ennemi) + multiplicateur Corruption + lien InventoryComponent

#### BP_EssenceOrb -- VALIDE PIE
- Composants : SphereComponent (root), StaticMesh (NoCollision), PointLight
- Variables : EssenceDropValue (int64), TargetCharacter (HC ref), FlySpeed (float), ArrivalThreshold (float)
- BeginPlay : GetPlayerCharacter -> Cast HC -> SET TargetCharacter
- Tick : IsValid(TargetCharacter) -> VInterpTo(SelfPos, TargetPos, DeltaSeconds, FlySpeed) -> SetActorLocation
- VSize(Target - Self) < ArrivalThreshold -> OnArrival
- OnArrival : GetStatValue(EssenceValue) + EssenceDropValue -> Conv_Int64ToDouble -> SetStatValue(EssenceValue) -> DestroyActor
- Path UE5 : /Game/Systems/Essence/BP_EssenceOrb

#### BP_Enemy_Base -- modifications VALIDE PIE
- OnDeath -> SpawnActor(BP_EssenceOrb, GetActorLocation) -> SET EssenceDropValue (hardcode 15 en C1)
- RandomFloatInRange(0,1) > 0.5 -> Branch true : SpawnActor(BP_ItemDrop) -- stub, branche non connectee en C1
- EssenceDropValue hardcode C1 -- migrer vers DT_Enemy en C2
- ItemDropChance hardcode 0.5 C1 -- migrer vers DT_Item en C2

#### UI_HUD_Main -- fix affichage Essence
- Bug : EssenceValue affichait des decimales
- Cause : UpdateStatText utilisait Conv_DoubleToString au lieu de Conv_DoubleToInt64 -> Conv_Int64ToString
- Fix : correction dans UpdateStatText + ajout call UpdateStatText dans HUD_OnStatChanged
- Bug 2 : HUD_OnStatChanged n'appelait pas UpdateStatText -> Essence jamais rafraichi au pickup
- Fix 2 : ajout call UpdateStatText apres RefreshAllStats dans HUD_OnStatChanged

#### Bugs resolus pendant la session
- BP_EssenceOrb condition arrivee inversee (> au lieu de <) -> Orb disparaissait au spawn
- VLerp alpha = DeltaSeconds * FlySpeed > 1 -> Orb depassait la cible et oscillait -- remplace par VInterpTo
- FlySpeed default 0.0 -> Orb immobile -- valeur a regler dans Details panel

#### Etat final
ENEMY-DropSystem VALIDE PIE. Tuer un ennemi spawne un BP_EssenceOrb qui vole vers le hero, credite l'Essence et met a jour le HUD.

---

### 05/06/2026 -- DESIGN-ReplanificationC1 -- session design

#### Etat final
Session design pure. Aucun Blueprint modifie. Roadmap, CLAUDE.md et Decisions.md mis a jour.

---

### 04/06/2026 -- SYS-StatSystem -- VALIDE PIE

#### Etat final
SYS-StatSystem VALIDE PIE complet. Tous les systemes C1 core valides.

---

### 03/06/2026 -- SYS-SaveGame -- VALIDE PIE

#### Etat final
SYS-SaveGame VALIDE PIE. Overlap Fontaine -> save + restauration HP/ST/MP/Corruption. Mort -> drop Essence -> respawn Fontaine. Premiere mort sans save -> respawn PlayerStart.

---

### 02/06/2026 -- SYS-EssenceMana -- VALIDE PIE

#### Etat final
BP_EssenceDrop VALIDE PIE. Mort -> drop Essence + fade -> respawn. Pickup -> restitution Essence + HUD.

---

### 31/05/2026 -- SYS-CorruptionSystem -- VALIDE PIE

#### Etat final
BP_CorruptionComponent VALIDE PIE. TrackDeityUsage, PurgeCorruption, GetWeakDeity operationnels.

---

### 31/05/2026 -- COMBAT-SwordMoveset -- CLOS VALIDE PIE

#### Etat final
Combo epee fonctionnel (Light x2 + Heavy x1). TenaciteEtat dans AttributeSet (base 25).

---

### 31/05/2026 -- SaveDesign + C1-HUDCore -- VALIDE

---

### 30/05/2026 -- DESIGN-WeaponProgression -- VALIDE

---

### 29/05/2026 -- Session design Lore + C1-WeaponArchitecture -- CLOTURE

---

### 28/05/2026 -- Sessions design -- Stats / StatusEffects / Corruption / Economy / Lore

---

### 27/05/2026 -- C1-CleanupDettes + MagicUnlockSystem + RadialUnlock -- VALIDE PIE

---

### 25-26/05/2026 -- Data layer deites + Magic_Progression DESIGN

---

### 23/05/2026 -- C1-InputsUI COMPLET -- VALIDE PIE

---

### 18-21/05/2026 -- CollisionFix / HitFeel / ComboFix / TestBed / LockMove

---

### 17/05/2026 -- J-Camera COMPLET -- VALIDE PIE

---

### 15/05/2026 -- J-lock + J-Renommage COMPLET

---

### 14/05/2026 -- Session design Roadmap + J-Nettoyage + ART + MUS

---

### 12-13/05/2026 -- J-13 Radial Menu + J-15 HUD_Main + J-10 a J-14 POC Magie

---

### 11/05/2026 -- Sessions design + jalons #8 et #9

### 07/05/2026 -- Jalons #1 a #7

### 2025 -- Sessions fondatrices (voir historique complet)

