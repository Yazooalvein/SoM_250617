# BPFL_CombatFX

Path : /Game/Systems/Combat/BPFL_CombatFX (BlueprintFunctionLibrary)
Role : effets de combat hors coups, appeles de la meme facon par tous les ennemis.

## Fonctions
- SpawnShockwave(Location, Radius) : anneau au sol (NS_Shockwave, User.Radius)
- SpawnSweepArc(Location, Radius, Yaw) : arc de 120 degres devant l'attaquant (NS_SweepArc)
- SpawnDeathPoof(Target) : disparition (NS_Death_Poof), taille = rayon de capsule / 40 (0.8 a 3.5)

## Appelants
- Shockwave : DoLeapImpact (Boss1, Gardien, Fauve, Artificier, GrandLapyn), BP_GroundAOE.Exploser
- SweepArc : DoSweepHit (Boss1, Gardien, Fauve, Artificier)
- DeathPoof : BP_Enemy_Base.KillMeNow, juste avant SetLifeSpan

*Dernier snapshot : 27/12/2026 -- COMBAT-HitFeel*
