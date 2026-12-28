# BP_Enemy_Base -- Snapshot

**Role** : Classe de base de tous les ennemis : stats (via BP_EnemyStatsComponent), degats recus, mort et drops, lock-on, barre de vie, arme.
**Path UE5** : /Game/Characters/Enemies/Blueprints/BP_Enemy_Base
**Type** : Character Blueprint
**Enfants** : BP_Enemy_Knight (EventGraph vide, herite tout), BP_Enemy_Boss_Base -> BP_Enemy_Boss1
**Jalon** : ENEMY-Base (15/12/2026) ; ENEMY-Boss1 (16/12/2026, parametrage)

---

## Interfaces implementees

| Interface | Implementation |
|---|---|
| BPI_Lockable | GetLockMeshes -> meshes visibles + arme, stencil 1 (17/12/2026) ; GetLockSocketName -> "HeadLock" ; IsDeadOrDestroyed -> bIsDead OR IsActorBeingDestroyed ; OnLockableTargetDied -> OnDeath |
| BPI_TakeDamage | ReceiveDamage(DamageAmount, Instigator, Causer) |

---

## Composants et variables (regeneres depuis le graphe)

| Nom | Type | Notes |
|---|---|---|
| EnemyStats | BP_EnemyStatsComponent | ProgressionTable = DT_Prog_EnemyBase. SEULE source des stats (PV, Attaque, Defense...) |
| EnemyLevel | int (defaut 1) | Instance Editable, categorie Stats. Sera fixe par la zone -> SYS-ZoneLevel |
| bIsDead | bool | true dans KillMeNow |
| bIsLocked / bForceHealthBarVisible | bool | Visibilite barre de vie |
| EnemyHealthBarRef | UI_Enemy_HealthBar | Widget de Widget_HealthBar |
| FadeTimerHandle / HealthBarFadeDelay | TimerHandle / float | Masquage differe de la barre |
| WeaponClass / SpawnedWeapon | classe / Actor | Arme spawnee sur HandGrip_R du SkeletalMesh |
| bIsAttacking / bHasAlreadyHit / AttackRadius | bool / bool / float | Attaque (BTTask_PerformAttack) |
| HitFlashDMIs | Array MID | Vestige Hit Flash (ABANDONNE) |
| As BP Platforming Character / As BP AIController Enemy Base | refs | Cache PawnSensing |
| KnockbackStrength | float (400) | Recul au coup recu ; 0 pour les boss (16/12) |
| bUseOverheadHealthBar | bool (true) | false pour les boss (barre UI_BossBar a la place) |
| BehaviorTree | BehaviorTree | Lance par BP_AIController_Enemy_Base a la possession (BT_Boss1 pour le boss) |
| EnemyName / LockDotOffset | Text / float | Lus par BPI_Lockable (cadre cible, barre de boss) |

CurrentHealth et MaxHealth : SUPPRIMES (15/12/2026).

---

## Events / fonctions

| Nom | Role |
|---|---|
| BeginPlay | Bind OnPlayerDeath ; DMIs ; **EnemyStats.InitStats(EnemyLevel)** ; barre de vie a 100 % cachee ; EquipWeapon ; bind OnLockOnActivated/Deactivated du lock-on du hero |
| ReceiveDamage | Si vivant : HealthCurrent -= max(1, Degats - Defense x 0.5) via SetStatValue ; barre de vie ; PV <= 0 -> KillMeNow, sinon barre visible + timer + knockback 400 |
| KillMeNow | bIsDead ; OnLockableTargetDied ; camera shake ; spawn BP_EssenceOrb avec EssenceDropValue = stat EssenceDrop ; detruit l'arme si IsValid(SpawnedWeapon) (16/12 : le boss n'a pas d'arme) ; SetLifeSpan 0.1 ; branche drop objet (0.5) vide |
| Tick | Supprime (16/12/2026, debug retire) |
| PerformAttack | Rotation vers la cible, montage AM_Enemy_Light_Sword_1, son |
| EquipWeapon / Enable- / DisableWeaponCollision | Spawn + attache de l'arme si IsValidClass(WeaponClass) ; collision QueryOnly / NoCollision |
| OnSelfLocked / OnSelfUnlocked / UpdateHealthBarVisibility / OnHealthBarFadeTimerExpired | Barre de vie selon le lock |
| OnPlayerDied | AIController.LoseAggro |
| PawnSensing OnSeePawn | AIController.RegisterTarget(hero) |
| TriggerHitFlash | Plus appele (Hit Flash ABANDONNE) |

---

## Intentions et gotchas

- Ne jamais relire de PV en variable : `GetStatValue(EnemyStats, "HealthCurrent")`. Toute ecriture passe par SetStatValue.
- La mort se declenche dans ReceiveDamage, une seule fois (garde bIsDead) -- plus de test de mort dans le Tick.
- SetLifeSpan 0.1 plutot que DestroyActor : laisse le lock-on et l'UI voir IsDeadOrDestroyed = true une frame avant la destruction.
- Les degats de l'arme ennemie viennent de la stat Attaque du porteur (lue par BP_Enemy_Sword01).

---

## Dependances

- **Utilise** : BP_EnemyStatsComponent, BP_EssenceOrb, BP_AIController_Enemy_Base, UI_Enemy_HealthBar, CS_EnemyDeath
- **Ecoute** : BP_CombatLockOnComponent.OnLockOnActivated / OnLockOnDeactivated, HC.OnPlayerDeath
- **Appele par** : BP_Weapon_Base (ReceiveDamage), BP_CombatLockOnComponent (BPI_Lockable), BTTask_PerformAttack, BP_Enemy_Sword01 (lit EnemyStats)

