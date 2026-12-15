# BP_Enemy_Knight -- Snapshot

**Path UE5 :** `/Game/Characters/Enemies/Blueprints/BP_Enemy_Knight`
**Parent :** BP_Enemy_Base
**Noeuds totaux :** 22
**Dernier snapshot :** 05/06/2026 -- Audit global

---

## Variables

Aucune variable propre -- herite tout de BP_Enemy_Base.

## Fonctions

| Nom | Notes |
|---|---|
| EquipWeapon | Override |
| EnableWeaponCollision | Override |
| EnableWeaponCollision_0 | ⚠️ DOUBLON -- coexiste avec EnableWeaponCollision -- a supprimer |
| DisableWeaponCollision | Override |

## Dettes actives

- `EnableWeaponCollision_0` doublon -> supprimer ENEMY-Types C2

- 15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer : CDO EnemyName = "Chevalier"

## Ajouts 15/12/2026 -- COMBAT-DegatsCritique + QA-NettoyagePreBoss1

- EnableWeaponCollision / DisableWeaponCollision agissent directement sur Sword_Box ; doublons _0 et prints supprimes
- Le Knight ne spawn pas d'arme (EquipWeapon vide) : il frappe avec Sword_Box
