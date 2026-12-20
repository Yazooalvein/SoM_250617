# BP_StatusEffectComponent -- Snapshot SYS-StatusEffects (20/12/2026)

**Path UE5** : `/Game/Systems/StatusEffects/BP_StatusEffectComponent` (ActorComponent)
**Statut** : branche sur BP_SoM_HeroCharacter et BP_Enemy_Base (composant `StatusEffects`) ; compile ; teste en PIE (banc d'essai + heros) ; a valider en jeu par Nico. Design : `Architecture/Design_Auto_20261220.md`.
**Assets lies** : `FSoM_StatusEffect` (struct : Element, TickInterval, TickDamage, MaxStacks, BaseDuration, SpeedMultiplier), `DT_StatusEffect` (lignes Poison, Burn, Haste -- valeurs provisoires), `BP_Test_StatusEffect` (banc d'essai : stats + composant, Poison x2 au BeginPlay).

## Variables
EffectTable (DataTable), ActiveDurations (Map Name -> Float), ActiveStacks (Map Name -> Integer), ActivePowers (Map Name -> Float, puissance de la source, 1 = normale), TickAccumulator, TickInterval (0.5). Dispatchers : OnEffectApplied(EffectID), OnEffectEnded(EffectID).

## Fonctions
| Nom | Role |
|---|---|
| ApplyEffect(EffectID, Power) | Point d'entree unique : lit DT_StatusEffect, duree = BaseDuration x (1 - tenacite), +1 stack (plafond MaxStacks), relance la duree, garde la plus forte Power (niveau du sort / de l'ennemi, decision Nico 20/12), OnEffectApplied |
| TickEffects(Step) | Drain = TickDamage x stacks x Power x Step via DrainOwnerHealth, decompte des durees, fin d'effet (OnEffectEnded) |
| DrainOwnerHealth(Amount) | GameplayStatics.ApplyDamage sur le proprietaire (la mort normale se declenche ; la formule de degats de l'ennemi s'applique donc) |
| GetOwnerTenacity | TenaciteEtat du proprietaire (BP_EnemyStatsComponent, sinon HC.AttributeSetRef) ramenee en 0..1 (valeur > 1 = pourcentage) |
| HasEffect / ClearEffects | Test / purge de tous les effets |
| EventGraph ReceiveTick | Ne simule que si un effet est actif, un pas tous les TickInterval |

## Test PIE (20/12/2026)
Acteur isole, 100 PV, tenacite 25 : Poison x2 puissance 1 : 12 ticks de 3.0 PV sur 6 s (= 8 s x 0.75). Avec puissance 1 puis 2 (garde 2) : 12 ticks de 6.0 PV. OK.

## Dettes / a decider
- Le composant caste vers BP_EnemyStatsComponent et BP_SoM_HeroCharacter (GetOwnerTenacity) : a remplacer par BPI_StatusEffectable.
- ApplyDamage : le bloc (BP_BlockComponent) et la defense ennemie s'appliquent au poison ; a trancher (degats "vrais" ?).
- Tenacite : echelle heros 25 / ennemis 0.25 geree par une heuristique (> 1 = pourcentage) ; a normaliser.
- Rien n'est sauvegarde (voulu : purge au repos / mort -- appeler ClearEffects depuis OnFountainRest et la mort, non fait).
- SpeedMultiplier (Haste) lu nulle part : modificateurs de stats a implementer.

## Branchements (20/12/2026)
- Heros : composant `StatusEffects` + tag Unblockable (poison non bloquable). Ennemis : composant sur BP_Enemy_Base.
- BP_SporeCloud.ApplyToTarget : ReceiveDamage puis ApplyEffect("Poison", 1 + 0,1 x (EnemyLevel - 1)), une fois par nuage (bPoisonApplied).
- BP_QuickUseComponent : PurgeStatus -> ClearEffects (refuse si HasAnyEffect = faux) ; GameMode.ApplyFountainEffects et ApplyLoadedSave -> ClearEffects.
- DrainOwnerHealth : ecriture directe des PV (enemis : BP_EnemyStatsComponent, heros : AttributeSetRef) ; tick mortel -> BPI_TakeDamage.ReceiveDamage.
- Tenacite : lue en pourcentage 0-100 (ennemis DT_Prog_*, heros AttributeSet) ; HasAnyEffect(bAny).

## Indices visuels (20/12/2026)
- UpdateVisuals : teinte emissive de tous les SkeletalMeshComponent du proprietaire (parametres `StatusTint` / `StatusColor` ajoutes a `M_Master_PBR`, commun a tous les persos / mobs) : Poison vert 0.55, Burn orange 0.7, Haste cyan 0.4 ; cree un MID par emplacement si besoin. Appelee a chaque ApplyEffect / fin d'effet / ClearEffects.
- PushStatusUI : heros -> `UI_HUD_Main.SetStatusIcons(bPoison, bBurn, bHaste)` (icones `T_StatusIcon_*`, rangee `StatusIcons` sous la barre de corruption) ; ennemi -> `UI_Enemy_HealthBar.SetStatusPip(bPoison)` (texte vert "POISON" sous le nom).
- Gotchas DSL : `CreateDynamicMaterialInstance` exige les 4 arguments ; pas de local de type LinearColor (3 floats) ; `Actor.K2_GetComponentsByClass` ; `GetComponentByClass` sur un ennemi renvoie le mesh vide `CharacterMesh0` (le corps est le composant `SkeletalMesh`) -> boucler sur tous les meshes.
- Teste PIE : heros et Sporgnon -> teinte 0.55, icone / pastille visibles, retour a 0 a la purge.

