# BP_InteractionComponent -- Snapshot

**Path UE5** : /Game/Systems/World/BP_InteractionComponent (ActorComponent, sur BP_SoM_HeroCharacter)
**Dernier snapshot** : 23/12/2026 -- UI-InteractPrompt (cree)
**Role** : cible d'interaction unique + invite a l'ecran.

## Variables
CurrentTarget (Actor), CurrentPrompt (Text), BestScore (float), PromptWidget (UI_PickupPrompt)

## Graphe
- Tick -> UpdatePrompt : overlaps du heros implementant BPI_Interactable avec un verbe non vide ; score = distance - 100 x dot(avant du heros, direction), le plus petit gagne
- ShowPrompt : "[touche]  verbe" (touche lue dans le mapping actif de IA_Interact), position = cible + 100 cm en Z projetee a l'ecran
- TryInteract : BPI_Interactable.Interact(CurrentTarget, PC)

## Dependances
**Appele par** : BP_SoM_PlayerController (IA_Interact Started)
**Appelle** : BPI_Interactable, UI_PickupPrompt (Txt_Prompt)
