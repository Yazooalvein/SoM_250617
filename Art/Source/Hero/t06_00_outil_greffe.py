# Hero -- outil "Greffe Heros" : placer la tete dans le col a la main, en direct, puis valider.
# Lance par Outil_Greffe.bat : blender <SK_Hero_T06_outil_greffe.blend> --python t06_00_outil_greffe.py -- <greffe_hero.json>
# Le .blend de l'outil est prepare par t06_01_assemblage_col.py (variable HERO_GREFFE_PREP) : tete parentee a "Greffe_Pivot" (menton).
# Valider ecrit greffe_hero.json ; t06_01 le relit et la chaine (nettoyage, squelette, skin, export, UE) se relance sans retouche.
import bpy, json, math, os, sys, datetime
from mathutils import Vector, Euler

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
JSON_PATH = ARGS[0] if ARGS else os.path.join(os.path.dirname(bpy.data.filepath), "greffe_hero.json")
CLES = ("lateral_cm", "avance_cm", "hauteur_cm", "echelle", "incl_avant_deg", "incl_laterale_deg")


def pivot():
    return bpy.data.objects.get("Greffe_Pivot")


def appliquer(self=None, context=None):
    sc = bpy.context.scene; p = pivot()
    if p is None:
        return
    p0 = Vector(p["p0"]); cm = p["cm"]
    p.location = p0 + Vector((sc.greffe_lateral_cm * cm, -sc.greffe_avance_cm * cm, sc.greffe_hauteur_cm * cm))
    p.rotation_mode = 'XYZ'
    p.rotation_euler = Euler((math.radians(sc.greffe_incl_avant_deg), math.radians(sc.greffe_incl_laterale_deg), 0))
    p.scale = (sc.greffe_echelle,) * 3


def vue_3d():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == 'VIEW_3D':
                return area, area.spaces.active
    return None, None


VUES = {  # nom : (rotation de vue en degres, distance en fraction de la hauteur, cadrage buste)
    "FACE": ((90, 0, 0), 0.30, True), "TROIS_QUARTS": ((82, 0, 35), 0.30, True),
    "PROFIL": ((90, 0, 90), 0.30, True), "DOS": ((90, 0, 180), 0.30, True),
    "DESSUS": ((35, 0, 20), 0.30, True), "ENTIER": ((88, 0, 20), 1.35, False),
}


class GREFFE_OT_vue(bpy.types.Operator):
    bl_idname = "greffe.vue"; bl_label = "Vue"; bl_description = "Placer la camera de travail"
    vue: bpy.props.StringProperty(default="FACE")

    def execute(self, context):
        area, sp = vue_3d()
        corps = bpy.data.objects.get("SK_Hero_Corps"); p = pivot()
        if not area or not corps or not p:
            return {'CANCELLED'}
        rot, dist, buste = VUES[self.vue]
        h = corps.dimensions.z
        r3 = sp.region_3d
        r3.view_perspective = 'PERSP'
        r3.view_rotation = Euler([math.radians(a) for a in rot]).to_quaternion()
        cible = p.matrix_world.translation + Vector((0, 0, 0.06 * h)) if buste else Vector((0, 0, h / 2))
        r3.view_location = cible
        r3.view_distance = dist * h
        return {'FINISHED'}


class GREFFE_OT_reinit(bpy.types.Operator):
    bl_idname = "greffe.reinit"; bl_label = "Revenir au placement automatique"

    def execute(self, context):
        sc = context.scene
        sc.greffe_lateral_cm = sc.greffe_avance_cm = sc.greffe_hauteur_cm = 0.0
        sc.greffe_incl_avant_deg = sc.greffe_incl_laterale_deg = 0.0
        sc.greffe_echelle = 1.0
        return {'FINISHED'}


