# Zones C2 -- Design (SESSION-ZonesA1, 19/12/2026)

Statut : DESIGN valide par Nico. Greybox : MAP-VillageExit (zones 1-3) puis MAP-Mountain (zones 4-6).

## Vue d'ensemble

| # | Zone | Mobs | Contenu cle | Fontaine |
|---|---|---|---|---|
| **C2a -- Sortie du village** | | | | |
| 1 | Sortie du village | Lapyn | Apprentissage : deplacement, lock-on, combo | aucune (point de respawn au depart) |
| 2 | Fosse et couloir | Sporgnon + Dardelle | Remontee du couloir | F2 (premiere fontaine) : l'activer effondre le sol |
| 3 | Arene de la Mante (souterraine) | Mante de quartz (Boss1) | Pretresse soigne a 10 % PV, mort impossible (Boss1_Design.md) ; porte, squelette + **hache 1H** apres la victoire | tombee avec le heros, **ravivee apres la victoire** |
| **C2b -- Montagne de Gnome** | | | | |
| 4 | Pied des monts | Loups sauvages + quelques blobs | Premieres resistances / patterns | F3 a l'entree |
| 5 | Mines | Taupes + loups + blobs | Zone la plus dure, mobs porteurs d'Essence | F4 au milieu |
| hub | Village des Gnomes (hors comptage) | aucun | Forge, arc (pose pres de la forge), evolution des armes, arbres de talents, deblocage Gnome | F5 (fontaine + forge) |
| 6 | Arene du Gardien (Boss2) | Gardien de la montagne | Mort scenarisee + **Eveil d'Ombre etape 1** | **apparait apres la victoire** |

Le hub est place entre la derniere zone de mobs (5) et l'arene Boss2 (6).

## Regles de fontaines
- Fontaines de zone : F2 (C2a, premiere du jeu) ; F3, F4, F5 (C2b). F1 = simple point de respawn (24/12/2026).
- **Fontaines d'arene** : une fontaine apparait dans l'arene de chaque boss une fois le boss vaincu (pas avant). Pas de fontaine pendant le combat.
- Chaque fontaine : 1ere interaction = activation + sauvegarde sans menu ; ensuite mini-menu (Systemes_Reference.md, Fontaine de Fee).
- Dependance : SYS-FixSaveFontaines (ActivatedFountains cumulatif) avant MAP-VillageExit.

## Armes
- Epee 1M : acquise des le depart.
- **Hache 1H** : dans l'arene de la Mante, pres du squelette devant la sortie, apres la victoire. Le radial est actif des le debut (objets) ; la hache introduit le changement d'arme (texte a valider).
- **Arc** : pose a cote de la forge (hub) **pour les tests seulement**. Provenance reelle (pas le Forgeron) = a definir en lore.
- **Fouet** : coffre en zone 4. **Javelot** : coffre en zone 5 (fouet et javelot servent a developper les specificites d'armes ; detail : Weapons_Progression.md).
- Forge (hub) : evolution niveau 1 -> 2, arbres de talents d'armes, fabrication de consommables (FORGE-Draft). Pas accessible avant le hub : le joueur arrive au Boss2 avec des armes niveau 1-2 -> SYS-WeaponXP compte l'XP d'arme des C2a.

## Niveaux d'ennemis proposes (SYS-ZoneLevel, valides SESSION-Economie 19/12/2026)
Z1 : 1-2 ; Z2 : 2-3 ; Boss1 : 5 ; Z4 : 4-5 ; Z5 : 5-7 ; Boss2 : 8.

## Eveil d'Ombre -- en 2 etapes
1. **Etape 1 (C2b, Boss2)** : le heros est tue par le Gardien ; la Corruption le ramene a la vie (scenarise, pas de dialogue, images ambigues d'Ombre).
2. **Etape 2 (C3)** : lors de la traversee en bateau village du sable <-> village de la Lune, l'equipe echoue sur le **petit ilot du trajet**. Un **temple intermediaire d'Ombre** y applique l'Eveil complet et livre le lore d'Ombre et sa relation avec le heros. Hors perimetre C2.

## Points ouverts
- Provenance reelle de l'arc (lore).
- Plafond d'arme en C2 : niveau 3 (Boss1 -> forge 1->2, Boss2 -> 2->3).
- Detail des mobs porteurs d'Essence par zone (SYS-EssenceMana-Full).
- Couts forge / niveau / purge : Economy_Drops.md section 10.

## Level design
Principes (boucles, raccourcis, verticalite, mesures du heros, checklist de playtest) : Level_Design_DS.md. Une carte par region (C2a, C2b) ; plans de boucle des zones 1 a 3 : SESSION-ZonesA2.

## MAP-Mantis (24/12/2026, remplace les zones 2-3 ci-dessus en cas d'ecart)
- F2 : activer -> effondrement, le heros tombe directement dans la grande salle (pas de couloir). Plus tard : cinematique (fee, eboulement, chute, decouverte du boss), point d'entree unique BP_CollapseFloor.PlayCollapse
- Fermeture du jeu : reprise au depart de zone tant qu'aucune fontaine n'est activee ; le trou reste ouvert, le raccourci eboulis ramene vite
- A terme toute la zone est une caverne ; le couloir de sortie remonte vers la surface (pas une rampe pure) jusqu'a une sorte d'eboulement cote C2b
- Mini-boss facultatif en haut de map : materiau de craft utile mais non indispensable (facon lezard de cristal de DS3) -> FAIT 24/12/2026 : Grand Lapyn (Croc venimeux, epee niveau 5)

## Plan C2b (24/12/2026, remplace la zone 4 ci-dessus en cas d'ecart)
- Zones_C2b_Plans.md : une seule fontaine au pied des monts, 3 raccourcis, Loup alpha facultatif, coffre d'equipement ; suite apres la grotte a decider

## Fin de C2 (25/12/2026, remplace l'ordre des zones 5 / hub / 6 ci-dessus)
- Ordre : pied des monts -> Gardien (Boss2) a l'entree de la grotte -> tunnel -> village des Gnomes (F5) -> Mines (branche depuis le village, F4, coffre Javelot)
- Consequence : forge, arc et deblocage de Gnome arrivent APRES le Gardien ; ils servent dans le village et les Mines
- Greybox : Outils/greybox_village.py (carte de test L_C2c_Greybox, ajoute a L_C2_Region sans relancer fusion_c2.py)
- **Precisions (25/12)** : Gardien (Boss2) a l'entree du village, eveil a la Corruption, Pretresse et Suivante bloquees par des rochers ; boss de fin des Mines = Jewel (Colosse et Gnome liberes), sortie ouest du village ouverte apres lui ; village et Mines entierement souterrains ; niveau max acte 1 = 25. Detail : Continent_Sud_Plan.md
