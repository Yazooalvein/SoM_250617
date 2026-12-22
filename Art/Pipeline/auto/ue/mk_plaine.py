import unreal, math, random
# Habillage "plaine aeree" de L_C2a_VillageExit_Habille (22/12/2026) : terrain exterieur + montagne de Gnome (GeometryScript, sans collision)
# + decor clairseme. Relancable : supprime les acteurs tagues PlaineDecor avant de reconstruire. Executer via execute_python, niveau ouvert.
random.seed(2212)
eal = unreal.EditorAssetLibrary
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert 'VillageExit_Habille' in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
for a in sub.get_all_level_actors():
    if a.actor_has_tag('PlaineDecor'):
        sub.destroy_actor(a)
acts = sub.get_all_level_actors()

# ---- emprises des sols
rects, disks, keep = [], [], []
for a in acts:
    f = str(a.get_folder_path()); l = a.get_actor_label()
    o, e = a.get_actor_bounds(False)
    if f in ('Greybox/Sols', 'Greybox/Salles', 'Greybox/Rampes'):
        top = 0.0 if f.endswith('Rampes') else o.z + e.z
        if l.startswith('Salle_'):
            disks.append((o.x, o.y, e.x, top))
        else:
            rects.append((o.x, o.y, e.x, e.y, top))
    if a.actor_has_tag('KeepClear'):
        keep.append((o.x, o.y))

def floors(x, y):
    for cx, cy, ex, ey, top in rects:
        yield math.hypot(max(abs(x - cx) - ex, 0), max(abs(y - cy) - ey, 0)), top
    for cx, cy, r, top in disks:
        yield max(math.hypot(x - cx, y - cy) - r, 0), top

def inside_depth(x, y):
    """profondeur a l'interieur du sol jouable (>0 = dedans)"""
    d = -1.0
    for cx, cy, ex, ey, _ in rects:
        d = max(d, min(ex - abs(x - cx), ey - abs(y - cy)))
    for cx, cy, r, _ in disks:
        d = max(d, r - math.hypot(x - cx, y - cy))
    return d

def rnd(ix, iy):
    n = (ix * 374761393 + iy * 668265263) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return (n & 0xffff) / 65535.0

def noise(x, y):
    ix, iy = math.floor(x), math.floor(y); fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = rnd(ix, iy), rnd(ix + 1, iy), rnd(ix, iy + 1), rnd(ix + 1, iy + 1)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy

def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)

def ground(x, y):
    ds = list(floors(x, y))
    dmin = min(d for d, _ in ds)
    near = [t for d, t in ds if d <= 440]
    if near:
        base = min(near)
    else:
        sw = sv = 0.0
        for d, t in ds:
            w = 1.0 / (d + 100.0) ** 4
            sw += w; sv += w * t
        base = sv / sw
    hills = smooth((dmin - 600) / 4000) * (noise(x / 3500, y / 3500) * 900 + noise(x / 1300, y / 1300) * 250 - 250)
    rise = smooth((dmin - 5000) / 12000) * (1500 + 2000 * noise(x / 7000, y / 7000))
    if x > 9000:  # couloir de vue vers la montagne
        k = 1 - 0.7 * smooth((x - 9000) / 4000) * (1 - smooth((abs(y - 7000) - 9000) / 6000))
        hills *= k; rise *= k
    return base - 8 + hills + rise

# ---- meshes
def build(name, verts, tris, colors, mat):
    path = '/Game/Art/Horizon/' + name
    dm = unreal.DynamicMesh()
    buf = unreal.GeometryScriptSimpleMeshBuffers()
    buf.set_editor_property('vertices', verts)
    buf.set_editor_property('triangles', tris)
    # UV obligatoires : sans elles UE plante (assert NumUVs > 0) a la creation de l'asset
    buf.set_editor_property('uv0', [unreal.Vector2D(p.x / 400.0, p.y / 400.0) for p in verts])
    if colors:
        buf.set_editor_property('vertex_colors', colors)
    unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, buf)
    unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    sm = eal.load_asset(path)
    sm.set_material(0, mat)
    eal.save_asset(path, only_if_is_dirty=False)
    return sm

