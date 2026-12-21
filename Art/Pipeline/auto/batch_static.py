# Lance prop_chain.sh sur tous les props/armes de la nuit (hauteurs lues dans specs/night_*.json), puis rend les apercus.
# Usage : python batch_static.py   (journal : night/batch_static.log ; reprise : saute les assets ayant export/SM_<N>.fbx)
import glob, json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = os.path.join(HERE, "night", "batch_static.log")
R = r"C:/Users/nmarc/.claude/plugins/cache/blender-agent-skills/blender-agent-skills/2.0.0/skills/blender-core/scripts/run_in_blender.py"
DENSE = {"Prop_ArbreVivantA", "Prop_ArbreVivantB", "Prop_ArbreMortA", "Prop_BuissonA", "Prop_BuissonB", "Prop_HerbeHaute", "Prop_Fougere",
         "Prop_Fleurs", "Prop_TenteLambeaux", "Prop_ArcheRuine", "Prop_StatueUsee", "Prop_CharretteCassee"}
def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(map(str, a)); print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")
for sp in sorted(glob.glob(os.path.join(HERE, "specs", "night_*.json"))):
    s = json.load(open(sp, encoding="utf-8")); n = s["name"]
    if not (n.startswith("Prop_") or n.startswith("Arme_")): continue
    exp = f"C:/AI/Blender/{n}/export/SM_{n}.fbx"
    if os.path.exists(exp): log(n, "deja fait"); continue
    tris = 2500 if n.startswith("Arme_") else (4500 if n in DENSE else 3000)
    t0 = time.time()
    r = subprocess.run(["bash", os.path.join(HERE, "prop_chain.sh"), n, str(s["height_m"]), str(tris)], capture_output=True, text=True)
    ok = os.path.exists(exp)
    log(n, "OK" if ok else "ECHEC", f"{time.time() - t0:.0f}s", tris, "tris", "" if ok else (r.stdout + r.stderr)[-300:].replace("\n", " | "))
    if ok:
        subprocess.run([sys.executable if False else "python", R, "--blend", f"C:/AI/Blender/{n}/SK_{n}_T12_export.blend", os.path.join(HERE, "prop_preview.py"), "--", f"C:/AI/Blender/{n}/prev"], capture_output=True)
log("TERMINE")
