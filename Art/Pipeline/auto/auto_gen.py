# Boucle de generation automatique (sans Claude dans la boucle) : concept -> juge VLM -> TRELLIS -> controle maillage -> juge VLM.
# Usage : python auto_gen.py specs/<nom>.json [--stage concept|mesh|all] [--concept-rounds 3] [--cands 3] [--mesh-tries 2]
# Etat et rapports : Art/Source/<Nom>/auto/ (state.json, rapport.md, planches). Un seul occupant de la VRAM a la fois :
# ComfyUI est lance puis ARRETE avant chaque appel Ollama (et inversement).
import argparse, base64, glob, io, json, os, shutil, subprocess, sys, time, urllib.request
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
COMFY = r"C:\AI\ComfyUI"; COMFY_IN = COMFY + r"\ComfyUI\input"; COMFY_OUT = COMFY + r"\ComfyUI\output"
RUN_PROMPT = os.path.join(ROOT, "Art", "Pipeline", "ComfyUI", "run_prompt.py")
QWEN = os.path.join(ROOT, "Art", "Pipeline", "ComfyUI", "SoM_QwenEdit2511_GGUF_api.json")
TRELLIS = os.path.join(ROOT, "Art", "Pipeline", "ComfyUI", "SoM_TRELLIS2_api_12GB.json")
RUN_BLENDER = r"C:\Users\nmarc\.claude\plugins\cache\blender-agent-skills\blender-agent-skills\2.0.0\skills\blender-core\scripts\run_in_blender.py"
OLLAMA = "http://127.0.0.1:11434"; VLM = "qwen2.5vl:7b"
_comfy = None


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- VRAM : ComfyUI <-> Ollama
def comfy_up():
    try: urllib.request.urlopen("http://127.0.0.1:8188/system_stats", timeout=3); return True
    except Exception: return False


def comfy_start():
    global _comfy
    if comfy_up(): return
    ollama_unload()
    _comfy = subprocess.Popen([COMFY + r"\python_embeded\python.exe", "-s", "ComfyUI/main.py", "--windows-standalone-build", "--disable-auto-launch",
                               "--listen", "127.0.0.1", "--port", "8188"], cwd=COMFY, stdout=open(r"C:\AI\comfy_auto.log", "w"), stderr=subprocess.STDOUT)
    t0 = time.time()
    while not comfy_up():
        if time.time() - t0 > 240: sys.exit("ComfyUI ne demarre pas")
        time.sleep(2)
    log("ComfyUI demarre")


def comfy_stop():
    global _comfy
    if _comfy is not None:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(_comfy.pid)], capture_output=True); _comfy = None
    else:  # serveur lance par un autre process : on ne le touche pas
        pass
    time.sleep(4)


def ollama_post(path, body, timeout=600):
    req = urllib.request.Request(OLLAMA + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def ollama_unload():
    try: ollama_post("/api/generate", {"model": VLM, "keep_alive": 0}, 60)
    except Exception: pass


def b64(path, maxside=1024):
    im = Image.open(path).convert("RGB"); im.thumbnail((maxside, maxside))
    buf = io.BytesIO(); im.save(buf, "PNG"); return base64.b64encode(buf.getvalue()).decode()


def vlm_json(prompt, images):
    comfy_stop()
    r = ollama_post("/api/chat", {"model": VLM, "stream": False, "format": "json", "options": {"temperature": 0.1, "num_ctx": 8192},
                                  "messages": [{"role": "user", "content": prompt, "images": [b64(i) for i in images]}]})
    txt = r["message"]["content"]
    try: return json.loads(txt)
    except Exception: return {"parse_error": txt[:300]}


# ---------------------------------------------------------------- ComfyUI
def run_prompt(workflow, args):
    comfy_start()
    r = subprocess.run([sys.executable, RUN_PROMPT, workflow, "--min-free-vram", "6000"] + args, capture_output=True, text=True)
    return r.stdout + r.stderr


ANGLE_LORA = "qwen-image-edit-2511-multiple-angles-lora.safetensors"


def qwen_concept(spec, prompt, seed, prefix, src=None, angle_lora=False):
    """Qwen-Image-Edit : part de la reference (ou de `src`). angle_lora=True ajoute le LoRA Multiple Angles (prompt '<sks> ...')."""
    src = src or os.path.join(HERE, spec["ref"]); name = prefix + "_in.png" if angle_lora else os.path.basename(src)
    shutil.copy(src, os.path.join(COMFY_IN, name))
    d = json.load(open(QWEN, encoding="utf-8")); d["prompt"]["9"]["inputs"]["prompt"] = prompt
    if angle_lora:
        d["prompt"]["17"] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["4", 0], "lora_name": ANGLE_LORA, "strength_model": 1.0}}
        d["prompt"]["14"]["inputs"]["model"] = ["17", 0]
    tmp = os.path.join(HERE, "_tmp_qwen.json"); json.dump(d, open(tmp, "w"))
    run_prompt(tmp, ["--image", name, "--seed", str(seed), "--prefix", prefix])
    f = sorted(glob.glob(os.path.join(COMFY_OUT, "img", prefix + "_*.png")))
    return f[-1] if f else None


