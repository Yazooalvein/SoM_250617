# BP_ProgressionComponent -- Snapshot

**Path UE5 :** /Game/Systems/Progression/BP_ProgressionComponent (composant du heros ; BPI_Saveable)
**Dernier snapshot :** 27/12/2026 -- niveaux 25 (texte des gains)

**Role** : niveau du heros et points de personnalisation. Points d'entree uniques : LevelUp et SpendPoints.

## Variables
- HeroLevel (1), UnspentPoints, PointsHealth, PointsStamina, PointsMana, PointsAttack, PointsDefense ; dispatcher OnLevelChanged

## Fonctions
- GetNextLevelCost -> (Cost, bMaxed) ; CanLevelUp ; GetNextLevelGains -> texte des gains automatiques
- Plafond 25 ecrit en dur a deux endroits (GetNextLevelCost, GetNextLevelGains) : les changer ensemble
- LevelUp : depense l'Essence, +1 niveau, +2 UnspentPoints, RefreshStats
- SpendPoints(AddHealth..AddDefense) : somme > 0 et <= UnspentPoints ; +5 PV / Endurance / Mana, +1 Attaque / Defense par point
- RefreshStats : stats derivees (DT_StatList + DT_HeroLevel + points), via SetStatValue ; jamais sauvegardees
- ApplyDefense(Damage) : seule la Defense au-dessus de 5 reduit les degats (0,5 par point, minimum 1)
- SaveData / LoadData : niveau, points, Essence

## Dependances
- Appele par : BP_SoM_HeroCharacter.ReceiveDamage (ApplyDefense), UI_LevelUp, UI_Pg_Stats, GameMode (BPI_Saveable)
- Donnees : DT_HeroLevel (FSoM_HeroLevelRow : niveaux 1-25 ; cout 50 x N^1.8 jusqu'a 9, puis 2610 + 40 x (N-9) ; plafond >= 25 dans GetNextLevelCost, 25/12/2026)
