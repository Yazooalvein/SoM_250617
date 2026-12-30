# BP_CinePurification -- Snapshot

**Path UE5** : `/Game/Systems/Story/Purif/BP_CinePurification` ; **Parent** : Actor
**Role** : joue LS_PurifMante a la mort du boss puis active la fontaine.
**Dernier snapshot** : 28/12/2026 -- recit lot 3 (cree)

## Variables
BossID (Name, instance : Boss1_Mante), Fontaine (Actor, instance : F2_Arene), bCine, bTransforme, Lecteur

## Graphe
- BeginPlay : bind WorldState.OnBossDefeated -> QuandBossVaincu (3,5 s, input coupe, fondu)
- LancerCinematique : heros place, interface masquee, sequence ; 8,4 s -> Transformer (PlayActivation) ; 14,1 s -> FinCinematique
- FinCinematique (aussi Espace / bouton bas) : ActivateFountain, RefreshFromWorldState, input rendu

## Gotchas
- Doit etre dans le meme sous-niveau que la fontaine (SL_C2a)
- Sequence et lumiere du trou generees par Art/Pipeline/auto/ue/cine_purif.py (relancer ecrase les retouches)

## 30/12/2026
- QuandBossVaincu prend le seul parametre BossID (OnBossDefeated n'en envoie qu'un) : avec un second, le BP ne compile plus et la scene disparait sans message en jeu
