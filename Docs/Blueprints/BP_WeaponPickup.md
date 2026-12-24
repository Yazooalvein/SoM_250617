# BP_WeaponPickup -- Snapshot

**Path UE5 :** `/Game/Weapons/Pickups/BP_WeaponPickup`
**Parent :** Actor
**Interfaces :** BPI_Interactable
**Role :** Arme posee au sol, ramassee par interaction : ajoute l'arme a l'inventaire, peut debloquer le radial et afficher un message de tutoriel.
**Dernier snapshot :** 16/12/2026 -- COMBAT-Hache1H ; SYS-LoadGame

---

## Composants
| Nom | Type | Notes |
|---|---|---|
| PickupRange | SphereComponent | Rayon 120, profil Trigger -- c'est ce que PC.IA_Interact trouve (GetOverlappingActors du heros) |
| PickupMesh | StaticMeshComponent | Sans collision, pitch 90, Z +20 ; maillage regle par le Construction Script |

## Variables (toutes Instance Editable, categorie Pickup)
| Nom | Type | Defaut |
|---|---|---|
| WeaponRowName | Name | Axe_01 |
| PickupStaticMesh | StaticMesh | SM_Hache1H |
| TutorialMessage | Text | "Nouvelle arme ! Ouvre le menu radial pour changer d'arme a tout moment." (vide = pas de message) |
| bUnlockRadial | bool | true |

## Graphe
- UserConstructionScript : PickupMesh.SetStaticMesh(PickupStaticMesh)
- BeginPlay : si WeaponRowName deja dans Inventory.GetWeapons -> DestroyActor (deja ramasse, persiste via DiscoveredWeapons)
- BPI_Interactable.Interact(Instigator PC) : Inventory.AddWeapon ; si bUnlockRadial -> HC.WorldState.UnlockFeature("Radial") (sauvegarde) ; si message -> UI_TutorialMessage (Message) AddToViewport ; si bUnlockRadial -> PC.OpenRadial ; DestroyActor

## Intentions et gotchas
- Generique : toute arme se pose avec ce BP en changeant WeaponRowName + PickupStaticMesh (arme en StaticMesh uniquement pour l'instant)
- BeginPlay : s'abonne a BP_SoM_GameMode.OnGameLoaded puis appelle CheckAlreadyPicked ; CheckAlreadyPicked : arme deja dans l'inventaire -> DestroyActor (16/12/2026 SYS-LoadGame : la save de Reprendre est appliquee apres BeginPlay)
- Le radial reste ouvert apres le ramassage (le joueur choisit l'arme, ou ferme avec Annuler)

## Dependances
**Appelle :** BP_InventoryComponent.AddWeapon/GetWeapons, BP_WorldStateComponent.UnlockFeature, UI_TutorialMessage, BP_SoM_PlayerController.OpenRadial
**Appele par :** BP_SoM_PlayerController (IA_Interact -> BPI_Interactable.Interact)
**Place dans :** L_Boss1Test (Pickup_Hache1H, x=300 devant le PlayerStart)

## MAJ 23/12/2026 (UI-InteractPrompt)
- GetInteractPrompt = "Ramasser"

## MAJ 24/12/2026 (MAP-Mantis)
- RequiredBossID (Name, instance, defaut None) + IsBossLocked() : boss vivant -> invite vide, Interact sans effet (arme visible)
- Instance Arene_Hache (L_C2a_VillageExit) : Axe_01, RequiredBossID Boss1_Mante, message "Nouvelle arme ! Vous pouvez changer d'arme avec le menu radial." (texte a valider) ; bUnlockRadial reste a true (ouvre le radial)
