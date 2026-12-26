# Fiches du bestiaire cendre / sable : creatures ORIGINALES (texte seul, toile blanche en entree de Qwen-Image-Edit).
import json, os
from PIL import Image

AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Image.new("RGB", (1024, 1024), "white").save(os.path.join(AUTO, "refs", "blank.png"))

STYLE = ("Cute colorful chibi monster in the spirit of 1990s Japanese fantasy action RPGs and their 3D remakes: oversized head, short chunky limbs, "
         "bright saturated colors, smooth glossy toy-like surfaces, simple clean shapes, big expressive mischievous eyes, playful not scary. 3D rendered game model. "
         "Whole object visible, front three-quarter view, centered, plain pure white background, no ground, no shadow, no text, no frame.")

# nom, hauteur (m), triangles, type, pattes attendues, description, questions (toutes attendues vraies)
A = [
 ("Dardecendre", 1.1, 9000, "creature", None,
  "a plump golden-yellow desert scorpion with a big round head-body, two oversized rounded pincers with violet tips, six short stubby legs, a thick beaded tail curled over its head ending in a violet stinger, two huge cheeky eyes",
  ["Is it a scorpion?", "Is the tail curled up over its back with a stinger?", "Does it have two big pincers?"]),
 ("Calebrasille", 0.8, 7000, "creature", None,
  "a round bright orange living pumpkin bomb with a big jagged carved grin glowing yellow inside, two slanted glowing eyes, a short green stem with a curly vine used as a burning fuse, two tiny root feet, no arms",
  ["Is it a pumpkin creature with a face?", "Is there a stem or fuse on top?", "Is the body round and orange?"]),
 ("Faucharde", 1.3, 14000, "creature", None,
  "a round smooth glossy orange critter with NO fur, mostly one big face with a grumpy mouth and big yellow eyes, two large curved ivory horns, standing on six thick sturdy curved blade legs of deep blue-violet, three on each side, well separated from each other",
  ["Is the body smooth without fur?", "Does it have two horns?", "Does it stand on thick blade-like legs?"]),
 ("PiafPillard", 1.0, 9000, "creature", 2,
  "a chubby white duck soldier with a big orange bill, an oversized round olive-green army helmet covering its eyebrows, a small green vest and backpack, orange webbed feet, small wings held away from the body, empty",
  ["Is it a duck?", "Is it wearing a green helmet?", "Is it standing on two legs?"]),
 ("Cuirasablon", 1.2, 10000, "creature", 4,
  "a stocky burrowing beast with bright golden armor plates over a lime-green body, a pointed beak-like snout with three short horns, large fan-shaped ears, big digging claws, short tail, four short legs",
  ["Does it have golden armor plates?", "Does it have horns or a pointed snout?", "Is it standing on four legs?"]),
 ("Braisillon", 0.9, 8000, "creature", 2,
  "a very round chubby bright yellow baby fire dragon, egg-shaped body with a cream belly, one big round friendly eye on each side, tiny nubby arms, two stout feet, small orange flame-shaped crest and a short tail with an orange flame tip",
  ["Is it a small chubby dragon creature?", "Is it mostly yellow?", "Does it have a tail?"]),
 ("Grondver", 1.0, 9000, "creature", None,
  "a cheerful-looking burrowing larva monster with a segmented bright red-orange body with yellow swirl patterns, lime-green belly, front half raised, round head with small blue pincers and big eyes, short blue hook legs, spiked tail tip",
  ["Is it a segmented larva or worm creature?", "Is the front part raised?", "Is it mostly red or orange?"]),
 ("GobelinCendre", 1.2, 9000, "creature", 2,
  "a chibi goblin with a huge head, magenta-pink skin, long pointed ears sticking out sideways, a small horned leather cap, a wide fanged grin, red tunic with a gold collar, brown gloves and boots, standing in an A-pose with arms away from the body, empty open hands",
  ["Is it a goblin with long or pointed ears?", "Is it standing upright on two legs with two arms?", "Are both hands empty (no weapon)?"]),
 ("Artificier", 2.0, 24000, "creature", 2,
  "an adult human villain commander, a boss with realistic adult proportions about seven heads tall, visible human face with sharp eyes and a cold smirk, swept back silver hair, emerald-green officer armor with bronze trim and large shoulder plates, long flame-orange half cape, a belt of round dark blue bombs, tall boots, standing in an A-pose with arms away from the body, empty open hands",
  ["Is it an adult human with a visible face (no helmet covering it)?", "Are the proportions adult, not chibi?", "Are both hands free of weapons?"]),
 ("DroneBraise", 0.7, 5000, "object", None,
  "a flying war drone, a mechanical gadget with no legs and no feet: a round steel-blue riveted sphere with one big round yellow glass lens, a short front cannon, two small side thrusters with orange flames, short brass spikes on top, hovering in the air",
  ["Is it a small mechanical flying device?", "Does it have a lens eye?", "Is it completely without legs, feet or boots?"]),
 ("FauveObsidienne", 2.4, 24000, "creature", 4,
  "a huge chunky bright orange tiger boss with dark brown stripes, a fluffy white beard-mane and white belly, two rows of big ivory spikes along its back, two oversized sabre fangs, massive round paws, a thick striped tail, big fierce blue eyes, low heavy stance",
  ["Is it a tiger on four legs?", "Are there big spikes along its back?", "Is it mostly orange?"]),
 ("Arme_SabreArtificier", 1.1, 3000, "object", None,
  "one sword lying alone, an inanimate weapon: a chunky cartoon sabre with a broad curved steel blade, bronze crossguard with a round green gem, wrapped grip, vertical with the tip up",
  ["Is the picture only a sword, with no creature or character?", "Is there no face, hand or arm?"]),
 ("Prop_BombeArtificier", 0.3, 1500, "object", None,
  "one classic cartoon bomb, an inanimate object: a plain smooth glossy dark blue sphere with a brass cap and a short burning fuse",
  ["Is it a plain round bomb?", "Is it completely without face, eyes, arms or legs?"]),
]

