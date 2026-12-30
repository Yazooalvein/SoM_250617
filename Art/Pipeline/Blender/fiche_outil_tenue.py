# Ajoute la tenue (decor non modifiable) dans le .blend de l'Outil Greffe. blender -b Hero_fiche_outil.blend -P ... -- Hero_tenue.blend
import bpy, sys
src = sys.argv[sys.argv.index('--') + 1]
with bpy.data.libraries.load(src) as (a, b): b.objects = [n for n in a.objects]
for o in b.objects:
    if o is None or o.type != 'MESH' or o.name.startswith('SK_Hero'): continue
    bpy.context.scene.collection.objects.link(o)
    for m in [m for m in o.modifiers if m.type == 'ARMATURE']: o.modifiers.remove(m)
    o.parent = None
    for v in o.data.vertices: v.co.z -= 0.003        # repere du rig -> repere de la greffe
    o.hide_select = True
for x in list(bpy.data.objects):
    if x.type == 'ARMATURE' and x.users_scene == (): bpy.data.objects.remove(x)
bpy.ops.file.pack_all(); bpy.ops.wm.save_mainfile()
print('TENUE AJOUTEE', len([o for o in bpy.data.objects if o.hide_select]))
