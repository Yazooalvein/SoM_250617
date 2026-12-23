# Generation V2 (nuit du 23/12) : concept V1 retouche (cataclysme mana / arme niveau 2) -> juge VLM par paires -> TRELLIS 1536
# -> controle maillage -> chaine statique (bake 2048) -> mise a l'echelle sur la V1 -> planche V1 / V2.
# Usage : python v2_gen.py [--only Nom] [--deadline HH:MM]   (reprise automatique ; rien de V1 n'est modifie)
import argparse, ctypes, datetime, json, os, shutil, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); AUTO = os.path.dirname(HERE); sys.path.insert(0, AUTO); sys.path.insert(0, HERE)
import auto_gen as G
from assets import ASSETS

ROOT = G.ROOT; SRC = os.path.join(ROOT, "Art", "Source"); PY = sys.executable
BASH = r"C:\Program Files\Git\bin\bash.exe"
SEEDS, MIN_RAM_GO, MESH_MAX_S = 1, 1.5, 900
PHASE = ["concept"]
# 1536 par defaut ; un incident RAM ne fait passer que l'objet en echec en 1024
ETAT_RAM = "C:/AI/Blender/_v2_ram.json"
EN_COURS = [None]


def incidents():
    return json.load(open(ETAT_RAM)) if os.path.exists(ETAT_RAM) else []


def note_incident(pourquoi):
    l = incidents() + [{"asset": EN_COURS[0], "quoi": pourquoi, "quand": time.strftime("%H:%M")}]
    json.dump(l, open(ETAT_RAM, "w")); G.log("INCIDENT RAM", len(l), EN_COURS[0], pourquoi)


def resolutions(n):
    l = incidents()
    return [1024] if any(i["asset"] == n for i in l) else [1536, 1024]
RAM_MIN = [99.0]


class MEM(ctypes.Structure):
    _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ("tot", "avail", "tpf", "apf", "tv", "av", "ext")]


def garde_ram():
    bas = None
    while True:
        m = MEM(); m.len = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        go = m.avail / 2**30; RAM_MIN[0] = min(RAM_MIN[0], go)
        if go >= MIN_RAM_GO: bas = None
        elif bas is None: bas = time.time()
        # creux bref normal au chargement de Qwen ; on coupe si critique ou si cela dure
        commit = m.apf / 2**30
        if go < 0.3 or commit < 3 or (bas and time.time() - bas > 120):
            G.log("GARDE-FOU RAM : %.1f Go libres, arret" % go); PHASE[0] == "trellis" and note_incident("garde-fou %.1f Go" % go); G.comfy_stop(); G.ollama_unload(); os._exit(7)
        time.sleep(2)


def v1_concept(a):
    if a.get("concept"): return os.path.join(SRC, a["concept"])
    d = os.path.join(SRC, a["v1"], "auto")
    st = json.load(open(os.path.join(d, "state.json")))
    f = (st.get("meshes") or [{}])[0].get("concept") or st["concepts"][0]["file"]
    return f


def judge(a, ref, cand):
    q = "\n".join(f'"c{i}": {t}' for i, t in enumerate(a["checks"]))
    p = f"""You are a strict art director. Image 1 is the ORIGINAL {a['kind']} design. Image 2 is a CANDIDATE upgraded redraw.
Judge IMAGE 2 only. Return ONLY JSON: {{"answers": {{"c0": bool, ...}}, "same_object": bool (still recognisably the object of image 1),
"clean": bool (one single object, fully visible, plain white background, no character, no text), "appeal": 0-10}}
Questions:
{q}"""
    j = G.vlm_json(p, [ref, cand])
    ans = j.get("answers") if isinstance(j.get("answers"), dict) else {}
    score = 2 * sum(ans.get(f"c{i}") is True for i in range(len(a["checks"]))) + 3 * (j.get("same_object") is True) + 3 * (j.get("clean") is True) + float(j.get("appeal", 0) or 0)
    return score, j