---

## Dettes actives

- Drop objet : branche RandomFloat > 0.5 vide, chance hardcodee -> DT_Item C2
- TriggerHitFlash + HitFlashDMIs : code mort -> nettoyage C2
- EnemyLevel regle a la main par instance -> SYS-ZoneLevel
- Warnings HandGrip_R quand une instance n'a pas de SkeletalMesh

---

## Ajouts 15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer

- Variables : `EnemyName` (Text, "Ennemi", Instance Editable, cat. Stats), `LockDotOffset` (Float, 30, Instance Editable, cat. LockOn -- hauteur du point de lock au-dessus du centre capsule)
- `GetTargetInfo` (BPI_Lockable) : EnemyName, EnemyLevel, HealthCurrent / max(1, HealthMax)
- `GetLockDotLocation` (BPI_Lockable) : ActorLocation + (0, 0, LockDotOffset)
- `UpdateHealthBarVisibility` : mini barre masquee si l'ennemi est la cible verrouillee ; appelee par ReceiveDamage
- `EnableWeaponCollision` / `DisableWeaponCollision` : IsValid(SpawnedWeapon) avant SetCollisionEnabled (fix erreurs a la sortie de PIE)

*Dernier snapshot : 15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer*

## Ajouts 15/12/2026 -- COMBAT-DegatsCritique + QA-NettoyagePreBoss1

- EquipWeapon : GetSocketTransform(HandGrip_R) sur SkeletalMesh (modele visible) et plus sur Mesh (CharacterMesh0 vide) -> fin des warnings HandGrip_R

---

## Gotcha 16/12/2026 -- reglages des enfants

- Modifier un composant herite pour un enfant : get_object_for_blueprint(data, enfant) (surcharge propre). get_object() renvoie le template de BP_Enemy_Base : le 16/12, Knight et tous les ennemis avaient pris SK_Boss1 / ABP_Boss1 / DT_Prog_Boss1 (corrige, valeurs d'origine remises : SKM_Manny_Simple, ABP_Unarmed, Z -90, DT_Prog_EnemyBase).

- 16/12/2026 : override materiau M_Mannequin du composant SkeletalMesh supprime (masquait les materiaux des modeles enfants, ex. Boss1) -- ne pas remettre d'override au niveau de la base

## Mise a jour 16/12/2026 -- MAP-C1Level (Lapyn)

- Variables : AttackMontage, HitMontage, DeathMontage (cat. Animation, vides par defaut ; DeathMontage remonte de BP_Enemy_Boss_Base), ContactHitRange 150 / ContactDamageMul 1.0 (cat. Combat)
- PerformAttack : AttackMontage valide -> montage puis bIsAttacking = false ; sinon montage d'epee historique (Knight)
- DoContactHit (nouvelle fonction) : heros a moins de ContactHitRange et devant (dot >= 0.5) -> BPI_TakeDamage.ReceiveDamage(Attaque x ContactDamageMul) ; appelee par AN_EnemyContactHit
- ReceiveDamage : HitMontage joue si l'ennemi survit (avant le recul)
- KillMeNow : DeathMontage valide -> DetachFromControllerPendingDestroy, capsule ignore Pawn, montage + 0.3 s, puis orbe et destruction
- EnemyLevel : Expose on Spawn (BP_EnemySpawnPoint) ; AttackRadius n'est PLUS Expose on Spawn (la valeur de la base ecrasait celle de l'enfant)
- CDO : AutoPossessAI = Placed in World or Spawned
- Gotcha : un SpawnActor avec la classe BP_Enemy_Base passe les valeurs de la BASE pour toute variable Expose on Spawn -> n'exposer que ce que le spawner fournit vraiment

## 17/12/2026 -- HUD-LockOutline (VALIDE PIE)
- `GetLockMeshes` (BPI_Lockable) : SkeletalMeshComponent + StaticMeshComponent visibles (SceneComponent.IsVisible) de l'ennemi, puis ceux de SpawnedWeapon si valide ; StencilValue = 1 (ennemi). La barre de vie (WidgetComponent) n'est pas incluse
- Herite tel quel par Lapyn, Knight et Boss1 : aucun reglage par ennemi ; un enfant aux meshes particuliers peut surcharger GetLockMeshes
- LockDotOffset ne sert plus qu'au point de lock masque (bShowLockDot du PC)

*Dernier snapshot : 17/12/2026 -- HUD-LockOutline*

## Mise a jour 19/12/2026 -- SYS-Items
- Variable DropID (Name, defaut Default ; Lapyn / Sporgnon / Dardelle sur les enfants) ; fonction RollDrops (DT_EnemyDrops : EnemyID == DropID, tirage Chance, SpawnActor BP_ItemDrop + ItemID / Qty) appelee en fin de KillMeNow ; ancien stub ItemDropChance 0.5 supprime

- (20/12/2026, SYS-StatusEffects) composant `StatusEffects` ; TenaciteEtat des DT_Prog_* passee en pourcentage (25 / 20 / 90).

## 27/12/2026 -- COMBAT-HitFeel
- Composant HitFeedback ; ReceiveDamage (ennemi vivant) -> PlayHit(Instigator si Causer est une arme, sinon null) : a-coup et vibration ; recul et HitMontage inchanges
- KillMeNow : BPFL_CombatFX.SpawnDeathPoof avant SetLifeSpan 0.1 (tous les enfants passent par la)

## Ajouts 28/12/2026 -- COMBAT-HitFeel 1d

- Composant HookTarget (BP_HookTargetComponent), Response reglee par enfant
