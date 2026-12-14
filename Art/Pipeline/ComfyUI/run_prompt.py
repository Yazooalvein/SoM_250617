# Usage : python run_prompt.py <prompt_api.json>  -- soumet le prompt au serveur ComfyUI local (127.0.0.1:8188), attend la fin, affiche duree, pic VRAM et sorties
import json,sys,time,urllib.request,subprocess,threading
prompt_file=sys.argv[1]
B='http://127.0.0.1:8188'
peak=[0]; stop=[False]
def vram():
    while not stop[0]:
        try:
            v=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits']).decode().strip())
            peak[0]=max(peak[0],v)
        except Exception: pass
        time.sleep(0.5)
th=threading.Thread(target=vram,daemon=True); th.start()
base=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits']).decode().strip())
req=urllib.request.Request(B+'/prompt',data=open(prompt_file,'rb').read(),headers={'Content-Type':'application/json'})
try:
    r=json.load(urllib.request.urlopen(req))
except urllib.error.HTTPError as e:
    print('REJET',e.read().decode()[:3000]); sys.exit(2)
pid=r['prompt_id']; t0=time.time(); print('prompt_id',pid,'vram_base_MiB',base,flush=True)
while True:
    h=json.load(urllib.request.urlopen(B+'/history/'+pid))
    if pid in h:
        st=h[pid]['status']; break
    if time.time()-t0>3600: print('TIMEOUT'); break
    time.sleep(2)
stop[0]=True
print('duree_s',round(time.time()-t0,1),'pic_vram_MiB',peak[0],'statut',st.get('status_str'),flush=True)
for m in st.get('messages',[]):
    if m[0] in ('execution_error','execution_interrupted'): print(json.dumps(m[1])[:3000])
for nid,o in h[pid].get('outputs',{}).items():
    print('sortie',nid,json.dumps(o)[:300])
