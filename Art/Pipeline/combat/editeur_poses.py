"""Fabrique editeur_poses.html avec les poses cles de hache_spec.py (ou des dernieres retouches)."""
import json
import pathlib

ici = pathlib.Path(__file__).parent
source = (ici / "hache_spec.py").read_text(encoding="utf-8")
espace = {}
exec(source.split("specs = dict(")[0], espace)
clips = {"hache_l1": "L1", "hache_l2": "L2", "hache_crochet2": "CROCHET", "hache_l3": "L3"}
data = {}
for nom, variable in clips.items():
    acc, complet = {}, []
    for cle in espace[variable]:
        acc = {**acc, **cle}  # chaque cle herite des champs absents
        complet.append(dict(acc))
    data[nom] = complet
retouches = ici / "retouches_hache.json"
if retouches.exists():
    data.update(json.loads(retouches.read_text(encoding="utf-8")))
page = (ici / "editeur_poses.src.html").read_text(encoding="utf-8")
(ici / "editeur_poses.html").write_text(page.replace("__DATA__", json.dumps(data)), encoding="utf-8")
print("ok", {n: len(v) for n, v in data.items()})
