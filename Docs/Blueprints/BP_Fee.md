# BP_Fee -- Snapshot (28/12/2026, recit lot 3)

**Path :** /Game/Systems/Story/BP_Fee (Actor)
**Role :** scene de purification d'une fontaine, detruit a la fin.

- Composants : Racine, Mesh (SK_Fee, yaw -90, sans collision), Lueur (PointLight 12, rayon 250)
- Variable : Fontaine (BP_Fountain_Actor)
- Purifier(Cible) : Verrouiller(true), NS_Cast_Glow, A_Fee_Purifie ; 2,2 s -> PlayActivation ; +2,7 s -> effet, Verrouiller(false), DestroyActor

**Appele par :** BP_FountainComponent.OnPlayerInteract (1re activation)
