# Roadmap Gameplay — Shadow of Mana

Document de reference pour la planification complete du projet.
Mis a jour apres chaque session de design ou de developpement.

---

## Vision des Cycles — Milestones jouables

Chaque cycle = un etat du jeu testable de bout en bout.
Les jalons a l'interieur d'un cycle utilisent un prefixe thematique (COMBAT-, SYS-, MAP-, etc.).

```
C1 — Proof of Concept jouable
     Couloir, epee, Lumina, 2-3 mobs, 1 boss, fontaine, save/respawn, corruption/essence draft
     => On peut jouer une session complete meme si tout est placeholder
     => PERIMETRE POC : mecaniques validees, valeurs calibrees en C2, assets placeholder OK

C2 — Premiere zone jouable
     Une zone quasi complete, 2-3 armes, 2-3 deites, ennemis types, forge draft, StatusEffects
     => On peut explorer, mourir, progresser dans une vraie zone

C3 — Contenu narratif draft
     Plusieurs zones, hub, compagnons (a definir en session C3), dialogues/quetes draft
     => On peut suivre un fil narratif de bout en bout meme sommaire

C4 — Alpha Test
     Acte 1 complet, polish suffisant pour faire tester a des externes
     => Premier vrai feedback joueur
```

---

## Modules existants (etat au 09/06/2026)

| Module | Etat | Notes |
|--------|------|-------|
| Stats (SetStatValue / OnStatChanged) | ✅ Stable | Architecture solide, ne bougera pas |
| HUD event-driven | ✅ VALIDE PIE | HP/ST/MP/Corruption/Essence -- HUD-Core complet |
| Iframes dash/roll | ✅ Stable | Via AnimNotify, Dark Souls style |
| Mort du joueur | ✅ Stable | bIsDead + OnPlayerDeath dispatcher |
| Flux mort/respawn | ✅ VALIDE PIE (C1 POC) | Fade + reset stats + TeleportTo PlayerStart -- LastFountainTransform en SYS-SaveGame |
| BP_EssenceDrop | ✅ VALIDE EN JEU (SYS-EssenceDrop, 21/12/2026) | Drop persiste (WorldState + save), remplace a la 2e mort, recree au Continue -- mob porteur C2 |
| BP_EssenceOrb | ✅ VALIDE PIE (C1 POC) | Drop actif mort ennemi, vol automatique vers hero via VInterpTo |
| Lock-On | ✅ VALIDE PIE | COMBAT-LockOnRefacto complet 09/06/2026 |
| Strafe lock-on | ✅ VALIDE PIE | ABP_Manny_Platforming + BS_Unarmed_Strafe (placeholder) |
| Deplacement en lock-on | ✅ VALIDE PIE | Move() via CameraRotation, Rotation Rate -1 |
| Camera | ✅ VALIDE PIE | SpringArm regle, IA_Look dans PC, UpdateLockOnRotation V2 |
| Screen shake | ✅ VALIDE PIE | CS_HitReceived + CS_EnemyDeath |
| Knockback ennemi | ✅ VALIDE PIE | LaunchCharacter 400.0 depuis ReceiveDamage |
| Radial menu armes | ✅ VALIDE PIE | PopulateWeaponSlots depuis InventoryComponent, rotation sur arme equipee |
| Quickslot POC | ✅ POC | 3 slots operationnels |
| Combo system | ✅ VALIDE PIE | TMap + InitComboTree + LevelMin=0, attaque fonctionnelle |
| Sword_01 moveset | ✅ VALIDE PIE | Light x2 + Heavy x1, montages branches, TenaciteEtat dans AttributeSet |
| IA ennemis | ✅ POC | Behavior Tree + PawnSensing |
| Hit Flash joueur | ✅ Stable | M_Hero HitFlashAmount |
| Hit Flash ennemi | ❌ Abandonne | Decision 21/05 : screen shake + anim suffisent |
| Systeme de magie | ✅ VALIDE PIE | BP_MagicComponent + radial 2 niveaux + CastSpell valides PIE |
| Radial menu magie | ✅ VALIDE PIE | COMBAT-RadialMagie complet 25/05/2026 |
| Hero placeholder | ✅ PIE | Mesh Meshy + AccuRIG + retargeting Mannequin |
| TestBed | ✅ VALIDE PIE | Lvl_TestBed, BP_Enemy_TestBed, SFX placeholder |
| Collisions capsule | ✅ VALIDE PIE | CapsuleComponent Pawn = Block |
| IMC dedies (5 contextes) | ✅ VALIDE PIE | COMBAT-InputsUI complet -- swap OpenRadial/CloseRadial |
| Stats & Progression | ✅ DESIGN VALIDE | 7 stats, hybride, Essence+PO, formules, elements -- Stats_Progression.md |
| Effets de statut | ✅ DESIGN VALIDE | 8 effets par deite, interactions -- Combat_StatusEffects.md |
| Corruption Magique | ✅ VALIDE PIE | BP_CorruptionComponent, tracking deites, purge, barre HUD -- 31/05/2026 |
| EssenceMana (EssenceValue) | ✅ VALIDE PIE (C1 POC) | Perte mort + drop + pickup + HUD -- 02/06/2026 |
| Economie & Drops | ✅ DESIGN VALIDE | Double monnaie, Seiken drops, Mana, equipement -- Economy_Drops.md |
| Lore & Cast | ✅ DESIGN VALIDE enrichi | Structure actes, Armes Mana, Hub, Corruption heros -- Lore_ShadowOfMana.md |
| Archi armes/combo/inventaire | ✅ VALIDE PIE | ComboManager source verite, InventoryComponent, EquipWeapon refacto -- 29/05/2026 |
| Save System | ✅ VALIDE PIE | BPI_Saveable, BP_SaveGame_SoM, flux fontaine/respawn -- 03/06/2026 |
| SYS-StatSystem | ✅ VALIDE PIE | TMap stats, Option B GetStatValue -- 04/06/2026 |
| ENEMY-DropSystem | ✅ VALIDE PIE | BP_EssenceOrb vol auto + BP_ItemDrop stub -- 06/06/2026 |
| UI-FountainMenu | ✅ VALIDE PIE | BPI_Interactable, mini-menu fontaine, SetInputModeUIOnly -- 07/06/2026 |
| COMBAT-LockOnRefacto | ✅ VALIDE PIE | BPI_Lockable, refacto complete, HP bars hide/show -- 09/06/2026 |