def trellis(concept_png, name, seed, outdir):
    shutil.copy(concept_png, os.path.join(COMFY_IN, f"{name}_auto.png"))
    prefix = f"{name}_auto_s{seed}"
    run_prompt(TRELLIS, ["--prefix", prefix, "--image", f"{name}_auto.png", "--seed", str(seed), "--set", '147.reference_mesh=["241",0]',
                         "--set", "186.target_face_count=200000", "--copy-to", outdir])
    g = os.path.join(outdir, prefix + ".glb")
    return g if os.path.exists(g) else None


# ---------------------------------------------------------------- juges
def _checks_block(spec):
    return "\n".join(f'"c{i}": {q}' for i, (q, _) in enumerate(spec["checks"]))


def _eval_checks(spec, j, tolerate=0):
    ans = j.get("answers", {}) if isinstance(j.get("answers"), dict) else {}
    miss = [q for i, (q, want) in enumerate(spec["checks"]) if ans.get(f"c{i}") is not want]
    return len(miss) <= tolerate, miss


def judge_concept(spec, cand):
    p = f"""You are a strict QA reviewer for video-game {spec.get('kind','creature')} concept art. Image 1 is the REFERENCE design. Image 2 is a CANDIDATE redraw of it.
Look at IMAGE 2 only to answer the questions below, with true or false, honestly and strictly (do not be generous).
Return ONLY a JSON object: {{"legs_count": integer ({spec['count_question']}), "single_creature": true/false (exactly one {spec.get('kind','creature')}, whole object visible, plain white background, no text or frame),
"answers": {{"c0": bool, "c1": bool, ...}}, "appeal": 0-10, "defects": [short strings], "fix": "one short English sentence to ADD to the drawing prompt to fix the main defect, empty if none"}}
Questions:
{_checks_block(spec)}"""
    if spec.get("t2i"):
        p = p.replace("Image 1 is the REFERENCE design. Image 2 is a CANDIDATE redraw of it.", "Image 1 is a blank page, ignore it. Image 2 is a CANDIDATE drawing of: " + spec["describe"] + ".")
        j = vlm_json(p, [os.path.join(HERE, spec["ref"]), cand])
        good, miss = _eval_checks(spec, j)
    else:
        j = vlm_json(p, [os.path.join(HERE, spec["ref"]), cand])
        good, miss = _eval_checks(spec, j)
    notcr = spec.get("kind", "creature") != "creature"
    if notcr and "leg" in str(j.get("fix", "")).lower(): j["fix"] = ""
    ok = good and (notcr or j.get("single_creature") is True) and j.get("appeal", 0) >= 6 and (spec.get("count_expected") is None or j.get("legs_count") == spec["count_expected"])
    n_ok = len(spec["checks"]) - len(miss)
    score = n_ok * 2 + j.get("appeal", 0) if "parse_error" not in j else 0
    if miss and not j.get("fix"): j["fix"] = "Make sure: " + "; ".join(("yes: " if w else "no: ") + q for q, w in spec["checks"] if q in miss[:2])
    j["miss"] = miss
    return ok, score, j


