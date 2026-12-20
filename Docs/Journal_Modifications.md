# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 20/12/2026 -- SYS-Consumables (usage des objets : soin / mana, annulation, icones HUD) -- COMPILE, a valider PIE

#### BP_QuickUseComponent -- usage d'un objet (valide en jeu par Nico pour le coeur)
- UseItem (etait un stub) : refuse si bUsingItem, cooldown (ItemCooldownEnd, temps reel 1 s) ou quantite 0 ; lit DT_Item (FSoM_Item) ; refuse HealHP si PV pleins et RestoreMana si mana plein (objet non consomme) ; PurgeStatus refuse + log (pas de StatusEffects, objet conserve) ; sinon bUsingItem = true, PendingItemID, timer K2_SetTimer "FinishItemUse" (ItemUseDuration 0.6 s)
- FinishItemUse : RemoveItem(ID, 1) puis ApplyItemEffect(Effect, Value), cooldown, bUsingItem = false
- ApplyItemEffect(Effect, Value) : HealHP / RestoreMana -> SetStatValue(HealthCurrent / ManaCurrent, min(cur + Value, max)) + NS_Heal_Halo sur le heros (meme FX que la Pretresse) ; autre -> PrintString
- CancelItemUse : K2_ClearTimer "FinishItemUse", bUsingItem = false (rien consomme, pas de cooldown)
- IsBusy (pure) : renvoie bUsingItem (le blocage du lancer de sort viendra avec le refactor magie)
- Variables ajoutees : bUsingItem, PendingItemID, ItemUseDuration

#### BP_SoM_HeroCharacter
- Move : sort sans rien faire si QuickUseComponent.IsBusy() (pas de deplacement pendant l'usage)
- CancelItemUse appele dans ReceiveDamage (avant ResolveBlock : coup subi, pare ou non), IA_Dodge (apres l'acceptation, avec StopSprint / CancelCombo), IA_Attack_Light et IA_Attack_Heavy (attaque acceptee)

#### UI_QuickslotIcon -- icones d'objets
- Tick : si le slot est de type Item, icone depuis DT_Item (FSoM_Item.Icon) et voile vide ; sinon comportement des sorts inchange

#### Decisions de design (Nico)
- Un objet n'est jamais consomme s'il ne sert a rien (PV / mana pleins) ; la magie, elle, est consommee meme a PV pleins
- Coup subi, esquive et attaque annulent l'usage ; pas de deplacement pendant l'usage ; pas d'animation heros -> FX visuel seul
- Blocage du deplacement pendant un sort : reporte au refactor magie (CastSpell ne tient jamais bIsCasting, instantane, CastTime inutilise)

#### Pieges
- DSL : les noms de liaison (bind) sont uniques dans tout l'evenement, y compris entre branches (_category deja pris) -> prefixer (_i_)
- DSL : dans un composant, Actor.K2_GetActorLocation avec la cible (self.K2_GetActorLocation n'existe pas)
- DSL : une entree de graphe qui partage des noeuds avec d'autres (IA_Dodge) ne se lit que par EventGraph entier ; segment avec "/" entre accents graves ; l'ordre des champs du break de FSoM_Item = displayname, effect, stacksize, description, questid, category, value, pricepo, droppable, icon
- MCP : les modifications BP ne sont ecrites sur disque qu'apres save_asset (git status reste propre sinon)

#### Dettes restantes
- Bouton Utiliser (UI_ItemRow / page Objets) : non fait, decision Nico (plus tard)
- Quantite dans le HUD des quickslots ; FX des le debut de l'usage (le halo n'apparait qu'a la fin des 0.6 s) ; 2e page de raccourcis (Fl. Bas) ; Miel / Plante (lignes DT_Item) ; purge de l'Herbe -> SYS-StatusEffects ; blocage du deplacement en magie -> refactor magie ; animation d'usage -> ANIM-Pass1-Hero
- Edition de l'EventGraph du heros : le serveur a reconstruit les evenements Started (compile OK) ; surveiller roulade / dash / attaques

#### Etat final
Les consommables (Bonbon, Noix : soin ; Plante : mana a venir) s'utilisent via le radial et les raccourcis : 0.6 s, annulable par coup / esquive / attaque, objet consomme a la fin ; icones d'objets dans le HUD.
