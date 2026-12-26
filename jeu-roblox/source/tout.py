"""Refait tout, dans l'ordre : `python tout.py`. Demande Python 3 (numpy, scipy, pillow, matplotlib) et lune (https://lune-org.github.io/docs).
Les textures, plus lentes, se refont à part : `python textures.py`."""
import subprocess as sp, sys, os, json, shutil, numpy as np
from pathlib import Path
ICI = Path(__file__).resolve().parent; B = ICI / 'build'; MAP = ICI.parent / 'map'; B.mkdir(exist_ok=True); MAP.mkdir(exist_ok=True); LUNE = os.environ.get('LUNE') or shutil.which('lune') or 'lune'; py = [sys.executable, '-W', 'ignore']
def attendu():
    """Position et taille de chaque pièce posée, calculées ici indépendamment du script Roblox."""
    d = json.load(open(B / 'donnees.json')); out = []
    for e in d['placements']:
        k = d['kit'][e['o']]['pieces']; t = np.radians(e['r']); s = np.broadcast_to(np.array(e.get('e', 1.), float), 3)
        for m, p in k.items(): x, y, z = np.array(p['c']) * s; out.append(dict(c=f"{e['o']}|{m if len(k) > 1 else ''}", p=[e['p'][0] + x * np.cos(t) + z * np.sin(t), e['p'][1] + y, e['p'][2] - x * np.sin(t) + z * np.cos(t)], t=(np.array(p['t']) * s).tolist()))
    json.dump(out, open(B / 'attendu.json', 'w'))
def va(*c): r = sp.run([str(x) for x in c], cwd=ICI, capture_output=True, text=True); print((r.stdout + r.stderr).strip()[-2600:]); r.returncode and sys.exit(r.returncode)
if __name__ == '__main__':
    t = sp.Popen([*py, 'terrain.py', B / 'terrain.bin', B / 'terrain.npz'], cwd=ICI); t.wait() and sys.exit(1)      # le relief d'abord : l'écume des rives en suit la ligne d'eau
    va(*py, 'glb.py', MAP / 'KitIlesDuPhare.glb', B / 'kit.json'); va(*py, 'placements.py', B / 'kit.json', B)
    attendu(); va(LUNE, 'run', 'construire', B / 'terrain.bin', B / 'donnees.json', B / 'lieux.json', MAP / 'IlesDuPhare.rbxl'); va(LUNE, 'run', 'essai', MAP / 'IlesDuPhare.rbxl', B / 'donnees.json', B / 'attendu.json')
    va(*py, 'prairie.py', B, B / 'prairie.json'); va(LUNE, 'run', 'essai_prairie', MAP / 'IlesDuPhare.rbxl', B / 'prairie.json')
