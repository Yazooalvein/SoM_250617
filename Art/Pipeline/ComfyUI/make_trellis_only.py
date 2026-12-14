# Usage : python make_trellis_only.py <template_officiel.json> <sortie.json>  -- derive le workflow TRELLIS.2 seul du template 3d_pixal3d_trellis2_image_to_model
import json,sys
src,dst=sys.argv[1],sys.argv[2]
d=json.load(open(src,encoding='utf-8'))
N={n['id']:n for n in d['nodes']}
L={l[0]:l for l in d['links']}
switches=[314,315,318]
# 1. rebrancher les sorties de chaque switch sur sa source on_true
for s in switches:
    true_link=L[next(i['link'] for i in N[s]['inputs'] if i['name']=='on_true')]
    for l in d['links']:
        if l[1]==s: l[1],l[2]=true_link[1],true_link[2]
# 2. supprimer nodes Pixal3D / MoGe / switches
drop={314,315,316,317,318,319,298,55,56,242}
d['nodes']=[n for n in d['nodes'] if n['id'] not in drop]
d['links']=[l for l in d['links'] if l[1] not in drop and l[3] not in drop]
# 3. reconstruire les références de liens dans les nodes
N={n['id']:n for n in d['nodes']}
for n in d['nodes']:
    for i in n.get('inputs',[]): i['link']=None
    for o in n.get('outputs',[]): o['links']=[]
for l in d['links']:
    lid,a,asl,b,bsl,t=l
    N[a]['outputs'][asl]['links'].append(lid)
    N[b]['inputs'][bsl]['link']=lid
# 4. encodeur DINOv3 du depot TRELLIS.2
N[15]['widgets_values']=['dino_v3_vit_l.safetensors']
# 5. note modeles
N[313]['widgets_values']=["**SoM -- workflow TRELLIS.2 seul** (derive du template officiel 3d_pixal3d_trellis2_image_to_model, Pixal3D et MoGe retires)\n\nModeles :\n- diffusion_models/trellis_2_int8_convrot.safetensors\n- vae/trellis_2_shape_vae_bf16.safetensors\n- vae/trellis_2_texture_vae_bf16.safetensors\n- clip_vision/dino_v3_vit_l.safetensors\n- background_removal/birefnet.safetensors"]
d.pop('id',None)
json.dump(d,open(dst,'w',encoding='utf-8'),indent=1,ensure_ascii=False)
# controle
ids={n['id'] for n in d['nodes']}
assert all(l[1] in ids and l[3] in ids for l in d['links'])
unlinked=[(n['id'],n['type'],i['name']) for n in d['nodes'] for i in n.get('inputs',[]) if i['link'] is None and 'widget' not in i]
print('nodes',len(d['nodes']),'links',len(d['links']))
print('entrees non connectees:',unlinked)
print('modeles:',sorted({str(n['widgets_values'][0]) for n in d['nodes'] if n['type'] in ('UNETLoader','VAELoader','CLIPVisionLoader','LoadBackgroundRemovalModel','LoadMoGeModel')}))
