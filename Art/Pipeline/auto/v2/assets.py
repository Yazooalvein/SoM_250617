# Liste ordonnee des assets V2 (priorite = ordre). "target" : dimension finale imposee, sinon celle de la V1.
STYLE = ("Keep the stylized 3D-rendered hand-painted game asset look, same camera angle, single object centered, plain pure white background, "
         "no shadow, no ground plane, no character, no text.")


def prop(v1, goal, checks, h, target=None, tris=40000, cands=2):
    d = {"name": v1 + "_V2", "v1": v1, "kind": "environment prop", "goal": goal, "checks": checks, "h": h, "tris": tris, "cands": cands,
         "prompt": f"Redraw this same object with much richer, finer detail and crisp materials. It survived a magical mana cataclysm: {goal}. "
                   f"Keep it clearly the same object. {STYLE}"}
    if target: d["target"] = target
    return d


def arme(v1, desc, h, concept=None):
    goal = f"a reforged level 2 upgrade: {desc}"
    d = {"name": v1 + "_N2", "v1": v1, "kind": "RPG weapon", "goal": goal, "h": h, "tris": 15000, "cands": 2,
         "checks": ["Does it look like a clearly upgraded, better crafted version of image 1?", "Is it the same type of weapon with a similar silhouette and length?",
                    "Is the whole weapon visible and straight, in the same orientation as image 1?"],
         "prompt": f"Redraw this weapon as its reforged level 2 upgrade, a natural evolution of the same weapon: same type, same silhouette, same length proportions, "
                   f"same orientation, same grip position. Upgrade: {desc}. A few small violet mana crystal inlays from the mana cataclysm. {STYLE}"}
    if concept: d["concept"] = concept
    return d


SCAR = ["Are there violet crystals or violet glowing cracks on it?", "Is it damaged or scarred by a disaster?"]

