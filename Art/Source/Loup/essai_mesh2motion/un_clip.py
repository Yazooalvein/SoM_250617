# blender -b export/SK_Loup_M2M_T12.blend -P un_clip.py -- NomAction sortie.blend  (ne garde qu'une action)
import bpy, sys
nom, out = sys.argv[sys.argv.index('--') + 1:]
for a in list(bpy.data.actions):
    if a.name != nom: bpy.data.actions.remove(a)
sc = bpy.context.scene; a = bpy.data.actions[nom]
sc.frame_start, sc.frame_end = (int(v) for v in a.frame_range)
print('GARDE', [x.name for x in bpy.data.actions], sc.frame_start, sc.frame_end)
bpy.ops.wm.save_as_mainfile(filepath=out)
