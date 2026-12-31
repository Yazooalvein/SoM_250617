"""ENEMY-Jewel -- mise en place du boss dans l'antre de la carte ouverte (L_Puits_Organique). Relancable.

A relancer apres organique_puits.py (qui recree la carte), puis 'RebuildNavigation' et sauvegarde.
"""
import math
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eal = unreal.EditorAssetLibrary
V = unreal.Vector
BOSS = '/Game/Characters/Enemies/Boss/'

ETIQUETTES = ('Boss_Jewel', 'Arene_Jewel', 'Fontaine_Antre', 'Colosse_Sorti', 'Lanterne_Colosse',
              'Lanterne_Colosse_Feu')


def pt(t, r, z):
    a = math.radians(t)
    return V(r * math.cos(a), r * math.sin(a), z)


for a in list(eas.get_all_level_actors()):
    if a.get_actor_label() in ETIQUETTES + ('Futur_Jewel',):
        eas.destroy_actor(a)


def poser(classe, loc, label, dossier='Gameplay/Boss', yaw=0.0):
    a = eas.spawn_actor_from_class(classe, loc, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(dossier)
    return a


def prop(nom, loc, hauteur, label, etiquette, yaw=0.0):
    sm = unreal.load_asset('/Game/Art/_V2/Props/SM_Prop_%s_V2' % nom)
    bb = sm.get_bounding_box()
    k = hauteur / (bb.max.z - bb.min.z)
    a = eas.spawn_actor_from_object(sm, V(loc.x, loc.y, loc.z - bb.min.z * k), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_scale3d(V(k, k, k))
    a.static_mesh_component.set_collision_profile_name('NoCollision')
    a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    a.set_actor_hidden_in_game(True)
    a.tags = [etiquette]
    a.set_actor_label(label)
    a.set_folder_path('Gameplay/Boss')
    return a


# le Jewel est pose au centre : il y prend ses reperes puis se cache sous la montagne
boss = poser(eal.load_blueprint_class(BOSS + 'BP_Boss_Jewel'), V(0, 0, 262), 'Boss_Jewel', yaw=90.0)
decl = poser(eal.load_blueprint_class(BOSS + 'BP_BossArenaTrigger'), V(0, 950, 150), 'Arene_Jewel')
decl.set_actor_scale3d(V(4.0, 4.0, 2.0))
decl.set_editor_property('Boss', boss)

fontaine = poser(eal.load_blueprint_class('/Game/Systems/Save/BP_Fountain_Actor'), pt(202, 1450, 0), 'Fontaine_Antre',
                 yaw=22.0)
for c in fontaine.get_components_by_class(unreal.ActorComponent):
    if 'FountainComponent' in c.get_class().get_name():
        c.set_editor_property('FountainID', 'Fountain_Puits_Antre')
fontaine.set_editor_property('RequiredBossID', 'Boss_Jewel')
fontaine.set_editor_property('bShowWhileLocked', True)

# figurants (le Colosse n'a pas encore de modele : statue en attendant)
prop('StatueUsee', pt(15, 1560, 0), 380.0, 'Colosse_Sorti', 'ColosseSorti', yaw=195.0)
prop('Brasero', V(0, 0, 0), 220.0, 'Lanterne_Colosse', 'LanterneColosse')
feu = poser(unreal.PointLight, V(0, 0, 420), 'Lanterne_Colosse_Feu')
c = feu.point_light_component
c.set_editor_property('intensity', 250000.0)
c.set_editor_property('attenuation_radius', 2200.0)
c.set_editor_property('cast_shadows', False)
c.set_light_color(unreal.LinearColor(1.0, 0.65, 0.35, 1))
c.set_mobility(unreal.ComponentMobility.MOVABLE)
feu.set_actor_hidden_in_game(True)
feu.tags = ['LanterneColosse']

# lumieres que le Jewel brise en phase 3 (tout le bas du puits)
n = 0
for a in eas.get_all_level_actors():
    if isinstance(a, (unreal.PointLight, unreal.SpotLight)) and a != feu and a.get_actor_location().z < 2600:
        a.tags = ['LumiereAntre']
        a.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        n += 1
les.save_current_level()
RESULT = {'lumieres_antre': n}
