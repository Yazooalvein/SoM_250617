# UI_PerfectHitCue -- Snapshot

**Path UE5 :** `/Game/UI/Widgets/PerfectHit/UI_PerfectHitCue`
**Parent :** UserWidget
**Role :** cible du coup parfait : un cercle blanc se retrecit sur un cercle dore pendant la fenetre, puis "Parfait !"

## Arbre

- SizeBox_Root (96x96, HitTestInvisible) > Overlay_Cue
  - Overlay_Rings [var] (Collapsed par defaut)
    - Image_RingFixed (T_UI_Ring, dore)
    - Image_RingShrink [var] (T_UI_Ring, blanc alpha 0.85)
  - Text_Perfect [var] ("Parfait !", 20, dore, Collapsed par defaut)

## Logique

- Tick : ComboManager du pawn (GetComponentByClass)
  - bInPerfectWindow -> RenderScale de Image_RingShrink = Lerp(2.5, 1, progression) ; Overlay_Rings visible ; sinon Collapsed
  - Temps - LastPerfectHitTime < 0.5 s -> Text_Perfect visible

## Gotchas

- Masquer les conteneurs internes, jamais le widget (un widget masque ne Tick plus)
- Aide visuelle peut-etre retiree ou mise en option plus tard (decision Nico a prendre)

## Dependances

**Lit :** BP_ComboManagerComponent (bInPerfectWindow, PerfectWindowStart, PerfectWindowDuration, LastPerfectHitTime)
**Contenu dans :** UI_HUD_Main (PerfectHitCue)

*Dernier snapshot : 15/12/2026 -- COMBAT-PerfectHit (cree)*

## Ajouts 15/12/2026 -- COMBAT-DegatsCritique + QA-NettoyagePreBoss1

- Text_Crit [var] ("Critique !", 18, orange, bas de l'overlay) : visible 0.5 s apres ComboManager.LastCritHitTime
