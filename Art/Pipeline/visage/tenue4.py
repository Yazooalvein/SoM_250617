# Tenue 3 + traits nets du visage (essai_visage) -> FBX cm, Tenue4
import bpy, math, shutil
from mathutils import Matrix, Vector
V3='C:/AI/Blender/Hero_corps/v3/export/'; D='C:/AI/Blender/Hero_corps/v4/export/'; E='C:/AI/Blender/Hero_corps/essai_visage/'
bpy.ops.wm.open_mainfile(filepath=V3+'Hero_final.blend')
sc=bpy.context.scene
arm=next(o for o in sc.objects if o.type=='ARMATURE')
body=max((o for o in sc.objects if o.type=='MESH'), key=lambda o:len(o.data.vertices))
print('avant: meshes',[o.name for o in sc.objects if o.type=='MESH'],'haut',max((body.matrix_world@v.co).z for v in body.data.vertices))
with bpy.data.libraries.load(E+'essai_visage.blend') as (src,dst):
    dst.objects=[n for n in src.objects if n.split('.')[0] in ('sclere','bord_iris','iris','pupille','reflet','cil','bas','sourcil','cicatrice1','cicatrice2','bouche','sous_levre')]
traits=dst.objects
cols=[]
for o in traits:
    c=o.data.materials[0].name.split('.')[0]
    if c not in cols: cols.append(c)
# palette : une case de 16 px par couleur, sur une grille 4x4
img=bpy.data.images.new('T_Hero_Tenue4_Traits',64,64,alpha=True); px=[0.0]*(64*64*4)
for k,c in enumerate(cols):
    rgb=[int(c[i:i+2],16)/255 for i in (1,3,5)]
    for y in range(16):
        for x in range(16):
            j=((k//4*16+y)*64+k%4*16+x)*4; px[j:j+4]=rgb+[1.0]
img.pixels[:]=px; img.filepath_raw=D+'T_Hero_Tenue4_Traits.png'; img.file_format='PNG'; img.save()
m=bpy.data.materials.new('traits'); m.use_nodes=True
t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img
m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
uvname=body.data.uv_layers.active.name
for o in traits:
    sc.collection.objects.link(o)
    me=o.data; k=cols.index(me.materials[0].name.split('.')[0])
    uv=me.uv_layers.new(name=uvname)
    for l in uv.data: l.uv=((k%4+0.5)/4,(k//4+0.5)/4)
    me.materials.clear(); me.materials.append(m)
    for p in me.polygons:
        if p.normal.y>0: p.flip()   # UE n'affiche qu'une face
    g=o.vertex_groups.new(name='head'); g.add(range(len(me.vertices)),1.0,'REPLACE')
assert 'head' in arm.data.bones
bpy.ops.object.select_all(action='DESELECT')
for o in traits+[body]: o.select_set(True)
bpy.context.view_layer.objects.active=body
bpy.ops.object.join()
tris=sum(len(p.vertices)-2 for p in body.data.polygons)
print('triangles',tris,'materiaux',[s.name for s in body.data.materials],'groupe head',body.vertex_groups.get('head') is not None)
bpy.ops.wm.save_as_mainfile(filepath=D+'Hero_tenue4.blend')
sc.unit_settings.scale_length=0.01
objs=[o for o in sc.objects if o.type in ('ARMATURE','MESH')]
bpy.ops.object.select_all(action='DESELECT')
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active=arm
for o in objs:
    mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=Matrix.Scale(100,4)@mw
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
for o in objs:
    if o.type=='MESH': o.parent=arm
bpy.ops.export_scene.fbx(filepath=D+'SK_Hero_Tenue4.fbx',use_selection=True,object_types={'ARMATURE','MESH'},
    add_leaf_bones=False,mesh_smooth_type='FACE',apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Z',axis_up='Y',bake_anim=False)
shutil.copy(E+'T_visage_BC.png',D+'T_Hero_Tenue4_BC.png')
print('FBX fait')