---

## CYCLE 1 — Proof of Concept jouable

**Objectif :** couloir → 2-3 mobs → fontaine → arene boss. Epee + Lumina. Corruption et Essence en draft. Pas de son ni d'anim avancee. On teste la synergie des mecaniques.

**Philosophie POC C1 :** chaque jalon vise la mecanique validee en PIE, pas le polish. Les valeurs sont placeholder, les assets sont placeholder, les animations sont placeholder. Tout ce qui est marque "POC" sera enrichi en C2.

### Jalons completes C1

| Jalon | Statut | Date | Mode |
|---|---|---|---|
| COMBAT-LockOn | ✅ VALIDE PIE | 15/05/2026 | -- |
| COMBAT-Camera | ✅ VALIDE PIE | 17/05/2026 | -- |
| COMBAT-LockMove | ✅ VALIDE PIE | 18/05/2026 | -- |
| COMBAT-ComboFix | ✅ VALIDE PIE | 18/05/2026 | -- |
| COMBAT-CollisionFix | ✅ VALIDE PIE | 18/05/2026 | -- |
| COMBAT-HitFeel | 🔧 PARTIEL | 18/05/2026 | knockback+shake OK, gamepad+hitstop reportes C2 |
| COMBAT-HitFlashEnemies | ❌ ABANDONNE | 21/05/2026 | -- |
| COMBAT-InputsUI | ✅ VALIDE PIE | 23/05/2026 | -- |
| MAGIC-RadialMagie | ✅ VALIDE PIE | 25/05/2026 | -- |
| MAGIC-ProgressionDesign | ✅ DESIGN VALIDE | 25/05/2026 | -- |
| MAGIC-DataLayer | ✅ VALIDE PIE | 25/05/2026 | -- |
| MAGIC-UnlockSystem | ✅ VALIDE PIE | 27/05/2026 | -- |
| COMBAT-CleanupDettes | ✅ COMPLET | 27/05/2026 | -- |
| DESIGN-StatsProgression | ✅ DESIGN VALIDE | 28/05/2026 | -- |
| DESIGN-StatusEffects | ✅ DESIGN VALIDE | 28/05/2026 | -- |
| DESIGN-Corruption | ✅ DESIGN VALIDE | 28/05/2026 | -- |
| DESIGN-Economy | ✅ DESIGN VALIDE | 28/05/2026 | -- |
| DESIGN-Lore | ✅ DESIGN VALIDE enrichi | 15/12/2026 (revue coherence) | -- |
| COMBAT-WeaponArchitecture | ✅ VALIDE PIE | 29/05/2026 | -- |
| DESIGN-WeaponProgression | ✅ DESIGN VALIDE | 30/05/2026 | -- |
| HUD-Core | ✅ VALIDE PIE | 31/05/2026 | -- |
| DESIGN-SaveDesign | ✅ DESIGN VALIDE | 31/05/2026 | -- |
| COMBAT-SwordMoveset | ✅ VALIDE PIE | 31/05/2026 | -- |
| SYS-CorruptionSystem | ✅ VALIDE PIE | 31/05/2026 | Calibrage +5/sort = POC, affinage SESSION-Economie |
| COMBAT-HitFeel lot 2 (Corruption) | PIE AUTO (28/12/2026), a tester par Nico | Eveil au Gardien + dash d'ombre |
| Recit lot 3 (fee, forgeron) | FAIT (28/12/2026) | Fee, forgeron, cinematiques chute et Mante, endurance, coup parfait ; forge du Garcon Loup reportee (Dettes) |
| SYS-EssenceMana | ✅ VALIDE PIE | 02/06/2026 | POC : drop au sol uniquement, respawn PlayerStart, drop indefini |
| SYS-SaveGame | ✅ VALIDE PIE | 03/06/2026 | BPI_Saveable, BP_FountainComponent, flux save/load/respawn |
| INFRA-BlueprintSnapshotLayer | ✅ COMPLET | 04/06/2026 | -- |
| INFRA-MigrationUE59 | ✅ COMPLET | 15/12/2026 | -- |
| INFRA-RetraitUnrealClaude | ✅ COMPLET | 15/12/2026 | -- |
| ART-Hero (modele provisoire) | ✅ VALIDE PIE | 15/12/2026 | decalage tete/col en posture epee -> ANIM-Pass1 |
| SYS-StatSystem | ✅ VALIDE PIE | 04/06/2026 | TMap stats, Option B GetStatValue, validation complete |
| ENEMY-DropSystem | ✅ VALIDE PIE | 06/06/2026 | BP_EssenceOrb vol auto + BP_ItemDrop stub C1 |
| UI-FountainMenu | ✅ VALIDE PIE | 07/06/2026 | BPI_Interactable, mini-menu, SetInputModeUIOnly |
| COMBAT-LockOnRefacto | ✅ VALIDE PIE | 09/06/2026 | BPI_Lockable, HP bars hide/show, plus d'erreurs pending kill |
| ENEMY-Base | ✅ VALIDE PIE | 15/12/2026 | BP_EnemyStatsComponent + DT_Prog_EnemyBase (niveaux 1-3), lock-on robuste a la mort, purge avant save -- niveau par zone -> SYS-ZoneLevel |
| HUD-LockOnTarget | ✅ VALIDE PIE | 15/12/2026 | point de lock + cadre cible via BPI_Lockable |
| HUD-Quickslots | ✅ VALIDE PIE | 15/12/2026 | icones + cooldown, FSoM_SpellData.Icon |
| COMBAT-InputBuffer | ✅ VALIDE PIE | 15/12/2026 | file d'un coup, AN_ComboWindow, esquive annule |
| COMBAT-PerfectHit | ✅ VALIDE PIE | 15/12/2026 | ANS_PerfectWindow, vitesse 1.4 + degats x1.3, cible visuelle -- bonus en stats/talents C2 |
| COMBAT-DegatsCritique + QA-NettoyagePreBoss1 | ✅ VALIDE PIE | 15/12/2026 | Attaque x CoeffArme x crit plafonne 75 %, anti multi-touche, coups lourds/2H touchent, logs nettoyes |
| ENEMY-Boss1 | ✅ VALIDE PIE | 16/12/2026 | Mante de quartz : BP_BossPatternComponent + BT_Boss1, 3 patterns (Eclats en phase 2), plancher PV + soin de la Pretresse, boss vaincu sauvegarde -- carte L_Boss1Test |
| MAP-C1Level | ✅ VALIDE PIE | 16/12/2026 | L_C1_Zone01 (blocs) : depart + fontaine -> 3 Lapyn (BP_EnemySpawnPoint) + hache -> arene Boss1 + fontaine post-boss ; Lapyn jouable ; activation = save, repos = soin + reapparition |
| SYS-LoadGame | ✅ VALIDE PIE | 16/12/2026 | Page d'accueil L_MainMenu (Nouvelle partie / Reprendre / Effacer), GameMode.ApplyLoadedSave seul chemin de chargement (lancement + mort), LoadData remplace l'etat, arme equipee restituee |
| QA-DettesC1 | ✅ VALIDE PIE | 17/12/2026 | CanAttack supprime (attaque bloquee en roulade/dash), roulade lock-on vers l'input, point de lock suivi pendant l'esquive, Eclats du Boss1 tires (bug de boucle) + tete chercheuse, Fauche 3.2 s |
| HUD-LockOutline | ✅ VALIDE PIE | 17/12/2026 | Halo flou rouge sombre autour de la cible verrouillee (BPI_Lockable.GetLockMeshes + stencil, post-process MI_PP_LockHalo), masque par tout ce qui est devant (profondeur), point de lock masque |
| ART-Mobs (Sporgnon + Dardelle) | ✅ VALIDE PIE | 17/12/2026 | Deux mobs C2 generes de A a Z (concept Qwen, TRELLIS.2, rig + 5 clips par script), BP_Enemy_Sporgnon / BP_Enemy_Dardelle (copies de Lapyn), carte de test L_MobsTest ; suite = ENEMY-Types (vrai vol, attaques specifiques) |
| ART-Bestiaire (Loup, Taupe, Blob, Chauvesouris, Boss2, Pretresse) | 🟡 IMPORTE UE, PIE a valider | 20/12/2026 | Boucle auto de generation (Qwen depuis la reference + juge VLM Ollama + TRELLIS.2 + controles maillage), rigs v2, 37 clips (fiches Bestiaire_Fiches_Anim.md), QA auto Blender + UE, mini-map L_Test_Bestiaire ; pas de BP ennemis |
| ART-Bestiaire cendre / sable (11 creatures) | 🟡 PLACEHOLDERS, PIE auto | 26/12/2026 | `L_Test_CendreSable` ; dettes dans Dettes.md |
| ENEMY-Types (attaques des mobs + vol) | ✅ VALIDE PIE | 17/12/2026 | Systeme de patterns du boss generalise (BP_EnemyPatternComponent, BT_Enemy_Patterns) ; Sporgnon : coup de tete + nuage de spores (BP_SporeCloud) ; Dardelle : piqure + dard tire a tete chercheuse (BP_EnemyProjectile_Homing, os stinger masque puis repousse) + vrai vol (BP_FlyingComponent) ; Boss1 sans regression |

