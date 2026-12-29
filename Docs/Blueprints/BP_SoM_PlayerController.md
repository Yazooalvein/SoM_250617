# BP_SoM_PlayerController -- Snapshot

**Role** : Controleur joueur. Gere les inputs, la camera lock-on, les interactions, l'UI et le flux mort/respawn.
**Path UE5** : /Game/Characters/Players/Blueprint/BP_SoM_PlayerController
**Type** : PlayerController Blueprint
**Jalon** : COMBAT-LockOnRefacto (08/06/2026)

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| PlayerCharacterRef | BP_SoM_HeroCharacter ref | Set dans BeginPlay |
| LockOnIndicatorWidgetRef | UI_LockOnIndicator ref | Widget indicateur lock-on |
| LockOnPitchMin / LockOnPitchMax | float | Clamp pitch camera en lock-on |
| LockOnReturnSpeed | float | Vitesse retour camera vers cible |
| LookReturnDelay | float | Delai avant retour auto camera |
| LookIdleTime | float | Temps ecoule sans input camera |
| bPlayerIsLooking | bool | true si le joueur donne un input camera |
| bIsLockOnActive | bool | Miroir local de bisLockOnActive |
| LastFountainTransform | Transform | Position derniere fontaine activee pour respawn |

---

## Fonctions

| Nom | Notes |
|---|---|
| GetBP_CombatLockOnComponent | Accessor vers le composant lock-on sur le Hero |
| UpdateLockOnUIIndicator | GetBP_CombatLockOnComponent -> IsValid(CurrentTarget) puis Message IsDeadOrDestroyed : cible invalide ou morte -> SetVisibility(Hidden) ; sinon Message GetLockSocketName(CurrentTarget) -> GetSocketLocation -> ProjectWorldToScreen -> SetPositionInViewport. Branch(ProjectionOK) -> SetVisibility(Visible) / SetVisibility(Hidden) |
| UpdateLockOnRotation | GetBP_CombatLockOnComponent -> DoesImplementInterface(CurrentTarget, BPI_Lockable) -> True : RInterpTo + SetControlRotation. False : DeactivateLockOn |
| OnInteract | IA_Interact Triggered -> GetOverlappingActors(HC) -> ForEachLoop -> DoesImplementInterface(BPI_Interactable) -> Message Interact(Target=Element, Instigator=Self) |
| OnHeroDied | Flux mort/respawn : WorldState.SetEssenceDrop (Essence, niveau courant, GetEssenceDropSpot + 100 Z) -> Essence 0 -> GameMode.RespawnPendingEssenceDrop -> fondu -> Delay 1.5 -> HP/ST/MP max -> bIsDead false -> GameMode.RespawnAtLastFountain -> fondu retour -> EnableInput (voir Mise a jour 21/12/2026) |
| OnFountainRest (delegation) | Delegation vers GameMode.OnFountainRest |

---

## Inputs bindes

| IA | Evenement | Handler |
|---|---|---|
| IA_LockOn | Triggered | ActivateLockOn / DeactivateLockOn |
| IA_LockOnSwitch | Triggered | SwitchLockOnTarget |
| IA_Look | Triggered | UpdateLockOnRotation (en lock) + camera libre |
| IA_Interact | Triggered | OnInteract |
| IA_Attack | Triggered | ComboManager.HandleAttack |
| IA_Jump / Dodge / Sprint | Triggered | Actions mouvement |

---

## Dependances

- **Utilise** : BP_CombatLockOnComponent (via GetBP_CombatLockOnComponent)
- **Utilise** : BPI_Lockable (DoesImplementInterface + Message GetLockSocketName dans UpdateLockOnUIIndicator)
- **Utilise** : BPI_Interactable (DoesImplementInterface + Message Interact dans OnInteract)
- **Reference** : BP_SoM_HeroCharacter (PlayerCharacterRef)
- **Reference** : BP_SoM_GameMode (via GetGameMode)

---

## Dettes actives

