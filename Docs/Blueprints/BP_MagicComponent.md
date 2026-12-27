# BP_MagicComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Magic/Core/BP_MagicComponent`
**Parent :** ActorComponent
**Noeuds totaux :** 187
**Dernier snapshot :** 05/06/2026 -- Audit global

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| bIsCasting | bool | |
| QuickslotSlots | TArray<FName> | Sorts assignes slots rapides |
| UnlockedSpells | TMap<FName,FSoM_DeitySpells> | Sorts accessibles |
| LockedDeities | TArray<FName> | Deites verrouillees -- sauvegarde (delta) |
| SpellCooldowns | TMap<FName,double> | |
| SpellUsageCounts | TMap<FName,int32> | |
| SpellLevels | TMap<FName,int32> | |
| TalentPoints | int32 | |
| OnSpellCast | Dispatcher | |
| CategoryThresholdsConfig | BP_SpellCategoryThresholds_C* | |

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| CastSpell | SpellID:FName | -- | Point d'entree unique lancement sort |
| CanCast | SpellID:FName | bool | |
| ConsumeMana | Amount:double | -- | Via GetStatValue + SetStatValue |
| IsDeityAccessible | DeityID:FName | bool | Contains(UnlockedSpells) AND NOT Contains(LockedDeities) |
| IsSpellUnlocked | SpellID:FName | bool | |
| UnlockDeity | DeityName:FName | -- | "Set Members in FSoM_DeitySpells" -- PAS Make |
| LockDeity | DeityID:FName | -- | |
| IncrementSpellUsage | SpellID:FName | -- | |
| LevelUpSpell | SpellID:FName | -- | |
| AddTalentPoint | -- | -- | |

## Dependances

**Appelle :** BP_AttributeSet_Base (ConsumeMana via GetStatValue/SetStatValue), DT_Deities, DT_Spells, BP_Spell_Base sous-classes
**Appele par :** BP_SoM_PlayerController (CastSpell quickslot), UI_Radial_Main (ValidateRadial)
**BPI_Saveable :** oui -- LockedDeities sauvegarde, UnlockedSpells reconstruit depuis DT_Deities au load

## Notes techniques

- UnlockDeity : "Set Members in FSoM_DeitySpells" NON "Make FSoM_DeitySpells" -- Make a bDefaultValueIsIgnored=True
- UnlockDeity Map_Contains : TRUE = deja present -> return (guard)
- IsDeityAccessible = Contains(UnlockedSpells) AND NOT Contains(LockedDeities)
- DT_Deities BaseSpells : [0=Attack, 1=Heal, 2=Buff, 3=Debuff]
- Deite C1 : Lumina uniquement
- Sauvegarde : LockedDeities (delta) -- UnlockedSpells reconstruit depuis DT_Deities au load

## Mise a jour 16/12/2026 -- UI-RadialRefacto
- Quickslots (Map Name -> Name, defaut Up=Lumina_Heal, Left=Lumina_Attack, Right=Lumina_Buff) = SOURCE UNIQUE des raccourcis ; GetQuickslotSpell(SlotKey) (pure) / SetQuickslotSpell(SlotKey, SpellID) (seul point d'ecriture, assignation depuis le radial en C2)
- QuickslotSlots (vide, inutilise) supprime

## Mise a jour 16/12/2026 -- SYS-FixSaveMagie
- Bug corrige : SaveData et LoadData etaient inverses (LoadData ecrivait le composant dans la save, SaveData relisait la save) ; en plus LoadData debloquait TOUTES les deites de DT_Deities non verrouillees
- SaveData : LockedDeities, SpellUsageCounts (-> SpellUsageCounters), cles de UnlockedSpells (-> UnlockedDeities), SpellLevels, TalentPoints, Quickslots
- LoadData : relit les memes champs ; Quickslots seulement si la save en contient (anciennes saves -> defauts gardes) ; UnlockDeity pour chaque deite de UnlockedDeities uniquement
- PIE : aller-retour save -> composant vierge -> load OK (Lumina + ses 4 sorts, 3 points de talent, raccourci Up modifie)

## Mise a jour 16/12/2026 -- SYS-LoadGame
- LoadData remplace l'etat : Map_Clear(UnlockedSpells) avant UnlockDeity pour chaque deite de la save (rechargement apres mort = etat sauve)
- Une save anterieure au 16/12 (sans UnlockedDeities) rend un heros sans deite : effacer la save

## Mise a jour 19/12/2026 -- UI-RadialRefacto2
- Quickslots (variable), GetQuickslotSpell et SetQuickslotSpell SUPPRIMES : les raccourcis vivent dans BP_QuickUseComponent (source unique)
- SaveData / LoadData n'ecrivent / ne lisent plus SaveGame.Quickslots (champ garde en lecture seule par QuickUseComponent.LoadData pour convertir les anciennes saves)
- Reste : CastSpell(SpellID) = point d'entree unique des sorts, appele par QuickUseComponent.UseSlot

## 27/12/2026 -- COMBAT-HitFeel 1c
- Variable PendingSpellID ; bIsCasting desormais utilisee
- CastSpell : refus si roulade / dash / sonne / objet en cours / mort / en l'air ; puis CanCast, PlayCastFx, timers ReleaseSpell (0.5) et EndCast (1.0)
- ReleaseSpell : ancien corps de CastSpell (mana et cooldown a ce moment) ; CancelCast : timers, montage, rien de consomme
- CancelCast appele par le heros : esquive, attaques, garde, coup fort (bInterrupt)