def judge_mesh(spec, concept, rendus, metrics):
    sheet = Image.new("RGB", (4 * 512, 512))
    for i, r in enumerate(rendus): sheet.paste(Image.open(r).convert("RGB").resize((512, 512)), (i * 512, 0))
    sp = os.path.join(os.path.dirname(rendus[0]), "sheet.png"); sheet.save(sp)
    p = f"""You are a strict QA reviewer for a 3D model of a video-game {spec.get('kind','creature')}. Image 1 is the intended concept. Image 2 shows 4 renders of the generated 3D model
(front, side, back, three-quarter). Judge IMAGE 2 only, with true or false, honestly and strictly.
Return ONLY a JSON object: {{"legs_count": integer ({spec['count_question']}), "extra_or_missing_limbs": true/false (compared with the concept),
"floating_or_broken_parts": true/false (detached pieces, holes, melted or merged shapes), "answers": {{"c0": bool, ...}}, "cleanliness": 0-10, "defects": [short strings]}}
Questions:
{_checks_block(spec)}"""
    j = vlm_json(p, [concept, sp])
    good, miss = _eval_checks(spec, j, tolerate=1)
    m_ok = True; why = [("question ratee : " + q) for q in miss]
    r = spec.get("ratios", {})
    for k in ("w_over_h", "d_over_h"):
        if k in r and not (r[k][0] <= metrics[k] <= r[k][1]): m_ok = False; why.append(f"{k}={metrics[k]} hors {r[k]}")
    if spec.get("contacts_expected") and metrics["contacts"] != spec["contacts_expected"]: m_ok = False; why.append(f"contacts sol={metrics['contacts']} (attendu {spec['contacts_expected']})")
    if metrics["main_share"] < 0.9: m_ok = False; why.append(f"pieces detachees (main_share={metrics['main_share']})")
    v_ok = good and j.get("extra_or_missing_limbs") is False and j.get("floating_or_broken_parts") is False and j.get("cleanliness", 0) >= 6 \
        and (spec.get("count_expected") is None or j.get("legs_count") == spec["count_expected"])
    score = (len(spec["checks"]) - len(miss)) * 2 + j.get("cleanliness", 0) if "parse_error" not in j else 0
    return m_ok and v_ok, score, j, why



def judge_pair(spec, a, b):
    """Juge PAR PAIRES (recommande par la litterature) : lequel ressemble le plus a la reference ? Deux ordres, vainqueur seulement si coherent."""
    def ask(x, y):
        p = f"""Image 1 is the REFERENCE design of a game creature. Image 2 is candidate A, image 3 is candidate B (redraws of the reference).
Which candidate is more faithful to the reference design (shape, proportions, colors, distinctive features) AND looks more appealing as a polished game creature?
Return ONLY JSON: {{"winner": "A" or "B"}}"""
        if spec.get("t2i"):
            p = p.replace("Image 1 is the REFERENCE design of a game creature.", "Image 1 is a blank page, ignore it. The intended design is: " + spec["describe"] + ".").replace("redraws of the reference", "drawings of it").replace("faithful to the reference design", "faithful to the description")
        return vlm_json(p, [os.path.join(HERE, spec["ref"]), x, y]).get("winner")
    w1 = ask(a, b); w2 = ask(b, a)
    if w1 == "A" and w2 == "B": return a
    if w1 == "B" and w2 == "A": return b
    return None  # position biaisee ou egalite -> on garde le meilleur score


