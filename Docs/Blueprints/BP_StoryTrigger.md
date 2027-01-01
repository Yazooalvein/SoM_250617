# BP_StoryTrigger -- Snapshot (01/01/2027, NAR-Colosse)

**Path :** /Game/Systems/Story/BP_StoryTrigger (Actor) ; secousse BP_CS_Grondement
**Role :** zone d'evenement narratif jouee une seule fois (texte, secousse et poussiere en option).

- Composant : Zone (BoxComponent, Trigger, 400 x 400 x 260)
- Variables d'instance : EventID (Name, unique), Texte (Text), bSecousse, BossInterdit (ne joue pas si ce boss est vaincu)
- ActorBeginOverlap (heros) : WorldState.IsFeatureUnlocked(EventID) sinon UnlockFeature, UI_TutorialMessage, secousse + NS_Hit_Stone, GameMode.AutoSave

**Persistance :** EventID range dans WorldState.UnlockedFeatures. **Genere par :** Outils/recit_colosse.py (relancable).
