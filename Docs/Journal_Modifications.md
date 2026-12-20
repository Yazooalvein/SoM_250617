# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 20/12/2026 -- SYS-Shortcuts (raccourcis de niveau : porte a barre v1) -- PIE AUTO OK, VALIDE EN JEU (Nico, 20/12/2026)

#### Etat du monde
- BP_WorldStateComponent : OpenedShortcutIDs (Array Name) ; MarkShortcutOpened (seul point d'ecriture) / IsShortcutOpened / GetOpenedShortcuts ; SaveData / LoadData branches sur BP_SaveGame_SoM.OpenedShortcuts (champ cree). Compile OK.

#### Acteurs
- /Game/Systems/World/BP_Shortcut_Base (BPI_Interactable ; InteractRange + DoorMesh ; ShortcutID, bOpenFromFront, OpenedHeight, OpenDuration, LockedMessage, bOpened, LastLockedMsgTime) et BP_Shortcut_Door (enfant, v1 identique). Fiche : Docs/Blueprints/BP_Shortcut.md.
- Cote d'ouverture par produit scalaire (heros - acteur) . forward ; mauvais cote -> UI_TutorialMessage « Cette porte est verrouillee de ce cote. » (1 fois / 2 s).

#### Tests PIE auto (niveau /Game/Maps/Test/L_ShortcutTest, cree ; GameMode BP_SoM_GameMode)
- Porte A (cote avant) : E ouvre, ID dans WorldState, mesh monte (Z 150 -> 470), collision coupee. Porte B (cote arriere) : reste fermee, message affiche.
- Nouvelle porte au meme ID -> naissance ouverte ; ID inconnu -> fermee (RefreshFromWorldState).
- Bug trouve et corrige : IA_Interact est Triggered a chaque tick -> le message s'empilait (21 widgets) ; garde de 2 s (LastLockedMsgTime).
- NON teste : cycle complet SaveData -> disque -> LoadGame (evite d'ecraser la save de Nico) ; la lecture BP est calquee sur les fontaines.

#### Dettes / suite
- Valide en jeu par Nico (20/12/2026) : ressenti, cote avant/arriere, message. Niveau de test eclaire (soleil + skylight + atmosphere Movable, ajoutes apres coup : le niveau neuf etait vide).
- Echelle et ascenseur : enfants de BP_Shortcut_Base (surcharge de PlayOpen) au greybox MAP-VillageExit ; art de la grille a remplacer (cube greybox).
- Reste a verifier a l'usage : cycle complet Continue (save disque) sur une vraie zone.

### 20/12/2026 -- MUS-Eval (ACE-Step 1.5 : evaluation basique de la generation musicale) -- OUTIL ADOPTE POUR MAQUETTES

#### ACE-Step 1.5 turbo via ComfyUI -- TESTE (ecoute par Nico)
- Checkpoint `ace_step_1.5_turbo_aio.safetensors` (9,34 Gio) dans `C:\AI\ComfyUI\ComfyUI\models\checkpoints\` ; script `Art/Pipeline/ComfyUI/ace_step_gen.py` (API ComfyUI, sans UI, arguments tags / seed / BPM / tonalite / duree / temperature).
- Perf RTX 3080 Ti 12 Go : 60 s d'audio en 6 a 15 s, sans depassement de VRAM (modele de texte ~4,7 Go puis modele audio ~4,6 Go). UE5.9 ferme pendant les tests.
- Pistes generees (hors repo, `C:\AI\ComfyUI\ComfyUI\output\audio\`) : theme de plaine C2a clair (Re majeur) puis 3 variantes sombres « monde ravage par la catastrophe de mana » (Re mineur, 96 BPM, toutes retenues pour des moments differents), theme de menu sombre original (La mineur, 76 BPM ; la graine 41 preferee).
- Verdict : style et melodie bons ; **mixage irregulier** (basses tantot au premier plan tantot inaudibles, trous, notes parfois inadaptees) -> maquettes / pistes de travail, pas de master final.
- Decision : themes originaux uniquement (le derive d'une melodie existante a ete refuse, meme hors produit final).
- Reglage utile : temperature 0,7 au lieu de 0,85 pour un arrangement moins chaotique ; percussions a demander explicitement dans le prompt (sinon trop discretes).

#### Dettes restantes
- Leitmotif sombre -> « paix retrouvee » : tester le template `audio_ace_step_1_m2m_editing` (melodie de reference) sinon ecrire le motif a la main (MIDI) -> jalon MUS-
- Mixage / boucles : montage et normalisation a la main ou outil externe avant integration ; formats et boucles UE (Sound Wave, MetaSounds) -> AUDIO-

#### Etat final
Chaine de generation musicale locale operationnelle (maquettes) ; pas d'integration UE ni de jalon MUS- ouvert.

### 20/12/2026 -- SYS-StatusEffects (Poison, Brulure, Hate ; composant branche heros + ennemis) + Kid Goblin -- COMPILE, PIE auto OK, a valider en jeu

#### SYS-StatusEffects -- VALIDE (test PIE automatique)
- Nouveaux assets `Content/Systems/StatusEffects/` : `FSoM_StatusEffect`, `DT_StatusEffect` (Poison / Burn / Haste, valeurs provisoires), `BP_StatusEffectComponent`, `BP_Test_StatusEffect` (banc d'essai isole).
- `ApplyEffect(EffectID, Power)` = point d'entree unique : duree = BaseDuration x (1 - tenacite), +1 stack (plafond MaxStacks), relance la duree, garde la plus forte Power (niveau du sort / de l'ennemi, decision Nico). Drain = TickDamage x stacks x Power x pas. `ClearEffects`, `HasAnyEffect`, dispatchers OnEffectApplied / OnEffectEnded.
- `DrainOwnerHealth` : ecriture directe des PV a chaque tick (pas de flash ni d'annulation d'action) ; tick mortel -> BPI_TakeDamage.ReceiveDamage pour declencher la mort normalement.
- Branchements : composant `StatusEffects` ajoute a BP_SoM_HeroCharacter (+ tag Unblockable) et a BP_Enemy_Base ; BP_SporeCloud.ApplyToTarget pose le Poison une fois par nuage (Power = 1 + 0,1 x (niveau du lanceur - 1), provisoire) ; BP_QuickUseComponent : Herbe (PurgeStatus) = ClearEffects, refusee sans effet actif ; GameMode.ApplyFountainEffects (repos / voyage) et ApplyLoadedSave (mort / chargement) purgent les effets.
- Tenacite ennemie normalisee en pourcentage (0-100) dans DT_Prog_* : 0,25 -> 25, 0,2 -> 20, boss 0,9 -> 90.
- Tests PIE : banc d'essai 12 ticks de 3,0 PV (puissance 1) puis 6,0 PV (puissance 2) ; heros : 100 -> 91 PV en 3 s, purge = drain arrete.
- Bugs resolus : parentheses non equilibrees du DSL (verifier le compte avant envoi) ; Map_Find retourne (valeur, bool) ; ReceiveTick sans DeltaSeconds (utiliser GetWorldDeltaSeconds).

#### Indices visuels des etats -- VALIDE (test PIE automatique)
- Teinte verte emissive (poison) via `M_Master_PBR` (StatusTint / StatusColor), icones d'etat dans le HUD (`T_StatusIcon_Poison/Burn/Haste`, `SetStatusIcons`), pastille "POISON" sous le nom de l'ennemi (`SetStatusPip`). Bug resolu : GetComponentByClass renvoyait le mesh vide des ennemis (CharacterMesh0) -> boucle sur tous les meshes.
- Pas encore : particules (NS_Status_Poison), pulsation de la teinte, icone des ennemis autres que le poison.

#### Kid Goblin -- IMPORTE UE (a juger par Nico)
- Boucle auto (concept 20/20, TRELLIS, mesh OK), rig 17 os, 8 clips (Idle, Walk, Run, Attack_Stab, Attack_Sweep, Taunt, Hit, Death), QA anim OK ; assets dans `Content/Art/Mobs/KidGoblin/`, zone 6 de `L_Test_Bestiaire` (45 acteurs, QA OK).
- Design : `Architecture/Design_Auto_20261220.md` (StatusEffects, WeaponXP, ANIM-Pass1-Tech, Shortcuts, FountainTravel), `Architecture/Zones_C2a_Plans.md` (boucles zones 1-3).

#### Dettes restantes
- Valeurs de degats / duree du Poison a calibrer (defense, niveau, magie) ; cast `BPI_StatusEffectable` a la place des casts du composant ; effets Burn / Haste non branches (pas de source) ; FX / icone HUD des etats
- Kid Goblin : pas de BP / ABP ennemi, mesh decentre (pivot), lance sans os, material a assigner a la main apres import_mob.py

#### Etat final
SYS-StatusEffects fonctionne de bout en bout (poison de spores, purge Herbe / repos / mort) ; reste la validation en jeu par Nico.
