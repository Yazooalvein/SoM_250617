# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 28/12/2026 -- COMBAT-HitFeel lot 2 : Corruption (eveil, dash d'ombre) + nacelle R3 -- PARTIEL (PIE auto, commite a la demande de Nico)

#### Eveil par la Corruption
- Gardien a 50 % : onde puis coup inevitable ; le heros tombe, se releve (ShadowDash debloque, sauvegarde), voile violet (M_CorruptionOverlay)
- Au relevement : dash d'ombre automatique au ralenti a travers le Gardien (10 % de sa vie max)

#### Dash d'ombre
- Sprint ou saut + esquive : traverse les ennemis, degats = Attaque (une fois par ennemi et par dash), invincible 0.22 s, +2 Corruption ; a l'arret = roulade

#### Nacelle R3 et ascenseurs -- "ok pas mal" (Nico), derniere version non rejouee par lui
- Bug resolu : barrieres de station embarquees sur la plateforme -> cause : TopBlock / BottomBlock enfants de Rail_W -> fix : rattachees a la racine
- Bug resolu : station basse sous le terrain -> deplacee contre la fontaine F1 (recompense du deblocage), decollage LiftOff 3 m
- Heros libre pendant le trajet (pas de rambarde) ; murs tagues PassageNacelle ignores a bord ; tomber loin des stations = mort

#### Dettes restantes
- Station R3 deplacee dans SL_C2b seulement (pas dans la carte source)

#### Etat final
Lot 2 et nacelle verifies en PIE automatique ; reste le test en jeu de l'eveil et de la mort a la chute.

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

