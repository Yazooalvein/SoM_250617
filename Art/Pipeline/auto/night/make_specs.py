# Genere specs/night_*.json + run_night.sh pour la nuit de generation (props C2, armes de base, mobs, boss).
# Usage : python make_specs.py   (depuis Art/Pipeline/auto/night/)
import json, os

HERE = os.path.dirname(os.path.abspath(__file__)); AUTO = os.path.dirname(HERE); SPECS = os.path.join(AUTO, "specs")

STYLE = ("stylized 3D-rendered fantasy game asset, polished hand-painted look, soft saturated colors, rounded chunky readable shapes, "
         "warm lush fantasy-plains mood, single object centered, three-quarter view, plain pure white background, no shadow, no ground, no text, no frame, no border")
BROAD = {"w_over_h": [0.02, 3.5], "d_over_h": [0.01, 3.5]}


def prop(name, desc, check, h, tris=6000, kind="object", ratios=None):
    return {"name": name, "ref": "refs/blank_ref.png", "kind": kind, "height_m": h, "tris": tris,
            "concept_prompt": f"Draw on this blank white canvas: {desc}. {STYLE}.",
            "describe": desc, "count_question": "How many separate objects are drawn? Put the number in legs_count.",
            "count_expected": None, "contacts_expected": None, "ratios": ratios or BROAD,
            "checks": [[check, True], ["Is there a character, an animal, a landscape or any text in the picture?", False]]}


# ------------------------------------------------------------------ props C2 (plaine) -- 32
PROPS = [
    # roches
    ("Prop_RocheGrosse", "a large mossy boulder of grey-brown stone with green moss and a few small flowers at its base", "Is it a large rock or boulder?", 2.5),
    ("Prop_RocheMoyenne", "a medium rounded rock of grey stone with patches of moss", "Is it a rock?", 1.2),
    ("Prop_AmasPierres", "a small cluster of three stacked flat stones and pebbles", "Is it a group of stones?", 0.5),
    ("Prop_Menhir", "a tall ancient standing stone menhir with faint carved runes and moss at the base", "Is it a tall standing stone?", 3.0),
    ("Prop_RocheMousse", "a flat-topped rock thickly covered in bright green moss and tiny mushrooms", "Is it a rock covered with moss?", 1.0),
    # vegetation
    ("Prop_ArbreVivantA", "a round-crowned leafy tree with a thick twisting trunk and a lush green canopy", "Is it a tree with green leaves?", 6.0),
    ("Prop_ArbreVivantB", "a slender tree with a light-green drooping canopy and a pale trunk, a few orange fruits", "Is it a tree with green leaves?", 5.0),
    ("Prop_ArbreMortA", "a dead leafless tree with a twisted grey trunk and bare crooked branches", "Is it a dead tree without leaves?", 5.0),
    ("Prop_ArbreMortB", "a broken dead tree trunk, split and hollow at the top, bare short branches", "Is it a dead tree trunk without leaves?", 3.5),
    ("Prop_Souche", "a big cut tree stump with visible growth rings and a few roots, moss on one side", "Is it a tree stump?", 0.8),
    ("Prop_BuissonA", "a round green leafy bush with small red berries", "Is it a bush?", 1.0),
    ("Prop_BuissonB", "a bushy shrub with violet flowers and dense green leaves", "Is it a bush or shrub?", 1.0),
    ("Prop_HerbeHaute", "a tuft of tall green grass blades with a few violet wildflowers", "Is it a tuft of grass?", 0.8),
    ("Prop_Fleurs", "a small patch of violet and white wildflowers with green leaves", "Is it a group of flowers?", 0.4),
    ("Prop_Fougere", "a large green fern plant with arching fronds", "Is it a fern plant?", 0.8),
    # architecture
    ("Prop_PilierIntact", "an ancient stone pillar, square section, weathered with moss and a simple carved band", "Is it a stone pillar?", 3.5),
    ("Prop_PilierBrise", "a broken ancient stone pillar, snapped at an angle with a jagged top, moss and cracks", "Is it a broken stone pillar?", 2.0),
    ("Prop_PilierEnfoui", "an ancient stone pillar half buried in earth and leaning, covered with moss and vines", "Is it a leaning stone pillar?", 2.0),
    ("Prop_ArcheRuine", "a ruined stone archway with one side collapsed, mossy weathered stones", "Is it a stone arch?", 3.5),
    ("Prop_MurRuine", "a low crumbling ruined stone wall section with moss on top", "Is it a stone wall?", 1.2),
    ("Prop_DalleGravee", "a flat square stone slab lying on the ground with a carved glowing-free spiral pattern, mossy edges", "Is it a flat stone slab?", 0.3),
    ("Prop_StatueUsee", "a weathered worn stone statue of a small hooded guardian figure on a square plinth, moss and cracks", "Is it a stone statue?", 2.2),
    # objets
    ("Prop_Caisse", "a sturdy wooden crate with iron corner brackets, planks slightly worn", "Is it a wooden crate?", 0.8),
    ("Prop_CaisseBrisee", "a broken wooden crate with splintered planks and one side collapsed", "Is it a broken wooden crate?", 0.7),
    ("Prop_Tonneau", "a wooden barrel with two iron hoops, slightly worn", "Is it a wooden barrel?", 0.9),
    ("Prop_TorcheMurale", "a wall torch in an iron bracket with a lit orange flame, short wooden handle", "Is it a torch with a flame?", 0.8),
    ("Prop_TorchePied", "a standing torch on a tall wooden post with iron wrapping and a lit orange flame", "Is it a torch with a flame on a post?", 1.8),
    ("Prop_Brasero", "an iron brazier bowl on three legs filled with glowing embers and a small flame", "Is it a brazier with fire?", 1.0),
    ("Prop_Panneau", "a wooden signpost with two blank arrow-shaped boards on a post", "Is it a wooden signpost?", 1.8),
    ("Prop_CharretteCassee", "a broken wooden cart tipped on one side with a missing wheel and spilled planks", "Is it a broken wooden cart?", 1.3),
    ("Prop_TasFoin", "a round haystack pile of golden hay with a pitchfork-free simple shape", "Is it a pile of hay?", 1.2),
    ("Prop_TenteLambeaux", "a small ragged canvas tent, patched and torn, held by wooden poles", "Is it a tent?", 1.8),
]

