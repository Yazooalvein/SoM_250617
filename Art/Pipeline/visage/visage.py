import bpy, bmesh, math, json, sys, subprocess
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=r"C:/AI/Blender/Hero_corps/essai_visage/"; OLD=r"C:/AI/Blender/Hero_corps/v3/export/"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=OLD+"SK_Hero_Tenue3.fbx")
head=[o for o in bpy.context.scene.objects if o.type=="MESH"][0]
MW=head.matrix_world.copy()
V=[MW@v.co for v in head.data.vertices]
TOP=max(p.z for p in V)
K=0.0002
def W(px,py): return ((px-500)*K, TOP-0.16+(500-py)*K)   # pixels du gros plan face_flat.png -> monde (x, z)
head.data.calc_loop_triangles()
uvl=head.data.uv_layers.active.data
tris=[(list(t.vertices),[tuple(uvl[l].uv) for l in t.loops]) for t in head.data.loop_triangles]

# 1. effacer les anciens traits sur une copie de la texture
zones={"yeux_g":(225,440,455,585),"yeux_d":(545,440,775,585),"cicatrice":(630,600,880,790)}
dump=[]
for ids,uv in tris:
    p=[V[i] for i in ids]; c=(p[0]+p[1]+p[2])/3
    if c.y>-0.02: continue
    for name,(a,b,cc,d) in zones.items():
        x0,z1=W(a,b); x1,z0=W(cc,d)
        if x0<c.x<x1 and z0<c.z<z1: dump.append([name,uv])
json.dump(dump,open(D+"zones.json","w"))
import numpy as np
src=bpy.data.images.load(OLD+"T_Hero_Tenue3_BC.png"); w,h=src.size
A=np.array(src.pixels[:],dtype=np.float32).reshape(h,w,4)
masks={}
for name,uv in dump:   # rasterisation des triangles UV (ligne 0 = bas de l'image)
    m=masks.setdefault(name,np.zeros((h,w),bool))
    p=np.array([[u%1*(w-1),v%1*(h-1)] for u,v in uv])
    x0,y0=np.floor(p.min(0)).astype(int); x1,y1=np.ceil(p.max(0)).astype(int)
    if x1-x0>200 or y1-y0>200: continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
    e=[(p[(i+1)%3,0]-p[i,0])*(Y-p[i,1])-(p[(i+1)%3,1]-p[i,1])*(X-p[i,0]) for i in range(3)]
    ins=((e[0]>=-1)&(e[1]>=-1)&(e[2]>=-1))|((e[0]<=1)&(e[1]<=1)&(e[2]<=1))
    m[Y[ins],X[ins]]=True
rgb=A[:,:,:3]
for name,m in masks.items():
    L=rgb@np.array([0.3,0.6,0.1]); mx=rgb.max(2); sat=(mx-rgb.min(2))/np.maximum(mx,1e-5)
    peau=m&(mx>0.67)&(sat>0.23)&(rgb[:,:,0]>rgb[:,:,1])&(rgb[:,:,1]>rgb[:,:,2])
    if peau.sum()<20: continue
    ref=np.median(L[peau])
    bad=m&(L<ref-0.07) if name=="cicatrice" else m&((sat<0.23)|(L<ref-0.16))
    for ax in (0,1):
        bad=bad|np.roll(bad,1,ax)|np.roll(bad,-1,ax)
    n=int(bad.sum()); ton=np.median(rgb[peau],axis=0)
    rgb[bad]=ton
    for it in range(60):   # diffusion depuis la peau voisine
        moy=(np.roll(rgb,1,0)+np.roll(rgb,-1,0)+np.roll(rgb,1,1)+np.roll(rgb,-1,1))/4
        rgb[bad]=moy[bad]
    print(name,n,"px")
def teinte(uv):
    u=sum(q[0] for q in uv)/3; v=sum(q[1] for q in uv)/3
    return rgb[int(v%1*(h-1)),int(u%1*(w-1))]
