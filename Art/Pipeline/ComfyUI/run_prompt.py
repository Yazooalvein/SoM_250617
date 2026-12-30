# Usage : python run_prompt.py <prompt_api.json> [--prefix NOM] [--seed N] [--image FICHIER] [--copy-to DOSSIER] [--start-server] [--min-free-vram MiB]
# Soumet un prompt API au serveur ComfyUI local (127.0.0.1:8188), attend la fin, affiche duree, pic VRAM et sorties.
#   --prefix      renomme les sorties SaveGLB : 3d/<NOM>_1_structure, _2_painted, _3_final ; SaveImage : img/<NOM>
#   --seed        fixe la graine des KSampler (sinon celle du prompt)
#   --image       image d'entree, deja presente dans ComfyUI/input/
#   --copy-to     copie le .glb final dans ce dossier (ex : Art/Source/Test)
#   --start-server demarre ComfyUI s'il ne repond pas, et l'arrete a la fin (libere la VRAM)
#   --set         surcharge NODE.INPUT=VALEUR : 94.target_resolution (upsample), 186.target_face_count (decimation), 288.value (texture)
#   --min-free-vram refuse de lancer si la VRAM libre est sous ce seuil (defaut 9728 MiB), liste UE/Blender/Ollama a fermer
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


def vram_free():
    out = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"])
    return int(out.decode().strip())


def gpu_occupants():
    """Gros occupants connus de la VRAM : UE5, Blender, modeles Ollama charges."""
    found = []
    try:
        tl = subprocess.check_output(["tasklist", "/FO", "CSV", "/NH"]).decode(errors="ignore").lower()
        for exe, label in (("unrealeditor.exe", "Unreal Editor"), ("blender.exe", "Blender")):
            if '"' + exe + '"' in tl:
                found.append(label)
    except Exception:
        pass
    try:
        # "ollama ps" demarre Ollama s'il est ferme, et le processus lance garde le tube ouvert : blocage sans fin (29/12)
        if '"ollama.exe"' not in tl:
            return found
        ps = subprocess.check_output(["ollama", "ps"], stderr=subprocess.DEVNULL, timeout=20).decode(errors="ignore").splitlines()[1:]
        for line in ps:
            if line.strip():
                found.append("Ollama : " + line.split()[0] + " (ollama stop " + line.split()[0] + ")")
    except Exception:
        pass
    return found


def check_vram(min_free_mib):
    free = vram_free()
    occ = gpu_occupants()
    print("vram_libre_MiB", free, "seuil_MiB", min_free_mib, "occupants", occ or "aucun", flush=True)
    if free < min_free_mib:
        print("REFUS : VRAM libre insuffisante (%d < %d MiB). Fermer : %s"
              % (free, min_free_mib, ", ".join(occ) if occ else "les applications qui utilisent le GPU"), flush=True)
        sys.exit(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--prefix")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--image")
    ap.add_argument("--copy-to")
    ap.add_argument("--start-server", action="store_true")
    ap.add_argument("--set", action="append", default=[], metavar="NODE.INPUT=VALEUR",
                    help="surcharge un parametre, ex : --set 94.target_resolution=768 (valeur JSON ou texte)")
    ap.add_argument("--min-free-vram", type=int, default=9728,
                    help="VRAM libre minimale en MiB avant generation (defaut 9728 = 9,5 Go ; pic TRELLIS.2 mesure 8,2-9,2 Go)")
    a = ap.parse_args()

    data = json.load(open(a.prompt, encoding="utf-8"))
    p = data["prompt"]
    if a.prefix:
        for nid, suf in SAVE_SUFFIX.items():
            if nid in p and p[nid]["class_type"] == "SaveGLB":
                p[nid]["inputs"]["filename_prefix"] = f"3d/{a.prefix}_{suf}"
        for n in p.values():
            if n["class_type"] == "SaveImage":
                n["inputs"]["filename_prefix"] = f"img/{a.prefix}"
    if a.seed is not None:
        for n in p.values():
            if n["class_type"] in ("KSampler", "KSamplerAdvanced"):
                n["inputs"]["seed"] = a.seed
    for kv in a.set:
        key, val = kv.split("=", 1)
        nid, inp = key.split(".", 1)
        try:
            val = json.loads(val)
        except ValueError:
            pass
        p[nid]["inputs"][inp] = val
        print("surcharge", nid, p[nid]["class_type"], inp, "=", val, flush=True)
    if a.image:
        for n in p.values():
            if n["class_type"] == "LoadImage":
                n["inputs"]["image"] = a.image

    proc = None
    already_up = server_up()
    if not already_up:
        # T08 : controle avant de charger quoi que ce soit sur le GPU
        check_vram(a.min_free_vram)
    if not already_up:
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
            resp = json.load(urllib.request.urlopen(req))
            pid = resp["prompt_id"]
            if resp.get("node_errors"):
                print("ATTENTION nodes rejetes (sorties ignorees) :", json.dumps(resp["node_errors"])[:2000], flush=True)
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
            for f in o.get("images", []):
                print("sortie", nid, os.path.join(COMFY_ROOT, "ComfyUI", f.get("type", "output"), f.get("subfolder", ""), f["filename"]))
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
