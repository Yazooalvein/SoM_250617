# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 20/12/2026 -- ART-Bestiaire (Loup, Taupe, Blob, Chauvesouris, Boss2 + Pretresse : creation, process automatique, rigs v2, clips, import UE, mini-map) -- IMPORTE, a valider en jeu (PIE)

#### Creation et process -- IMPORTE UE
- Nuit (Nico absent) : 5 creatures de bout en bout ; 4 rates (loup a 5 pattes, blob laid, taupe obese, Boss2 sans rapport avec la reference) -> **boucle automatique** `Art/Pipeline/auto/` : concept Qwen-Image-Edit PARTANT de la capture de Nico, juge VLM local Ollama `qwen2.5vl:7b` par questions oui/non (les notes 0-10 etaient trop genereuses), TRELLIS.2, controle de maillage Blender, juge sur 4 rendus, retries. Loup, Blob, Taupe, Boss2 regeneres ; Chauvesouris regeneree avec la boucle complete (juge par paires + vues LoRA Qwen Multiple Angles, Apache-2.0).
- Rigs v2 (skin auto Blender `ARMATURE_AUTO`) : cou/machoire/queue 3 segments/pattes 2 segments (Loup), crete + bras 2 segments (Taupe), face + 6 pattes 2 segments + faux 3 segments (Boss2), ailes 2 segments + membrane (Chauvesouris). Blob inchange (valide par Nico).
- Fiches d'animation `Docs/Architecture/Bestiaire_Fiches_Anim.md` (ecrites par Claude, a corriger par Nico) ; clips reecrits (anticipation, tenues, ressorts) dont des morts propres a chaque creature. 37 clips au total.
- Mini-map `/Game/Maps/Test/L_Test_Bestiaire` : 5 zones, un acteur par clip, sol solide, lecture en boucle reglee sur le composant, chauves-souris a 70 cm. Generee par `Art/Pipeline/auto/ue/mk_level.py`.
- Pretresse (humanoide, sans animation) dans /Game/Art/Characters/Pretresse/ ; baton non fait. UniRig etudie et ecarte (WSL2 absent, noeud ComfyUI experimental, noms d'os incompatibles avec les clips).

#### Garde-fous -- VALIDE (automatique)
- `anim_qa.py` (Blender, branche dans rest.sh) : etirement d'arete, clip fige, penetration du sol. A trouve le bras-ruban de la taupe et la mort du Boss2 sous le sol (corriges). `ue/qa_level.py` : 37 acteurs OK (mesh, materiau, animation en boucle, pose qui change).
- Bugs resolus : lumiere noire dans la map = `unreal.Rotator(roll, pitch, yaw)` (ordre des arguments) ; pas de sol = plans sans collision, ajout d'un cube `Sol_Collision` ; "aucune animation" au PIE = `set_animation/play` non persistes, il faut `SingleAnimationPlayData` sur le composant ; un seul clip importe = FBX sans `bake_anim_use_all_actions=True`.

#### Dettes restantes
- Pas de BP d'ennemi ni d'ABP pour ces mobs ; AnimNotify a poser (cle `evenements` des JSON) -> ENEMY-Mountain / ENEMY-Boss2
- Mort de la Chauvesouris : l'acteur doit tomber (gravite) via BP_FlyingComponent ; mort de la Taupe : passe sous z = 0 volontairement (dissolution) -> ENEMY-Mountain
- Kid Goblin, baton et animations de la Pretresse, validation visuelle de Nico (fiches d'animation, echelles, poids des faux) -> prochaine session art

#### Etat final
Bestiaire importe dans UE et teste automatiquement ; seul le jugement en PIE de Nico manque.