def judge_views(spec, front, side, back):
    sheet = Image.new("RGB", (3 * 512, 512), "white")
    for i, f in enumerate((front, side, back)):
        im = Image.open(f).convert("RGB"); im.thumbnail((512, 512)); sheet.paste(im, (i * 512, 0))
    sp = os.path.join(os.path.dirname(front), "views_sheet_" + os.path.basename(front)); sheet.save(sp)
    p = f"""This sheet shows THREE views of the SAME game creature: left = front/three-quarter, middle = right side, right = back.
Answer strictly with true or false. Return ONLY JSON: {{"same_creature": bool (same colors, same parts, same style in all 3 views), "back_plausible": bool (the back view shows the creature from behind, coherent with the front),
"limbs_consistent": bool (same number of legs/arms/wings in all views), "defects": [short strings]}}
The creature is: {spec['describe']}."""
    j = vlm_json(p, [sp])
    ok = j.get("same_creature") is True and j.get("back_plausible") is True and j.get("limbs_consistent") is True
    return ok, j, sp


def stage_views(spec, st):
    """LoRA Multiple Angles : vues de cote et de dos du meilleur concept ; si incoherentes, on essaie le concept suivant. Reordonne st['concepts']."""
    N = spec["name"]; adir = st["dir"]; pool = [c for c in st["concepts"] if c["ok"]] or st["concepts"][:2]
    # departage par paires des deux meilleurs
    if len(pool) >= 2:
        w = judge_pair(spec, pool[0]["file"], pool[1]["file"])
        if w == pool[1]["file"]: pool[0], pool[1] = pool[1], pool[0]
        log(N, "paires :", os.path.basename(w) if w else "pas de vainqueur net")
    good = []
    for c in pool[:3]:
        base = os.path.splitext(os.path.basename(c["file"]))[0]
        side = qwen_concept(spec, "<sks> right side view eye-level shot medium shot", 7, base + "_vside", src=c["file"], angle_lora=True)
        back = qwen_concept(spec, "<sks> back view eye-level shot medium shot", 7, base + "_vback", src=c["file"], angle_lora=True)
        if not (side and back): continue
        for f, nm in ((side, "side"), (back, "back")): shutil.copy(f, os.path.join(adir, f"{base}_{nm}.png"))
        ok, j, sp = judge_views(spec, c["file"], side, back)
        c["views"] = {"ok": ok, "judge": j, "sheet": sp}
        log(N, "vues", base, "OK" if ok else "KO", json.dumps(j, ensure_ascii=False)[:300])
        if ok: good.append(c); break
    rest = [c for c in st["concepts"] if c not in good]
    st["concepts"] = good + rest
    json.dump(st, open(os.path.join(adir, "state.json"), "w"), indent=1)
    ollama_unload()


# ---------------------------------------------------------------- etapes
def stage_concept(spec, st, rounds, ncand):
    N = spec["name"]; adir = st["dir"]; fixes = []
    cands = st.setdefault("concepts", [])
    for rd in range(rounds):
        prompt = spec["concept_prompt"] + (" " + " ".join(fixes) if fixes else "")
        round_c = []
        for k in range(ncand):
            seed = 1000 * (rd + 1) + 42 + 7 * k
            log(N, "concept round", rd, "seed", seed)
            f = qwen_concept(spec, prompt, seed, f"{N}_auto_r{rd}_s{seed}")
            if not f: continue
            dst = os.path.join(adir, f"concept_r{rd}_s{seed}.png"); shutil.copy(f, dst)
            round_c.append(dst)
        for c in round_c:
            ok, score, j = judge_concept(spec, c)
            log(N, os.path.basename(c), "OK" if ok else "KO", score, json.dumps(j, ensure_ascii=False)[:400])
            cands.append({"file": c, "ok": ok, "score": score, "judge": j, "round": rd})
            if j.get("fix") and not ok: fixes = [j["fix"]] if len(fixes) == 0 else fixes[:1] + [j["fix"]]
        if any(c["ok"] for c in cands if c["round"] == rd): break
        log(N, "round", rd, "sans candidat valide ; corrections :", fixes)
    cands.sort(key=lambda c: (c["ok"], c["score"]), reverse=True)
    json.dump(st, open(os.path.join(adir, "state.json"), "w"), indent=1)
    ollama_unload()