ASSETS = [
    # fontaine sacree : intacte (la corrompue sera derivee de sa geometrie)
    {"name": "Prop_FontaineSacree_V2", "v1": "Prop_FontaineSacree", "concept": "Prop_FontaineSacree/Prop_FontaineSacree_concept_original.png", "kind": "sacred fountain",
     "goal": "the same intact sacred fountain with far richer carved detail, warm gold trim and clean pale stone", "h": 1.5, "tris": 50000, "cands": 3, "seeds": 3,
     "checks": ["Is it an intact, clean, sacred stone fountain?", "Are the basins completely dry, with no water and no water jets?", "Does it keep the same overall shape as image 1?"],
     "prompt": "Redraw this same sacred fountain with much richer, finer carved detail: pale stone, warm gold trim, small engraved leaves. It is intact and pure, but the basins are completely dry and empty: no water, no jets, no splashes. "
               "Keep exactly the same overall shape, proportions and basin height. " + STYLE},
    prop("Prop_DalleGravee", "a flat square carved stone slab, split by a jagged crack with violet mana crystals growing out of it, spiral rune partly glowing violet", SCAR, 0.2, {"xy": 1.2}),
    prop("Prop_RocheMoyenne", "a tall rounded chunky boulder, not flat, split open with a cluster of violet mana crystals and thin violet veins, patches of moss", SCAR, 0.8, {"z": 0.8}),
    # armes niveau 2
    arme("Arme_EpeeBronze1M", "tempered darker bronze blade with a central fuller and engraved edges, reinforced cross guard, better leather grip, violet gem in the guard", 0.9),
    arme("Hache1H", "heavier forged head with a reinforced socket, a sharper longer bit and a back spike for guard breaking, iron bands on the haft", 0.8,
         concept="Hache1H/concept_hache1h_A.png"),
    arme("Arme_Arc", "layered composite limbs with horn tips and metal reinforcements, engraved grip", 1.3),
    arme("Arme_Fouet", "thicker braided dark leather lash with small metal segments and a barbed tip, carved handle with a metal pommel", 0.7),
    arme("Arme_JavelotAbime", "repaired and reforged: straight shaft with metal rings and a long clean piercing spearhead, new cloth wrap", 1.6),
    arme("Arme_Epee2M", "forged steel greatsword with an engraved fuller, wider reinforced cross guard and weighted pommel", 1.5),
    arme("Arme_Hache2M", "larger reforged steel axe head with engraved cheek and back spike, reinforced haft with iron bands", 1.4),
    # props durs les plus visibles
    prop("Prop_PilierIntact", "deep cracks filled with violet light, violet crystals erupting near the top and base, chipped carved band", SCAR, 3.5),
    prop("Prop_PilierBrise", "shattered top with violet mana crystals growing from the break, scorched stone, violet veins", SCAR, 2.0),
    prop("Prop_ArcheRuine", "collapsed side, violet crystals wedged in the broken stones and violet veins running along the arch", SCAR, 3.5),
    prop("Prop_MurRuine", "a blasted breach with violet crystals growing through it, scorch marks, fallen blocks", SCAR, 1.2),
    prop("Prop_Menhir", "a split running down the stone, runes leaking violet light, crystal shards at the base", SCAR, 3.0),
    prop("Prop_StatueUsee", "a broken arm and cracked face, violet crystals growing over one shoulder and from the plinth", SCAR, 2.2),
    prop("Prop_Tonneau", "cracked staves, bent rusty hoops, small violet crystals sprouting from a split", SCAR, 0.9),
    prop("Prop_CharretteCassee", "splintered burnt planks, a missing wheel, violet crystals growing through the cart bed", SCAR, 1.3),
    prop("Prop_RocheMousse", "one single smooth thick domed boulder, not flat, with large simple patches of moss and three big violet mana crystals piercing it, no small details", SCAR, 0.6, {"z": 0.6}),
    # retouche : charrette avec une roue
    {**prop("Prop_CharretteCassee", "splintered burnt planks, violet crystals growing through the cart bed, ONE large wooden spoked wheel still attached on one side and the other wheel missing", SCAR, 1.3),
     "name": "Prop_CharretteCassee_V3", "checks": SCAR + ["Is there exactly one wooden wheel attached to the cart?"], "cands": 3},
    # lot 2 (23/12 apres-midi) : props restants
    prop("Prop_RocheGrosse", "a huge craggy boulder split by a deep fissure full of violet mana crystals, thick moss, broken fragments at the base", SCAR, 2.5),
    prop("Prop_AmasPierres", "a small cairn of stacked cracked stones with violet crystals between them", SCAR, 0.5),
    prop("Prop_Souche", "the same natural warm brown wooden stump with green moss, a split top with a violet crystal cluster growing out and a few thin violet veins in the brown bark; keep the wood BROWN, no red, no black", SCAR, 0.8),
    prop("Prop_PilierEnfoui", "a leaning half buried carved pillar, cracked, violet crystals pushing out of the ground around it", SCAR, 2.0),
    prop("Prop_Caisse", "reinforced planks and iron corners, a cracked side with violet crystals sprouting through", SCAR, 0.8),
    prop("Prop_CaisseBrisee", "a solid wooden crate with one side smashed open, a few large thick broken planks, a cluster of big violet crystals inside; chunky shapes, no thin splinters", SCAR, 0.7),
    prop("Prop_TorcheMurale", "an unlit wall torch with NO fire and NO flame: forged iron bracket, empty iron basket with charred wood and violet crystal shards", SCAR, 0.8),
    prop("Prop_TorchePied", "an unlit standing torch post with NO fire and NO flame: cracked wooden post, forged iron basket with charred wood, violet crystals at the foot", SCAR, 1.8),
    prop("Prop_Brasero", "an unlit iron brazier with NO fire and NO flame: dented bowl on three legs filled with dark charred coals and violet crystal shards", SCAR, 1.0),
    prop("Prop_Panneau", "a weathered broken signpost with two blank arrow boards, one cracked and hanging, violet crystals at the foot", SCAR, 1.8),
    prop("Prop_TasFoin", "a round haystack, partly blackened and scorched, a few violet crystals piercing the hay", SCAR, 1.2),
    prop("Prop_TenteLambeaux", "a torn scorched patched canvas tent on splintered poles, violet crystals growing at one corner", SCAR, 1.8),
]
