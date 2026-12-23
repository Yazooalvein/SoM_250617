# UI_Radial_Main -- Snapshot

**Path UE5 :** `/Game/UI/Widgets/RadialMenu/UI_Radial_Main`
**Role :** Menu radial (anneau facon Secret of Mana) : armes, ecoles de magie, sorts. Ouvert/ferme par BP_SoM_PlayerController.
**Dernier snapshot :** 16/12/2026 -- UI-RadialRefacto (points 1-10)

## Variables cles
| Nom | Type | Notes |
|---|---|---|
| HeroRef | BP_SoM_HeroCharacter | Expose on Spawn ; regle par PC.OpenRadial avant AddToViewport (le widget ne cherche plus le pion lui-meme) |
| MagicComponentRef | BP_MagicComponent | Regle par PC.OpenRadial |
| SlotDataList / SlotWidgets | FSoM_RadialSlotData[] / UI_RadialSlot[] | Donnees et widgets des emplacements |
| SelectedIndex, TargetRotation, CurrentRotation, InterpSpeed, RadialRadius | | Roue : la selection est toujours ramenee en haut |
| CurrentCategory | RadialMode | NewEnumerator0 = Armes, 1 = Ecoles de magie, 2 = Sorts (noms internes figes d'un enum Blueprint ; documente en commentaire dans Construct) |

## Fonctions
| Nom | Notes |
|---|---|
| Construct | PopulateWeaponSlots seulement |
| Tick | Interpole CurrentRotation -> TargetRotation (InDeltaTime UI = temps reel, fluide pendant le ralenti) |
| PopulateWeaponSlots | Inventaire de HeroRef -> slots (SlotID, DisplayName de DT_Weapons ou ID si vide, Description "Puissance xC   Vitesse xV", icone, StatA/B/C = coeff/vitesse/niveau) ; SelectedIndex = arme equipee ; GenerateSlots + SnapToSelected UNE fois |
| PopulateMagicSchools / PopulateMagicSpells | idem pour la magie, selection sur 0 |
| GenerateSlots | Cree les UI_RadialSlot autour du cercle (angle decimal) |
| GetAnglePerSlot (pure) | 360 / nombre de slots (decimal) -- source unique de l'angle |
| SnapToSelected | Rotation immediate sur SelectedIndex + RefreshSelection |
| RefreshSelection | SetSelected sur chaque slot + UpdateCenterInfo |
| UpdateSelection(AxisValue) | +/- 1 cran, rotation animee |
| SwitchCategory | Armes <-> Magie (si au moins une deite) |
| UpdateCenterInfo | Nom, description, categorie en clair (Armes / Magie / Sorts) |
| ValidateSelectedWeapon | HeroRef.EquipWeapon + PC.CloseRadial |

## Intentions et gotchas
- Bug corrige 16/12 : la 1re arme restait en surbrillance (Construct refaisait SetSelected(index == 0)) ; les slots etaient regeneres a chaque arme dans la boucle
- Selection pas a pas (fidele a l'anneau de SoM) : pas de selection par angle de stick (la roue tourne sous le stick) ; IMC_Radial = un cran par appui (InputTriggerPressed) au clavier, stick, croix
- DebugPrintVar n'est plus appelee (fonction conservee)

## Dependances
**Ouvert par :** BP_SoM_PlayerController.OpenRadial (deblocage WorldState.IsFeatureUnlocked("Radial"), ralenti RadialTimeDilation, souris centree)
**Lit :** HeroRef (InventoryComponent, ComboManagerComponent), DT_Weapons (DisplayName, WeaponCoeff, AttackSpeed), MagicComponentRef

## Mise a jour 19/12/2026 -- UI-RadialRefacto2
| Nom | Type | Notes |
|---|---|---|
| CurrentTab | Integer | 0 Armes / 1 Magie (Ecoles / Sorts selon CurrentCategory) / 2 Objets |

- **SwitchCategory(Direction)** reecrit : cycle a 3 onglets (Direction < 0 = arriere, sinon avant), saute l'onglet Magie sans UnlockedSpells ; pose CurrentTab + CurrentCategory puis appelle PopulateWeaponSlots / PopulateMagicSchools / PopulateItemSlots
- **PopulateItemSlots** (nouvelle) : HeroRef.InventoryComponent.GetCarriedItemIDs -> DT_Item (FSoM_Item : DisplayName, Effect, StackSize, Description, QuestId, Category, Value, PricePO, Droppable, Icon) ; seuls les Consumable ; StatA = quantite, StatB = pile max ; slot "Aucun objet" (SlotID None) si vide
- **PopulateMagicSpells** : DT_Spells (nom, "Mana : x   Recharge : y", icone), Category NewEnumerator2 ; SET CurrentMagicSchool = SchoolID (avant "None")
- **UpdateCenterInfo** : Text_Category = Armes / Objets / Magie / "Magie - [CurrentMagicSchool]"
- ValidateSelectedWeapon : plus appelee (UseSlot la remplace), conservee -> dette
- Dependances ajoutees : lit DT_Item, DT_Spells, InventoryComponent ; la validation est dans BP_SoM_PlayerController.ValidateRadial

## Mise a jour 22/12/2026
- UI_RadialSlot : Text_Qty + SetQuantity(Qty), appelee par GenerateSlots sur l'onglet Objets
- Textes centraux : override_default_style (Roboto 20 / 28 / 18, blanc, ombre), centres ; PopulateItemSlots : description sans la quantite
- Gotcha : un override de style RichText sans font_object affiche des carres

## Ajouts 23/12/2026 -- FORGE-Draft

- PopulateWeaponSlots lit GetEffectiveWeaponData
