# BP_HitFeedbackComponent

Path : /Game/Systems/Combat/BP_HitFeedbackComponent (ActorComponent)
Role : ressenti d'un coup (a-coup, vibration, recul et reactions du heros). Porte par BP_SoM_HeroCharacter et BP_Enemy_Base sous le nom HitFeedback.

## Variables (categorie Tuning)
HeavyRatio 0.2, HitStopLight 0.06, HitStopHeavy 0.1, HitStopDilation 0.05, StaggerDuration 0.7, ImmunityDuration 1.0, KnockbackLight 300, KnockbackHeavy 700, KnockbackBlock 400, LightMontage / HeavyMontage / BlockMontage (AM_Hit_*)
Etat : bStaggered, ImmuneUntil (temps de jeu)
FX (categorie FX) : FX_Flesh, FX_Carapace, FX_Stone, FX_Hero, FX_Block (NiagaraSystem, regles sur le CDO), Surface (name : Flesh / Carapace / Stone)

## Fonctions / events
- PlayHit(Attacker, Damage, MaxHealth, bBlocked) -> bInterrupt : point d'entree unique ; Attacker peut etre un Controller (converti en Pawn) ou null
- PlayFX(Source, bBlocked, bStrong) : effet sur la cible, cote attaquant ; heros = FX_Hero ou FX_Block, sinon selon Surface ; User.HitScale x1.7 si fort, x l'echelle de l'acteur (1 a 2)
- Freeze(Duration) / EndHitStop : CustomTimeDilation de SON porteur seulement (timer monde)
- EndStagger ; Rumble(Intensity, Duration) (event : noeud latent)

## Intentions et gotchas
- Chaque acteur se degele lui-meme : un ennemi detruit ne laisse pas le heros fige
- Le composant reste neutre : l'interruption (garde, combo, collision d'arme) est faite par BP_SoM_HeroCharacter quand bInterrupt
- Les reactions ne concernent que le joueur ; les ennemis gardent HitMontage + KnockbackStrength
- Surface par ennemi : Stone = Gardien, Fauve (boss et mob), Calebrasille ; Carapace = Mante, Cuirasablon, Dardelle, Dardecendre, Faucharde, DroneBraise, Knight ; les autres = Flesh

## Dependances
Appele par : BP_SoM_HeroCharacter.ReceiveDamage, BP_Enemy_Base.ReceiveDamage. Lu par : BP_QuickUseComponent.UseSlot (bStaggered)

*Dernier snapshot : 27/12/2026 -- COMBAT-HitFeel*
