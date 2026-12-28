# Lot 3 (scenes muettes) : fee et forgeron nain. Images de Nico -> retouche Qwen (pose en A, sans effets,
# ailes / marteau retires : faits a part) -> TRELLIS.2. Editeur UE ferme (RAM / VRAM).
# Usage : python lot3_gen.py concept|mesh [--only Fee|Nain_marteau|...] [--res 1536]
import argparse, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import auto_gen as G

SRC = os.path.join(G.ROOT, "Art", "Source")
IMAGES = r"C:\Users\nmarc\Documents\3d_models\Nouvelles images"
FOND = (" Plain flat white background, soft even lighting, no glow, no sparkles, no particles, no swirls, no ground shadow,"
        " no text. Keep exactly the same character design, colors, proportions and painting style.")
ASSETS = {
    "Fee": ("Fée mana.png",
            "Remove the wings completely. Remove all the glowing ribbons, swirls, stars and flowers floating around her."
            " Full body front view of the same fairy, symmetrical A-pose, arms straight and away from the body, fingers"
            " visible, both legs straight and slightly apart. KEEP HER VERY LONG HAIR: thick wavy locks starting light"
            " green on the head and fading to pink and lilac at the tips, reaching down to her knees, hanging behind her"
            " back and visible on both sides of her body, not flying sideways. Keep the layered petal dress with its"
            " long green leaf panels. KEEP ALL HER ORNAMENTS exactly as in the image: the big white flower brooch with a"
            " yellow heart and white collar at her neck, the green criss-cross vine bands around both arms, the bracelet"
            " of purple flowers on her wrist, the vine ties with small leaves around both ankles. The dress petals keep"
            " their rainbow colors: green, blue, pink, yellow and purple." + FOND),
    "Fee_ailes": ("Fée mana.png",
                  "Show only the pair of translucent butterfly wings of this image, alone, flat and perfectly front facing,"
                  " symmetrical, fully visible and complete including the inner parts near the body, with their glowing"
                  " cream veins and their yellow, green, light blue and red colors. No girl, no body, no hair. Plain flat"
                  " pure white background, no sparkles, no swirls, no glow, no text."),
    # regeneration du 28/12 : pose en T pour que les membres ne soient pas soudes aux habits
    "Fee_T": ("Fée mana.png",
              "Change only her pose to a strict T-pose: both arms stretched straight out horizontally at shoulder height,"
              " palms down, fingers together. A large empty white gap between her arms and her hair and dress: nothing"
              " touches the arms or the hands. Her long hair hangs straight down behind her back, narrow, not wider than"
              " her hips, never above or across the arms. The long green leaf panels of the dress are narrow and hang"
              " close to the legs. Legs straight and clearly apart. Keep the same face, colors, dress and painting style."
              " Plain flat white background."),
    "Nain_T": ("Nain forgeron.png",
               "Change only his pose to a strict T-pose: both arms stretched straight out horizontally at shoulder height,"
               " empty open gloved hands, palms down. A large empty white gap between the arms and the body, coat, belt and"
               " pouches: nothing touches the arms or the hands. Legs straight and clearly apart. Keep the same helmet with"
               " horns, dark face with glowing eyes, white beard, apron with mountain emblem, clothes, colors and painting"
               " style. Plain flat white background."),
    "Nain": ("Nain forgeron.png",
             "Remove the hammer completely. Remove all the flames, swirls and rocks. Full body front view of the same dwarf"
             " blacksmith, symmetrical A-pose, both arms straight down and away from the body with empty open gloved hands,"
             " feet apart. Keep the horned blue helmet, the dark face with two glowing eyes, the white beard, the apron"
             " with the mountain emblem, the belt and the pouch." + FOND),
    "Nain_marteau": ("Nain forgeron.png",
                     "Show only the big stone forging hammer of this image, alone: heavy segmented stone head with glowing"
                     " orange seams and a leather wrapped wooden handle. The hammer stands vertically, head at the top,"
                     " seen from the front, three quarter. No character, no hands." + FOND),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["concept", "mesh"])
    ap.add_argument("--only"); ap.add_argument("--res", type=int, default=1536); ap.add_argument("--seed", type=int, default=3100)
    a = ap.parse_args()
    for name, (image, prompt) in ASSETS.items():
        if a.only and a.only != name: continue
        d = os.path.join(SRC, name, "auto"); os.makedirs(d, exist_ok=True)
        ref = os.path.join(SRC, name, name + "_ref.png")
        if not os.path.exists(ref): shutil.copy(os.path.join(IMAGES, image), ref)
        concept = os.path.join(d, "concept.png")
        if a.stage == "concept":
            f = G.qwen_concept({"ref": ref}, prompt, a.seed, f"{name}_s{a.seed}", src=ref)
            if not f: sys.exit("concept absent : " + name)
            shutil.copy(f, concept); G.log(name, "concept", concept)
        else:
            shutil.copy(concept, os.path.join(G.COMFY_IN, f"{name}_auto.png"))
            prefix = f"{name}_r{a.res}_s{a.seed}"; G.comfy_start()
            r = subprocess.run([sys.executable, G.RUN_PROMPT, G.TRELLIS, "--min-free-vram", "6000", "--prefix", prefix,
                                "--image", f"{name}_auto.png", "--seed", str(a.seed), "--set", '147.reference_mesh=["241",0]',
                                "--set", "186.target_face_count=300000", "--set", f"94.target_resolution={a.res}", "--copy-to", d],
                               capture_output=True, text=True, timeout=1500)
            g = os.path.join(d, prefix + ".glb")
            if not os.path.exists(g): sys.exit("TRELLIS echec %s : %s" % (name, (r.stdout + r.stderr)[-800:]))
            G.log(name, "mesh", g)
    G.comfy_stop()


if __name__ == "__main__":
    main()
