# Level Design -- principes "Dark Souls" -- Shadow of Mana (MAP-DesignRules, 19/12/2026)

Statut : DESIGN, cadre valide par Nico (4 decisions ci-dessous). Les chiffres marques "A VERIFIER" sont des valeurs lues dans les assets, pas encore confirmees en jeu. Greybox : MAP-VillageExit (C2a), MAP-Mountain (C2b). Zones : Zones_C2.md.

## 1. Decisions de Nico (19/12/2026)
1. **Une carte par region** : C2a = une carte, C2b = une carte (pour le moment). Une region contient des zones logiques (Zones_C2.md).
2. **Verticalite** : pentes, escaliers, echelles, ascenseurs. Pas de plateformes de precision. Des **raccourcis nes de la magie** sont prevus (activation du statut d'une deite -> pont de pierre, mini-couloir...) : meme grammaire que les raccourcis normaux.
3. **Teleportation entre fontaines limitee a la region.** Raison : garder un interet a Flammy en fin de jeu (voyage global = Flammy ; sinon plus aucun besoin de voler sur la carte du monde). Interdite en combat (a confirmer au design de SYS-FountainTravel).
4. **Principe de la boucle** : en arrivant a une fontaine, on VOIT ou aller (silhouette de la prochaine fontaine ou de la zone suivante) mais on ne peut pas y aller directement. Il faut faire des detours et debloquer des raccourcis. Pas de duree cible chiffree pour l'instant (a regler au playtest).

## 2. Grammaire d'une zone
- **Fontaine = ancre.** Chaque fontaine ouvre sur une vue (repere visuel unique : tour, arbre, cascade, brasier) vers la suite.
- **Boucle** : fontaine -> chemin principal (3 a 5 rencontres) -> un raccourci qui RAMENE a la fontaine -> la suite devient accessible plus vite. Un raccourci s'ouvre toujours depuis le cote "sortie" (levier, barre, echelle a descendre, pont qui se deploie).
- **Reveal-puis-detour** : le joueur voit la prochaine fontaine tres tot ; le chemin direct est coupe (ravin, mur, grille). Le vrai chemin monte, descend, contourne.
- **Rythme** : securite -> danger -> recompense. Une zone respire apres chaque rencontre dure.
- **Recompenses** : au moins un objet ou coffre hors du chemin principal par zone.
- **Fontaines d'arene** : apparaissent apres la victoire du boss (regle existante, Zones_C2.md). Jamais de fontaine avant un boss.
- **Niveaux d'ennemis** par zone : Zones_C2.md (SYS-ZoneLevel).

## 3. Types de raccourcis et de liaisons
| Type | Version | Principe |
|---|---|---|
| Porte a barre / grille | v1 | S'ouvre d'un seul cote (Interact), ne se referme pas |
| Echelle | v1 | Liaison verticale, interaction en haut ou en bas |
| Ascenseur | v1 | Appel d'un cote, puis disponible des deux |
| Chute volontaire (corniche) | v1 | Aller simple vers une zone plus basse |
| Pont / couloir issu d'un statut de deite | v2 | Active par un sort ou une communion (Magic_Progression.md) ; meme etat sauvegarde |
| Mur illusoire | v2 | Frappe pour reveler |

Contraintes techniques (a respecter pour ne pas bloquer la suite) :
- Etat "ouvert" = **BP_WorldStateComponent.OpenedShortcutIDs** (liste d'IDs, BPI_Saveable sur le heros), comme ActivatedFountainIDs ; l'acteur se rafraichit au BeginPlay et sur GameMode.OnGameLoaded (voir Decisions.md, 19/12/2026).
- Interaction via BPI_Interactable (UI-InteractPriority si plusieurs interactables se superposent).
- Les raccourcis magiques : le declencheur (sort lance, deite liberee) doit pouvoir marquer le meme ID ; mecanisme precis a designer avec MAGIC-TreeModule.

## 4. Mesures du heros (lues dans BP_SoM_HeroCharacter, 19/12/2026)
| Mesure | Valeur | Consequence pour le level design |
|---|---|---|
| Capsule | rayon 35, demi-hauteur 90 (70 x 180 cm) | porte >= 200 cm de large, passage serre >= 150 cm |
| Vitesse max de marche | 750 cm/s, valeur par defaut du composant ; aucun reglage de vitesse ni sprint trouve dans le graphe du heros (IA_Sprint non branchee) | vitesse unique et rapide : 30 m = 4 s ; **trop legere au gout de Nico (cible DS3 / Elden Ring), a retuner** |
| Saut | vitesse 350, gravite x2.5 -> hauteur ~25 cm, ~0.29 s en l'air | **le saut ne franchit ni muret ni vide** : saut = petit obstacle, pas de la plateforme |
| Hauteur de marche | 45 cm | marches de 15-20 cm ; au-dela, rampe ou echelle |
| Pente maximum | 44.8 degres | pentes de confort <= 30-35 degres ; plus raide = escalier ou echelle |
| Camera | bras 350 cm, FOV 90, retard de camera actif | couloirs de combat >= 400 cm de large et >= 450 cm de haut ; bras trop serres = camera qui colle au mur |
| Lock-on | portee 1200 cm | arenes de boss assez larges pour laisser le recul ; ennemis visibles de loin |
| Roulade (au sol) | MM_A_Roll_IdleFwd : 1.0 s, **459 cm** de root motion (330 cm en 0.5 s, puis freinage) ; invincible via bIsInvincible | trop longue pour le ressenti DS3 (cible ~3 a 3.5 m en ~0.7-0.8 s, a tester) ; arenes et esquives a dimensionner APRES le retuning |
| Dash (en l'air) | MM_Dash : 0.97 s, **886 cm** (732 cm en 0.5 s), gravite coupee, invincible pendant le dash, cout StaminaCostDash | geste de plateforme arcade, sans rapport avec un saut de 25 cm ; **decision 19/12/2026** : retire du kit de depart (code conserve), reserve a un pouvoir lie a l'Ombre (UnlockFeature, Eveil d'Ombre), pas d'Ombre court ~3-4 m a designer |
| Double saut / saut mural | variables et code de saut mural (LaunchCharacter) presents dans le graphe du heros, restes du modele de plateforme | **ecartes (decision 19/12/2026)** ; code de saut mural a nettoyer |

**Apres COMBAT-MovementFeel (19/12/2026, valeurs a mesurer en PIE)** : course 550 cm/s (30 m = 5.5 s), sprint 700 cm/s (stamina 8/s, ~6 s sur 50) ; roulade ~0.95 s et ~330 cm (RollPlayRate 1.28, RollMontageFraction 0.72), i-frames 0.3 s ; controle en l'air 0.35 ; saut simple au sol (double saut et saut mural supprimes) ; dash aerien verrouille derriere ShadowDash (pouvoir de l'Ombre, a venir). Les distances de niveau se calent sur ces valeurs.

Recommandations de depart (a ajuster au playtest, pas de la doc "fixe") : arene de boss >= 30 m de diametre ; couloir de transit 3-4 m ; hauteur de rencontre >= 4.5 m ; echelle = 3 a 6 m de haut.

## 5. Methode par zone
1. **Plan papier** : graphe des aires et liaisons (noeuds = aires, aretes = chemins, raccourcis en pointille), fontaine, repere visuel, mobs, objets, vue vers la suite. Dans Zones_C2.md ou un fichier par zone.
2. **Greybox** modulaire dans UE avec les mesures ci-dessus (reprendre les blocs de L_C1_Zone01).
3. **Playtest** (checklist ci-dessous), puis ajustement des distances.
4. **Habillage** seulement apres validation du greybox.

### Checklist de playtest
- [ ] La prochaine fontaine ou le repere est visible depuis la fontaine de depart
- [ ] Le chemin direct est bien coupe, le detour est lisible (pas de chemin evident rate)
- [ ] Chaque raccourci revient a une fontaine deja activee
- [ ] Aucune fontaine juste avant un boss ; fontaine d'arene absente avant la victoire
- [ ] Aucun mob ne bloque un raccourci a sens unique avant son ouverture
- [ ] La camera ne colle pas aux murs dans les passages de combat
- [ ] Le raccourci reste ouvert apres mort, Continue et changement de region
- [ ] Au moins un objet cache hors du chemin principal

## 6. Jalons proposes
| Jalon | Contenu |
|---|---|
| MAP-DesignRules | Ce document (fait) ; mesures de roulade et de dash relevees le 19/12/2026 |
| COMBAT-MovementFeel | Poids des deplacements facon DS3 / Elden Ring (vitesse, acceleration, roulade, controle en l'air, dash, double saut) : a faire AVANT le greybox, car toutes les distances en dependent |
| SESSION-ZonesA2 | Plans papier des zones 1 a 3 (boucles, raccourcis, vues) |
| SYS-Shortcuts | FAIT 20/12/2026 (porte a barre v1 : BP_Shortcut_Base + BP_Shortcut_Door ; echelle / ascenseur restent a faire) -- BP_ShortcutDoor / echelle / ascenseur, OpenedShortcutIDs dans le WorldState, rafraichissement sur OnGameLoaded |
| SYS-FountainTravel | Teleportation limitee a la region, UI dans UI_FountainMenu, regles (combat, boss) |
| MAP-VillageExit | Greybox d'apres les plans, avec raccourcis et verticalite |

## 7. Points ouverts
- Duree cible entre deux fontaines : a regler au playtest.
- Mecanisme exact des raccourcis nes de la magie (interface de declencheur ?).
- Brouillard de boss et mur illusoire : v2.
- Plusieurs cartes par region a l'avenir (streaming) : impact sur la definition de "zone" de SYS-FountainTravel.