OBJ = ("Polished stylized 3D-rendered game prop, bright saturated colors, smooth glossy toy-like surfaces. A single inanimate object, not alive: "
       "no face, no eyes, no mouth, no arms, no legs, no character. Centered, plain pure white background, no ground, no shadow, no text.")
HUMAIN = ("Colorful anime fantasy action RPG character in the spirit of the Japanese 1990s Mana-like games and their 3D remakes, adult proportions, NOT chibi, "
          "clean smooth cel-like surfaces, bright saturated colors, imposing and charismatic. 3D rendered game model. Whole body visible, front three-quarter view, "
          "centered, plain pure white background, no ground, no shadow, no text.")
for name, h, tris, kind, legs, desc, checks in A:
    spec = {"name": name, "ref": "refs/blank.png", "t2i": True, "height_m": h, "tris": tris, "kind": kind,
            "concept_prompt": f"Replace this blank white canvas with a new original design: {desc}. {OBJ if kind == 'object' else HUMAIN if name == 'Artificier' else STYLE}",
            "describe": desc, "count_question": "How many legs or feet does it stand on?", "count_expected": None,
            "contacts_expected": None, "checks": [[q, True] for q in checks]}
    spec["legs_hint"] = legs
    json.dump(spec, open(os.path.join(AUTO, "specs", f"c2_{name}.json"), "w", encoding="utf-8"), indent=1)
print(len(A), "fiches")

# PIAF_RETENU : le premier concept donnait trois becs en 3D
_p = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'specs', 'c2_PiafPillard.json'), encoding='utf-8'))
_p['concept_prompt'] = 'Replace this blank white canvas with a new original design: a chubby white duck soldier, one single round head with one short rounded orange bill, two clear eyes, a small olive-green helmet sitting high on top of the head far above the eyes, a simple green vest, no backpack, orange webbed feet, two small white wings held out from the body. Cute colorful chibi 3D rendered game character, smooth glossy toy-like surfaces, front three-quarter view, whole body visible, plain pure white background, no shadow, no text.'
json.dump(_p, open(os.path.join(os.path.dirname(__file__), '..', 'specs', 'c2_PiafPillard.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