### Jalons restants C1

| Jalon | Prefixe | Contenu | Mode POC C1 | Dependances |
|---|---|---|---|---|
| COMBAT-Hache1H ✅ VALIDE PIE 16/12/2026 | COMBAT | Hache a une main : ligne DT_Weapons, mesh, ramassage (BPI_Interactable -> Inventory.AddWeapon), deblocage radial (bRadialUnlocked) + tuto | POC : montages de l'epee 1M reutilises -- combo propre C2 | ENEMY-Boss1 ✅ |
| SYS-LoadGame ✅ VALIDE PIE 16/12/2026 | SYS | Charger la save au lancement (GameMode : LoadGameFromSlot -> LoadData sur tous les BPI_Saveable -> heros a la derniere fontaine) + choix minimal Continuer / Nouvelle partie ; au rechargement apres mort, repartir de l'etat sauve (pas d'ajout sur l'etat courant) | Aujourd'hui la save est ecrite mais jamais relue au lancement | SYS-FixSaveMagie ✅ |
| MAP-C1Level ✅ VALIDE PIE 16/12/2026 | MAP | Mini map couloir : spawn → mobs → fontaine → fosse + couloir (squelette, hache) → arene boss | POC : geometrie BSP ou kit, assets placeholder -- vraie zone C2 | UI-FountainMenu ✅, ENEMY-Boss1 ✅, COMBAT-Hache1H ✅, SYS-LoadGame ✅ |

**Critere de completion C1 :** la MAP-C1Level est jouable de bout en bout -- spawn, combattre, mourir, respawn a la fontaine, tuer le boss. Tout en placeholder, tout fonctionnel.

**C1 COMPLET (16/12/2026)** : critere atteint sur L_C1_Zone01, valide en jeu par Nico.

---

## CYCLE 2 — Premiere region jouable (sortie du village + montagne de Gnome)

**Objectif :** deux regions enchainees, chacune jouable de bout en bout (planification du 17/12/2026).
- **C2a — Sortie du village** (2 zones de mobs + arene Boss1) : armes + radial, montee de niveau, objets, inventaire
- **C2b — Montagne de Gnome** (2 zones + arene Boss2) : magie Gnome, ennemis loups sauvages / taupes / blobs, forge + arbres de talents, arc

