# BP_EnemyStatsComponent -- Snapshot

**Role** : Stats d'un ennemi, initialisees depuis sa table de progression selon son niveau. Equivalent ennemi de BP_AttributeSet_Base, sans stamina ni corruption.
**Path UE5** : /Game/Characters/Enemies/Components/BP_EnemyStatsComponent
**Type** : ActorComponent Blueprint (cree le 15/12/2026)
**Jalon** : ENEMY-Base (15/12/2026)

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| ProgressionTable | DataTable (S_EnemyStatsRow) | Instance Editable, categorie Stats. Une table par type d'ennemi |
| StatValues | Map Name -> Float | Valeurs courantes. SEUL stockage des stats |
| OnStatChanged | Dispatcher (StatName, NewValue) | Notifie chaque ecriture |

---

## Fonctions

| Nom | Entrees | Sorties | Role |
|---|---|---|---|
| GetStatValue | StatName | Value (double) | UNIQUE point de lecture (Map_Find) |
| SetStatValue | StatName, Value | -- | UNIQUE point d'ecriture ; HealthCurrent borne a [0, HealthMax] ; appelle OnStatChanged |
| InitStats | Level (int) | -- | Ligne = Level (min 1) ; si absente, descend jusqu'a une ligne existante (PrintString de repli) ; remplit HealthMax, HealthCurrent = HealthMax, Attaque, Defense, Resistance, Vitesse, VitesseAttaque, TenaciteEtat, EssenceDrop ; table absente -> PrintString |

BeginPlay et Tick : vides (placeholders par defaut).

---

## Intentions et gotchas

- Les noms de lignes de la table sont les niveaux ("1", "2", "3"...).
- Appele par le proprietaire (BP_Enemy_Base.BeginPlay -> InitStats(EnemyLevel)), pas en autonome : le niveau viendra de la zone (SYS-ZoneLevel).
- Le composant ne connait pas la formule de degats : elle est dans BP_Enemy_Base.ReceiveDamage.

---

## Dependances

- **Lit** : DT_Prog_EnemyBase (via ProgressionTable), S_EnemyStatsRow
- **Utilise par** : BP_Enemy_Base (InitStats, Get/SetStatValue), BP_Enemy_Sword01 (Attaque)

---

## Dettes actives

- Aucune

---

*Dernier snapshot : 15/12/2026 -- ENEMY-Base*
