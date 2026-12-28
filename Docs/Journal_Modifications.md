# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 28/12/2026 -- COMBAT-HitFeel-Full 1d : coups forts, crochet, hachette -- PARTIEL (PIE auto, non valide)

#### Coups forts et effets
- BP_AttackFxComponent (heros) : percee (epee), tourbillon + onde (2 mains), accroche (hachette) ; zones de frappe en plus de la boite de l'arme ; trainees NS_Weapon_Trail
- BP_HookTargetComponent (BP_Enemy_Base) : le crochet ramene le mob derriere le heros (Pull), l'interrompt (Stagger) ou echoue (Resist, boss)
- Hachette : 3 coups rapides + crochet (A_Hache_*), poses cles Blender retouchees par Nico (Art/Pipeline/combat/)
- Bug resolu : le crochet infligeait 3 fois les degats -> cause : TryDealDamage ne renvoyait rien sur un refus, l'EventGraph gardait l'ancienne valeur -> fix : return 0

#### Dettes restantes
- Animations de combat mises de cote (28/12, "trop rapide") : pipeline a ameliorer avant de reprendre ; epee / 2 mains non refaites

#### Etat final
Commite a la demande de Nico sans validation en jeu des coups.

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
