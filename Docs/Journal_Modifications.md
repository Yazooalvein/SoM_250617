# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 27/12/2026 -- Niveaux 25 et equilibrage de l'Essence acte 1 -- PIE AUTO OK ; a tester par Nico

#### Montee de niveau
- Bug resolu : plus de texte des gains a partir du niveau 10 -> cause : GetNextLevelGains limite a `HeroLevel < 10` -> fix : `< 25`
- PIE auto : niveaux 1 a 25 (53 686 Essence), refus au 25, 48 points repartis, stats identiques apres SaveData / LoadData ; sauvegarde restauree

#### Essence et niveaux ennemis -- NON TESTE en jeu
- Constat : un passage complet sans forge ne menait qu'au niveau 17, face a un Artificier 23
- Essence x1.7 a partir du niveau 9 (Gardien et apres) ; GrandLapyn et Mante inchanges (Outils/tables_mobs.py, 20 tables)
- C3 : 14-17 -> 12-14 ; C4b : 20-22 -> 17-19 ; drones de l'Artificier 22 -> 19 ; Fauve 19 -> 17 ; Artificier 23 -> 20 (scripts de placement et de boss a jour)
- Calcul (tout tuer une fois) : niveau 20 devant l'Artificier, 22 apres ; un 2e passage de C4b = 22 devant, 24 apres

#### Etat final
Commite et pousse a la demande de Nico ; rythme et difficulte a juger en jeu.