side=np.zeros((h,w),bool)
for ids,uv in tris:
    p=[V[i] for i in ids]; c=(p[0]+p[1]+p[2])/3
    if not (0.028<abs(c.x)<0.095 and TOP-0.245<c.z<TOP-0.135 and c.y<0.05): continue
    if teinte(uv)@np.array([0.3,0.6,0.1])<0.40: continue
    p2=np.array([[u%1*(w-1),v%1*(h-1)] for u,v in uv])
    x0,y0=np.floor(p2.min(0)).astype(int); x1,y1=np.ceil(p2.max(0)).astype(int)
    if x1-x0>200 or y1-y0>200: continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
    e=[(p2[(i+1)%3,0]-p2[i,0])*(Y-p2[i,1])-(p2[(i+1)%3,1]-p2[i,1])*(X-p2[i,0]) for i in range(3)]
    ins=((e[0]>=-1)&(e[1]>=-1)&(e[2]>=-1))|((e[0]<=1)&(e[1]<=1)&(e[2]<=1))
    side[Y[ins],X[ins]]=True
L=rgb@np.array([0.3,0.6,0.1])
peau=side&(L>0.5)
bad=side&(L<np.median(L[peau])-0.10)
for ax in (0,1): bad=bad|np.roll(bad,1,ax)|np.roll(bad,-1,ax)
rgb[bad]=np.median(rgb[peau],axis=0)
for it in range(80):
    moy=(np.roll(rgb,1,0)+np.roll(rgb,-1,0)+np.roll(rgb,1,1)+np.roll(rgb,-1,1))/4
    rgb[bad]=moy[bad]
print("cotes",int(bad.sum()),"px")
out=bpy.data.images.new("v",w,h,alpha=True); out.pixels[:]=A.ravel()
out.filepath_raw=D+"T_visage_BC.png"; out.file_format="PNG"; out.save()

# 2. profondeur du visage (sans les meches)
img=bpy.data.images.load(D+"T_visage_BC.png"); w,h=img.size; px=list(img.pixels)
def col(u,v):
    i=(int(v%1*(h-1))*w+int(u%1*(w-1)))*4; return px[i],px[i+1],px[i+2]
skin=[]
for ids,uv in tris:
    r,g,b=col(sum(q[0] for q in uv)/3,sum(q[1] for q in uv)/3)
    if 0.3*r+0.6*g+0.1*b>0.47: skin.append(ids)
T_skin=BVHTree.FromPolygons(V,skin); T_all=BVHTree.FromPolygons(V,[t[0] for t in tris])
def ray(T,x,z):
    h_=T.ray_cast(Vector((x,-0.5,z)),Vector((0,1,0)),1.0)[0]; return None if h_ is None else h_.y
