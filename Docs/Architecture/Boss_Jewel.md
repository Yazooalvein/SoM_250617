# Boss Jewel -- fiche de design (validee par Nico et construite le 31/12/2026)

Boss de fin des mines. BossID `Boss_Jewel`, niveau 13 (mobs du puits 10-13, C3 ensuite 12-14). Combat vise : 3 a 4 min.

**Idee** : la bete a devore la montagne, elle s'en sert. Elle sort des parois, fait tomber le plafond, et ses propres
eboulis finissent par se retourner contre elle.

## Arene
Antre rond de 35 m, tas de sable a l'arrivee, 6 trous (angles 60, 105, 150, 240, 285, 330), faille du Colosse (15).
Jewel a l'echelle 3.0 a 3.6 : environ 10-12 m de long, 5-6 m de haut.

## Entree
Le heros tombe sur le sable ; antre vide. Grondement, un trou s'eclaire en violet, le Jewel en jaillit et rugit.
La barre de boss apparait. Pas de porte : on ne remonte pas.

## Attaques
Degats en % des PV du heros au niveau attendu. "Annonce" = temps entre le signal et le coup.

| Attaque | Phase | Signal | Annonce | Degats | Reponse du joueur |
|---|---|---|---|---|---|
| Double griffe (devant, pres) | 1+ | recul d'epaule | 0.8 s puis 0.5 s | 25 % x 2 | roulade de cote, ou garde |
| Balayage (arc de 180) | 1+ | se ramasse, bec au sol | 1.0 s | 35 % | reculer, ou roulade a travers |
| Ruade (heros dans le dos ou sous le ventre) | 1+ | se dresse | 0.7 s | 25 %, onde de 6 m | s'ecarter : empeche de rester colle derriere |
| Charge a travers la paroi | 1+ | entre dans un trou ; poussiere et lueur au trou de sortie | 1.5 s | 45 % | se decaler de la ligne |
| Eboulement | 2+ | frappe la paroi ; cercles au sol | 1.2 s | 30 % par rocher | sortir des cercles (6 a 8) |
| Double charge | 3 | deux trous s'eclairent l'un apres l'autre | 1.0 s | 40 % | lire l'ordre |

## Phases
1. **100 -> 60 % : la bete.** Griffes, balayage, ruade, une charge de temps en temps. On apprend les distances.
2. **60 -> 30 % : la montagne tombe.** Eboulements. 3 rochers au plus restent au sol. Si le Jewel charge dans un rocher,
   il se brise le bec : **etourdi 3 s**, la grande fenetre de degats. Le joueur provoque donc la charge en se placant.
3. **30 -> 0 % : le noir.** Il brise les lumieres. Restent les cristaux, ses yeux et les lueurs des trous. Double charge,
   attaques au sol plus rapides (x1.2).

## Colosse
Coince dans la faille pendant tout le combat : il crie quand le Jewel s'enfonce dans la paroi (indice sonore).
Debut de phase 3 : il jette une lanterne au centre, qui donne le cercle de lumiere du final.

## Fin
Le Jewel s'effondre ; le Colosse sort, Gnome est libere. La fontaine de l'antre se purifie, le monte-charge R3 et la
sortie ouest du village s'ouvrent (`RequiredBossID`). Essence et fragments, pas de recette directe.

## Reutilisation
- `BP_Enemy_Boss_Base` : rencontre, barre, reset a la mort, boss vaincu sauvegarde ; `BP_BossArenaTrigger` au sable
- `BP_EnemyPatternComponent` : portee, poids, delai, phase ; `BP_GroundAOE` : rochers et cercles
- Charge : fonction `Charger` du Fauve + apparition / disparition deja faite pour les passages
- **Nouveau** : 3e phase (la base n'en a que 2), choix selon l'angle (ruade), etourdissement, rochers persistants,
  extinction des lumieres

## Animations
Existantes : Idle, Walk, Run, Attack_Claw, Hit, Death. Manquantes : balayage, ruade, jaillissement, etourdi, rugissement.
Les lots 1 et 2 se jouent avec Claw / Run a vitesses differentes ; les vraies animations viennent au lot 3.

## Lots (chacun testable en jeu dans `L_Puits_Organique`)
1. Boss qui se bat : rencontre, griffe, balayage, ruade, mort, ouverture R3 et fontaine
2. Charge dans la paroi, eboulements, etourdissement
3. Phase du noir, Colosse, animations et sons

## Risques a tester tot
- Camera et lock-on sur une bete de 6 m : viser la tete basse, pas le centre
- Rotation d'un gros boss (pas de Motion Warping) : il doit pouvoir etre contourne
- Lisibilite dans le noir : les cercles au sol doivent rester emissifs

## Etat au 31/12/2026 (Outils/boss_jewel.py, jewel_arene.py ; `L_Puits_Organique`)
Construit : les trois phases, les attaques, les rochers et l'etourdissement, le noir et la lanterne, la fin.
Teste en PIE automatique ; pas encore joue.
Ecarts : pas de son (le projet n'en a aucun), le Colosse parle par messages a l'ecran et une statue le remplace ;
animations manquantes remplacees par Claw / Hit / Run ; Gnome non debloque.
