import unreal, math, random, heapq
# Complement de mk_plaine.py : chemin en terre continu F1 -> F2, bordure discrete, barrieres anti-chute manquantes.
# A lancer APRES mk_plaine.py (execute_python, niveau ouvert). Relancable (tags PlaineBord / PlaineBarriere).
random.seed(2213)
eal = unreal.EditorAssetLibrary
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert 'VillageExit_Habille' in world.get_path_name()
for a in sub.get_all_level_actors():
    if a.actor_has_tag('PlaineBord') or a.actor_has_tag('PlaineBarriere'):
        sub.destroy_actor(a)
acts = sub.get_all_level_actors()

rects, disks, ramps, doors, ladders, keep = [], [], [], [], [], []
for a in acts:
    f = str(a.get_folder_path()); l = a.get_actor_label(); o, e = a.get_actor_bounds(False)
    if f == 'Greybox/Rampes':
        ramps.append((o.x, o.y, e.x, e.y))
    elif f in ('Greybox/Sols', 'Greybox/Salles'):
        if l.startswith('Salle_'):
            disks.append((o.x, o.y, e.x, o.z + e.z))
        else:
            rects.append((o.x, o.y, e.x, e.y, o.z + e.z))
        if f == 'Greybox/Sols':  # une seule lecture du chemin : tous les sols en herbe, la terre = le ruban
            a.static_mesh_component.set_material(0, eal.load_asset('/Game/Art/Ground/MI_Ground_Herbe'))
    if 'Ladder' in a.get_class().get_name():
        ladders.append((o.x, o.y))
    if 'Shortcut_Door' in a.get_class().get_name():
        doors.append((o.x, o.y))
    if a.actor_has_tag('KeepClear'):
        keep.append((o.x, o.y))

def height(x, y):
    """hauteur du sol jouable en (x, y), None hors limites"""
    for cx, cy, ex, ey in ramps:
        if abs(x - cx) <= ex and abs(y - cy) <= ey:
            return 400.0 * (x - (cx - ex)) / (2 * ex)
    h = None
    for cx, cy, ex, ey, top in rects:
        if abs(x - cx) <= ex and abs(y - cy) <= ey:
            h = top if h is None else max(h, top)
    for cx, cy, r, top in disks:
        if math.hypot(x - cx, y - cy) <= r:
            h = top if h is None else max(h, top)
    return h

