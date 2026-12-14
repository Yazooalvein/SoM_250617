# Usage : python run_prompt.py <prompt_api.json> [--prefix NOM] [--seed N] [--image FICHIER] [--copy-to DOSSIER] [--start-server]
# Soumet un prompt API au serveur ComfyUI local (127.0.0.1:8188), attend la fin, affiche duree, pic VRAM et sorties.
#   --prefix      renomme les sorties SaveGLB : 3d/<NOM>_1_structure, _2_painted, _3_final
#   --seed        fixe la graine des KSampler (sinon celle du prompt)
#   --image       image d'entree, deja presente dans ComfyUI/input/
#   --copy-to     copie le .glb final dans ce dossier (ex : Art/Source/Test)
#   --start-server demarre ComfyUI s'il ne repond pas, et l'arrete a la fin (libere la VRAM)
import argparse, json, os, shutil, subprocess, sys, threading, time, urllib.error, urllib.request

COMFY_ROOT = r"C:\AI\ComfyUI"
BASE = "http://127.0.0.1:8188"
SAVE_SUFFIX = {"246": "1_structure", "323": "2_painted", "322": "3_final"}


def get(path):
    return json.load(urllib.request.urlopen(BASE + path, timeout=10))


def server_up():
    try:
        get("/system_stats")
        return True
    except Exception:
        return False


def vram_used():
    out = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"])
    return int(out.decode().strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--prefix")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--image")
    ap.add_argument("--copy-to")
    ap.add_argument("--start-server", action="store_true")
    a = ap.parse_args()

    data = json.load(open(a.prompt, encoding="utf-8"))
    p = data["prompt"]
    if a.prefix:
        for nid, suf in SAVE_SUFFIX.items():
            if nid in p and p[nid]["class_type"] == "SaveGLB":
                p[nid]["inputs"]["filename_prefix"] = f"3d/{a.prefix}_{suf}"
    if a.seed is not None:
        for n in p.values():
            if n["class_type"] == "KSampler":
                n["inputs"]["seed"] = a.seed
    if a.image:
        for n in p.values():
            if n["class_type"] == "LoadImage":
                n["inputs"]["image"] = a.image

    proc = None
    if not server_up():
        if not a.start_server:
            sys.exit("Serveur ComfyUI injoignable (relancer avec --start-server)")
        log = open(os.path.join(os.path.dirname(COMFY_ROOT), "comfyui_run_prompt.log"), "w", encoding="utf-8")
        proc = subprocess.Popen(
            [os.path.join(COMFY_ROOT, "python_embeded", "python.exe"), "-s", "ComfyUI/main.py",
             "--windows-standalone-build", "--disable-auto-launch", "--listen", "127.0.0.1", "--port", "8188"],
            cwd=COMFY_ROOT, stdout=log, stderr=subprocess.STDOUT)
        t0 = time.time()
        while not server_up():
            if proc.poll() is not None or time.time() - t0 > 180:
                sys.exit("Echec du demarrage de ComfyUI (voir comfyui_run_prompt.log)")
            time.sleep(2)
        print("serveur demarre", flush=True)

    try:
        peak = [0]
        stop = [False]

        def sample():
            while not stop[0]:
                try:
                    peak[0] = max(peak[0], vram_used())
                except Exception:
                    pass
                time.sleep(0.5)

        base = vram_used()
        threading.Thread(target=sample, daemon=True).start()
        req = urllib.request.Request(BASE + "/prompt", data=json.dumps(data).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            pid = json.load(urllib.request.urlopen(req))["prompt_id"]
        except urllib.error.HTTPError as e:
            sys.exit("REJET " + e.read().decode()[:3000])
        t0 = time.time()
        print("prompt_id", pid, "vram_base_MiB", base, flush=True)
        while True:
            h = get("/history/" + pid)
            if pid in h:
                break
            if time.time() - t0 > 3600:
                sys.exit("TIMEOUT")
            time.sleep(2)
        stop[0] = True
        st = h[pid]["status"]
        print("duree_s", round(time.time() - t0, 1), "pic_vram_MiB", peak[0], "statut", st.get("status_str"), flush=True)
        for m in st.get("messages", []):
            if m[0] in ("execution_error", "execution_interrupted"):
                print(json.dumps(m[1])[:3000])
        final = None
        for nid, o in h[pid].get("outputs", {}).items():
            for f in o.get("3d", []):
                path = os.path.join(COMFY_ROOT, "ComfyUI", f.get("type", "output"), f.get("subfolder", ""), f["filename"])
                print("sortie", nid, path)
                if nid == "322":
                    final = path
        if a.copy_to:
            if not final or not os.path.exists(final):
                sys.exit("Pas de .glb final a copier")
            os.makedirs(a.copy_to, exist_ok=True)
            name = (a.prefix + ".glb") if a.prefix else os.path.basename(final)
            dest = os.path.join(a.copy_to, name)
            shutil.copy2(final, dest)
            print("copie", dest, os.path.getsize(dest), "octets")
        if st.get("status_str") != "success":
            sys.exit(1)
    finally:
        if proc:
            proc.terminate()
            try:
                proc.wait(30)
            except subprocess.TimeoutExpired:
                proc.kill()
            print("serveur arrete", flush=True)


if __name__ == "__main__":
    main()
