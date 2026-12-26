# Planche de validation : par creature, meilleur concept + 4 rendus du meilleur maillage + verdict.
import glob, json, os
from PIL import Image, ImageDraw, ImageFont

AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(AUTO, "..", "..", "Source")
font = ImageFont.truetype("arial.ttf", 24)
rows = []
for f in sorted(glob.glob(os.path.join(AUTO, "specs", "c2_*.json"))):
    N = json.load(open(f, encoding="utf-8"))["name"]
    row = Image.new("RGB", (5 * 384, 420), "white"); d = ImageDraw.Draw(row)
    try: st = json.load(open(os.path.join(SRC, N, "auto", "state.json")))
    except Exception: st = {}
    m = (st.get("meshes") or [None])[0]
    concept = m["concept"] if m else (st.get("concepts") or [{}])[0].get("file")
    if concept and os.path.exists(concept): row.paste(Image.open(concept).convert("RGB").resize((384, 384)), (0, 36))
    if m and os.path.exists(m["sheet"]): row.paste(Image.open(m["sheet"]).convert("RGB").resize((1536, 384)), (384, 36))
    verdict = "pas de maillage" if not m else ("controle OK" if m["ok"] else "a regarder : " + "; ".join(m["why"])[:110])
    d.text((8, 6), f"{N} | {verdict}", fill="black", font=font)
    rows.append(row)
for p in range(0, len(rows), 5):
    part = rows[p:p + 5]
    sheet = Image.new("RGB", (part[0].width, 420 * len(part)), "white")
    for i, r in enumerate(part): sheet.paste(r, (0, 420 * i))
    sheet.save(os.path.join(AUTO, "night", f"planche_c2_{p // 5 + 1}.jpg"), quality=90)