def place(sm, label, loc, yaw=0.0, scale=1.0, shadow=True, folder='Decor/Plaine'):
    a = sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label); a.set_folder_path(folder)
    a.set_editor_property('tags', ['PlaineDecor'])
    c = a.static_mesh_component
    c.set_static_mesh(sm)
    c.set_collision_profile_name('NoCollision')
    c.set_editor_property('can_ever_affect_navigation', False)
    c.set_editor_property('cast_shadow', shadow)
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return a

def grid(x0, y0, nx, ny, step, zf):
    verts, tris = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + i * step, y0 + j * step
            verts.append(unreal.Vector(x, y, zf(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; b = a + 1; c = a + nx + 1; d = c + 1
            tris.append(unreal.IntVector(a, c, b)); tris.append(unreal.IntVector(b, c, d))
    return verts, tris

v, t = grid(-27000, -25000, 260, 220, 300, ground)
terrain = build('SM_Plaine_Exterieur', v, t, None, eal.load_asset('/Game/Art/Ground/MI_Ground_Herbe'))
place(terrain, 'Terrain_Plaine', (0, 0, 0), shadow=False)

# montagne de Gnome : pic principal + deux epaulements, cretes par bruit
PEAKS = [(80000, 9000, 40000, 30000), (72000, -16000, 26000, 15000), (76000, 34000, 28000, 17000)]

def mount(x, y):
    h = -600.0
    for cx, cy, r, top in PEAKS:
        d = math.hypot(x - cx, y - cy) / r
        if d < 1:
            ridge = 1 - abs(noise(x / 6000, y / 6000) * 2 - 1)
            h = max(h, top * (1 - d) ** 1.35 * (0.7 + 0.45 * ridge) + (noise(x / 2200, y / 2200) - 0.5) * 1800 * (1 - d))
    return h

v, t = grid(42000, -44000, 110, 150, 700, mount)
cols = []
for p in v:
    snow = smooth((p.z - 17000 - 5000 * noise(p.x / 2500, p.y / 2500)) / 2500)
    green = 1 - smooth((p.z - 3000 - 3000 * noise(p.x / 4000, p.y / 4000)) / 3000)
    k = 0.8 + 0.4 * noise(p.x / 1500, p.y / 1500)
    rock = [0.11 * k, 0.095 * k, 0.085 * k]
    col = [r * (1 - green) + g * green for r, g in zip(rock, (0.045, 0.085, 0.03))]
    col = [c * (1 - snow) + 0.75 * snow for c in col]
    cols.append(unreal.LinearColor(col[0], col[1], col[2], 1))

mpath = '/Game/Art/Horizon/M_Horizon'
if not eal.does_asset_exist(mpath):
    ml = unreal.MaterialEditingLibrary
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Horizon', '/Game/Art/Horizon', unreal.Material, unreal.MaterialFactoryNew())
    vc = ml.create_material_expression(m, unreal.MaterialExpressionVertexColor, -400, 0)
    ro = ml.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    ro.set_editor_property('r', 1.0)
    ml.connect_material_property(vc, '', unreal.MaterialProperty.MP_BASE_COLOR)
    ml.connect_material_property(ro, '', unreal.MaterialProperty.MP_ROUGHNESS)
    ml.recompile_material(m)
    eal.save_asset(mpath, only_if_is_dirty=False)
mountain = build('SM_Montagne_Gnome', v, t, cols, eal.load_asset(mpath))
place(mountain, 'Montagne_Gnome', (0, 0, 0), shadow=False)

if not any(isinstance(a, unreal.ExponentialHeightFog) for a in acts):
    fog = sub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    fog.set_actor_label('Brume_Horizon'); fog.set_editor_property('tags', ['PlaineDecor'])
    c = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    c.set_editor_property('fog_density', 0.004)
    c.set_editor_property('start_distance', 6000.0)
    c.set_editor_property('fog_max_opacity', 0.7)

# ---- ancien habillage PCG retire (le volume reste, desactive)
for a in acts:
    if isinstance(a, unreal.PCGVolume):
        pc = a.get_component_by_class(unreal.PCGComponent)
        pc.cleanup_local(True)
        pc.set_editor_property('activated', False)

# ---- decor clairseme
M = {n: eal.load_asset('/Game/Art/Props/SM_Prop_' + n) for n in
     ('ArbreVivantA', 'ArbreVivantB', 'BuissonA', 'BuissonB', 'Fougere', 'HerbeHaute', 'Fleurs', 'RocheMoyenne', 'RocheMousse', 'RocheGrosse', 'AmasPierres')}
count = {}

def prop(n, x, y, z, scale, shadow=True):
    count[n] = count.get(n, 0) + 1
    place(M[n], 'P_%s_%03d' % (n, count[n]), (x, y, z), random.uniform(0, 360), scale, shadow)

def clear(x, y, r):
    return all(math.hypot(x - kx, y - ky) > r for kx, ky in keep)

# zone jouable : quelques massifs au bord des salles rondes uniquement, couloirs nus
for cx, cy, r, top in disks:
    spots = []
    for k in range(60):
        ang = random.uniform(0, 2 * math.pi)
        x, y = cx + math.cos(ang) * (r - 130), cy + math.sin(ang) * (r - 130)
        # bord reel : pas sur l'arrivee d'un couloir
        ox, oy = cx + math.cos(ang) * (r + 180), cy + math.sin(ang) * (r + 180)
        if inside_depth(ox, oy) < 0 and clear(x, y, 500) and all(math.hypot(x - a, y - b) > 600 for a, b in spots):
            spots.append((x, y))
            if len(spots) == 3:
                break
    for i, (x, y) in enumerate(spots):
        prop(('BuissonA', 'RocheMousse', 'BuissonB')[i], x, y, top, random.uniform(0.8, 1.0))
        for _ in range(3):
            prop('HerbeHaute', x + random.uniform(-140, 140), y + random.uniform(-140, 140), top, random.uniform(0.6, 0.9), False)
    for k in range(20):  # une tache de fleurs par salle
        ang = random.uniform(0, 2 * math.pi); d = r * random.uniform(0.45, 0.7)
        x, y = cx + math.cos(ang) * d, cy + math.sin(ang) * d
        if clear(x, y, 500):
            for _ in range(5):
                prop('Fleurs', x + random.uniform(-120, 120), y + random.uniform(-120, 120), top, random.uniform(0.7, 1.0), False)
            break

# hors zone : bosquets de plus en plus espaces
def clusters(n, dlo, dhi, names, nb, spread, slo, shi, margin, shadow=True):
    done, centers, tries = 0, [], 0
    while done < n and tries < 20000:
        tries += 1
        x, y = random.uniform(-22000, 30000), random.uniform(-20000, 34000)
        d = min(d for d, _ in floors(x, y))
        if not (dlo <= d <= dhi) or any(math.hypot(x - a, y - b) < spread * 3 for a, b in centers):
            continue
        centers.append((x, y)); done += 1
        for _ in range(random.randint(*nb)):
            px, py = x + random.uniform(-spread, spread), y + random.uniform(-spread, spread)
            if min(d for d, _ in floors(px, py)) >= margin:
                prop(random.choice(names), px, py, ground(px, py) - 10, random.uniform(slo, shi), shadow)

clusters(28, 500, 2500, ('ArbreVivantA', 'ArbreVivantB', 'ArbreVivantB'), (1, 4), 420, 0.8, 1.2, 450)
clusters(30, 2500, 9000, ('ArbreVivantA', 'ArbreVivantB'), (3, 7), 800, 1.0, 1.8, 2000)
clusters(22, 9000, 17000, ('ArbreVivantA', 'ArbreVivantB'), (4, 9), 1200, 1.5, 2.5, 6000, False)
clusters(30, 300, 3000, ('RocheMoyenne', 'RocheMousse', 'AmasPierres', 'RocheGrosse'), (1, 3), 220, 0.8, 1.6, 250)
clusters(90, 200, 1800, ('HerbeHaute', 'HerbeHaute', 'BuissonA', 'Fougere'), (3, 6), 200, 0.8, 1.3, 150, False)
result = count
