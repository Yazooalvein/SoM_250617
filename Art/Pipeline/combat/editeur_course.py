"""Fabrique editeur_course.html a partir de course_data.json (positions exportees de MF_Unarmed_Jog_Fwd / MM_Idle)."""
import json
import pathlib

ici = pathlib.Path(__file__).parent
data = json.loads((ici / "course_data.json").read_text(encoding="utf-8"))
data["duree"] = (data["fin"] - data["debut"]) / 0.92  # une foulee, a la vitesse jouee par BS_1HSword_Walk_Run
page = (ici / "editeur_course.src.html").read_text(encoding="utf-8")
(ici / "editeur_course.html").write_text(page.replace("__DATA__", json.dumps(data)), encoding="utf-8")
print("ok", len(data["course"]), "images", round(data["duree"], 2), "s")
