# BP_NPC_Pretresse -- Snapshot

**Role** : Pretresse compagnon (C1 : soutien du combat tutoriel Boss1). Soigne le heros quand ses PV tombent bas pendant la rencontre d'un boss.
**Path UE5** : /Game/Characters/NPC/Pretresse/BP_NPC_Pretresse
**Type** : Character (placeholder : SKM_Manny_Simple + ABP_Unarmed)
**Jalon** : ENEMY-Boss1 (16/12/2026, cree)

---

| Nom | Notes |
|---|---|
| WatchedBoss | BP_Enemy_Boss_Base, Instance Editable |
| HealThreshold 0.1 / HealRatio 0.5 / HealCooldown 8 | Soin a <= 10 % PV, 50 % de HealthMax |
| HealMontage / HealPlayRate 0.5 | Placeholder : drawsword1_UE_Montage |
| HealVFX | NS_Heal_Halo (copie de RadialBurst, placeholder) |
| bCanHeal / bHealing | Etat |
| BeginPlay | Timer CheckHero 0.2 s en boucle |
| CheckHero | Si boss valide, rencontre active, pas en soin : PV/Max <= seuil -> StartHeal |
| StartHeal (event) | Se tourne vers le heros, montage, Delay 20 % -> ApplyHeal, fin d'anim, cooldown |
| ApplyHeal | Spawn BP_Spell_Heal, Caster = heros, SpellData.EffectValues = HealRatio x HealthMax, Execute ; VFX sur le heros |

## Intentions

- Reutilise le sort de soin du heros (BP_Spell_Heal) sans consommer son mana ni son cooldown.
- Ne bouge pas en C1 (pas d'IA de deplacement).

## Dettes actives

- Modele, animation de soin et VFX (couleur, etoiles) placeholder
- Pas de deplacement / suivi du heros -> NAR-Compagnons

## 28/12/2026 -- recit lot 3
- Visuel : PretresseVisual (SK_Pretresse_Cm, ABP_Pretresse_Retarget, sans collision), enfant de CharacterMesh0 qui reste invisible mais anime (AlwaysTickPoseAndRefreshBones) ; assets dans /Game/Systems/Story/Chute
