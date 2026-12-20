"""Generation musicale ACE-Step 1.5 (turbo) via l'API ComfyUI -- sans UI.

Prerequis : ComfyUI lance (port 8188, UE ferme : un seul gros occupant de VRAM) et
`ace_step_1.5_turbo_aio.safetensors` dans C:\\AI\\ComfyUI\\ComfyUI\\models\\checkpoints\\.
Sortie : C:\\AI\\ComfyUI\\ComfyUI\\output\\audio\\<prefix>_NNNNN.flac

Exemple :
  python ace_step_gen.py --tags "Instrumental 16-bit JRPG field theme, ..." --seed 31 \
      --bpm 96 --key "D minor" --duration 60 --temperature 0.7 --prefix audio/SoM_C2a_dark_s31

Mesures du 20/12/2026 (RTX 3080 Ti 12 Go) : 60 s d'audio en 6 a 15 s (le premier appel charge le modele).
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--tags", required=True, help="description du style / des instruments (anglais)")
ap.add_argument("--lyrics", default="[Instrumental]")
ap.add_argument("--seed", type=int, default=31)
ap.add_argument("--bpm", type=int, default=100)
ap.add_argument("--key", default="D minor", help="ex. 'D minor', 'A major'")
ap.add_argument("--duration", type=float, default=60.0)
ap.add_argument("--temperature", type=float, default=0.7)
ap.add_argument("--prefix", default="audio/SoM_eval")
ap.add_argument("--host", default="127.0.0.1:8188")
a = ap.parse_args()

prompt = {
    "97": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "ace_step_1.5_turbo_aio.safetensors"}},
    "94": {"class_type": "TextEncodeAceStepAudio1.5", "inputs": {
        "clip": ["97", 1], "tags": a.tags, "lyrics": a.lyrics, "seed": a.seed, "bpm": a.bpm,
        "duration": a.duration, "timesignature": "4", "language": "unknown", "keyscale": a.key,
        "generate_audio_codes": True, "cfg_scale": 2.0, "temperature": a.temperature,
        "top_p": 0.9, "top_k": 0, "min_p": 0.0}},
    "78": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["97", 0], "shift": 3.0}},
    "47": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["94", 0]}},
    "98": {"class_type": "EmptyAceStep1.5LatentAudio", "inputs": {"seconds": a.duration, "batch_size": 1}},
    "3": {"class_type": "KSampler", "inputs": {
        "model": ["78", 0], "positive": ["94", 0], "negative": ["47", 0], "latent_image": ["98", 0],
        "seed": a.seed, "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
    "18": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["3", 0], "vae": ["97", 2]}},
    "106": {"class_type": "SaveAudioAdvanced", "inputs": {"audio": ["18", 0], "filename_prefix": a.prefix, "format": "flac"}},
}

req = urllib.request.Request(f"http://{a.host}/prompt", json.dumps({"prompt": prompt}).encode(),
                             {"Content-Type": "application/json"})
try:
    pid = json.load(urllib.request.urlopen(req))["prompt_id"]
except urllib.error.HTTPError as e:
    print(e.read().decode()[:2000])
    sys.exit(1)

t0 = time.time()
while True:
    h = json.load(urllib.request.urlopen(f"http://{a.host}/history/{pid}"))
    if pid in h:
        st = h[pid]["status"]
        print(st["status_str"], round(time.time() - t0, 1), "s")
        print(json.dumps(h[pid]["outputs"]))
        sys.exit(0 if st["status_str"] == "success" else 1)
    time.sleep(2)