def stage_mesh(spec, st, tries):
    N = spec["name"]; adir = st["dir"]; meshes = st.setdefault("meshes", [])
    for ci, c in enumerate(st["concepts"][:2]):
        for t in range(tries):
            seed = 100 + 17 * t + 5 * ci
            log(N, "TRELLIS concept", os.path.basename(c["file"]), "seed", seed)
            g = trellis(c["file"], N, seed, adir)
            if not g: continue
            comfy_stop()
            rd = os.path.join(adir, f"renders_c{ci}_s{seed}")
            r = subprocess.run([sys.executable, RUN_BLENDER, "--empty", os.path.join(HERE, "mesh_check.py"), "--", g, rd, N], capture_output=True, text=True)
            line = next((l for l in (r.stdout + r.stderr).splitlines() if l.startswith("{") and '"rendus"' in l), None)
            if not line: log(N, "mesh_check echec", (r.stdout + r.stderr)[-300:]); continue
            m = json.loads(line)
            ok, score, j, why = judge_mesh(spec, c["file"], m["rendus"], m)
            log(N, os.path.basename(g), "OK" if ok else "KO", score, why, json.dumps(j, ensure_ascii=False)[:400])
            meshes.append({"glb": g, "ok": ok, "score": score, "metrics": {k: v for k, v in m.items() if k != "rendus"}, "judge": j, "why": why, "sheet": os.path.join(rd, "sheet.png"), "concept": c["file"]})
            json.dump(st, open(os.path.join(adir, "state.json"), "w"), indent=1)
            if ok: break
        if any(x["ok"] for x in meshes): break
    meshes.sort(key=lambda x: (x["ok"], x["score"]), reverse=True)
    json.dump(st, open(os.path.join(adir, "state.json"), "w"), indent=1)
    ollama_unload()


def report(spec, st):
    N = spec["name"]; L = [f"# Rapport auto_gen -- {N}", ""]
    for c in st.get("concepts", []): L.append(f"- concept `{os.path.basename(c['file'])}` : {'OK' if c['ok'] else 'KO'} score {c['score']} | {json.dumps(c['judge'], ensure_ascii=False)[:300]}")
    for m in st.get("meshes", []): L.append(f"- mesh `{os.path.basename(m['glb'])}` : {'OK' if m['ok'] else 'KO'} score {m['score']} | {m['metrics']} | {m['why']} | {json.dumps(m['judge'], ensure_ascii=False)[:300]}")
    best = (st.get("meshes") or [None])[0]
    L += ["", f"**Meilleur** : {best['glb'] if best else 'aucun'} ({'OK' if best and best['ok'] else 'a regarder'})"]
    open(os.path.join(st["dir"], "rapport.md"), "w", encoding="utf-8").write("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--stage", default="all")
    ap.add_argument("--concept-rounds", type=int, default=3); ap.add_argument("--cands", type=int, default=3); ap.add_argument("--mesh-tries", type=int, default=2)
    a = ap.parse_args()
    spec = json.load(open(os.path.join(HERE, a.spec), encoding="utf-8")); N = spec["name"]
    adir = os.path.join(ROOT, "Art", "Source", N, "auto"); os.makedirs(adir, exist_ok=True)
    sp = os.path.join(adir, "state.json")
    st = json.load(open(sp)) if os.path.exists(sp) else {}
    st["dir"] = adir
    try:
        if a.stage in ("concept", "all"): stage_concept(spec, st, a.concept_rounds, a.cands)
        if a.stage in ("views", "all"): stage_views(spec, st)
        if a.stage in ("mesh", "all"): stage_mesh(spec, st, a.mesh_tries)
    finally:
        comfy_stop(); ollama_unload(); report(spec, st)
    log(N, "termine ->", os.path.join(adir, "rapport.md"))