# ------------------------------------------------------------------ armes (premieres versions de base) -- 6
WSTYLE = "stylized 3D-rendered fantasy RPG weapon, polished hand-painted look, simple basic starter-gear design, whole weapon visible, centered, plain pure white background, no hand, no character, no shadow, no text, no frame"
WEAPONS = [
    ("Arme_EpeeBronze1M", "a basic one-handed bronze sword, short straight bronze blade, simple cross guard, leather-wrapped grip, round pommel, held pointing straight up", "Is it a short sword with a bronze blade?", 0.9, 3500),
    ("Arme_Epee2M", "a basic two-handed iron greatsword, long broad straight blade, long grip, plain cross guard, held pointing straight up", "Is it a long two-handed sword?", 1.5, 4000),
    ("Arme_Fouet", "a basic brown leather whip with a wooden handle, the long braided leather lash loosely coiled in a neat spiral below the handle, handle on top", "Is it a whip with a leather lash?", 0.7, 3500),
    ("Arme_Arc", "a basic wooden hunting bow with a taut string and leather grip, simple curved limbs, held vertically", "Is it a bow with a string?", 1.3, 3500),
    ("Arme_JavelotAbime", "a damaged old javelin, wooden shaft slightly cracked and bent, rusty chipped iron spearhead, frayed cloth wrap on the grip, held pointing straight up", "Is it a javelin or short spear?", 1.6, 3500),
    ("Arme_Hache2M", "a basic two-handed battle axe, long wooden haft, one big single-bladed iron axe head slightly notched, held pointing straight up", "Is it a large axe?", 1.4, 4000),
]

# ------------------------------------------------------------------ mobs + boss (refs recadrees des captures du 21/12)
MOBSTYLE = ("Redraw this creature as a polished cute stylized 3D-rendered game character for an action RPG: full body, front three-quarter view, centered, "
            "plain pure white background, no shadow, no text, no frame, no border. Keep the same design as the reference: ")
