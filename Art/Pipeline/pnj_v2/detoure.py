# python detoure.py entree.png sortie_masque.png   (serveur ComfyUI allume)
import json, sys, time, shutil, urllib.request, os, uuid
src, out = sys.argv[1:3]
nom = 'det_' + uuid.uuid4().hex[:8]
shutil.copy(src, f'C:/AI/ComfyUI/ComfyUI/input/{nom}.png')
p = {'1': {'class_type': 'LoadImage', 'inputs': {'image': nom + '.png'}},
     '2': {'class_type': 'LoadBackgroundRemovalModel', 'inputs': {'bg_removal_name': 'birefnet.safetensors'}},
     '3': {'class_type': 'RemoveBackground', 'inputs': {'bg_removal_model': ['2', 0], 'image': ['1', 0]}},
     '4': {'class_type': 'MaskToImage', 'inputs': {'mask': ['3', 0]}},
     '5': {'class_type': 'SaveImage', 'inputs': {'images': ['4', 0], 'filename_prefix': 'img/' + nom}}}
B = 'http://127.0.0.1:8188'
r = json.load(urllib.request.urlopen(urllib.request.Request(B + '/prompt', json.dumps({'prompt': p}).encode(), {'Content-Type': 'application/json'})))
i = r['prompt_id']
while True:
    h = json.load(urllib.request.urlopen(B + '/history/' + i))
    if i in h: break
    time.sleep(1)
f = h[i]['outputs']['5']['images'][0]
shutil.copy(os.path.join('C:/AI/ComfyUI/ComfyUI/output', f['subfolder'], f['filename']), out)
os.remove(f'C:/AI/ComfyUI/ComfyUI/input/{nom}.png')
