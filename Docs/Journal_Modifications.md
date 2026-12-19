# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 19/12/2026 -- UI-GameMenu (menu de jeu a pages, sans pause) -- VALIDE PIE (Nico)

#### Menu -- VALIDE PIE
- UI-PauseMenu renomme UI-GameMenu : le jeu ne se met PAS en pause (esprit DS, heros vulnerable, jeu visible en transparence) ; touche T / Start (IA_GameMenu), Retour = BackSpace / Rond (IA_UI_Back), page precedente / suivante = A / E ou L1 / R1 (IA_UI_TabPrev / IA_UI_TabNext)
- Inputs : IMC_GameMenu (nouveau, priorite 1, remplace IMC_Gameplay a l'ouverture) ; IA_GameMenu ajoutee aussi a IMC_Gameplay (Escape retire : il sort du PIE) ; IMC_Menu (reste du template TPS) non touche
- Assets /Game/UI/GameMenu/ : UI_GameMenu, UI_GameMenuTab, FSoM_GameMenuPage + DT_GameMenuPages (PageID, Label, Order, FeatureRequired), Pages/UI_Pg_Home, Stats, Settings, Weapons / Magic / Items (placeholders) ; Weapons / Magic / Items masquees tant que WorldState.IsFeatureUnlocked(Menu_Weapons / Menu_Magic / Menu_Items) est faux
- Mise en page : voile noir 60 % plein ecran, parchemin 80 % a gauche (marge 40), bande libre 20 % a droite ; colonne d'onglets (20 %) toujours visible, onglet actif surligne, page a droite (80 %)
- Navigation a 2 niveaux : accueil (liste + resume : stats, arme equipee, deite du jour provisoire) -> page ; Retour = page -> accueil -> fermeture (UI_GameMenu.HandleBack)
- Camera decalee (CameraBoom.SocketOffset.Y de CamTargetY -280, CamSpeed 8, retour x2.5) pour montrer le heros dans la bande de droite ; HUD principal masque pendant le menu
- PlayerController : GameMenuRef, CamBaseY, bCamBaseSet ; OpenGameMenu / CloseGameMenu / ToggleGameMenu ; input mode GameAndUIEx (pas UIOnly : les actions IMC doivent atteindre le PC)
- Page Reglages : plein ecran (console fullscreen), Quitter avec confirmation (retour L_MainMenu)
- Bugs resolus : menu minuscule (slots Overlay / HorizontalBox centres a la taille du contenu -> alignement Fill) ; camera qui ne revenait pas (un widget Hidden ne tick plus -> fermeture = RenderOpacity 0 + HitTestInvisible, le Tick ramene la camera puis RemoveFromParent) ; contenu invisible apres ReplaceWidgetWithTemplate Col -> HorizontalBox (largeur nulle -> nouvelle HorizontalBox + MoveWidget des enfants) ; T sans effet (mappe seulement dans IMC_GameMenu)

#### Dettes restantes
- Volume : pas de mix audio dans le projet, option non faite ; deite du jour : lore a fixer ; nom d'arme affiche = nom de ligne (Sword_01), pas de nom d'affichage
- Pages Armes / Magie / Objets vides -> SYS-WeaponXP / SYS-TalentTree / SYS-Items + UI-Inventory ; page Stats = doublon de l'accueil (a detailler)
- Habillage (texture de parchemin, onglets plus grands, separateur) ; focus manette (stick + A) et retour de camera dans un couloir etroit non testes

#### Etat final
Menu de jeu a pages fonctionnel et valide en jeu par Nico ; les pages se remplissent avec les systemes (objets, armes, magie) qui arrivent.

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
