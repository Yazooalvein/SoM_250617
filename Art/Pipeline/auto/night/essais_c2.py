# Plusieurs maillages par creature, a departager a l'oeil (4 vues) : essais_c2.py Nom concept_index graine...
import json, os, subprocess, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import auto_gen as G
N, ci, seeds = sys.argv[1], int(sys.argv[2]), [int(s) for s in sys.argv[3:]]
adir = os.path.join(G.ROOT, "Art", "Source", N, "auto")
st = json.load(open(os.path.join(adir, "state.json")))
files = sorted((c["file"] for c in st["concepts"]), key=os.path.basename)
rows = []
for s in seeds:
    g = G.trellis(files[ci], N, s, adir)
    G.comfy_stop()
    rd = os.path.join(adir, f"essai_s{s}")
    r = subprocess.run([sys.executable, G.RUN_BLENDER, "--empty", os.path.join(G.HERE, "mesh_check.py"), "--", g, rd, N], capture_output=True, text=True)
    m = json.loads(next(l for l in (r.stdout + r.stderr).splitlines() if l.startswith("{") and '"rendus"' in l))
    row = Image.new("RGB", (2048, 512), "white")
    for i, f in enumerate(m["rendus"]): row.paste(Image.open(f).convert("RGB").resize((512, 512)), (i * 512, 0))
    rows.append(row); print(s, g, flush=True)
out = Image.new("RGB", (2048, 512 * len(rows)), "white")
for i, r in enumerate(rows): out.paste(r, (0, 512 * i))
out.resize((1600, 400 * len(rows))).save(os.path.join(adir, "essais.jpg"))
