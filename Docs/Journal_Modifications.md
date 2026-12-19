# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 19/12/2026 -- COMBAT-Block (garde simple a absorption partielle) -- VALIDE PIE (Nico)

#### Blocage -- VALIDE PIE
- Nouveau composant BP_BlockComponent (/Game/Systems/Combat/, sur le heros : BlockComponent) : StartBlock / StopBlock / ResolveBlock(Damage, Causer, Instigator) -> FinalDamage, bBlocked, bBroken ; ClearGuardBreak (timer)
- IA_Block (Started / Canceled / Completed) -> StartBlock / StopBlock ; refuse en roulade / dash ; marche lente 220 pendant la garde ; lock-on independant de la garde
- HC.ReceiveDamage : apres bIsInvincible / bIsDead, ResolveBlock puis SetStatValue(HealthCurrent, PV - FinalDamage) ; coup pare = son d'impact seul (pas de flash ni de camera shake)
- ResolveBlock : garde levee ET Causer sans tag Unblockable ET Instigator dans l'arc frontal (120 deg) ; absorption = clamp(AbsorptionBase1H 0.6 + 0.03 x (HeroLevel - 1), 0.2, 0.9)
- Cout stamina en POURCENTAGE (retour Nico) : (Damage / HealthMax) x StaminaMax x StaminaCostRatio (1.5) ; stamina insuffisante -> garde brisee (degats complets, StopBlock, indisponible GuardBreakDuration 1 s)
- Sprint, attaques legeres / lourdes impossibles pendant la garde ; IA_Dodge appelle StopBlock avant StopSprint
- Tag Unblockable pose sur le CDO de BP_SporeCloud (les autres sources restent blocables)
- Bug resolu : mort du heros un coup trop tard -- cause : le test PV <= 0 lisait les PV AVANT le SetStatValue ; fix : test sur PV - FinalDamage (dans les deux branches de ReceiveDamage)

#### Dettes restantes
- HeroLevel (variable provisoire du composant) et niveau du mob fixe a 1 -> SYS-ZoneLevel / stat de niveau
- AbsorptionBase2H non lue (pas d'arme 2M) ; reglages de garde dans le composant, pas dans DT_Weapons -> avec les armes 2M / evolutions du bouclier
- Regeneration de stamina non suspendue pendant la garde ; PlayGuardPose absente (pas de pose de garde) -> ANIM-Pass1-Hero
- Strafe du lock-on = BS_Unarmed_Strafe (placeholder, anim sans arme) -> ANIM-Pass1-Hero

#### Etat final
Garde fonctionnelle et validee en jeu par Nico ; valeurs (ratio 1.5, absorption 60 %) a reajuster a l'usage.

### 19/12/2026 -- COMBAT-MovementFeel (deplacements facon DS3) + design COMBAT-Block -- VALIDE PIE (Nico)

#### Deplacements -- VALIDE PIE
- CharacterMovement : vitesse 750 -> 550 (RunSpeed), accel 2048 -> 1400, freinage 2500 -> 1800, controle en l'air 1.0 -> 0.35
- Sprint branche (IA_Sprint etait mappee mais sans evenement) : maintenu, 700 cm/s (SprintSpeed), 8 stamina/s (SprintStaminaPerSecond) via timer SprintTick 0.1 s ; coupe au relachement, stamina vide, arret, attaque, roulade/dash, degats recus ; PAS coupe par le lock-on
- Roulade : play rate 1.25 -> 1.28 (variable RollPlayRate, 20 % plus lente que le 1.6 initial), i-frames 0.3 s (RollIFrameDuration, avant : tout le montage), distance via RollMontageFraction 0.72 (montage coupe par StopAnimMontage dans RollTimers, ~3.3 m estimes, a mesurer)
- Evenement RollReset (fin / coupe / interruption du montage) : regle la dette « montage interrompu -> Is Rolling et bIsInvincible bloques »
- Saut : Try Multi Jump = saut simple au sol (saut mural et double saut supprimes) ; plus de stamina consommee pour un saut en l'air
- Dash aerien : conserve mais derriere WorldState.IsFeatureUnlocked("ShadowDash") (fonction pas encore debloquee) ; stamina non prelevee quand verrouille
- Bugs / gotchas : voir Regles_BP.md (revision stale apres compile, goto partage aplati, timer Object null, root motion scale non expose)

#### COMBAT-Block -- DESIGN valide Nico (pas encore code)
- IA_Block existe et est mappee (molette / R1) mais aucun evenement ne l'ecoute ; ReceiveDamage du heros = point de branchement
- Bouclier = objet narratif a evolutions, commun a toutes les armes 1M, pas reellement equipable ; 2M = arme levee
- Garde simple (pas de parry), absorption partielle dependante du niveau (heros et mob), pose de garde provisoire en attendant ANIM-Pass1-Hero ; apres MovementFeel, avant les arenes / Boss1

#### Dettes restantes
- Variables du saut mural / double saut inutilisees sur le heros (Wall Jump *, Has Wall Jumped, Has Double Jumped, Delay Between Wall Jumps) -> nettoyage
- Distances reelles (roulade, vitesses) a mesurer en PIE -> Level_Design_DS.md section 4
- StaminaRegenRate 10 / interval 0.1 s lu comme ~100/s : a verifier si la stamina doit peser plus (DT_StatList)

#### Etat final
Deplacements retunes et valides en jeu par Nico ; COMBAT-Block designe, a coder ensuite.

### 19/12/2026 -- MAP-DesignRules (cadre de level design, mesures du heros) -- DESIGN

#### Level design facon Dark Souls -- DESIGN valide Nico
- Une carte par region (C2a, C2b) ; verticalite par pentes, escaliers, echelles, ascenseurs ; raccourcis nes de la magie prevus en v2 ; teleportation entre fontaines limitee a la region (voyage global = Flammy) ; a chaque fontaine on voit la suite sans pouvoir y aller directement
- Docs : Level_Design_DS.md (nouveau), Zones_C2, Roadmap (MAP-DesignRules, SESSION-ZonesA2, SYS-Shortcuts, SYS-FountainTravel regional, COMBAT-MovementFeel), Dettes, Decisions

#### Mesures du heros
- Capsule 35 x 90, vitesse 750 cm/s fixe, saut ~25 cm (350 / gravite 2.5), marche 45 cm, pente 44.8 degres, camera bras 350 / FOV 90, lock-on 1200
- Roulade 459 cm en 1.0 s ; dash aerien 886 cm en 0.97 s (gravite coupee, invincible) ; double saut / saut mural = restes du modele de plateforme
- Decisions : deplacements trop legers (cible DS3 / Elden Ring), saut garde, dash aerien retire du kit de depart (futur pouvoir d'Ombre), double saut et saut mural ecartes

#### Dettes restantes
- COMBAT-MovementFeel avant le greybox ; SESSION-ZonesA2, SYS-Shortcuts, SYS-FountainTravel ; nettoyage du saut mural ; mecanisme des raccourcis magiques

#### Etat final
Cadre de level design pose et mesures relevees ; aucun Blueprint modifie dans cette partie de la session.
