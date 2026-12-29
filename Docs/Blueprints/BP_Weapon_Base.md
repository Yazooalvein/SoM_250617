# BP_Weapon_Base -- Snapshot

**Path UE5 :** `/Game/Weapons/Blueprints/BP_Weapon_Base`
**Parent :** Actor
**Role :** Arme du hero : collision de frappe, calcul des degats depuis DT_Weapons, envoi de BPI_TakeDamage.
**Dernier snapshot :** 22/12/2026 -- SYS-WeaponData

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| WeaponStaticMesh | StaticMeshComponent | Vide par defaut, sans collision ; visuel des armes en StaticMesh (pipeline art SM_) -- 16/12/2026 COMBAT-Hache1H |
| WeaponCollisionBox | BoxComponent | Collision de frappe (QueryOnly pendant l'attaque) |
| bCanDealDamage | bool | Fenetre de frappe ouverte |
| TouchedActors | TArray<Actor*> | Anti-multi-hit, vide a chaque EnableWeaponCollision |

## Fonctions / events

| Nom | Notes |
|---|---|
| WeaponCollisionBox.OnComponentBeginOverlap | TryDealDamage(OtherActor) ; ReceiveDamage envoye seulement si OtherActor != Owner ET Degats > 0 ET OtherActor implemente BPI_TakeDamage |
| TryDealDamage(OtherActor) -> Damages, Instigator, Weapon | Si bCanDealDamage et OtherActor != Owner (comparaison d'acteurs) : degats = DT_Weapons[ComboManager.CurrentWeaponID].Stats.Damage |
| EnableWeaponCollision | bCanDealDamage = true, QueryOnly, vide TouchedActors |
| DisableWeaponCollision | NoCollision, bCanDealDamage = false |
| OnEquipped / OnUnequipped | Vides |

## Sous-classes

- **BP_Weapon_Sword** / **BP_Weapon_2HSword** : variable unique `RowName (FName)` -- identifiant DT_Weapons ; visuel et boite de frappe fournis par DT_Weapons
- **BP_Weapon_Axe** (16/12/2026, copie de Sword) : RowName Axe_01
- Le visuel vient de DT_Weapons.VisualMesh (22/12/2026). Les maillages restes dans les BP enfants ne servent qu'a leur apercu ; DT_Weapons.Mesh (SkeletalMesh) n'est pas lu

## Intentions et gotchas

- Exclure le porteur par reference d'acteur, jamais par DisplayName : le filtre par nom a laisse l'epee blesser le hero (5 coups de 5, diagnostic 15/12/2026). Cause exacte non identifiee.
- TryDealDamage suppose un porteur BP_SoM_HeroCharacter (cast) : arme du hero uniquement ; les ennemis utilisent BP_Enemy_Sword01.

## Dependances

**Appelle :** BPI_TakeDamage.ReceiveDamage sur la cible, DT_Weapons, BP_ComboManagerComponent.CurrentWeaponID
**Spawn par :** BP_SoM_HeroCharacter.EquipWeapon

## Dettes actives

- Le test `Array_Find(TouchedActors) -> Conv_IntToBool` ne remplit jamais TouchedActors : anti-multi-hit a verifier

## Ajouts 15/12/2026 -- COMBAT-PerfectHit

- TryDealDamage : Degats = DT_Weapons.Damage x (ComboManager.bCurrentHitPerfect ? PerfectHitDamageMultiplier : 1)
- Dette : la stat Attaque du hero n'entre pas dans les degats

## Ajouts 15/12/2026 -- COMBAT-DegatsCritique + QA-NettoyagePreBoss1

- TryDealDamage : Degats = Attaque (hero, AttributeSetRef) x WeaponCoeff x crit x bonus coup parfait ; Stats.Damage n'est plus lu
- Critique : bLastHitCrit = RandomFloat < min(0.75, ChanceCritique + Stats.ChanceCrit) ; x(1 + DamageCrit/100) ; ecrit ComboManager.LastCritHitTime
- Anti multi-touche corrige : cible ignoree si deja dans TouchedActors, sinon ajoutee (liste videe par EnableWeaponCollision) -- dette "TouchedActors jamais rempli" close
- Nouvelle variable : bLastHitCrit (bool, cat. Combat)

## Ajouts 22/12/2026 -- SYS-WeaponXP

- Overlap : apres le `message ReceiveDamage` (cible qui encaisse, degats > 0), appel de `BP_WeaponProgressComponent.GrantWeaponXP(CurrentWeaponID)` sur le composant du heros (cast pur du porteur vers BP_SoM_HeroCharacter). TryDealDamage inchange.

## Ajouts 22/12/2026 -- SYS-WeaponData

- UserConstructionScript : si WeaponData.VisualMesh est valide -> WeaponStaticMesh (maillage, Z = GripOffset), WeaponMesh vide et remis a zero (position, rotation), WeaponCollisionBox (position = HitBoxCenter, extent = HitBoxExtent). Sinon les composants du BP enfant restent tels quels.
- Convention : maillage SM_ avec la prise a l'origine et la lame vers +Z ; HitBoxCenter / HitBoxExtent dans le repere de l'arme.
- La remise a zero de la position de WeaponMesh est obligatoire : le visuel et la boite en heritent (Sword et Axe la deplacent).
- Ajouter une arme : une ligne DT_Weapons + un BP enfant (RowName) ; aucun composant a regler.

## Ajouts 23/12/2026 -- FORGE-Draft

- TryDealDamage lit self.WeaponData (donnees effectives passees au spawn) au lieu de DT_Weapons

## Ajouts 23/12/2026 -- SYS-TalentTree

- TryDealDamage : + bonus Attack, CritChance, CritDamage de BP_TalentComponent

## Ajouts 28/12/2026 -- COMBAT-HitFeel 1d

- Variables TrailColor, TrailFx : NS_Weapon_Trail pendant la fenetre de frappe (plus large en coup fort)
- HitTarget(Target) : touche directe (zones de BP_AttackFxComponent), meme anti multi-touche ; l'overlap et HitTarget appellent AttackFx.NotifyHit
- TryDealDamage renvoie 0 sur chaque refus (inactif, porteur, deja touche) : sans ce retour l'EventGraph rejouait les degats precedents

## Ajouts 29/12/2026 -- petits mobs
- FrappeBasse (ReceiveTick si bCanDealDamage) : lame projetee au sol (segment axe Z de la boite + epaisseur max X/Y + rayon du mob), hauteur ignoree vers le bas -> HitTarget
