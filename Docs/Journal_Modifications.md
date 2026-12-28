# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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
