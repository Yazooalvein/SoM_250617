# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 23/12/2026 -- ANIM-Pass1-Tech : mort du heros et ABP_Hero -- VALIDE PIE (Nico)
- Mort : deux chutes (A_Hero_Death_FallForward / FallBackward, clips Kimodo sans les 0.8 s d'immobilite) ; AM_Death_* sans blend out auto ; AM_Death supprime.
- HC : evenement Die(DamageSource) remplace les deux branches en double ; coup de face = chute arriere, coup de dos = chute avant, sans source = arriere ; FinishDeath = 1.8 s puis OnPlayerDeath. PC.OnHeroDied : StopAnimMontage apres le fondu.
- Bug resolu : le heros se relevait pendant le fondu (blend out auto a ~0.85 s, delai 0.2 s).
- ABP_Manny_Platforming renomme ABP_Hero. Decalage tete/col : aucun changement (os du cou alignes sur le torse au repos), juge OK en jeu.
- Gotcha : changer un segment de montage en Python ne recalcule pas sa duree -> raccourcir la sequence (controller.resize_number_of_frames) puis recreer le montage.

#### Dettes restantes
- Corps a travers les murs a la mort (capsule immobile) -> avant la premiere zone interieure.

### 23/12/2026 -- UI-InteractPrompt : invite contextuelle standard -- VALIDE (Nico)
- BPI_Interactable : + GetInteractPrompt(Instigator) -> Prompt (Text ; vide = non interactif).
- BP_InteractionComponent (nouveau, sur le heros) : cible unique (la plus proche, bonus devant), invite "[E]  verbe" au-dessus (UI_PickupPrompt), masquee si curseur visible ou pause.
- PC : IA_Interact Started -> TryInteract (avant : Triggered sur tous les overlaps).
- Verbes : Ramasser, Activer / Se reposer, Ouvrir, Faire ebouler, Examiner (raccourci cote bloque), rien si deja ouvert.
- BP_ItemDrop : composant Prompt et overlaps retires.
- Absorbe UI-InteractPriority.

### 23/12/2026 -- SYS-ShortcutRockfall : eboulis a la place de l'echelle (C2a habillee) -- VALIDE (Nico)
- BP_Shortcut_Rockfall (enfant de BP_Shortcut_Base) : DoorMesh = bloqueur invisible, 3 amas SM_Prop_AmasPierres ; PlayOpen / ApplyOpenedInstant surcharges ; base inchangee.
- L_C2a_VillageExit_Habille : echelle retiree, pente fixe (Pente_Eboulis, 34 deg), ShortcutID Shortcut_C2a_Z2_Rockfall ; L_C2a_VillageExit inchangee.
- Test PIE par script : ferme = bloque depuis le bas, pas d'ouverture de ce cote ; ouverture depuis le haut puis montee complete.
- Gotcha : PIE sur la map habillee charge Slot_1 ; un Interact de test y ecrit (AutoSave).
- Suite : UI-InteractPrompt (invite contextuelle standard, design valide 23/12).
