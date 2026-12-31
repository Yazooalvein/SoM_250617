# BP_Boss_Jewel + BP_JewelRock -- Snapshot

**Path UE5** : `/Game/Characters/Enemies/Boss/BP_Boss_Jewel` (copie de BP_Enemy_Boss1, parent BP_Enemy_Boss_Base) ;
`/Game/Characters/Enemies/Boss/Jewel/BP_JewelRock`
**Dernier snapshot** : 31/12/2026 (ENEMY-Jewel, cree). Genere par Outils/boss_jewel.py ; design : Architecture/Boss_Jewel.md

## Reglages
BossID Boss_Jewel, niveau 13 (DT_Prog_Jewel : PV 1350, Attaque 33), echelle 3, capsule 250, Phase2Threshold 0.6, phase 3 a 0.3.
Patterns : Griffes, Balayage, Charge, Eboulement (phase 2), DoubleCharge (phase 3).

## Graphe
- Pose au centre de l'arene : Centre memorise, acteur cache jusqu'a la rencontre
- Tick : debut de rencontre -> Entree ; Etat 1 (vers un trou) / 2 (sous terre) / 3 (charge) ; ruade si le heros reste dans le dos
- Figer : IA, deplacement et rotation coupes pendant charge et etourdissement
- Charge : trou le plus proche -> sortie a l'oppose du heros (annoncee au sol) ; rocher sur la route -> Percuter (3 s)
- Phase 3 : acteurs `LumiereAntre` caches, puis `LanterneColosse` affichee ; mort : `ColosseSorti` affiche
- Mort du heros : combat remis a zero

## Gotchas
- Ne PAS surcharger StartEncounter (fonction de la base) : erreur interne du compilateur (CreateExecutionSchedule)
- Angles des trous en -180..180 (NormalizeAxis)
- L'arene a besoin des acteurs etiquetes ci-dessus (Outils/jewel_arene.py, a relancer apres organique_puits.py)