def pairwise(a, ref, x, y):
    def ask(u, v):
        p = f"""Image 1 is the original {a['kind']}. Images 2 (A) and 3 (B) are upgraded redraws. Goal: {a['goal']}.
Which one reaches the goal best while staying recognisable, readable and well built as a 3D game asset? Return ONLY JSON: {{"winner": "A" or "B"}}"""
        return G.vlm_json(p, [ref, u, v]).get("winner")
    w1, w2 = ask(x, y), ask(y, x)
    return x if (w1, w2) == ("A", "B") else y if (w1, w2) == ("B", "A") else None


def concepts(a, st, adir):
    ref = v1_concept(a); n = a["name"]
    for k in range(a.get("cands", 2)):
        if len(st["concepts"]) > k: continue
        seed = 2300 + 11 * k
        f = G.qwen_concept({"ref": ref}, a["prompt"], seed, f"{n}_s{seed}", src=ref)
        if not f: raise RuntimeError("concept Qwen absent")
        dst = os.path.join(adir, f"concept_s{seed}.png"); shutil.copy(f, dst)
        st["concepts"].append({"file": dst})
    for c in st["concepts"]:
        if "score" not in c: c["score"], c["judge"] = judge(a, ref, c["file"])
    st["concepts"].sort(key=lambda c: c["score"], reverse=True)
    top = st["concepts"][:2]
    if len(top) == 2 and abs(top[0]["score"] - top[1]["score"]) <= 3:
        if pairwise(a, ref, top[0]["file"], top[1]["file"]) == top[1]["file"]:
            st["concepts"][:2] = [top[1], top[0]]
    G.ollama_unload()


def trellis(concept, n, seed, adir, res):
    shutil.copy(concept, os.path.join(G.COMFY_IN, f"{n}_auto.png"))
    prefix = f"{n}_r{res}_s{seed}"
    PHASE[0] = "trellis"; G.comfy_start()
    cmd = [PY, G.RUN_PROMPT, G.TRELLIS, "--min-free-vram", "6000", "--prefix", prefix, "--image", f"{n}_auto.png", "--seed", str(seed),
           "--set", '147.reference_mesh=["241",0]', "--set", "186.target_face_count=300000", "--set", f"94.target_resolution={res}", "--copy-to", adir]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=MESH_MAX_S); out = r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        note_incident(f"maillage {res} > {MESH_MAX_S} s"); G.comfy_stop(); return None
    g = os.path.join(adir, prefix + ".glb")
    if not os.path.exists(g): G.log(n, "TRELLIS echec", res, out[-600:]); return None
    return g


def meshes(a, st, adir):
    n = a["name"]; concept = st["concepts"][0]["file"]
    for k in range(SEEDS or a.get("seeds", 2)):
        if len(st["meshes"]) > k: continue
        seed = 100 + 17 * k
        g = None
        for res in resolutions(n):
            g = trellis(concept, n, seed, adir, res)
            if g: break
            G.comfy_stop()
        g = g or trellis(st["concepts"][-1]["file"], n, seed + 31, adir, 1024)
        if not g: continue
        G.comfy_stop(); PHASE[0] = "concept"
        rd = os.path.join(adir, f"renders_s{seed}")
        r = subprocess.run([PY, G.RUN_BLENDER, "--empty", os.path.join(AUTO, "mesh_check.py"), "--", g, rd, n], capture_output=True, text=True)
        line = next((l for l in (r.stdout + r.stderr).splitlines() if l.startswith("{") and '"rendus"' in l), None)
        if not line: G.log(n, "mesh_check echec"); continue
        m = json.loads(line)
        sheet = G.Image.new("RGB", (4 * 512, 512))
        for i, p in enumerate(m["rendus"]): sheet.paste(G.Image.open(p).convert("RGB").resize((512, 512)), (i * 512, 0))
        sp = os.path.join(rd, "sheet.png"); sheet.save(sp)
        j = G.vlm_json("""Image 1 is a concept drawing. Image 2 shows 4 renders (front, side, back, three-quarter) of a 3D model built from it.
Return ONLY JSON: {"faithful": 0-10, "broken_or_floating_parts": bool, "flat_or_melted": bool}""", [concept, sp])
        score = float(j.get("faithful", 0) or 0) - 3 * (j.get("broken_or_floating_parts") is True) - 3 * (j.get("flat_or_melted") is True) + 6 * m["main_share"]
        st["meshes"].append({"glb": g, "score": round(score, 2), "sheet": sp, "main_share": m["main_share"], "judge": j})
        G.log(n, os.path.basename(g), "score", round(score, 2), j)
        json.dump(st, open(os.path.join(adir, "state.json"), "w"), indent=1)
    st["meshes"].sort(key=lambda x: x["score"], reverse=True)
    G.ollama_unload()