- ~~Cast BP_Enemy_Base dans UpdateLockOnUIIndicator~~ : n'existe plus depuis le 15/12/2026 (GetLockDotLocation)
- Widget du point de lock (UI_LockOnIndicator) masque mais conserve : ReceiveTick (UpdateLockOnRotation) et IA_SwitchTarget testent IsValid(LockOnIndicatorWidgetRef) -> a basculer sur bisLockOnActive avant de supprimer le widget (nettoyage opportuniste)
- DebugPrintVar dans InitializeSystems -> avant MAP-C1Level

---

## Anomalies connues

- InitializeSystems contient DebugPrintVar (anomalie #11 audit 05/06/2026)

---

## Ajouts 15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer

- `UpdateLockOnUIIndicator` : IsValid(cible) -> not IsDeadOrDestroyed -> GetLockDotLocation -> ProjectWorldToScreen -> SetPositionInViewport (-12, -12) ; plus de cast BP_Enemy_Base ni de socket
- `QuickslotUp/Left/Right` lus par UI_QuickslotIcon (defauts Lumina_Heal / Attack / Buff) -- doublon avec MagicComponent.QuickslotSlots (dette C2)

*Dernier snapshot : 08/06/2026 -- COMBAT-LockOnRefacto (+15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer partiel)*

## Mise a jour 16/12/2026 -- UI-RadialRefacto
- OpenRadial : condition WorldState.IsFeatureUnlocked("Radial") ; regle HeroRef + MagicComponentRef du widget avant AddToViewport ; ralenti SetGlobalTimeDilation(RadialTimeDilation = 0.15, variable categorie Radial) ; souris recentree (GetViewportSize / SetMouseLocation)
- IA_Quickslot_Up/Left/Right : CastSpell(MagicComponent.GetQuickslotSpell("Up"/"Left"/"Right")) ; variables QuickslotUp/Left/Right supprimees

## Mise a jour 16/12/2026 -- SYS-LoadGame
- OnHeroDied : apres la restauration HP/ST/MP et bIsDead = false, appelle GameMode.ApplyLoadedSave (meme chemin que Reprendre : remplace l'etat, heros a la fontaine ou au PlayerStart) au lieu de sa propre boucle LoadData
- Boites de commentaire du EventGraph remises apres une ecriture DSL (voir gotcha CLAUDE.md)

## 17/12/2026 -- QA-DettesC1

- ReceiveTick : si lock actif + composant valide + widget valide -> UpdateLockOnUIIndicator a chaque image (roulade et dash compris) ; puis, hors roulade/dash seulement, UpdateLockOnRotation + compteur LookIdleTime. Avant : tout etait saute pendant l'esquive -> point de lock fige a l'ecran puis revenant sur la cible.
- UpdateLockOnUIIndicator (etat reel) : IsValid(cible) -> not IsDeadOrDestroyed -> GetLockDotLocation -> ProjectWorldToScreen -> SetPositionInViewport (-12, -12), Visible / Hidden. Point 24 px quasi invisible sur le Boss1 -> HUD-LockOutline.

## 17/12/2026 -- HUD-LockOutline (VALIDE PIE)
- Variables (cat. LockOn) : `HighlightedTarget` (Actor, cible dont le halo est allume -- etat visuel, la cible reste dans BP_CombatLockOnComponent) ; `bShowLockDot` (bool, false -- reaffiche l'ancien point)
- `SetLockHighlight(Target, bEnable)` : si IsValid + DoesImplementInterface(BPI_Lockable) -> GetLockMeshes -> pour chaque mesh valide SetRenderCustomDepth(bEnable) + SetCustomDepthStencilValue(bEnable ? StencilValue : 0)
- `RefreshLockHighlight` (sur OnLockOnActivated : activation, changement de cible, re-selection apres mort) : eteint HighlightedTarget s'il differe de CurrentTarget, allume CurrentTarget, HighlightedTarget = CurrentTarget
- `ClearLockHighlight` (sur OnLockOnDeactivated) : eteint HighlightedTarget, le remet a null
- `InitializeSystems` : 2 bindings de plus (OnLockOnActivated -> RefreshLockHighlight, OnLockOnDeactivated -> ClearLockHighlight), a cote de Show/HideLockOnIndicator
- `UpdateLockOnUIIndicator` : point Visible seulement si projection OK **et** bShowLockDot
- Gotcha : HandleTargetDeath envoie OnLockOnActivated sans Deactivated -> c'est HighlightedTarget qui permet d'eteindre la cible mourante (pas OnSelfUnlocked cote ennemi)

*Dernier snapshot : 17/12/2026 -- HUD-LockOutline*

## 19/12/2026 -- UI-GameMenu (VALIDE PIE)
- Variables : GameMenuRef (UI_GameMenu), CamBaseY (float), bCamBaseSet (bool) -- categorie GameMenu
- Fonctions : OpenGameMenu (gardes : menu / radial deja ouvert, heros mort ; CreateWidget UI_GameMenu z 90 ; SetInputMode_GameAndUIEx ; curseur ; retire IMC_Gameplay, ajoute IMC_GameMenu priorite 1), CloseGameMenu (inverse ; appelle UI_GameMenu.BeginClose qui ramene la camera puis se retire), ToggleGameMenu
- Evenements EnhancedInput : IA_GameMenu (Started -> Toggle), IA_UI_Back (-> UI_GameMenu.HandleBack), IA_UI_TabPrev / IA_UI_TabNext (-> SwitchTab -1 / +1), tous gardes par IsValid(GameMenuRef)
- Dependances : UI_GameMenu, IMC_GameMenu, IMC_Gameplay (IA_GameMenu : Gamepad_Special_Right + T)

## Mise a jour 19/12/2026 -- UI-RadialRefacto2
- **ValidateRadial** reecrite : garde (liste non vide) ; onglet 2 -> QuickUseComponent.UseSlot("Item") puis CloseRadial si Success ; onglet 1 -> Ecoles : descend vers PopulateMagicSpells / Sorts : UseSlot("Spell") + CloseRadial ; sinon UseSlot("Weapon") + CloseRadial ; local TempSchoolID (TempSpellID n'est plus utilise)
- **IA_UI_Radial_Cancel** : condition = CurrentCategory == Sorts (NewEnumerator2) -> CurrentCategory = Ecoles + PopulateMagicSchools ; sinon CloseRadial (avant : condition inversee)
- **IA_UI_Radial_ChangeCat** : SwitchCategory(-1) si ActionValue < 0, sinon (+1)
- **IA_Quickslot_Up / Left / Right** : QuickUseComponent.UseQuickslot("Up" / "Left" / "Right") (avant : CastSpell(MagicComponent.GetQuickslotSpell))
- Dependances ajoutees : HC.QuickUseComponent

## Mise a jour 21/12/2026 -- SYS-EssenceDrop
- OnHeroDied : plus de SpawnActorFromClass de BP_EssenceDrop ; l'Essence du heros va dans WorldState.SetEssenceDrop (position = GameMode.GetEssenceDropSpot(position du heros) + 100 en Z, carte = GetCurrentLevelName), puis Essence = 0 et GameMode.RespawnPendingEssenceDrop recree l'acteur ; le chemin de respawn est GameMode.RespawnAtLastFountain (plus ApplyLoadedSave, voir la mise a jour 20/12/2026 de la persistance Dark Souls)
- Edit du graphe : OnHeroDied partage des noeuds avec d'autres evenements -> pas d'ecriture scopee (voir Regles_BP.md)

## MAJ 23/12/2026 (UI-InteractPrompt)
- IA_Interact : Started -> HC.InteractionComponent.TryInteract (remplace OnInteract : Triggered + Interact sur tous les overlaps)

## Mise a jour 23/12/2026 -- ANIM-Pass1-Tech
- OnHeroDied : StopAnimMontage sur le heros juste apres le Delay 1.5 (ecran noir), avant la restauration des stats

## 29/12/2026 -- halo
- Refresh / ClearLockHighlight : AddOrUpdateBlendable(MI_PP_LockHalo, 1 / 0) sur la camera du heros
