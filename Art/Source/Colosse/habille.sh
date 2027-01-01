#!/usr/bin/env bash
set -e
ICI="$(cygpath -m "$(cd "$(dirname "$0")" && pwd)")"; mkdir -p "$ICI/habille"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b "$ICI/rig/rig_03b.blend" -P "$ICI/habille.py" -- "$ICI/pieces" "$ICI/habille/colosse.blend" "$ICI/habille" 2>&1 | grep -E "BOITE|CACHE|DEGAGE|BRAS|TRIS|Error|Traceback|line " || true
/c/AI/ComfyUI/python_embeded/python.exe -I -c "
import sys
from PIL import Image
d=sys.argv[1]; c=Image.new('RGB',(5000,1000),(190,190,195))
for i,n in enumerate(('face','quart','profil','dos','buste')):
    im=Image.open(f'{d}/h_{n}.png').convert('RGBA'); b=Image.new('RGBA',im.size,(190,190,195,255)); b.alpha_composite(im); c.paste(b.convert('RGB'),(i*1000,0))
c.resize((2500,500)).save(f'{d}/planche.png')
" "$ICI/habille"