MOBS = [
    {"name": "ChobinHood", "ref": "refs/chobinhood_ref.png", "height_m": 1.0, "tris": 9000, "kind": "creature",
     "concept_prompt": MOBSTYLE + "a small humanoid rodent (raccoon-like) archer standing upright on two legs, orange-brown fur, big round ears sticking out of a pointed orange hood, "
     "a green tunic, green tights and brown boots, a long bushy striped tail, holding a wooden bow with an arrow nocked.",
     "describe": "a small upright rodent archer in an orange hood with round ears, green tunic and tights, bushy tail, holding a bow",
     "count_question": "How many LEGS (feet touching the ground) does the creature have?", "count_expected": 2, "contacts_expected": None,
     "ratios": {"w_over_h": [0.3, 1.2], "d_over_h": [0.2, 1.2]},
     "checks": [["Is there an orange hood with round animal ears?", True], ["Is there a green tunic or green clothing?", True],
                ["Is it holding a bow?", True], ["Does it stand upright on two legs?", True], ["Is it a scary horror monster?", False]]},
    {"name": "Lullabud", "ref": "refs/lullabud_ref.png", "height_m": 0.9, "tris": 9000, "kind": "creature",
     "concept_prompt": MOBSTYLE + "a carnivorous flower monster rooted on the ground: a huge pink flower head with big layered pink petals and a yellow face-like center with a wide mouth and sharp teeth, "
     "on a short thick green stem with two green leaves and a few small roots; the head is large and round, ready to bite.",
     "describe": "a carnivorous plant with a big pink petalled flower head, a yellow toothy mouth in the center, short green stem and leaves",
     "count_question": "How many LEGS or feet does the creature have? Answer 0 if it is a plant rooted in the ground.", "count_expected": None, "contacts_expected": None,
     "ratios": {"w_over_h": [0.3, 2.0], "d_over_h": [0.3, 2.0]},
     "checks": [["Is there a big pink flower head with petals?", True], ["Is there a yellow center with a mouth or face?", True],
                ["Is there a green stem or leaves?", True], ["Is it a plant monster rather than an animal or humanoid?", True]]},
    {"name": "JewelEater", "ref": "refs/jeweleater_ref.png", "height_m": 2.6, "tris": 14000, "kind": "creature",
     "concept_prompt": MOBSTYLE + "a huge mole-like beast boss on four legs, shaggy brown fur with a spiky ridge of long fur along its back, a long pointed pale snout with small angry eyes, "
     "enormous front paws with long dark curved claws, pale fur tufts on the paws and cheeks, low heavy body close to the ground.",
     "describe": "a huge shaggy brown mole beast with a spiky fur ridge, long pale snout and enormous clawed front paws",
     "count_question": "How many LEGS (paws touching the ground) does the creature have?", "count_expected": None, "contacts_expected": None,
     "ratios": {"w_over_h": [0.5, 3.5], "d_over_h": [0.8, 4.0]},
     "checks": [["Is it a mole-like animal with brown shaggy fur?", True], ["Does it have huge front claws?", True],
                ["Is there a spiky ridge of fur on the back?", True], ["Is it standing on four legs, low to the ground?", True]]},
]


def write(spec):
    json.dump(spec, open(os.path.join(SPECS, "night_" + spec["name"] + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


order = []
for m in MOBS: write(m); order.append(("mob", m["name"]))
for n, d, c, h, t in WEAPONS:
    s = prop(n, d, c, h, tris=t, kind="weapon"); s["concept_prompt"] = f"Draw on this blank white canvas: {d}. {WSTYLE}."; write(s); order.append(("weapon", n))
for n, d, c, h in PROPS: write(prop(n, d, c, h)); order.append(("prop", n))

lines = ["#!/bin/bash",
         "# Nuit de generation : mobs -> armes -> props. Reprise automatique (state.json) : relancer le script saute les assets ayant un done.flag.",
         'cd "$(dirname "$0")/.."', 'PY="C:/AI/ComfyUI/python_embeded/python.exe"', 'L=night/night.log', 'echo "=== DEBUT $(date)" >> $L']
for kind, n in order:
    sp = f"specs/night_{n}.json"
    if kind == "mob":
        lines.append(f'F=../../Source/{n}/auto/done.flag; [ -f $F ] || {{ $PY auto_gen.py {sp} --stage all >> $L 2>&1; touch $F; echo "{n} fini $(date)" >> $L; }}')
    else:
        lines.append(f'F=../../Source/{n}/auto/done.flag; [ -f $F ] || {{ $PY auto_gen.py {sp} --stage concept --concept-rounds 2 --cands 2 >> $L 2>&1; $PY auto_gen.py {sp} --stage mesh --mesh-tries 2 >> $L 2>&1; touch $F; echo "{n} fini $(date)" >> $L; }}')
lines.append('echo "=== FIN $(date)" >> $L')
open(os.path.join(HERE, "run_night.sh"), "w", newline="\n").write("\n".join(lines) + "\n")
print(len(order), "specs ecrites")