S=0.001; NX=161; NZ=181; X0=-0.08; Z0=TOP-0.28
G=[[ray(T_skin,X0+i*S,Z0+j*S) for i in range(NX)] for j in range(NZ)]
def med(a): a=sorted(a); return a[len(a)//2]
ref=med([G[j][i] for j in range(60,150) for i in range(55,106) if G[j][i] is not None])
for j in range(NZ):
    for i in range(NX):
        if G[j][i] is not None and G[j][i]>ref+0.03: G[j][i]=None
for it in range(3):   # rejet des trous et des sauts
    H=[r[:] for r in G]
    for j in range(NZ):
        for i in range(NX):
            n=[G[b][a] for b in range(max(0,j-5),min(NZ,j+6),2) for a in range(max(0,i-5),min(NX,i+6),2) if G[b][a] is not None]
            if n and (G[j][i] is None or G[j][i]-med(n)>0.005 or med(n)-G[j][i]>0.006): H[j][i]=med(n)
    G=H
def depth(x,z):
    fx=(x-X0)/S; fz=(z-Z0)/S; i=max(0,min(NX-2,int(fx))); j=max(0,min(NZ-2,int(fz))); a=fx-i; b=fz-j
    q=[G[j][i],G[j][i+1],G[j+1][i],G[j+1][i+1]]; q=[v if v is not None else ref for v in q]
    y=(q[0]*(1-a)+q[1]*a)*(1-b)+(q[2]*(1-a)+q[3]*a)*b
    for dx,dz in ((0,0),(0.0012,0),(-0.0012,0),(0,0.0012),(0,-0.0012)):   # point le plus avance autour
        r=ray(T_all,x+dx,z+dz)
        if r is not None and -0.0028<r-y<0: y=r
    return y

brut=depth
FS=0.0008; FX0=-0.066; FZ0=TOP-0.25; FNX=166; FNZ=201
F=[[brut(FX0+i*FS,FZ0+j*FS) for i in range(FNX)] for j in range(FNZ)]
for it in range(25):   # lissage vers l avant seulement, commun a toutes les couches
    F=[[min(F[j][i],(F[max(0,j-1)][i]+F[min(FNZ-1,j+1)][i]+F[j][max(0,i-1)]+F[j][min(FNX-1,i+1)])/4) for i in range(FNX)] for j in range(FNZ)]
def depth(x,z):
    fx=max(0,min(FNX-1.001,(x-FX0)/FS)); fz=max(0,min(FNZ-1.001,(z-FZ0)/FS)); i=int(fx); j=int(fz); a=fx-i; b=fz-j
    return (F[j][i]*(1-a)+F[j][i+1]*a)*(1-b)+(F[j+1][i]*(1-a)+F[j+1][i+1]*a)*b

# 3. traits
def lin(c): return tuple(((v/255)/12.92 if v/255<=0.04045 else (((v/255)+0.055)/1.055)**2.4) for v in c)+(1,)
mats={}
def mat(c,rough=0.65):
    if c not in mats:
        m=bpy.data.materials.new("T%02x%02x%02x"%c); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value=lin(c); b.inputs["Roughness"].default_value=rough
        b.inputs["Specular IOR Level"].default_value=0.2; mats[c]=m
    return mats[c]
made=[]
def curve(pts,t):   # Catmull-Rom
    p=[pts[0]]+pts+[pts[-1]]; n=len(pts)-1; s=min(int(t*n),n-1); u=t*n-s
    a,b,c,d=(Vector(q) for q in p[s:s+4])
    return 0.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
def grid(name,f,nu,nv,color,lift,rough=0.65):
    verts=[]
    for i in range(nu+1):
        for j in range(nv+1):
            x,z=W(*f(i/nu,j/nv)); verts.append((x,depth(x,z)-lift-0.0004,z))
    faces=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat(color,rough))
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); made.append(o)
def stroke(name,pts,widths,color,lift):
    def f(u,v):
        c=curve(pts,u); d=curve(pts,min(1,u+0.01))-curve(pts,max(0,u-0.01)); n=Vector((-d.y,d.x)).normalized()
        k=u*(len(widths)-1); i=min(int(k),len(widths)-2); wd=widths[i]+(widths[i+1]-widths[i])*(k-i)
        q=c+n*wd*(v-0.5); return (q.x,q.y)
    grid(name,f,24,2,color,lift)