class GREFFE_OT_valider(bpy.types.Operator):
    bl_idname = "greffe.valider"; bl_label = "Valider le placement"
    bl_description = "Enregistre le reglage dans greffe_hero.json pour la chaine automatique"

    def execute(self, context):
        sc = context.scene
        data = {k: round(float(getattr(sc, "greffe_" + k)), 3) for k in CLES}
        data["valide_le"] = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        self.report({'INFO'}, "Placement enregistre : " + JSON_PATH)
        return {'FINISHED'}


class GREFFE_PT_panneau(bpy.types.Panel):
    bl_label = "Greffe Heros"; bl_space_type = 'VIEW_3D'; bl_region_type = 'UI'; bl_category = "Greffe"

    def draw(self, context):
        sc = context.scene; L = self.layout
        if pivot() is None:
            L.label(text="Fichier de l'outil introuvable (pas de Greffe_Pivot)", icon='ERROR'); return
        b = L.box(); b.label(text="Position de la tete (cm)")
        b.prop(sc, "greffe_hauteur_cm"); b.prop(sc, "greffe_avance_cm"); b.prop(sc, "greffe_lateral_cm")
        b = L.box(); b.label(text="Taille et inclinaison")
        b.prop(sc, "greffe_echelle"); b.prop(sc, "greffe_incl_avant_deg"); b.prop(sc, "greffe_incl_laterale_deg")
        b = L.box(); b.label(text="Vues")
        g = b.grid_flow(columns=3, align=True)
        for nom, txt in (("FACE", "Face"), ("TROIS_QUARTS", "3/4"), ("PROFIL", "Profil"), ("DOS", "Dos"), ("DESSUS", "Dessus"), ("ENTIER", "Entier")):
            g.operator("greffe.vue", text=txt).vue = nom
        L.separator()
        L.operator("greffe.reinit", icon='LOOP_BACK')
        L.operator("greffe.valider", icon='CHECKMARK')
        L.label(text="Le cou est resserre dans le col apres validation", icon='INFO')


PROPS = {
    "greffe_hauteur_cm": bpy.props.FloatProperty(name="Hauteur (+ = monte)", default=0.0, min=-8, max=8, step=10, precision=1, update=appliquer),
    "greffe_avance_cm": bpy.props.FloatProperty(name="Avance (+ = vers l'avant)", default=0.0, min=-8, max=8, step=10, precision=1, update=appliquer),
    "greffe_lateral_cm": bpy.props.FloatProperty(name="Lateral (+ = gauche du perso)", default=0.0, min=-5, max=5, step=10, precision=1, update=appliquer),
    "greffe_echelle": bpy.props.FloatProperty(name="Echelle", default=1.0, min=0.75, max=1.3, step=1, precision=3, update=appliquer),
    "greffe_incl_avant_deg": bpy.props.FloatProperty(name="Inclinaison avant (deg)", default=0.0, min=-25, max=25, step=50, precision=1, update=appliquer),
    "greffe_incl_laterale_deg": bpy.props.FloatProperty(name="Inclinaison laterale (deg)", default=0.0, min=-20, max=20, step=50, precision=1, update=appliquer),
}
CLASSES = (GREFFE_OT_vue, GREFFE_OT_reinit, GREFFE_OT_valider, GREFFE_PT_panneau)


def demarrage():
    # reprend le dernier reglage valide
    sc = bpy.context.scene
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, encoding="utf-8") as f:
            d = json.load(f)
        for k in CLES:
            if k in d:
                setattr(sc, "greffe_" + k, float(d[k]))
    appliquer()
    area, sp = vue_3d()
    if sp:
        sp.shading.type = 'MATERIAL'      # textures visibles
        sp.show_region_ui = True          # panneau lateral (onglet Greffe)
        with bpy.context.temp_override(window=bpy.context.window_manager.windows[0], area=area):
            bpy.ops.greffe.vue(vue="TROIS_QUARTS")
    return None


for k, v in PROPS.items():
    setattr(bpy.types.Scene, k, v)
for c in CLASSES:
    bpy.utils.register_class(c)
bpy.app.timers.register(demarrage, first_interval=0.5)
