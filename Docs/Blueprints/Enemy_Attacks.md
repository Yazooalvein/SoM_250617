# Attaques d'ennemis (acteurs) -- Snapshot

**Role** : Acteurs generiques poses par les attaques des mobs (ENEMY-Types). Tous dans /Game/Characters/Enemies/Patterns/Attacks/.
**Jalon** : ENEMY-Types (17/12/2026, crees)

---

## BP_SporeCloud (Actor)

| Element | Detail |
|---|---|
| Tag acteur | `Unblockable` (COMBAT-Block, 19/12/2026) : non blocable par la garde du heros |
| Cloud | StaticMesh Sphere (moteur), echelle 6 x 6 x 2.4, M_SporeCloud (translucide non eclaire, vert-jaune, plus opaque au centre), sans collision |
| Damage (1) / Radius (300) / Duration (4) / TickInterval (0.5) | Damage fixe par le lanceur |
| ReceiveBeginPlay | SetLifeSpan(Duration), timer DamageTick en boucle |
| ReceiveTick | Le nuage gonfle en 0.4 s |
| DamageTick | Heros a moins de Radius (XY) et a moins de 200 en Z -> ApplyToTarget |
| ApplyToTarget(Target) | BPI_TakeDamage.ReceiveDamage(Damage, Owner, self), puis (une fois par nuage, bPoisonApplied) ApplyEffect("Poison", 1 + 0,1 x (EnemyLevel du lanceur - 1)) sur le BP_StatusEffectComponent de la cible (SYS-StatusEffects 20/12/2026) |

## BP_EnemyProjectile_Homing (Actor)

- Copie de BP_Boss1_Shard (meme logique) : Hitbox sphere 22, ProjectileMesh (Cone moteur 0.12/0.12/0.3, pitch -90, M_EnemyProjectile brun sombre), ProjectileMovement 1000, gravite 0
- HomingDuration 0.6, HomingAcceleration 3000 : tete chercheuse en debut de vol, puis trajectoire droite (esquivable)
- Ne touche que le joueur : ReceiveDamage(Damage, Owner, self) puis destruction ; vie 4 s
- Utilise par BP_Enemy_Dardelle (ShootStinger)

## Dettes actives

- BP_Boss1_Shard a migrer vers BP_EnemyProjectile_Homing (doublon de logique)
- Placeholders visuels : nuage = sphere translucide, dard = cone moteur ; pas de VFX ni de son