UP=[(250,522),(290,508),(340,511),(385,528),(420,553)]
LO=[(250,522),(278,547),(325,560),(378,562),(420,553)]
mir=lambda s,p:[(x if s==0 else 997-x, y) for x,y in p]
for s in (0,1):
    up,lo=mir(s,UP),mir(s,LO)
    def eye(u,v,up=up,lo=lo):
        a,b=curve(up,u),curve(lo,u); q=a.lerp(b,v); return (q.x,q.y)
    def shade(u,v,up=up,lo=lo):
        a,b=curve(up,u),curve(lo,u); q=a.lerp(b,v*0.28); return (q.x,q.y)
    grid("sclere",eye,24,8,(208,200,192),0.0009,0.35)
    icx=338 if s==0 else 997-338; icy=536
    def disc(name,cx,cy,r,color,lift,rough=0.3):
        # disque rogne par les paupieres
        xs=[curve(up,i/60) for i in range(61)]; ls=[curve(lo,i/60) for i in range(61)]
        def lim(x,c): 
            c=sorted(c,key=lambda q:q.x)
            if x<=c[0].x: return c[0].y
            for a,b in zip(c,c[1:]):
                if a.x<=x<=b.x: return a.y+(b.y-a.y)*((x-a.x)/((b.x-a.x) or 1))
            return c[-1].y
        def f(u,v):
            x=cx-r+2*r*u; hh=math.sqrt(max(0,r*r-(x-cx)**2))
            a=max(cy-hh,lim(x,xs)); b=min(cy+hh,lim(x,ls)); b=max(a,b)
            return (x,a+(b-a)*v)
        grid(name,f,16,6,color,lift,rough)
    disc("bord_iris",icx,icy,31,(45,55,62),0.00105)
    disc("iris",icx,icy,27,(108,128,138),0.0012)
    disc("pupille",icx,icy,12,(22,24,28),0.00135)
    disc("reflet",icx-11,icy-9,5.5,(240,244,248),0.0015,0.2)
    grid("ombre_paupiere",shade,48,4,(150,138,136),0.00142) if False else None
    stroke("cil",up,[10,13,13,12,6],(38,20,16),0.0024)
    stroke("bas",mir(s,[(262,536),(280,549),(325,561),(378,563),(416,555)]),[1,3,3.5,3,1],(112,66,48),0.0016)
    stroke("sourcil",mir(s,[(236,470),(285,458),(345,468),(400,492),(446,516)]),[5,17,24,27,13],(62,34,22),0.0019)
stroke("cicatrice1",[(668,650),(700,682),(725,712),(752,748)],[1,9,9,1],(122,36,32),0.0007)
stroke("cicatrice2",[(748,636),(726,680),(700,722),(668,752)],[1,10,10,1],(122,36,32),0.0009)
stroke("bouche",[(414,831),(448,828),(476,826),(498,828),(520,826),(548,828),(582,831)],[0.5,2.5,3.5,4,3.5,2.5,0.5],(138,74,60),0.0007)
stroke("sous_levre",[(460,866),(498,871),(536,866)],[1,4,1],(176,112,84),0.0006)
# materiaux : avant (texture d'origine) / apres (texture effacee + traits)
def texmat(name,path):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(path); nt.links.new(t.outputs[0],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.65; b.inputs["Specular IOR Level"].default_value=0.25; return m
before=texmat("avant",OLD+"T_Hero_Tenue3_BC.png"); after=texmat("apres",D+"T_visage_BC.png")

sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"; sc.view_settings.view_transform="Standard"
sc.render.resolution_x=sc.render.resolution_y=900
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True
wd.node_tree.nodes["Background"].inputs[0].default_value=lin((128,128,128))
cam=bpy.data.cameras.new("c"); cam.type="ORTHO"; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
lights=[]
for e,az,el in ((2.4,-35,35),(0.8,55,10),(1.2,160,45)):
    l=bpy.data.lights.new("l","SUN"); l.energy=e; l.angle=0.3; o=bpy.data.objects.new("l",l); sc.collection.objects.link(o); lights.append((o,az,el))
def vec(az,el=0):
    a,e=math.radians(az),math.radians(el); return Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
def shot(name,az,scale,z):
    cam.ortho_scale=scale; t=Vector((0,0,z)); d=vec(az); co.location=t+d*2; co.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler()
    for o,la,le in lights: o.rotation_euler=(-vec(az+la,le)).to_track_quat("-Z","Y").to_euler()
    sc.render.filepath=D+name; bpy.ops.render.render(write_still=True)
for tag,m,show in (("avant",before,False),("apres",after,True)):
    for s in head.material_slots: s.material=m
    for o in made: o.hide_render=not show
    shot(tag+"_face.png",0,0.20,TOP-0.16); shot(tag+"_34.png",35,0.24,TOP-0.16); shot(tag+"_loin.png",15,0.75,TOP-0.30)
print("triangles ajoutes",sum(len(p.vertices)-2 for o in made for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=D+"essai_visage.blend")
