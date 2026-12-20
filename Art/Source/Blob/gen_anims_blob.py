# Genere anims_blob.json (clips du blob vert pour Art/Pipeline/Blender/anim_build.py). Ne pas editer a la main.
# Le blob n'a pas de membres : tout passe par l'ecrasement du corps (volume conserve), le deplacement avant / haut et le sommet "top" (gelee).
# Usage : python gen_anims_blob.py
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Pipeline", "Blender"))
from anim_lib import *

clips = []
clips.append(clip("A_Blob_Idle", 60, [
    {"f": 0, "ecrasement": 1.0, "roulis": -1.5, "sommet.pli": 0}, {"f": 15, "ecrasement": 0.93, "roulis": 0, "sommet.pli": 4},
    {"f": 30, "ecrasement": 1.0, "roulis": 1.5, "sommet.pli": 0}, {"f": 45, "ecrasement": 0.95, "roulis": 0, "sommet.pli": -4},
    {"f": 60, "ecrasement": 1.0, "roulis": -1.5, "sommet.pli": 0}], boucle=True))
# Hop : petits bonds en avant (ecrase - etire en l'air - rebond a l'atterrissage)
def hop(f0, dist, haut, dur):
    a = dur // 4
    return [{"f": f0, "ecrasement": 1.0, "haut": 0, "avant": 0},
            {"f": f0 + a, "ecrasement": 0.7, "haut": 0, "avant": 0.0, "interp": "sortie"},
            {"f": f0 + 2 * a, "ecrasement": 1.22, "haut": haut, "avant": dist * 0.55, "interp": "entree"},
            {"f": f0 + 3 * a, "ecrasement": 1.1, "haut": haut * 0.25, "avant": dist * 0.9},
            {"f": f0 + dur, "ecrasement": 0.82, "haut": 0, "avant": dist, "interp": "entree"}]
clips.append(clip("A_Blob_Hop", 32, fusion(hop(0, 0.0, 0.2, 16), [{"f": 0, "sommet.pli": 0}], hop(16, 0.0, 0.2, 14), [{"f": 32, "ecrasement": 1.0, "haut": 0, "avant": 0}]), boucle=True))
# Saut sur la cible : ecrase, bond en cloche, s'abat (impact f22), rebondit en gelee
clips.append(clip("A_Blob_Attack_Leap", 46, [
    {"f": 0, "ecrasement": 1.0, "haut": 0, "avant": 0},
    {"f": 10, "ecrasement": 0.6, "haut": 0, "avant": -0.08, "sommet.pli": 10, "interp": "sortie"},
    {"f": 16, "ecrasement": 1.35, "haut": 0.55, "avant": 0.5, "sommet.pli": -10, "interp": "entree"},
    {"f": 22, "ecrasement": 0.5, "haut": 0, "avant": 1.0, "sommet.pli": 16, "interp": "entree"},
    {"f": 28, "ecrasement": 1.15, "haut": 0.06, "avant": 0.95, "sommet.pli": -6},
    {"f": 36, "ecrasement": 0.92, "haut": 0, "avant": 0.8},
    {"f": 46, "ecrasement": 1.0, "haut": 0, "avant": 0, "sommet.pli": 0}], evenements={"saut_decollage": 14, "saut_impact": 22}))
# Crachat : gonfle (etire en hauteur), tremble, expulse un jet de gelee (tir f26)
clips.append(clip("A_Blob_Attack_Spit", 46, [
    {"f": 0, "ecrasement": 1.0, "avant": 0, "tangage": 0},
    {"f": 14, "ecrasement": 1.3, "avant": -0.06, "tangage": -10, "sommet.pli": -8, "interp": "sortie"},
    {"f": 20, "ecrasement": 1.36, "avant": -0.08, "tangage": -14, "roulis": 3},
    {"f": 23, "ecrasement": 1.32, "roulis": -3},
    {"f": 26, "ecrasement": 0.72, "avant": 0.1, "tangage": 12, "sommet.pli": 14, "roulis": 0, "interp": "entree"},
    {"f": 34, "ecrasement": 1.08, "avant": 0.04, "tangage": 3},
    {"f": 46, "ecrasement": 1.0, "avant": 0, "tangage": 0, "sommet.pli": 0}], evenements={"crachat_tir": 26}))
clips.append(clip("A_Blob_Hit", 18, [
    {"f": 0, "ecrasement": 1.0, "avant": 0, "roulis": 0}, {"f": 3, "ecrasement": 0.62, "avant": -0.12, "roulis": 9, "sommet.pli": 14, "interp": "sortie"},
    {"f": 8, "ecrasement": 1.14, "avant": -0.04, "roulis": -3, "sommet.pli": -6}, {"f": 18, "ecrasement": 1.0, "avant": 0, "roulis": 0, "sommet.pli": 0}]))
# Mort : se vide en flaque (ecrasement a 0.18), tremble puis se stabilise
clips.append(clip("A_Blob_Death", 50, [
    {"f": 0, "ecrasement": 1.0, "haut": 0}, {"f": 6, "ecrasement": 1.2, "haut": 0.03, "sommet.pli": -8, "interp": "sortie"},
    {"f": 16, "ecrasement": 0.35, "haut": 0, "interp": "entree"}, {"f": 22, "ecrasement": 0.5}, {"f": 30, "ecrasement": 0.22}, {"f": 38, "ecrasement": 0.28},
    {"f": 50, "ecrasement": 0.18, "sommet.pli": 0}], suivi=False))

spec = {"_doc": "Clips du blob vert (mob) pour Art/Pipeline/Blender/anim_build.py ; genere par gen_anims_blob.py. 30 i/s, sur place. evenements = frames a reporter en AnimNotify dans UE.",
        "_fichier": "anims_blob.json", "armature": "Armature_Blob", "mesh": "SK_Blob", "fps": 30, "sol": True,
        "corps": "body", "masse": "body_squash",
        "simples": {"sommet": "top"},
        "suivis_simples": {"sommet": {"raideur": 120, "amorti": 5, "gain": 140, "gain_haut": 1.0}},
        "clips": clips}
ecrire(spec, __file__)