def chain(a, st, adir):
    n = a["name"]; G.comfy_stop()
    glb = os.path.join(SRC, n, n + ".glb"); shutil.copy(st["meshes"][0]["glb"], glb)
    r = subprocess.run([BASH, "prop_chain.sh", n, str(a["h"]), str(a["tris"]), "2048"], cwd=AUTO, capture_output=True, text=True, errors="ignore")
    open(os.path.join(adir, "chain.log"), "w", encoding="utf-8").write(r.stdout + r.stderr)
    fbx = f"C:/AI/Blender/{n}/export/SM_{n}.fbx"
    if not os.path.exists(fbx): raise RuntimeError("chaine Blender sans FBX (voir chain.log)")
    r = subprocess.run([PY, G.RUN_BLENDER, "--blend", f"C:/AI/Blender/{n}/SK_{n}_T12_export.blend", os.path.join(HERE, "ajuste.py"), "--",
                        n, a["v1"], json.dumps(a.get("target", {})), os.path.join(SRC, "_V2_planches", n + ".png")], capture_output=True, text=True, errors="ignore")
    line = next((l for l in (r.stdout + r.stderr).splitlines() if l.startswith("{") and "\"dims\"" in l), None)
    if not line: raise RuntimeError("ajuste.py : " + (r.stdout + r.stderr)[-500:])
    st["final"] = json.loads(line)
    tool = os.path.join(os.path.dirname(G.RUN_BLENDER), "run_in_blender.py")
    subprocess.run([PY, tool, "--blend", f"C:/AI/Blender/{n}/SK_{n}_T12_export.blend", "--tool", "export_asset", "--", "--objects", "SM_" + n,
                    "--preset", "unreal", "--out", fbx, "--set", "mesh_smooth_type=FACE"], capture_output=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--deadline", default="19:00"); A = ap.parse_args()
    hh, mm = map(int, A.deadline.split(":")); now = datetime.datetime.now()
    end = now.replace(hour=hh, minute=mm, second=0)
    if end < now: end += datetime.timedelta(days=1)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)  # pas de veille tant que le script tourne
    os.makedirs(os.path.join(SRC, "_V2_planches"), exist_ok=True)
    threading.Thread(target=garde_ram, daemon=True).start()
    for a in ASSETS:
        n = a["name"]
        if A.only and n != A.only: continue
        adir = os.path.join(SRC, n, "auto"); os.makedirs(adir, exist_ok=True); sp = os.path.join(adir, "state.json")
        st = json.load(open(sp)) if os.path.exists(sp) else {"concepts": [], "meshes": []}
        st["dir"] = adir
        if st.get("final"): continue
        if datetime.datetime.now() >= end: G.log("ECHEANCE atteinte, reste a faire a partir de", n); break
        t0 = time.time()
        try:
            EN_COURS[0] = n; G.log(n, "=== debut")
            concepts(a, st, adir); json.dump(st, open(sp, "w"), indent=1)
            meshes(a, st, adir); json.dump(st, open(sp, "w"), indent=1)
            chain(a, st, adir); json.dump(st, open(sp, "w"), indent=1)
            G.log(n, "FINI en", int(time.time() - t0), "s", st["final"], "RAM libre min %.1f Go" % RAM_MIN[0]); RAM_MIN[0] = 99.0
        except Exception as e:
            G.log(n, "ECHEC", repr(e)[:600])
        finally:
            G.comfy_stop(); G.ollama_unload()
    G.log("=== FIN")
