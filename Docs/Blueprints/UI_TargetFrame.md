# UI_TargetFrame -- Snapshot

**Path UE5 :** `/Game/UI/Widgets/Target/UI_TargetFrame`
**Parent :** UserWidget
**Role :** cadre en haut au centre du HUD : nom, niveau et barre de PV de la cible verrouillee

## Arbre

- SizeBox_Root (largeur 460, HitTestInvisible)
  - VB_Target [var] (Collapsed par defaut)
    - Text_TargetName [var] (18, centre, ombre)
    - SizeBox (hauteur 14, padding haut 4) > ProgressBar_TargetHP [var] (remplissage rouge)

## Logique

- Tick : LockOn du pawn (GetComponentByClass) -> si lock actif et cible valide et pas morte : BPI_Lockable.GetTargetInfo -> "Nom   Nv X" + SetPercent ; sinon VB_Target Collapsed

## Gotchas

- Masquer VB_Target, jamais le widget lui-meme : un widget masque ne Tick plus
- Aucun cast vers un type d'ennemi : tout passe par BPI_Lockable

## Dependances

**Lit :** BP_CombatLockOnComponent (bIsLockOnActive, GetCurrentLockOnTarget), BPI_Lockable (IsDeadOrDestroyed, GetTargetInfo)
**Contenu dans :** UI_HUD_Main (TargetFrame)

*Dernier snapshot : 15/12/2026 -- HUD-LockOnTarget / COMBAT-InputBuffer (cree)*
