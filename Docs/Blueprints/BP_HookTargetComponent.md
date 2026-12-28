# BP_HookTargetComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Combat/BP_HookTargetComponent`
**Parent :** ActorComponent (BP_Enemy_Base, "HookTarget")
**Role :** Reaction d'un ennemi au crochet de la hachette.
**Dernier snapshot :** 28/12/2026 -- COMBAT-HitFeel 1d

## Reglage
Response (defaut "Pull") : Pull = tire derriere le heros ; Stagger = interrompu sur place (Cuirasablon, Knight, FauveObsidienne, Artificier mob, GrandLapyn) ; Resist = effet de garde seul (Mante, Gardien, Fauve, Artificier boss).

## Fonctions
| Nom | Notes |
|---|---|
| Hook(Hero) | Freeze + Release 0,9 s ; trajet seulement si la destination est sur la NavMesh et le chemin libre |
| Freeze / Release | Coupe / rend le mouvement (vol conserve) |
| Tick | Trajet 0,55 s, acceleration progressive, arc 45 |

## Dettes
- Mur, vide et boss non testes en PIE.
