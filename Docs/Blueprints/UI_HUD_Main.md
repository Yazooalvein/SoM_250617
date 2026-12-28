# UI_HUD_Main -- Snapshot

**Path UE5 :** `/Game/UI/Widgets/Main/UI_HUD_Main`
**Parent :** UserWidget
**Noeuds totaux :** 88
**Dernier snapshot :** 05/06/2026 -- Audit global (+15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer partiel)

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| AttributeSetRef | BP_AttributeSet_Base_C* | SET par InitHUD avant RefreshAllStats |
| PlayerCharacterRef | (type vide) | ⚠️ vestige debug -- a supprimer UI-HUDPolish C4 |
| HealthPercent | double | Calcule par RefreshAllStats |
| StaminaPercent | double | |
| ManaPercent | double | |
| EssenceValue | double | Conv_DoubleToString pour affichage |
| CorruptionPercent | double | GetStatValue("Corruption") / 100 |

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| InitHUD | AttributeSetRef:BP_AttributeSet_Base_C* | -- | SET ref -> RefreshAllStats -> UpdateStatText |
| RefreshAllStats | -- | -- | Recalcule tous % via GetStatValue |
| UpdateStatText | -- | -- | Textes Current/Max x3 + EssenceValue |
| UpdateEssenceText | -- | -- | |
| Get_HealthBar_Percent | -- | float | Binding ProgressBar |
| Get_StaminaBar_Percent | -- | float | |
| Get_ManaBar_Percent | -- | float | |
| Get_CorruptionBar_Percent | -- | double | |

**EventGraph :** 4 events dont HUD_OnStatChanged -> RefreshAllStats (switch supprime)

## Dependances

**Appelle :** BP_AttributeSet_Base.GetStatValue
**Cree par :** BP_SoM_HeroCharacter.Add_Main_HUD

## Notes techniques

- InitHUD DOIT SET HUD.AttributeSetRef AVANT RefreshAllStats -- sinon AttributeSetRef null
- EssenceValue : Conv_DoubleToString (pas Conv_Int64ToString)
- CorruptionPercent = GetStatValue("Corruption") / 100 (ProgressBar attend 0..1)
- HUD_OnStatChanged -> appel direct RefreshAllStats (plus de Switch)

## Ajouts 15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer

- `TargetFrame` (UI_TargetFrame) dans CanvasPanel_0 : ancre (0.5, 0), alignement (0.5, 0), position (0, 30), autosize
- `Quickslot_Up / Left / Right` (UI_QuickslotIcon, SlotKey regle) : ancre (1, 1), positions (-110,-180) / (-180,-110) / (-40,-110), autosize
- `PerfectHitCue` (UI_PerfectHitCue) : ancre (0.5, 0.5), alignement (0.5, 0.5), position (0, -120), autosize -- 15/12/2026 -- COMBAT-PerfectHit

## Ajouts 20/12/2026 -- SYS-StatusEffects
- HorizontalBox `StatusIcons` en bas de HUD_Main_VertBox : Images `Icon_Poison` / `Icon_Burn` / `Icon_Haste` (32 px, Collapsed par defaut) ; fonction `SetStatusIcons(bPoison, bBurn, bHaste)` appelee par BP_StatusEffectComponent.PushStatusUI.

## Ajouts 22/12/2026 -- SYS-WeaponXP (HUD)
- Row_Essence (Img_EssenceDot + TextBlock_Essence) sous StatusIcons ; SizeBox_Weapon (ex SizeBox_Essence) > Overlay_Weapon > Image_XPRing (M_UI_XPRing10) + Image_WeaponIcon (M_UI_RoundIcon), les deux en variables
- RefreshWeaponWidget : MID dynamiques (Progress, Icon) ; bind dans Construct sur WeaponProgressComponent.OnWeaponXPChanged et ComboManager.OnWeaponChanged (handlers HUD_OnWeaponXP / HUD_OnWeaponChanged)

## 28/12/2026 -- remanence d'endurance
- ProgressBar StaminaGhost derriere StaminaBar (fond de StaminaBar rendu transparent)
- Tick : part recuperable, clignotement jaune / blanc pendant la fenetre, flash de StaminaBar au gain (LastRecoverTime)
