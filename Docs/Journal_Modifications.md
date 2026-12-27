# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 27/12/2026 -- COMBAT-HitFeel-Full 1c : gestes de soin / objet et d'incantation -- VALIDE (Nico, "ca me va")

#### Objets et sorts
- Objet : AM_Item_Use (Kimodo, A_Hero_Boire), arme cachee, boule coloree en main (ItemProp), effet a 0,9 s ; coup recu = annule, objet conserve
- Sorts : AM_Cast (spellcast_UE) 1 s, depart a 0,5 s, immobile, lueur main gauche (NS_Cast_Glow) ; esquive / attaque / garde / coup fort annulent sans cout de mana
- Saut bloque pendant les deux gestes (QuickUse.IsBusy couvre bIsCasting)
- PIE auto : soin et ses annulations, objet pris / coupe, saut, garde, attaque ; marche / sprint et 3 autres sorts non testes

#### Etat final
Commite ; suite : 1d coups speciaux des armes actuelles.

### 27/12/2026 -- COMBAT-HitFeel-Full 1b : effets de coups, ondes de choc, disparition -- VALIDE (Nico, "ca me semble bien")

#### VFX (/Game/VFX/Hit/) et BP_HitFeedbackComponent
- 5 effets de coup (chair, carapace, pierre, heros, garde) joues par PlayHit ; matiere reglee par ennemi (Surface) ; x1.7 si lourd / critique / parfait
- Onde au sol (saut des boss, BP_GroundAOE) et arc 120 degres (balayage) via BPFL_CombatFX
- Pouf de disparition des mobs / boss a leur taille (BP_Enemy_Base.KillMeNow)
- PIE auto : coups, garde, saut / zones / balayage du Gardien, mort Lapyn et Gardien ; saut de la Mante et du Grand Lapyn non testes

#### Etat final
Commite ; suite : 1c gestes de soin / objet.

### 27/12/2026 -- COMBAT-HitFeel-Full 1a : reculs, a-coup, vibration -- VALIDE PIE (Nico)

#### BP_HitFeedbackComponent (heros + BP_Enemy_Base)
- A-coup 0,06 s / 0,10 s (lourd) sur l'attaquant et la cible, chacun gele par son propre composant ; vibration manette
- Heros : coup leger (reaction, recul 300, attaque conservee) ; lourd >= 20 % PV max (recul 700, attaque / objet / sorts interrompus 0,7 s) ; 1 s de protection ensuite ; coup bloque (impact sur la garde, recul 400)
- Montages AM_Hit_Light / AM_Hit_Heavy / AM_Hit_Block
- Bug resolu : erreurs Accessed None quand le heros tape -> cause : BP_Weapon_Base envoie le Controller comme Instigator -> fix : Controller converti en Pawn dans PlayHit

#### Dettes restantes
- Reaction lourde issue du pack epee et bouclier : a verifier avec la hache / l'epee 2 mains ; pas de reaction selon la direction du coup

#### Etat final
Commite ; suite : 1b effets de coups, 1c gestes de soin / objet, 1d coups speciaux ; puis lot 2 (Corruption) et lot 3 (recit, scenes muettes).
