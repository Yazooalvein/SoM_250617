# BP_BossArenaTrigger + UI_BossBar -- Snapshot

**Jalon** : ENEMY-Boss1 (16/12/2026, crees)

## BP_BossArenaTrigger

**Path UE5** : /Game/Characters/Enemies/Boss/BP_BossArenaTrigger (Actor)
- ArenaBox : BoxComponent 600 x 600 x 300, profil Trigger
- Boss : BP_Enemy_Boss_Base, Instance Editable
- ArenaBox.OnComponentBeginOverlap : si OtherActor = heros -> Boss.StartEncounter(heros) (les appels en double sont ignores par la garde de StartEncounter)

## UI_BossBar

**Path UE5** : /Game/UI/Widgets/Boss/UI_BossBar
- CanvasPanel -> VerticalBox bas-centre (900 x 60, -60) -> TextBlock BossName + ProgressBar HealthBar (rouge)
- BossActor (variable) ; Tick : BPI_Lockable.GetTargetInfo(BossActor) -> nom + pourcentage (aucun cast)
- Cree et retire par BP_Enemy_Boss_Base (StartEncounter / EndEncounter)
