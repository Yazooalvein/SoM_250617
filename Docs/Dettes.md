# Dettes techniques -- Shadow of Mana

Sorties de CLAUDE.md le 19/12/2026 (economie de tokens). A lire au choix du prochain jalon ; tenu a jour par som-commit-protocol.

### ANIM-Pass1-Hero / tenue 3 (02/01/2027)
- **Lock** : deplacement directionnel corrige (02/01/27, valide) ; anims encore a mains nues pour toutes les armes
- **Autres armes** : posture / course non faites ; saut et chute sans tenue du bras ; blocage du deplacement teste a l'epee seulement
- **Non teste** : degats et coup parfait avec les nouveaux montages, esquive hache / 2 mains
- **Visage v0.24** : frange sombre entre menton et col ; traits non verifies en course, combat, cinematiques
- **Tenue 3** (base de v0.24) : trous sous les epaulieres, aplats gris en haut des manches, moucheture des blancs, veste terne au soleil ; frange sombre au col en jeu (pose ou eclairage, absente au repos)
- **Art hors git** : anciens dossiers non suivis (Art/Source, _Tests, Essai) a trier

### Chutes, cages, performances (29/12/2026)
- **Chutes** : mort par chute, vide hors terrain et seuils 5 / 12 m non testes en jeu ; ni son ni animation d atterrissage lourd -> playtest / ANIM
- **Cages d ascenseur** : murs invisibles (bCageFermee) ; barreaux visibles a designer ; raccourci en cours de trajet = decocher ou n ouvrir qu un cote ; 4 cages sur 5 non testees
- **Performances** (RTX 3080 Ti, 1080p, depart : ~8 ms, Epic et High) : non mesures = combats de boss, a-coups en deplacement, build package, machine milieu de gamme
- **A faire si besoin** : menu d options graphiques (High par defaut) ; ~9700 cubes de greybox a regrouper ; streaming par region pour l acte 2

### Recit lot 3 (28/12/2026)
- **Colosse / mines** : pas de modele du Colosse (statue), aucun son (grondement et appels en texte) ; plaques Bouche_Trou planes dans SL_C2_Puits ; outil d'edition de carte demande par Nico
- **Loup / Mesh2Motion (01/01)** : patinage a juger en jeu ; sources `C:\AI\Blender\Loup` avec les anciennes course et mort ; `L_MobsTest` fait tomber un Loup ; scripts de fiche modifies pour le Colosse, hero non regenere depuis
- **Forgeron** : place seulement dans SL_C2_Souterrain (pas dans Outils/greybox_village.py) ; enclume en bloc
- **Reporte (hors lot 3)** : forge accessible a la fontaine suivante par le Garcon Loup
- **Coup parfait** : surbrillance trop mate (affiner au design) ; bonus au choix par arme (vitesse, attaque, soin...), RecoveryRatio jusqu'a 0,5 ; fenetre tres courte, hache non testee ; anneau UI_PerfectHitCue peut-etre en doublon ; MajLueur garde un parametre Progres inutilise
- **Cinematiques** : ni son ni dialogue ; chute faite avec des anims de mort / atterrissage (a remplacer) ; F2_Effondrement, F2_Arene et lumieres places dans L_Monde_Acte1 seulement (pas dans L_C2a_VillageExit_Habille) ; soin de la Pretresse non reteste avec son modele
- **Fontaines** : SphereInteraction de BP_Fountain_Actor visible en jeu (arcs rouges) -> cocher Hidden in Game (laisse a la demande de Nico)