**Ordre :** Phase 0 (design) et Phase 1 (socle) en parallele ; greybox de MAP-VillageExit des la fin de SESSION-ZonesA1 ; COMBAT-ArmesTuning toujours APRES ANIM-Pass1-Hero.

### Phase 0 — Design (claude.ai)

| Jalon | Contenu |
|---|---|
| ~~SESSION-ZonesA1~~ | ✅ 19/12/2026 -- 6 zones + hub forge, fontaines, armes, eveil en 2 etapes : Docs/Architecture/Zones_C2.md |
| ~~SESSION-ArmesMana~~ | ✅ 19/12/2026 -- 9 niveaux, passives aux niveaux pairs, forge +1, C2 plafonne a 3, 5 armes : Architecture/Weapons_Progression.md section 5 |
| ~~DESIGN-Items~~ ✅ 19/12/2026 (Architecture/Items_Design.md) | Liste des consommables, regles d'inventaire (piles, limites), usage en combat (radial + quickslots) |
| SESSION-Economie (legere) | Couts de montee de niveau, forge, purge en fontaine, Essence par ennemi |
| ~~SESSION-LoreDeites~~ | ✅ 19/12/2026 -- 5 niveaux de deite narratifs, noeuds payes en Essence, Gnome = apparition narrative, communion par quetes (Magic_Progression.md) |

### Phase 1 — Socle UI et systemes

