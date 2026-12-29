# BP_Shortcut_Base / BP_Shortcut_Door -- Snapshot

**Path UE5** : `/Game/Systems/World/BP_Shortcut_Base` ; `/Game/Systems/World/BP_Shortcut_Door` (enfant, v1 = identique a la base)
**Parent** : Actor (Door : BP_Shortcut_Base)
**Interfaces** : BPI_Interactable (`/Game/Systems/BPI/BPI_Interactable`)
**Jalon** : SYS-Shortcuts (20/12/2026, cree)
**Role** : raccourci de niveau a sens unique (porte a barre / grille) ; s'ouvre d'un seul cote, ne se referme pas, etat persistant.

## Composants
| Nom | Type | Notes |
|---|---|---|
| InteractRange | BoxComponent | extent 220 x 220 x 150, profil Trigger, couvre les deux faces (c'est ce que PC.IA_Interact trouve via GetOverlappingActors du heros) |
| DoorMesh | StaticMeshComponent | cube greybox scale (0.2, 3, 3), Z 150, BlockAll ; monte de OpenedHeight a l'ouverture |

## Variables (Instance Editable, categorie Shortcut)
| Nom | Type | Defaut | Notes |
|---|---|---|---|
| ShortcutID | Name | None | ID unique par instance (ex. Shortcut_C2a_Z1_Barre), cle de WorldState.OpenedShortcutIDs |
| bOpenFromFront | bool | true | vrai : le heros ouvre depuis la face avant (+X locale de l'acteur) ; faux : depuis l'arriere |
| OpenedHeight | float | 320 | montee de la porte (cm) |
| OpenDuration | float | 1.5 | duree d'animation (s) |
| bKeepCollisionWhenOpen | bool | false | vrai : le mesh reste solide une fois ouvert (echelle = rampe praticable) ; faux : collision coupee (porte) |
| OpenedOffset | Vector | 0 | MAP-VillageExit : decalage ajoute a la position ouverte (echelle) |
| OpenedRotation | Rotator | 0 | rotation relative du mesh ouvert (echelle : pitch 40) |
| LockedMessage | Text | "Cette porte est verrouillee de ce cote." | banniere UI_TutorialMessage du mauvais cote |
| bOpened | bool | false | reflet de WorldState (pas instance editable : jamais source de verite) |
| LastLockedMsgTime | float | -100 | anti-empilement du message (IA_Interact est Triggered a chaque tick) |

## Graphe (EventGraph)
- BeginPlay : bind GameMode.OnGameLoaded -> RefreshFromWorldState ; RefreshFromWorldState
- RefreshFromWorldState : WorldState.IsShortcutOpened(ShortcutID) -> bOpened = true + ApplyOpenedInstant
- ApplyOpenedInstant : DoorMesh a Z = 150 + OpenedHeight, collision NoCollision (pas d'animation)
- PlayOpen (evenement surchargeable par les variantes) : NoCollision puis MoveComponentTo (latent, ease in/out, OpenDuration)
- BPI_Interactable.Interact (apres MarkShortcutOpened : GameMode.SaveWorldState -> save immediate de l'etat du monde, 20/12/2026) : produit scalaire (position heros - position acteur) . forward ; si non ouvert et cote autorise -> WorldState.MarkShortcutOpened + bOpened + PlayOpen ; sinon, au plus 1 fois / 2 s -> UI_TutorialMessage(LockedMessage)

## Intentions et gotchas
- Raccourcis magiques (v2) : le declencheur appelle WorldState.MarkShortcutOpened(ID) puis RefreshFromWorldState sur l'acteur.
- Echelle : BP_Shortcut_Ladder (fait 20/12/2026), enfant sans surcharge : pose repliee dans son UserConstructionScript, defauts OpenedOffset (-238,0,-350) / OpenedRotation pitch 40 ; l'echelle passe par les variables de la base. Ascenseur : pas fait.
- Gotcha : un enfant ne doit PAS modifier son composant herite via SubobjectDataSubsystem (ecrit dans le template de la base) ; un enfant cree par Blueprint.Create contient des evenements vides (BeginPlay/Tick/overlap) qui masquent ceux du parent : les supprimer.
- IA_Interact est Triggered a chaque tick tant que la touche est tenue : toute action non idempotente doit etre gardee (ici bOpened + delai du message).
- Le cote se calcule depuis la position du heros, pas depuis la boite : une seule boite couvre les deux faces.
- Niveau de test : `/Game/Maps/Test/L_ShortcutTest` (GameMode BP_SoM_GameMode, PlayerStart cote avant de la porte A ; porte B retournee = cote verrouille).

## BP_Shortcut_Rockfall (23/12/2026, SYS-ShortcutRockfall)
- Enfant de BP_Shortcut_Base ; composants Rock0..2 (SM_Prop_AmasPierres, NoCollision) ; LockedMessage = "Des rochers bloquent le passage."
- UserConstructionScript : DoorMesh masque, (-45, 0, 80), echelle (0.6, 6, 2.8) = bloqueur en haut de la pente
- PlayOpen et ApplyOpenedInstant surcharges (les evenements personnalises de la base SONT surchargeables, via `self.NomEvenement`) : bloqueur sans collision, amas en bas de pente
- Positions finales en dur, relatives a l'acteur (chute de 400 cm, pente vers -X) : a adapter si une autre instance a une autre geometrie
- Pose : acteur au bord haut, +X vers le cote ouvrable ; la pente est un acteur de la map

## Dependances
**Appelle** : BP_WorldStateComponent (IsShortcutOpened / MarkShortcutOpened), BP_SoM_GameMode.OnGameLoaded, UI_TutorialMessage
**Appele par** : BP_SoM_PlayerController (IA_Interact -> BPI_Interactable.Interact)

## MAJ 23/12/2026 (UI-InteractPrompt)
- Base : variable ActionText (instance editable, "Ouvrir" ; Rockfall "Faire ebouler") ; GetInteractPrompt = vide si ouvert, ActionText du cote ouvrable, "Examiner" sinon

## MAJ 24/12/2026 (MAP-Mantis)
- Base : RequiredBossID (Name, instance, defaut None) + IsBossLocked() ; boss vivant : GetInteractPrompt = "Examiner", Interact = LockedMessage (quel que soit le cote)
- Instance Arene_Porte_Montagne : ShortcutID Shortcut_C2a_SortieMante, RequiredBossID Boss1_Mante, bOpenFromFront false, OpenedHeight 800, OpenDuration 3, DoorMesh (0.5, 6, 8)

## BP_Shortcut_Lift (25/12/2026, SYS-ShortcutLift)
**Path** : `/Game/Systems/World/BP_Shortcut_Lift` ; enfant de BP_Shortcut_Base. L'acteur = station haute ; DoorMesh = plateforme 4 x 4 m qui se deplace jusqu'a TravelOffset.
- Composants ajoutes : BottomRange (interaction station basse), Rail_N/S/E/W (actifs en trajet, attaches a DoorMesh), TopBlock / BottomBlock (ferment le puits de la station sans plateforme)
- Variables : TravelOffset (Vector local, instance), TravelSpeed (cm/s, instance), bAtBottom, bMoving, LastMoveTime
- Fonctions / evenements : UpdateBlockers, IsOnPlatform, IsHeroAtBottom, MoveLift(bToBottom) ; surcharges Interact, GetInteractPrompt ("Examiner" / ActionText / "Monter" / "Descendre" / "Appeler" / vide), ApplyOpenedInstant (plateforme en bas)
- Gotchas : activation seulement depuis le haut ; delai de 1 s entre deux trajets (IA_Interact est Triggered a chaque tick) ; l'extent d'InteractRange est porte a 330 dans le UserConstructionScript (invite depuis le sol, a cote de la plateforme) ; les evenements vides crees avec l'enfant ont ete supprimes
- Instances : L_C2b_Greybox, R2_MonteCharge (Shortcut_C2b_MonteCharge, 300 cm/s), R3_Nacelle (Shortcut_C2b_Telepherique, 2200 cm/s)

## MAJ 25/12/2026 (BP_Shortcut_Lift)
- **Event Tick obligatoire** (noeud sans effet) : acteur qui tique -> MoveComponentTo avance avant le CharacterMovement du heros pose sur la plateforme. Sans lui : une image de retard, le heros passe a travers (nacelle : ~14 m a bas framerate). Apres correctif : 2 cm sur les 4 ascenseurs, PIE aller + retour
- GetInteractPrompt : "Monter" / "Descendre" suivent le signe de TravelOffset.z (ascenseur pose en haut OU en bas)
- Greybox : rien de statique (sol, plafond, mur) dans l'emprise 4 x 4 m du puits sur toute la course

## BP_Shortcut_Lift (MAJ 28/12/2026)
- Variables ajoutees : LiftOff (float, instance ; decollage vertical depuis la station basse, R3 = 300), bRiding, bFallen (plus lue)
- MoveLift : deux MoveComponentTo (point au-dessus de la station basse, puis destination) ; heros a bord (collision des rails selon bCageFermee, voir 29/12), acteurs tagues PassageNacelle ignores par sa capsule pendant le trajet
- Tick : vide mais obligatoire (voir 25/12) ; la mort liee a la distance des stations (FallDeath) est supprimee depuis le 29/12
- TopBlock / BottomBlock rattaches a DefaultSceneRoot au construction script (sinon ils suivaient la plateforme)
- Pas de rambarde visible sur aucun ascenseur

## BP_Shortcut_Lift (MAJ 29/12/2026)
- bCageFermee (bool, instance, defaut vrai) : heros a bord -> Rail_N/S/E/W en collision pendant le trajet (cage invisible). A decocher sur un ascenseur qui aura un raccourci en route
- Les chutes sont gerees par BP_FallDamageComponent (heros)
