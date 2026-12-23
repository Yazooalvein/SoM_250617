# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 23/12/2026 -- ART-V2 : props, vegetation, armes niveau 2 et sols -- VALIDE (Nico ; fontaine validee en jeu)

#### Contenu `/Game/Art/_V2/`
- 26 props (dont fontaines sacree / corrompue), 9 vegetaux en geometrie, 7 armes niveau 2 + fleche, 3 sols anti-repetition (`M_V2_Sol`, couleur seule)
- Carte de comparaison `L_Test_V2` ; scripts `Art/Pipeline/auto/v2/`, planches `Art/Source/_V2_planches/`
- Decision Nico : les V2 ne remplacent pas les V1 (V1 = intact, V2 = touche par le cataclysme mana)
- Heros V2 (vetements projetes sur corps de base) refuse : non committe, heros actuel garde

#### Dettes restantes
- Armes N2 non branchees -> avec la forge (FORGE-, C2b)
- Flammes des torches / brasero absentes ; sols sans normal map

#### Etat final
Fontaine V2 branchee dans BP_Fountain_Actor (maillages `/Game/Art/_V2/Fontaine/`, composants seuls, aucun graphe) : etats superposes, decalage au deblocage corrige. Autres V2 disponibles a cote des V1.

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

