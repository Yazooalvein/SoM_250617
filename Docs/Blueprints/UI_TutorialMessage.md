# UI_TutorialMessage -- Snapshot

**Path UE5 :** `/Game/UI/Widgets/Tutorial/UI_TutorialMessage`
**Role :** Bandeau de texte simple (tutoriel), en bas au centre, disparait seul apres 5 s.
**Dernier snapshot :** 16/12/2026 -- COMBAT-Hache1H

## Arbre
Root (CanvasPanel) > MessageBorder (Border noir 60 %, ancre 0.5/0.78, auto-size, padding 24/12) > MessageText (TextBlock, variable, taille 22, centre)

## Variables
| Nom | Type | Notes |
|---|---|---|
| Message | Text | Expose on Spawn + Instance Editable ; a regler avant AddToViewport |

## Graphe
- Construct : MessageText.SetText(Message) -> Delay 5 -> RemoveFromParent

## Dependances
**Cree par :** BP_WeaponPickup.Interact
**Futur :** a remplacer par le systeme de dialogue / tutoriel (NAR-, C2) si besoin