### COMBAT-HitFeel (27/12/2026)
- **Reaction lourde** tiree du pack epee et bouclier (a verifier hache / epee 2 mains) ; pas de reaction selon la direction du coup
- **Animations de combat en pause (28/12)** : resultat juge trop rapide ; ameliorer le pipeline (piste : partir d'animations existantes) avant de reprendre ; epee / 2 mains non refaites
- **1d non valide en jeu** : crochet contre un mur / le vide et contre les boss non teste ; coup rapide a l'epee ne touche ni a 80 ni a 140 (touche a 110) ; boite de collision de l'arme visible en jeu
- **Gestes 1c** : main un peu haute au-dessus du visage (A_Hero_Boire) ; CastTime de DT_Spells ignore (0,5 s pour tous)
- **VFX 1b** : simples billes lumineuses, sans son ; pas d'anneau sur les attaques autres que saut / zones / balayage ; saut Mante et Grand Lapyn non testes en PIE

### ENEMY-Acte1 (26/12/2026)
- **A tester par Nico** : difficulte des tables (C2b et Mines etaient joues contre des stats de niveau 1), 3 boss, taille / portee des attaques, chemin de retour C3 -> Fauve
- **Cuirasablon C4a** : un exemplaire a disparu pendant un test (chute d'un bord probable) ; charge du Fauve jamais tiree au test (meme code que celle du Gardien)
- **Placeholders boss** : animation d'attaque unique recyclee (Fauve, Artificier), ni son ni VFX ; eveil au Gardien : mise en scene minimale (ni son ni camera, relevement = animation de mort a l'envers) ; ancien dash aerien long devenu inaccessible dans IA_Dodge (a supprimer)
- **Forge** : deblocages par boss dans Architecture/Forge_Acte1_Proposition.md (niveau 3 max en acte 1) ; BossID Boss_Jewel a reprendre quand le Jewel sera construit ; croc de loup / griffe de taupe / gelee de blob sans recette ; boss : fragments seulement
- **Jalon armes arc / fouet / javelot** : a prevoir bientot (Nico 26/12)
- **NAR-Acte1** (Nico 26/12) : jalon de scenarisation de l'acte 1 a venir, dont la mort face au Gardien et le retour par la Corruption
- **Anciens BP_Enemy_FauveObsidienne / BP_Enemy_Artificier** : gardes pour L_Test_CendreSable, a supprimer avec la carte

### ENEMY-MiniBoss (24/12/2026)
- **Reactions mobs / boss** (Nico : jalon dedie, bien plus tard) : le Grand Lapyn reste parfois fige et se laisse frapper si le heros ne bouge pas. Piste non verifiee : BTTask_RunEnemyPattern echoue hors de 60 deg de face et MoveTo ne fait pas pivoter a courte portee
- **Saut du Boss1** : LaunchCharacter calcule avec 490 x temps de vol, qui ignore GravityScale 2.5 -> saut probablement trop court (non mesure) ; meme correctif que le Grand Lapyn (GetGravityZ + freinage en l'air)
- **Grand Lapyn** : pas de son ni de VFX, saut = animation de bond ralentie sans signal au sol ; recette de l'epee niveau 5 a creer (acte 2)
- **Forge** : la recette Sword_01_3 (10 Essence, aucun materiau) ressemble a un reste de test -> a verifier

### MAP-Mantis (24/12/2026)
- **Attaques Mante** (demande de Nico) : AOE eboulement en phase 1, AOE cristaux de mana sortant de terre en phase 2, avec signal au sol -> ENEMY-
- **Placeholders** : arene, porte et couloir en blocs ; squelette en formes simples ; toute la zone en caverne a terme, sortie qui remonte vers un eboulement cote C2b -> MAP- / ART-
- **Cinematique d'effondrement** (fee, chute, decouverte du boss) -> BP_CollapseFloor.PlayCollapse
- **A verifier en jeu** : portee des coups de la Mante a l'echelle 1.4 ; message de la porte actionnee trop tot ; texte du tuto hache
- **Scripts Art/Pipeline/auto/ue/mk_*.py** : attendent encore l'ancien nom L_C2a_VillageExit_Habille

### Radial objets (demande de Nico, 22/12/2026)
- Fait : quantite sur chaque case, texte central agrandi. A discuter : acces direct aux objets (sans passer par les armes), radial verrouille sur une carte de test sans son deblocage -> UI-

### SYS-LevelUp / SYS-FountainTravel / ZoneLevel (22/12/2026)
- **Niveaux acte 1 (27/12)** : rythme non teste en jeu ; C5 (prevu 23-25) a recaler sous le hero attendu (~22) au moment de le peupler -> MAP- / playtest
- **Calibrage** : couts purge et Fragments (Economy_Drops 10) non appliques ; Boss1 donne 500 (doc : ~600) -> SYS-Items / playtest
- **UI_LevelUp / Voyager** : habillage et navigation manette non faits -> UI-GameMenu
- **Magie / Resistance / Vitesse** : a proposer au level up quand elles auront un effet
- **Changement de carte** : voyage limite a la carte courante ; transitions entre cartes a tester -> MAP-
- **Mort a 0 Essence** remplace le drop precedent (regle actuelle) ; mort dans le vide non testee en jeu

### ART-Fontaines (22/12/2026)
- Liseret dore et lumiere discrets en plein jour ; eau stylisee ; fontaine de 1,50 m (plus petite que le heros) -> a juger au playtest
- Corrompue : normale plate et AO retouchee a la main (a refaire si regeneree) ; gemmes violettes absentes ; sommet de la sacree different du concept

### C1 -- reglages restants (a l'oeil, jalons dedies)
- **COMBAT-ArmesTuning** : positions en main et boites de frappe (colonnes DT_Weapons GripOffset / HitBox*, HandGrip_R) avec le modele final du heros ; fenetres ANS_PerfectWindow (0.2 s), reperes de collision des coups lourds et 2HSword (35-55 %), taux de critique -- a refaire si nouvelles animations
- **Restes d'avant SYS-WeaponData** : maillages et reglages de boite dans BP_Weapon_Sword / 2HSword / Axe, colonne DT_Weapons.Mesh non lue, deux branches identiques dans EquipWeapon -> a retirer au prochain jalon armes
- **Lapyn** : pas de son ni de VFX ; equilibrage -> SYS-ZoneLevel
- **Boss1 polish** : Eclats (HomingDuration 0.5 / HomingAcceleration 3000) et Fauche (3.2 s) a affiner a l'oeil
- **Placeholders Boss1** : eclats (cone moteur), animation + VFX de soin, modele de la Pretresse

### COMBAT-Block -- reglages restants
- **AbsorptionBase2H non lue** (pas d'arme 2M) ; reglages de garde dans le composant, pas dans DT_Weapons -> armes 2M / evolutions du bouclier
- **Regeneration de stamina non suspendue pendant la garde** ; **PlayGuardPose absente** (pas de pose de garde) -> ANIM-Pass1-Hero
- **Strafe du lock-on = BS_Unarmed_Strafe** (anims a mains nues, bras droit tenu par le calque d'arme) -> ANIM-Pass1-Hero

### Nettoyage opportuniste (quand on touche le BP)
- **IA_Dodge : LastAxisX/Y jamais remis a zero** au relachement du stick (IA_Move Triggered seulement) -> la roulade peut partir dans la derniere direction tenue
- **Widget du point de lock masque mais conserve** : PC.ReceiveTick (UpdateLockOnRotation) et IA_SwitchTarget testent IsValid(LockOnIndicatorWidgetRef) -> basculer sur bisLockOnActive avant de supprimer le widget
- **HandleBossEvent a renommer HandleEnemyEvent** (BPI_EnemyEvents) : RenameGraph laisse les evenements des implementeurs orphelins -> recreer les evenements de Boss1, Sporgnon, Dardelle
- **BP_Boss1_Shard** -> migrer vers BP_EnemyProjectile_Homing (logique dupliquee)
- **Focus IA garde apres perte d'aggro** (Dardelle revient en regardant le heros) -> ClearFocus dans BTService_CheckAggroDistance
- **Montage de roulade sans OnInterrupted** : si un autre montage la coupe, Is Rolling / bIsInvincible restent a true (les attaques sont desormais bloquees pendant la roulade, risque residuel)

### ART-Nuit (21/12/2026)
- **Props a corriger** : Dalle gravee (2,2 m), RocheMousse / RocheMoyenne (trop grosses, plates), BuissonB (13k tris), ArbreVivantB (pale), flammes Brasero / TorchePied (carte noire -> Niagara) -> ART-PropsPass (fin C3, ne pas traiter avant)
- **Jewel Eater** : museau en bec ; Walk / Run non juges -> retour de Nico
- **Sols** : herbe vive et repetitive, bords nets (decals / transitions) ; chemins et couches : voir MAP-MeshTerrainTest -> ART- sols
- **Mobs sans BP / ABP / AnimNotify** (ChobinHood, Boss2) -> ENEMY-Boss2 ; armes (fouet, arc) importees, non placees -> jalon dedie

### MAP-MeshTerrainTest (21/12/2026)
- **Methode non appliquee a une vraie map** : tester sur une COPIE de L_C2a_VillageExit (Docs/Architecture/MeshTerrain_PCG.md) ; navmesh, collision et echelle des props vs heros non testes (PIE) -> MAP- habillage
- **Reglages a l'oeil** : relief (800 cm), taille des arbres, motif d'herbe en damier, bords francs du terrain -> MAP- / ART- sols
- **Plugins experimentaux** (MeshPartition, MeshTerrainMode, PCGBiomeCore / Sample, PCGMeshPartitionInterop) : surveiller a chaque version ; avertissement editeur Â« transformer pipeline is temporarily disabled Â» non elucide
- **Nettoyage** : supprimer /Game/PCG/PCG_SoM_Test (premier essai) ; L_Test_MeshTerrain est une carte jetable
### MAP-VillageExit-Plaine (22/12/2026, remplace l'habillage du 21/12)
- **Teste par Nico (22/12)** ; report dans la map principale volontairement differe -> MAP-
- **Copie L_C2a_VillageExit_Habille a reporter dans l'original** apres validation (decor, terrain, chemin, barrieres, etiquettes, volumes de navigation) -> MAP-
- **Visuel** : faces grises du greybox (arche, bloc sureleve), damier de l'herbe sur les grandes surfaces -> MAP- / ART- sols
- **~900 StaticMeshActor de decor** : passer en instances si les performances le demandent ; PCG_SoM_Level inutilise -> MAP-
### MAP-VillageExit-Test (21/12/2026)
- **Zone C (niveau haut)** : isolee par la coupure de la rampe ; decider si ses mobs peuvent redescendre -> MAP-
- **Rayon d'agent navmesh** = defaut : a comparer a la capsule des ennemis -> ENEMY-
- **Volumes de navigation et rampe a 23 degres** : a reporter dans l'original avec l'habillage -> MAP-
### SYS-WeaponXP / SYS-ZoneLevel (22/12/2026)
- **SYS-TalentTree (23/12)** : design de UI_WeaponTree a faire avec l'art (demande de Nico) ; manette / clavier non geres ; recette Sword_01_3 PROVISOIRE a remplacer (Boss2) ; 3e coup = coup lourd recycle (epee, hache) -> animations heros ; la page Armes affiche la vitesse sans le bonus de talent ; hache et epee 2M non jouees avec talents
- **FORGE-Draft (23/12)** : PNJ forgeron pose (28/12, BP_NPC_Forgeron) ; UI_Forge a refaire avec l'art (images, evolutions visibles, animations) -> UI-
- **Hache forgee decalee de 16 cm** : GripOffset 16 de Axe_01 applique au mesh N2 (origine au bas du manche) -> mettre 0 pour le niveau forge ; rotation / placement des armes en main -> COMBAT-ArmesTuning
- **Forge** : multiplicateur x1.1 provisoire ; recette niveau 3 a creer avec les mobs de C2b
- **Bouton "Charger la derniere sauvegarde"** : outil de test, a garder ou retirer du jeu final ; manette non testee -> UI-GameMenu
- **DT_WeaponXPMult** : une ligne par nouvelle arme (sinon multiplicateur non garanti) -> chaque jalon d'arme
- **Niveaux de zone** : mobs aux nouveaux niveaux non joues ; mini-boss (niveau 4) hors script -> MAP-
### C2 et plus
- **Mort du heros contre un mur** (ANIM-Pass1-Tech 23/12) : le corps traverse le decor (~1.2-1.8 m, capsule immobile) ; piste : dans HC.Die, trace ~1.8 m dans le sens de la chute et jouer l'autre si bloque ; couloir etroit = 3e anim d'affaissement ou ragdoll -> avant la premiere zone interieure (chateau, grotte)
- **BP_StatusEffectComponent** -> SYS-StatusEffects (C2, Phase 1)
- **HUD Designer : TextBlock_Essence et CorruptionBar hors Overlay/SizeBox standard** -> UI-HUDPolish (C4)
- **Composants d'armes niv 7-9** (sources, noms, quantites ; niv 9 = Arme Mana limite, lie au lore) -> sessions lore actes 3-4
- **Quetes de communion par deite** (contenu) -> SESSION-ZonesA2+
- **Mob porteur Essence** -> SYS-EssenceMana-Full (C2a)
- **Persistance DS (20/12/2026)** : brancher GameMode.AutoSave sur les coffres, mini-boss dedie, murs illusoires, raccourcis magiques ; drops d'objets des ennemis non persistes si on quitte (Essence : fait, SYS-EssenceDrop 21/12/2026) ; ne pas brancher AddItem tel quel (BeginPlay avant LoadData) ; BP_Weapon / ComboManager : arme equipee conservee a la mort (plus de rechargement)
- **Minimap** (idee de Nico, 20/12/2026) : systeme de minimap pour se reperer dans les zones en boucle -> jalon HUD- a concevoir (SceneCapture ortho ou carte dessinee, fontaines/raccourcis decouverts) ; a poser avant le habillage des cartes C2
- **Raccourcis (SYS-Shortcuts)** : echelle (BP_Shortcut_Ladder, inutilisee sur C2a habillee, pas d'animation de grimpe -> ANIM) ; eboulis greybox (pente en cubes, chute sans son ni poussiere -> ART / AUDIO) ; ascenseur a faire si besoin ; mesh de la porte = cube greybox a remplacer par l'art ; message de verrouillage = UI_TutorialMessage (banniere) a revoir avec UI-HUDPolish ; cycle Continue (save disque) a confirmer sur une vraie zone
- **Ascenseurs (SYS-ShortcutLift, 25/12/2026)** : barrieres visibles de station, levees quand la plateforme est absente et baissees quand elle est la (design dedie, demande de Nico) ; aujourd'hui bloqueurs invisibles. Plateforme / cable / montants en blocs, pas de son ; R3 ne demande pas encore la manivelle d'Alpha ; non testes : mort en trajet, Continue ; 28/12 : station basse R3 deplacee dans SL_C2b seulement (continent.py l'ecraserait) ; chute de nacelle = mort a valider par Nico ; pas de degats de chute ailleurs ; ascenseurs mines / cendres non retestes
- **L_C2_Region / greybox C2b (MAP-Mountain, 25/12/2026)** : materiaux montagne / falaises / prairie a rendre coherents (session design) ; a valider en jeu : porte apres la Mante (dont save avec Mante morte), montee, camera sur les corniches, sauvegarde / mort / fontaines, ascenseurs ; L_C2a_VillageExit toujours canonique ; arene Boss2 sans plafond ni combat (ENEMY-Boss2) ; coffres en blocs ; depuis le levier de R1 on peut tomber dans le ravin ; Zones_C2b_Plan.svg = ancien trace
- **ENEMY-Mountain (25/12/2026)** : Loup alpha non fait (un Loup niveau 6 en tient lieu) ; stats / butin provisoires, icones des 3 materiaux provisoires, butin non verifie en jeu ; pas de son ni d'effet ; harcelement en cercle du loup -> ENEMY-AI-Pass1
- **Nettoyage du heros apres COMBAT-MovementFeel** (19/12/2026) : variables du saut mural / double saut inutilisees (Wall Jump *, Has Wall Jumped, Has Double Jumped, Delay Between Wall Jumps) a supprimer ; distances reelles (roulade ~3.3 m estimee, vitesses) a mesurer en PIE puis reporter dans Level_Design_DS.md ; fonction ShadowDash a creer (Eveil) avec version courte du dash aerien (~3-4 m) ; timers de sprint vises sur GetPlayerCharacter(0), acceptable en solo ; ressenti final lie a ANIM-Pass1-Hero
- **2HSword_01** : plus donnee au depart, mecanisme de deblocage a definir (ramassage, quete ou forge)
- **GameMode.CollectSaveData** : `CurrentSlotName = SaveSlotName` de la save neuve ; sans danger (defaut "Slot_1") mais fragile quand les 3 slots arriveront
- **MAGIC-TreeModule** -> C2b, sur le systeme generique SYS-TalentTree
- **Invite d'interaction (UI-InteractPrompt)** : IA_Interact sans bouton manette ; style / icone de touche -> UI-HUDPolish ; doublon inutilise Content/Systems/BPI_Interactable (le bon est Systems/BPI/) a supprimer
- **Bonus coup parfait en variables ComboManager** (PerfectHitPlayRate / PerfectHitDamageMultiplier) -> stats + arbres de talents d'armes (SYS-TalentTree / FORGE-Draft, C2b)

### UI-GameMenu -- reglages restants
- **Volume** : option absente, pas de mix audio dans le projet -> AUDIO-
- **Deite du jour** : texte provisoire sur l'accueil -> lore a fixer (Magic_Progression.md / Lore)
- **Pages Armes / Magie** : placeholders caches par DT_GameMenuPages -> SYS-WeaponXP / SYS-TalentTree (debloquer Menu_Weapons / Menu_Magic) ; page Stats = doublon de l'accueil, a detailler
- **Habillage** : texture de parchemin, onglets plus grands / espaces, separateur, police -> UI-HUDPolish / UI-Full (C4)
- **Tests manquants** : focus manette (stick + A), retour de camera dans un couloir etroit, rouvrir pendant la fermeture
- **IMC_Menu** : reste du template TPS (Jump / Move / Look), utilise par le menu de fontaine -> a nettoyer
- **Radial / quickslots** : ValidateSelectedWeapon inutilisee (a supprimer) ; ancien champ SaveGame.Quickslots a retirer une fois les saves converties ; sens de Z/S dans IMC_Radial non verifie ; icones d'ecoles / sorts -> ART-MagicIcons ; assignation depuis le radial et 2e page (Fl. Bas) -> C2
- **Raccourcis (UI-QuickslotAssign)** : Retour manette (B) dans le panneau de choix ferme tout le menu (devrait revenir aux slots) ; libelles bruts (Up / Left / Right) et habillage -> UI-HUDPolish ; page Raccourcis a 3 slots codes en dur (ajouter des UI_QuickslotRow pour la 2e page) ; cube BP_Debug_UnlockDeity (BeginPlay) a retirer ; pages Objets / Magie : bande des raccourcis non faite (la page Raccourcis la remplace)
- **Items : valeurs provisoires** (soin Bonbon 30 / Noix 70, prix, taux de DT_EnemyDrops, noms, icones placeholder) -> SESSION-Economie / Lore / ART
- **Refill fontaine** seulement sur "Se reposer" (pas a l'activation) ; refill, bouton Inventaire de la fontaine et plafond 5/5 non testes en PIE
- **Consommables** : Miel / Plante = lignes DT_Item a ajouter (C2b) ; 2e page de raccourcis (Fl. Bas) -> jalon dedie ; aucun retour visuel si l'objet est utilise hors raccourci (radial / menu) avant la fin de l'usage
- **Bestiaire (ART-Bestiaire, 20/12/2026)** : BP / ABP d'ennemis et AnimNotify restants (cle `evenements` des `anims_*.json`) -> ENEMY-Boss2 ; mort de la Chauvesouris (l'acteur doit tomber, gravite via BP_FlyingComponent) et de la Taupe (passe sous z = 0, dissolution) ; fiches d'animation a valider par Nico ; Kid Goblin, baton et animations de la Pretresse ; mort du Blob / etirement p99,9 du Blob Death (2,36) tolere
| Particules des etats (NS_Status_Poison...) + pulsation de la teinte, pastilles Burn / Haste ennemies | SYS-StatusEffects | Ouvert (20/12/2026) |

### MUS- / ACE-Step (evaluation 20/12/2026)
- **Mixage irregulier** (basses, trous, notes inadaptees) : themes generes = maquettes ; montage / normalisation avant integration -> MUS-
- **Leitmotif** (version sombre -> « paix retrouvee ») : tester le template m2m ACE-Step ou ecrire le motif a la main -> MUS-

## Bestiaire cendre / sable (26/12/2026)
- **Placeholders** : non verifies en jeu (degats, reaction aux coups, mort, butin) ; bombes et AOE de l'Artificier et du drone, explosion de la Calebrasille, sons, emissif, equilibrage non faits ; cape de l'Artificier qui peut tirer ; bombe importee non utilisee -> ENEMY- / ART-

## Acte 1 (25/12/2026)
- Le heros peut encore lancer les sorts de Lumina : a retirer / reserver a la Pretresse (acte 1)
- Niveaux 11-25 : valeurs de depart, a equilibrer avec l'economie d'Essence (mobs, forge)
- Gardien et Jewel sans BP ; portes non verrouillees (arene -> tunnel) ou scellees (sortie ouest, RequiredBossID Boss_Jewel)
- LogRenderer "[VSM] Non-Nanite Marking Job Queue overflow" sur L_C2_Region (25/12) : perf seulement ; greybox sans Nanite + lumieres a ombres -> couper les ombres des lumieres greybox ou Nanite au moment de l'habillage

- **L_Monde_Acte1 (MAP-Acte1, 26/12/2026)** : pas teste en jeu ; tout le monde charge en meme temps (streaming par region + sauvegarde = SYS a designer) ; biomes en bandes, tuilage visible, lumiere unique (design) ; rochers parfois mal assis ; cartes Test greybox / habille devenues inutiles (a supprimer)
- **C4a reduit (27/12)** : pas teste ; C4b se joue avec des niveaux plus bas qu'avant (ajuster apres test) ; trois ombres rondes sans cause trouvee sur le belvedere ; une sauvegarde reposee a une fontaine de C4 / C5 pointe vers l'ancien emplacement
- **Souterrains + sortie montagne (27/12)** : pas testes en jeu par Nico ; pentes a retravailler, falaises voisines a textures etirees ; salle du Jewel uniforme ; porte de sortie ouest a resceller quand le Jewel aura son BP
- **Mante + sortie C2b (27/12)** : valide a l'oeil, combat et parcours pas joues en PIE ; murs invisibles au pied de la butte qui suivent encore en partie l'ancienne falaise ; paroi a aspect "briques" (matiere de falaise a faire) ; rochers de la bouche repetitifs -> session design

## Heros et cinematiques (30/12/2026)
- Tenue : bande brune au bas du dos quand le heros se penche (chemise trop courte) -> prochaine version du heros
- Pretresse en gris sombre dans la chute de la fontaine (cause non verifiee)
- Outils/organique_mante.py : ancien volume d'exposition et pas de lumieres en sortie de boyau ; le relancer ecraserait la correction

## PNJ V2 et tenue du heros (31/12/2026)

- Pretresse / Forgeron / Artificier `_V2` refuses (visages, bottes, bords) : a refaire selon le standard complet, un pilote d'abord (ART_Pipeline.md, "Erreurs a ne pas refaire") ; baton de la Pretresse non fait ; dossiers `_V2` (et `Art/Source/*/v2`) locaux, non commites, supprimables
- Heros "Tenue2" (SK_Hero, valide Nico le 31/12) : revers taches, bord blanc a l'avant-bras, bas de chemise irregulier

## MAP-Mines (31/12/2026)
- **L_Test_Puits** : greybox sans fontaine ni Jewel (R3 non testable) ; R2 ouvert sans muret aux stations ; integration dans L_Monde_Acte1 a faire (remplace les mines actuelles)
- **Forge** : la recette liee au Jewel cite encore le javelot -> fouet ; fouet sans attaques -> jalon armes
