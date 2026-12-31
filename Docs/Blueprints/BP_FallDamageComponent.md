# BP_FallDamageComponent -- Snapshot

**Path UE5** : `/Game/Systems/Combat/BP_FallDamageComponent` ; **Parent** : ActorComponent ; porte par BP_SoM_HeroCharacter (`FallDamage`)
**Dernier snapshot** : 31/12/2026 (dernier sol)
**Role** : degats de chute selon la hauteur (point le plus haut - point d'atterrissage).

## Variables
| Nom | Type | Notes |
|---|---|---|
| HauteurSansDegat | float (instance) | 500 cm |
| HauteurMortelle | float (instance) | 1200 cm ; entre les deux : degats lineaires en PV max |
| ApexZ / DernierZ / bEnChute | float / float / bool | suivi de la chute |
| DernierSolSur | Vector | derniere position au sol, hors BP_Shortcut_Base ; lue par GameMode.GetEssenceDropSpot |
| bMortChute | bool | vrai si la chute a tue ; remis a faux au retour au sol |

## Fonctions
- Tick -> Surveiller : suit l'apex tant que le heros tombe ; atterrissage -> Atterrissage(Chute)
- Atterrissage(Chute) : SetStatValue(HealthCurrent) ; PV a 0 -> HC.Die

## Gotchas
- Pendant la chute, un sol etiquete `AmortiChute` sous le heros (trace 60 m) remet l'apex a sa hauteur : aucun degat ni mort en l'air
- Surveiller ne note le sol que heros vivant : ne pas retirer ce test, l'Essence tomberait au fond
- Deplacement de plus de 10 m en une image = teleportation : chute annulee
- Chute de plus de HauteurMortelle + 10 m sans atterrir (vide hors terrain) : mort en l'air
- S'agripper a une echelle en pleine chute compte comme un atterrissage
