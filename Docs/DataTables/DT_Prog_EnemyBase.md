# DT_Prog_EnemyBase -- Snapshot

**Dernier snapshot :** 15/12/2026
**Jalon :** ENEMY-Base
**Path UE5 :** `/Game/Characters/Enemies/Data/DT_Prog_EnemyBase`
**Structure :** S_EnemyStatsRow
**Role :** Table de progression par niveau de l'ennemi de base (lue par BP_EnemyStatsComponent.InitStats). Une table de ce type par type d'ennemi.

---

| Ligne (niveau) | HealthMax | Attaque | Defense | Resistance | Vitesse | VitesseAttaque | TenaciteEtat | EssenceDrop |
|---|---|---|---|---|---|---|---|---|
| 1 | 100 | 5 | 2 | 5 | 1 | 1 | 0.25 | 15 |
| 2 | 130 | 7 | 4 | 7 | 1 | 1 | 0.25 | 20 |
| 3 | 170 | 9 | 6 | 9 | 1 | 1 | 0.25 | 27 |

Defense abaissee de 5/7/9 a 2/4/6 apres playtest (hero trop faible). Valeurs POC -- calibrage SESSION-Economie.