| Jalon | Contenu |
|---|---|
| UI-GameMenu (ex UI-PauseMenu) | VALIDE PIE (19/12/2026) : menu de jeu SANS pause (T / Start), UMG simple data-driven (DT_GameMenuPages), voile plein ecran + parchemin 80 %, colonne d'onglets + accueil (resume stats / arme / deite du jour), camera decalee, HUD masque ; pages Armes / Magie / Objets cachees jusqu'a leur systeme (features Menu_Weapons / Menu_Magic / Menu_Items). Reste : volume, deite du jour (lore), habillage, pages a remplir |
| SYS-Items + UI-Inventory | VALIDE PIE (19/12/2026) : DT_Item + DT_EnemyDrops (butin par ennemi), BP_InventoryComponent (CarriedItems / StoredItems, AddItem unique, plafond par StackSize, surplus au stock, refill au repos), BP_ItemDrop, kit de depart (2 Bonbons + 1 Herbe), page Objets (UI_Pg_Items) ; le bouton Inventaire de la fontaine ouvre cette page. Reste : usage -> SYS-Consumables |
| SYS-Consumables | VALIDE PIE (24/12/2026) : UseItem (0.6 s, annulable), HealHP / RestoreMana / purge, bouton Utiliser, radial et quickslots, quantite et voile au HUD, sauvegarde apres usage. Reste : Miel / Plante (C2b), animation (ANIM-Pass1-Hero), 2e page de raccourcis (Fl. Bas) |
| SYS-StatusEffects | LIVRE (20/12/2026, compile + PIE auto) : BP_StatusEffectComponent (ApplyEffect(ID, Power), tenacite, stacks, drain), DT_StatusEffect (Poison / Burn / Haste), branche heros + BP_Enemy_Base, BP_SporeCloud -> Poison, purge Herbe / repos / mort. Reste : calibrage, Burn / Haste sans source, typage elementaire + ResistanceElementaire, FX / HUD |
| SYS-FixSaveFontaines | VALIDE PIE (19/12/2026) : ActivatedFountainIDs cumulatif dans le WorldState, fontaine rafraichie sur OnGameLoaded, arme de depart au BeginPlay (Sword_01 seule) |
| MAP-DesignRules | Cadre de level design "Dark Souls" (Level_Design_DS.md) : boucles, raccourcis, verticalite, mesures du heros, checklist de playtest ; mesures de roulade et de dash relevees le 19/12/2026 |
| COMBAT-MovementFeel | VALIDE PIE (19/12/2026) : vitesse 550, sprint 700 (8 stamina/s), accel/freinage 1400/1800, air 0.35, roulade ~0.95 s / ~3.3 m (i-frames 0.3 s), saut simple, dash aerien derriere ShadowDash. Poids des deplacements facon DS3 / Elden Ring : vitesse, acceleration/freinage, roulade (distance et i-frames), controle en l'air, dash aerien retire du kit de depart (futur pas d'Ombre lie a l'Eveil), double saut et saut mural ecartes (decisions 19/12/2026) ; AVANT le greybox de MAP-VillageExit (les distances de niveau en dependent) ; ressenti final avec ANIM-Pass1-Hero |
| COMBAT-Block | VALIDE PIE (19/12/2026) : BP_BlockComponent (StartBlock / StopBlock / ResolveBlock), IA_Block, arc frontal 120 deg, absorption partielle 60 % (+3 %/niveau d'ecart), cout de stamina en % (PV evites / PV max x ratio 1.5), garde brisee si stamina vide, tag Unblockable (spores) ; marche lente, lock-on independant ; bug de mort tardive corrige. Reste : HeroLevel provisoire, 2M, DT_Weapons, pose de garde (ANIM-Pass1-Hero) ; parry / garde parfaite / poise / Brise-garde plus tard |
| SESSION-ZonesA2 | Plans papier des zones 1 a 3 (boucle, raccourcis, vue vers la fontaine suivante), avant le greybox |
| SYS-EssenceDrop | FAIT 21/12/2026 (PIE auto OK + VALIDE en jeu par Nico) -- Essence lachee a la mort persistee : WorldState.SetEssenceDrop / ClearEssenceDrop, GameMode.RespawnPendingEssenceDrop, save (DroppedEssenceMap cree) ; 2e mort remplace le drop ; correctif du respawn a la fontaine (heros enfonce dans le sol) |
| SYS-Shortcuts | FAIT 20/12/2026 (porte a barre ; PIE auto OK + VALIDE en jeu par Nico ; echelle / ascenseur : enfants de BP_Shortcut_Base a faire au greybox) -- Portes a barre, echelles, ascenseurs ; OpenedShortcutIDs dans le WorldState (rafraichi sur OnGameLoaded) ; raccourcis nes de la magie en v2 |
| SYS-ShortcutRockfall | FAIT 23/12/2026 (VALIDE Nico) -- eboulis declenche d'en haut, remplace l'echelle sur C2a habillee |
| UI-InteractPrompt | FAIT 23/12/2026 (VALIDE Nico) -- invite contextuelle standard (verbe par BPI_Interactable, une seule cible) |
| SYS-FountainTravel | FAIT 22/12/2026 (valide) : voyage entre fontaines de la carte, hors combat ; save rechargee a chaque entree de carte |
| SYS-WeaponXP | FAIT 22/12/2026 (VALIDE en jeu par Nico ; save differee de 5 s apres une touche) -- BP_WeaponProgressComponent, DT_WeaponXP / DT_WeaponXPMult ; XP par touche, plafonnee a 100 % jusqu'a la forge (C2b) |
| SYS-WeaponData | FAIT 22/12/2026 (valide) : visuel, boite de frappe et socket des armes lus dans DT_Weapons ; prealable a la forge et aux nouvelles armes |
| ANIM-Pass1-Tech | VALIDE PIE (23/12/2026) : ABP_Hero, mort avant / arriere, tete/col juge OK |

### Phase 2 — C2a Sortie du village

| Jalon | Contenu |
|---|---|
| MAP-VillageExit | GREYBOX FAIT 20/12/2026 (L_C2a_VillageExit, schema de Nico, PIE auto OK, a valider en jeu ; reste : habillage, vue vers F2, mini-boss dedie, transition vers la Mante) -- L_C1_Zone01 -> vraie region (greybox puis habillage) : zone Lapyn, zone Sporgnon + Dardelle, arene de la Mante |
| MAP-MeshTerrainTest | TEST FAIT 21/12/2026 (L_Test_MeshTerrain : Mesh Terrain + PCG + chemin en terre, valide a l'oeil ; PIE non teste) ; methode : Docs/Architecture/MeshTerrain_PCG.md ; reste : l'appliquer a une copie de L_C2a_VillageExit (habillage), navmesh / collision / echelle vs heros |
| MAP-VillageExit-Habillage | TEST FAIT 21/12/2026 (L_C2a_VillageExit_Habille, copie du greybox : sols herbe / terre, lisiere d'arbres et de pierres, tas de buissons / herbes / fleurs, arche du raccourci 1 ; valide a l'oeil, PIE non teste) ; reste : PIE (echelle, vue F1 -> F2), report dans L_C2a_VillageExit |
| MAP-VillageExit-Test | TEST FAIT 21/12/2026 (L_C2a_VillageExit_Habille : props solides, murs gris invisibles, navmesh, rampe a 23 degres, 2 coupures de poursuite : zones A / B / C ; chemins verifies par script ; VALIDE EN JEU par Nico le 22/12/2026) ; reste : report dans L_C2a_VillageExit |
| MAP-VillageExit-Plaine | FAIT 22/12/2026, teste par Nico (L_C2a_VillageExit_Habille : plaine aeree, terrain et montagne de Gnome hors zone, chemin F1 -> F2, bordure, barrieres anti-chute) ; reste : report dans L_C2a_VillageExit |
| MAP-Mantis | FAIT 24/12/2026 (valide) : L_C2a_VillageExit = carte habillee ; effondrement a F2, arene de la Mante, fontaine ravivee, sortie verrouillee + hache ; reste : mini-boss, caverne, cinematique, attaques Mante |
| ENEMY-MiniBoss | FAIT 24/12/2026 (valide) : Grand Lapyn facultatif en haut de L_C2a_VillageExit (croc empoisonne, saut de zone, Croc venimeux) |
| UI-InteractPriority | FAIT 23/12/2026 (absorbe par UI-InteractPrompt) |
| SYS-LevelUp | FAIT 22/12/2026 (valide) : niveaux 1-10 (porte a 25 le 25/12), gains automatiques + 2 points (PV, Endurance, Mana, Attaque, Defense) |
| SYS-EssenceMana-Full | Mob porteur d'Essence, destruction a la 2e mort, calibrage |
| SYS-ZoneLevel | FAIT 22/12/2026 (valide) : niveaux de zone sur L_C2a_VillageExit_Habille, EssenceDrop par niveau, garde selon l'ecart de niveau ; reste : equilibrage |
| ART-Fontaines | FAIT 22/12/2026 : fontaines corrompue / sacree + transition d'activation |
| **=> C2a jouable** | Village -> Mante dans une vraie region, avec progression et objets |

### Phase 3 — C2b Montagne de Gnome

| Jalon | Contenu |
|---|---|
| MAP-Mountain | EN COURS : greybox v2 + carte fusionnee L_C2_Region 25/12/2026 (a valider en jeu) ; reste : materiaux, habillage ; plan : Architecture/Zones_C2b_Plans.md |
| MAP-VillageGnome | GREYBOX VALIDE 25/12/2026 (tunnel, village, Mines, salle du Jewel sur L_C2_Region ; reste : boss, PNJ, habillage) |
| MAP-Acte1 | EN COURS : versions organiques + monde continu L_Monde_Acte1 26/12/2026 (a tester en jeu) ; souterrains organiques 27/12 (a tester) ; salle de la Mante + sortie vers C2b en organique 27/12 (valide Nico) ; C4a reduit au belvedere 27/12 ; reste : design, streaming ; plan : Architecture/Acte1_Monde_v2.svg |
| ENEMY-Acte1 | PIE auto OK 26/12/2026, a tester : mobs en C3-C4b, tables 1-25, boss Gardien / Fauve / Artificier, deblocages de forge |
| QA-Acte1-Reglages | 29/12/2026 : halo, PV, zones du Gardien, petits mobs valides ; degats de chute + cages d ascenseur a tester |
| Armes arc / fouet / javelot | A FAIRE BIENTOT (Nico 26/12) |
| NAR-Acte1 | A venir : scenarisation de l'acte 1 (dont la mort face au Gardien) |
| SYS-ShortcutLift | FAIT 25/12/2026 (BP_Shortcut_Lift : monte-charge et nacelle ; PIE auto OK, vitesse et camera validees par Nico) ; reste : barrieres de station (design dedie) |
| SYS-Equipment | A DESIGNER (24/12/2026) : equipement du heros ; premier usage = coffre des corniches (C2b) |
| SYS-TalentTree | POC armes FAIT 23/12/2026 (points par niveau forge, arbre depuis la page Armes, VALIDE Nico) ; reste : design de la page, niveaux 4-9, magie (MAGIC-TreeModule) |
| MAGIC-TreeModule + MAGIC-Gnome | Arbres Lumina + Gnome, deblocage de Gnome |
| FORGE-Draft + ART-NPC Forgeron | POC forge 1 -> 2 FAIT 23/12/2026 (VALIDE Nico) ; reste : PNJ forgeron, ecran avec art, arbres de talents (SYS-TalentTree), fabrication de consommables |
| COMBAT-BowPOC | Arc, tir sur la cible verrouillee ; le changement d'arme est deja assure par le radial (ex COMBAT-WeaponSwitching) |
| ENEMY-Mountain | FAIT 25/12/2026 (Loup, Blob avec dedoublement, Taupe ; PIE auto, a valider en jeu) ; reste : Loup alpha, sons / effets |
| ENEMY-AI-Pass1 | Patrouilles, aggro, ClearFocus apres perte d'aggro |
| ENEMY-Boss2 | Gardien de la montagne |
| **=> C2b jouable** | Montagne -> Boss2, forge, magie Gnome, arc |

### Phase 4 — Ressenti et habillage

| Jalon | Contenu |
|---|---|
| ANIM-Pass1-Hero | PARTIEL (02/01/2027) : coups epee 1M reprofiles, valides par Nico ; restent 3e coup, marche / course, autres armes, degainer / rengainer |
| COMBAT-ArmesTuning | APRES ANIM-Pass1-Hero : hache (boite de frappe, HandGrip_R), fenetres coup parfait, collisions lourds/2H, critique |
| COMBAT-HitFeel-Full | 1a, 1b, 1c VALIDES (27/12) : reculs, a-coup, vibration, effets, ondes de boss, disparition, gestes objet / sort ; 1d (coups forts, crochet) commite non valide, animations en pause (28/12) |
| FX-Pass1 | Niagara : impacts, nuage de spores, dard, sorts, orbe d'Essence, fontaine |
| COMBAT-SFX + MUS-C2 | Sons de combat ; themes village / montagne / 2 boss (Suno) |
| ART-EnvKit | Kit d'environnement pour habiller les zones (Fab/Megascans + PCG) |

### Phase 5 — Cloture

| Jalon | Contenu |
|---|---|
| QA-C2 | Partie complete C2a + C2b |
| BUILD-C2Internal | Premier build packagé interne |

### Deja faits / reportes

| Jalon | Statut |
|---|---|
| ENEMY-Types | ✅ VALIDE PIE 17/12/2026 (patterns generalises, Sporgnon, Dardelle, vol) |
| UI-RadialRefacto | ✅ VALIDE PIE 16/12/2026 |
| UI-RadialRefacto2 | ✅ Radial VALIDE PIE (19/12/2026) : 3 onglets (Armes / Magie / Objets), BP_QuickUseComponent (UseSlot = point d'usage unique, quickslots generiques sort-ou-objet, sauvegarde BPI_Saveable), slots de sorts complets, Cancel corrige. Migration des quickslots VALIDEE en jeu (19/12/2026, avec UI-QuickslotAssign). UseItem implemente par SYS-Consumables (20/12/2026) |
| UI-QuickslotAssign | ✅ VALIDE PIE (19/12/2026) : page Raccourcis (3 slots -> choix Magie / Objets), boutons Assigner dans les pages Objets et Magie (UI_QuickslotPicker), page Magie remplie, jamais d'arme en raccourci ; cube debug BP_Debug_UnlockDeity debloque Menu_Magic au BeginPlay |
| ART-Enemies | Absorbe : Lapyn, Sporgnon, Dardelle faits ; Boss2 dans ENEMY-Boss2 |
| COMBAT-WeaponSwitching | Fusionne dans COMBAT-BowPOC |
| ANIM-DeathMontage | Fusionne dans ANIM-Pass1-Tech |
| MAGIC-Deities2-3 | Gnome en C2b (MAGIC-Gnome) ; Luna -> C3 |
| UI-FountainMenu-Polish | -> C4 (avec UI-Full) |

---

> **MAP-Mines (31/12/2026)** : greybox du puits sur carte de test (PARTIEL), dans le cadre de MAP-Acte1.

## CYCLE 3 — Contenu narratif draft

**Objectif :** plusieurs zones enchainables, hub, compagnons (mecanique a definir en session C3), dialogues et quetes en draft. On suit un fil narratif.

| Jalon | Contenu |
|---|---|
| MAP-Hub | Ville hub niveau 1 (non reconstruite) |
| MAP-Zone2+ | Zones supplementaires (Salamandre, Sylphide...) |
| MAGIC-Luna | Luna deblocable (reportee de C2 le 17/12/2026) |
| NAR-DialogueSystem | Systeme dialogue draft |
| NAR-QuestSystem | Quetes draft (objectifs simples) |
| NAR-Companions | Compagnons IA (mecanique a definir) |
| NAR-HubState | Hub qui se reconstruit zone par zone |
| NAR-MoralFlag | Choix moral General fin A2 |
| SYS-SaveGame-Full | Save complete avec flags narratifs, etat monde |
| FORGE-Full | Forge complete avec Armes Mana et materiaux narratifs |
| ART-PropsPass | Fin de C3 (avant l'alpha) : passe de design globale, tous les props repris un par un ; inclut les corrections ART-Nuit (Dettes.md) -- decide le 23/12/2026 |

---

## CYCLE 4 — Alpha Test

**Objectif :** acte 1 complet jouable de bout en bout, polish suffisant pour feedback externe.

| Jalon | Contenu |
|---|---|
| MAP-Act1Complete | Toutes les zones A1 enchainables |
| AUDIO-Full | Musique + SFX complets |
| UI-Full | Menus, HUD polish, ecrans mort/chargement |
| QA-Playtest1 | Session de test externe, collecte feedback |
| BUILD-Alpha | Premier build distribuable |

---

## Sessions Creatives (intercalees librement)

| Session | Contenu |
|---------|---------|
| ART-Pipeline | Pipeline local concept -> asset UE5.7 (4 phases, pilote Lapyn). Phases 1 et 2 ✅ COMPLETES 14/12/2026 (export Blender, generation TRELLIS.2 locale) ; Phase 3 ✅ COMPLETE 15/12/2026 (pilote Lapyn anime dans UE5.7) ; Phase 4 delegation Ollama a venir -- voir Architecture/ART_Pipeline_Session.md |
| ART-Hero | LODs + correction 6 doigts + sockets (retopo 246K -> 10-15K) |
| ART-Enemies | Meshes ennemis (Knight + 1-2 types) |
| ART-Weapons | Assets armes Mana (Sword_01, 2HSword_01, Arc_01, Lance_01, Axe_01...) |
| ART-MagicIcons | Icones deites (8 ecoles) + icones sorts |
| ART-NPC | Pretresse, Suivante, Forgeron placeholders |
| ART-Fontaine | Vision : racines arbre Mana poussant a l'activation (Fee), Fee se reposant dans la Fontaine lors des interactions. A elaborer quand pipeline ART confirme. |
| MAP-Test/Hub/Start | Maps terrain UE5 |
| MUS-1/2/3 | Themes musicaux (maquettes ACE-Step 1.5 locales evaluees le 20/12 : bon style, mixage irregulier ; Suno en alternative ; leitmotif sombre -> paix a prevoir) |
| ~~SESSION-Mappemonde~~ | ✅ 16/12/2026 -- carte dans Docs/Lore/, ports/routes, Empire placé ; lieu eveil Ombre + trajet A1 -> SESSION-ZonesA1 |
| SESSION-Noms | Tous les personnages -- Soeur ET Fee ENSEMBLE ⚠️, ville hub |
| ~~SESSION-LoreDeites~~ | ✅ 19/12/2026 -- voir Magic_Progression.md |
| ~~SESSION-ZonesA1~~ | ✅ 19/12/2026 -- voir Architecture/Zones_C2.md |
| SESSION-ZonesA2 | Origine conflit Loup/DragonFolk, structure regions A2 |
| ~~SESSION-ArmesMana~~ | ✅ 19/12/2026 -- liste complete des 7-10 armes = session dediee ulterieure |
| SESSION-Economie | Calibrage PO/Essence, prix marchands, couts purge Corruption, montee Corruption par sort |

---

## Points de Design Encore Ouverts

| Sujet | Lie a | Statut |
|-------|-------|--------|
| Noms de TOUS les personnages (Soeur + Fee ensemble ⚠️) | SESSION-Noms | ❌ Ouvert |
| Nom de la ville hub (ref Wendel + Tsaata) | SESSION-Noms | ❌ Ouvert |
| Cout Essence par niveau de deite | SESSION-LoreDeites | ✅ 19/12/2026 : niveaux gratuits, noeuds a 40% du niveau hero |
| Rituels de communion par deite | SESSION-LoreDeites | ✅ 19/12/2026 : quetes liees aux gens du monde, contenu par zone (ZonesA2+) |
| Origine precise conflit Tribu Loup / DragonFolk | SESSION-ZonesA2 | ❌ Ouvert |
| Structure zones acte 1 + placement Fontaines | SESSION-ZonesA1 | ✅ Resolu 19/12/2026 pour C2 (Zones_C2.md) ; A2+ ouvert |
| Presence General avant boss A2 (Option A ou B) | SESSION lore A2 | ❌ En maturation |
| Circonstances mort Oracle (moment : fin A3) | SESSION lore A3 | ❌ En maturation |
| Mappemonde : ports, routes, Empire | SESSION-Mappemonde | ✅ Resolu 16/12/2026 |
| Lieu eveil Ombre + trajet A1 sur la nouvelle carte | SESSION-ZonesA1 | ✅ 19/12/2026 : etape 1 Boss2, etape 2 temple sur ilot (bateau) ; sortie ile sud reste ouverte |
| Agent "lore_keeper" (garant de la coherence du lore) | Workflow agents | ❌ A concevoir |
| Histoire propre de Flammy | C3 | ❌ Ouvert |
| Effet narratif Fee Corruption=100 | SESSION Lore Fee | ❌ Ouvert |
| Aura visuelle Corruption >= 25 | ART ou C3 | ❌ Ouvert |
| Valeurs ResistanceElementaire par type ennemi | SYS-StatusEffects (C2) | ❌ Ouvert |
| Types Armes Mana -- liste complete | SESSION-ArmesMana | ❌ Ouvert |
| Nombre d'etapes evolution par arme | SESSION-ArmesMana | ❌ A calibrer |
| Prerequis niveau pour equiper | FORGE-Full (C3) | ❌ Ouvert |
| Duree buff Repas | FORGE-Full (C3) | ❌ Ouvert |
| Noms definitifs consommables (lore Seiken) | SESSION-Noms/Lore | ❌ Ouvert |
| Calibrage PO/Essence/prix marchands | SESSION-Economie | ❌ Ouvert |
| Calibrage couts purge Corruption (75-99% et 100%) | SESSION-Economie | ❌ Ouvert |
| Calibrage montee Corruption par sort (+5 actuel) | SESSION-Economie | ❌ Ouvert |
| Cout Essence Se reposer (purge Corruption) en Fontaine | UI-FountainMenu (C1) | ❌ Ouvert |
| Compagnons : mecanique en combat + mort permanente ? | SESSION C3 | ❌ Ouvert |
| Distribution future : Steam / itch.io / perso | C4 | ❌ Ouvert |
| Touchpad PS5 : carte, journal, autre ? | C3/C4 | ⏳ Reserve C3/C4 |
| Vision ART Fontaine definitive | ART-Fontaine | ⏳ En maturation |
| Menu pause : pause complete ? | -- | ✅ Resolu : pause complete |
| Menu pause : contenu ? | UI-GameMenu (C2) | ✅ Resolu 17/12/2026 puis 19/12/2026 : menu SANS pause, pages Stats / Armes / Magie / Objets / Reglages (cachees jusqu'a leur systeme) ; depenses (niveau, talents, forge) aux fontaines / forgeron, sauf arbres d'evolution d'arme (page Armes, a trancher) |
| Ennemis de la montagne C2b | ENEMY-Mountain | ✅ Resolu 17/12/2026 : loups sauvages (pas la Tribu Loup, Acte 2), taupes, blobs |
| Forge : quand et ou ? | FORGE-Draft | ✅ Resolu 17/12/2026 : des C2, cote montagne (C2b) |
| Consommables en combat | SYS-Consumables | ✅ Resolu 17/12/2026 : radial ET quickslots |
| Corruption 75 : depuis derniere purge ? | Combat_StatusEffects | ✅ Resolu : depuis derniere purge |
| Garcon Loup : deite ? | Lore_ShadowOfMana | ✅ Resolu : sans deite, recoit Ondine |
| Colosse : Gnome confirme ? | Lore_ShadowOfMana | ✅ Resolu : Gnome confirme |
| Moment mort Oracle | Lore_ShadowOfMana | ✅ Resolu : cloture Acte 3, A4 s'ouvre sur ses consequences |
| Rencontre deite = liaison immediate ? | Lore_ShadowOfMana | ✅ Resolu : non, liaison via arc dedie |
| Source de verite arme courante | COMBAT-WeaponArchitecture | ✅ Resolu : ComboManager |
| Perimetre EquipWeapon/DiscoveredWeapons | COMBAT-WeaponArchitecture | ✅ Resolu : InventoryComponent |
| Switching armes : reset combo ? | COMBAT-WeaponArchitecture | ✅ Resolu : reset complet (punition) |
| TenaciteEtat valeur de base heros | COMBAT-SwordMoveset | ✅ Resolu : base 25, Float AttributeSet, FClamp(0,100) |
| StatusEffects : quand implementer ? | -- | ✅ Resolu : C2 (SYS-StatusEffects) |
| SaveDesign : spec Fontaine de Fee | DESIGN-SaveDesign | ✅ Resolu : voir SaveSystem.md |
| Slots de save | DESIGN-SaveDesign | ✅ Resolu : multi-slots inter-parties, 1 slot par partie |
| Essence au sol vs mob porteur | DESIGN-SaveDesign | ✅ Resolu : environnement=sol C1, mob porteur C2, boss=orbe BP_EssenceOrb + loot au sol (Nico 16/12/2026) |
| PurgeCorruption semantique | SYS-CorruptionSystem | ✅ Resolu : remet a 0 (pas soustraction) -- CostAmount = futur cout Essence |
| EssenceValue : perte mort + recuperation | SYS-EssenceMana | ✅ Resolu VALIDE PIE (02/06/2026) -- POC C1 |
| MAGIC-TreeModule : perimetre C1 ? | -- | ✅ Resolu : reporte C2 -- Lumina 4 sorts suffit pour POC C1 |
| ANIM-Pass1 : perimetre C1 ? | -- | ✅ Resolu : reporte C2 -- dette technique, pas bloquant pour POC |
| Fontaine : trigger automatique ou interaction ? | UI-FountainMenu | ✅ Resolu : interaction volontaire, 1ere activation = regen/save sans menu |
| Fontaine : menu accessible partout ou lieu dedie ? | UI-FountainMenu | ✅ Resolu : Fontaine uniquement (style DS) |
| Essence : monnaie unique pour level/magie/purge ? | UI-FountainMenu | ✅ Resolu : oui, tension intentionnelle (style DS souls) |

---

## Historique
- MAJ 24/12/2026 : MAP-Mantis VALIDE
- MAJ 24/12/2026 : ENEMY-MiniBoss VALIDE
- MAJ 17/12/2026 : planification C2 -- C2a Sortie du village / C2b Montagne de Gnome, 6 phases
- MAJ 16/12/2026 : MAP-C1Level VALIDE PIE -- C1 COMPLET

- Creation : 11/05/2026
- Refonte complete : 14/05/2026
- Resynchro complete : 18/05/2026
- MAJ 28/05/2026 : session design complete
- MAJ 29/05/2026 : C1-WeaponArchitecture COMPLET VALIDE PIE
- MAJ 31/05/2026 : refonte complete -- cycles milestones jouables
- MAJ 31/05/2026 : COMBAT-SwordMoveset + SYS-CorruptionSystem VALIDE PIE
- MAJ 02/06/2026 : SYS-EssenceMana VALIDE PIE
- MAJ 05/06/2026 : replanification C1 -- ENEMY-DropSystem + UI-FountainMenu ajoutes
- MAJ 07/06/2026 : ENEMY-DropSystem + UI-FountainMenu VALIDE PIE
- MAJ 09/06/2026 : COMBAT-LockOnRefacto VALIDE PIE -- 3 jalons restants C1
- MAJ 14/12/2026 : ART-Pipeline Phase 1 COMPLET (export Blender -> UE5.7 valide)
- MAJ 14/12/2026 : ART-Pipeline Phase 2 COMPLET (generation TRELLIS.2 locale)
- MAJ 15/12/2026 : ART-Pipeline Phase 3 COMPLET (pilote Lapyn)
- MAJ 15/12/2026 : INFRA-MigrationUE59 COMPLET (projet en UE5.9)
- MAJ 15/12/2026 : INFRA-RetraitUnrealClaude COMPLET (Claude Code modifie les BP, Nico valide)
- MAJ 15/12/2026 : ART-Hero provisoire VALIDE PIE (Manny invisible + HeroVisual, chaine_hero.sh, Outil Greffe)