# ---- zone reellement accessible : grille de 50 cm, sols moins les murs du greybox, remplissage depuis F1
S = 50
walls = set()
for a in acts:
    if str(a.get_folder_path()) not in ('Greybox/Murs', 'Greybox/BarrieresInvisibles'):
        continue
    o, e = a.get_actor_bounds(False); t = a.get_actor_transform(); sc = a.get_actor_scale3d()
    for i in range(int((o.x - e.x - 60) // S), int((o.x + e.x + 60) // S) + 1):
        for j in range(int((o.y - e.y - 60) // S), int((o.y + e.y + 60) // S) + 1):
            h = height(i * S, j * S)
            if h is None or not (o.z - e.z <= h + 60 <= o.z + e.z):
                continue
            l = unreal.MathLibrary.inverse_transform_location(t, unreal.Vector(i * S, j * S, o.z))
            if abs(l.x) <= 50 + 40 / abs(sc.x) and abs(l.y) <= 50 + 40 / abs(sc.y):
                walls.add((i, j))

def walk(c):
    return None if c in walls else height(c[0] * S, c[1] * S)

seed = (-1450 // S, 630 // S)
reach = {seed: walk(seed)}
assert reach[seed] is not None
stack = [seed]
while stack:
    c = stack.pop()
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (c[0] + di, c[1] + dj)
        if n not in reach:
            h = walk(n)
            if h is not None and abs(h - reach[c]) <= 60:
                reach[n] = h; stack.append(n)

# ---- chemin : A* dans la zone accessible, penalise les bords, evite les portes de raccourci
cells = {c: h for c, h in reach.items() if all(math.hypot(c[0] * S - a, c[1] * S - b) > 450 for a, b in doors + ladders)}

def margin(c):
    for r in range(1, 6):
        for di, dj in ((r, 0), (-r, 0), (0, r), (0, -r), (r, r), (-r, -r), (r, -r), (-r, r)):
            if (c[0] + di, c[1] + dj) not in cells:
                return r
    return 6

cost = {c: 1 + (6 - margin(c)) ** 2 * 0.5 for c in cells}

def nearest(x, y):
    return min(cells, key=lambda c: math.hypot(c[0] * S - x, c[1] * S - y))

start, goal = nearest(-1450, 630), nearest(8100, 2070)
best, prev, q = {start: 0}, {}, [(0, start)]
while q:
    d, c = heapq.heappop(q)
    if c == goal:
        break
    if d > best[c]:
        continue
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            n = (c[0] + di, c[1] + dj)
            if n == c or n not in cells or abs(cells[n] - cells[c]) > 60:
                continue
            nd = d + math.hypot(di, dj) * cost[n]
            if nd < best.get(n, 1e18):
                best[n] = nd; prev[n] = c; heapq.heappush(q, (nd, n))
assert goal in prev, 'pas de chemin F1 -> F2'
path = [goal]
while path[-1] != start:
    path.append(prev[path[-1]])
pts = [(c[0] * S, c[1] * S) for c in reversed(path)][::2] + [(goal[0] * S, goal[1] * S)]
for _ in range(14):
    pts = [pts[0]] + [tuple((pts[k - 1][n] + 2 * pts[k][n] + pts[k + 1][n]) / 4 for n in (0, 1)) for k in range(1, len(pts) - 1)] + [pts[-1]]

# ruban : 5 sommets en travers, largeur ~340 cm a bord irregulier, pose sur le sol
verts, tris, uvs, NW = [], [], [], 5
for k, (x, y) in enumerate(pts):
    ax, ay = pts[max(k - 2, 0)]; bx, by = pts[min(k + 2, len(pts) - 1)]
    L = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / L, (bx - ax) / L
    w = 150 + 25 * math.sin(k * 0.45) + random.uniform(-10, 10)
    for m in range(NW):
        off = w * (m / (NW - 1) * 2 - 1)
        px, py = x + nx * off, y + ny * off
        h = height(px, py)
        if h is None or abs(h - height(x, y)) > 80:
            h = height(x, y)
        verts.append(unreal.Vector(px, py, h + 3)); uvs.append(unreal.Vector2D(px / 400, py / 400))
for k in range(len(pts) - 1):
    for m in range(NW - 1):
        a = k * NW + m; b = a + 1; c = a + NW; d = c + 1
        tris.append(unreal.IntVector(a, b, c)); tris.append(unreal.IntVector(b, d, c))
# orientation : la normale doit sortir vers le haut (meme convention que le terrain de mk_plaine)
t = tris[0]
p, qq, r = verts[t.x], verts[t.y], verts[t.z]
if (qq.x - p.x) * (r.y - p.y) - (qq.y - p.y) * (r.x - p.x) > 0:
    tris = [unreal.IntVector(t.x, t.z, t.y) for t in tris]
dm = unreal.DynamicMesh()
buf = unreal.GeometryScriptSimpleMeshBuffers()
buf.set_editor_property('vertices', verts); buf.set_editor_property('triangles', tris); buf.set_editor_property('uv0', uvs)
unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, buf)
unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
mp = '/Game/Art/Horizon/SM_Chemin_C2a'
if eal.does_asset_exist(mp):
    eal.delete_asset(mp)
unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, mp, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
sm = eal.load_asset(mp)
sm.set_material(0, eal.load_asset('/Game/Art/Ground/MI_Ground_TerreChemin'))
eal.save_asset(mp, only_if_is_dirty=False)

def place(mesh, label, loc, yaw, scale, tag, folder, shadow=True):
    a = sub.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label); a.set_folder_path(folder); a.set_editor_property('tags', [tag])
    c = a.static_mesh_component
    c.set_static_mesh(mesh); c.set_collision_profile_name('NoCollision')
    c.set_editor_property('can_ever_affect_navigation', False); c.set_editor_property('cast_shadow', shadow)
    a.set_actor_scale3d(unreal.Vector(*scale))
    return a

place(sm, 'Chemin_F1_F2', (0, 0, 0), 0, (1, 1, 1), 'PlaineBord', 'Decor/Plaine', False)

def near_path(x, y, r):
    return any(math.hypot(x - a, y - b) < r for a, b in pts[::2])

removed = 0
for a in acts:
    if a.actor_has_tag('PlaineDecor') and a.get_actor_label().startswith('P_'):
        l = a.get_actor_location()
        if near_path(l.x, l.y, 380 if 'Arbre' not in a.get_actor_label() else 550):
            sub.destroy_actor(a); removed += 1

# ---- contour de la zone accessible ; un voisin sans mur qui est vide ou en contrebas = trou a boucher
border, gaps = [], []
for c, h in reach.items():
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (c[0] + di, c[1] + dj)
        if n in reach:
            continue
        x, y = c[0] * S, c[1] * S
        border.append((x, y, di, dj, h))
        hn = height(n[0] * S, n[1] * S)
        if n not in walls and (hn is None or h - hn > 100) and all(math.hypot(x - a, y - b) > 350 for a, b in ladders):
            gaps.append((x, y, di, dj, h))
border.sort()

M = {n: eal.load_asset('/Game/Art/Props/SM_Prop_' + n) for n in ('HerbeHaute', 'RocheMoyenne', 'RocheMousse', 'Fleurs')}
done, n = [], 0
for x, y, nx, ny, h in border:
    if all(math.hypot(x - a, y - b) > 270 for a, b in done) and not near_path(x, y, 220):
        done.append((x, y)); n += 1
        name, sc = ('HerbeHaute', random.uniform(0.7, 1.0))
        if n % 5 == 0:
            name, sc = random.choice((('RocheMoyenne', 0.45), ('RocheMousse', 0.5)))
        elif n % 11 == 0:
            name, sc = ('Fleurs', 0.9)
        place(M[name], 'B_%03d' % n, (x + nx * 60, y + ny * 60, h - 5), random.uniform(0, 360), (sc, sc, sc), 'PlaineBord', 'Decor/Bordure', False)

def blocked(x, y, di, dj, z):  # collision physique reelle vers l'exterieur (murs au-dessus du vide compris)
    return unreal.SystemLibrary.sphere_trace_single_by_profile(
        world, unreal.Vector(x, y, z), unreal.Vector(x + di * 170, y + dj * 170, z), 30.0,
        'Pawn', False, [], unreal.DrawDebugTrace.NONE, True) is not None

def is_open(g):
    x, y, di, dj, h = g
    return not (blocked(x, y, di, dj, h + 70) and blocked(x, y, di, dj, h + 300))

gaps = [g for g in gaps if is_open(g)]
cube = eal.load_asset('/Engine/BasicShapes/Cube')
placed = []
for x, y, nx, ny, h in sorted(gaps):
    if any(math.hypot(x - a, y - b) < 60 and nx == c and ny == d for a, b, c, d in placed):
        continue
    placed.append((x, y, nx, ny))
    a = place(cube, 'Barriere_%03d' % len(placed), (x + nx * 60, y + ny * 60, h + 250), math.degrees(math.atan2(ny, nx)), (0.3, 1.0, 6.0), 'PlaineBarriere', 'Greybox/BarrieresPlaine', False)
    a.static_mesh_component.set_collision_profile_name('InvisibleWall')
    a.set_actor_hidden_in_game(True)

# une barriere ne doit pas couper le chemin
cut = 0
for k in range(0, len(pts) - 4, 4):
    (ax, ay), (bx, by) = pts[k], pts[k + 4]
    hit = unreal.SystemLibrary.sphere_trace_single_by_profile(
        world, unreal.Vector(ax, ay, height(ax, ay) + 110), unreal.Vector(bx, by, height(bx, by) + 110), 40.0,
        'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
    cut += hit is not None

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
result = {'path_pts': len(pts), 'decor_removed': removed, 'border_props': n, 'reach_cells': len(reach), 'f2_reached': goal in reach, 'gap_edges': len(gaps), 'barriers': len(placed), 'open_after': sum(1 for g in gaps if is_open(g)),'path_blocked': cut}
