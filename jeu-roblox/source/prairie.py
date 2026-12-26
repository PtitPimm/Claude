"""LA PRAIRIE : quels carrés de brins poussent où, autour de la caméra. Jumeau Python du script « Nature » du jeu :
mêmes cases, mêmes rayons, mêmes règles. Il sert aux images, au trailer et aux contrôles."""
import json, numpy as np
from plan import HERBE, FORET, MONDE

CASE, PRES, LOIN = 8, 56, 136                                     # studs : côté d'une case, rayon des brins fins, rayon des brins larges
SORTES = {1: dict(pres=('Gazon_A', 'Gazon_B'), petit='Gazon_Petit', bord='Gazon_Bord', loin='Gazon_Loin'), 2: dict(pres=('Foret_A', 'Foret_A'), petit='Foret_Petit', bord='Foret_Bord', loin='Foret_Loin')}
VENT = 40                                                          # rayon où l'herbe ondule
COINS = ((0, 0), (-2, -2), (2, -2), (-2, 2), (2, 2))
def hasard(i, k, c): v = np.sin(i * 127.1 + k * 311.7 + c * 74.7) * 43758.5453; return v - np.floor(v)
def ampleur(x, z): return np.clip(1 + .3 * np.sin(x / 19 + 2) * np.cos(z / 15) + .12 * np.sin(x / 7 + z / 9), .68, 1.35)      # de grandes vagues de hauteur : herbe haute ici, rase là

class Prairie:
    def __init__(s, d, placements, kit):
        """d : terrain (h, eau, m en cases de 4 studs) ; placements : liste ou fichier ; kit : fiches du kit (pièces, collision)."""
        s.d = d; n = 2 * MONDE; s.pris = np.zeros((n, n), bool); L = json.load(open(placements)) if isinstance(placements, (str, bytes)) or hasattr(placements, 'read_text') else placements
        for p in L:
            f = kit.get(p['o'])
            if not f or f['collision'] == 'Non' or p.get('tourne'): continue
            arbre = p['o'].startswith(('Arbre', 'Sapin', 'Palmier')); e = np.broadcast_to(np.array(p.get('e', 1.), float), 3); t = np.radians(p['r'])
            for m, q in f['pieces'].items():
                if m in ('Feuillage', 'Palmes') : continue
                c, a = np.array(q['c']) * e, np.array(q['t']) * e / 2; a = np.minimum(a, 1.3) if arbre and p['o'] != 'Arbre_Geant' else a; x, z = p['p'][0] + c[0] * np.cos(t) + c[2] * np.sin(t), p['p'][2] - c[0] * np.sin(t) + c[2] * np.cos(t); R = int(np.hypot(a[0], a[2])) + 2
                i0, j0 = int(z) + MONDE - R, int(x) + MONDE - R; u, v = np.meshgrid(np.arange(j0, j0 + 2 * R) + .5 - MONDE - x, np.arange(i0, i0 + 2 * R) + .5 - MONDE - z); lx, lz = u * np.cos(t) - v * np.sin(t), u * np.sin(t) + v * np.cos(t)
                g = (np.abs(lx) < a[0]) & (np.abs(lz) < a[2]) if f['collision'] != 'Coque' and not p['o'].startswith(('Moulin', 'Phare', 'Fontaine', 'Puits')) else (lx / a[0])**2 + (lz / a[2])**2 < 1; s.pris[max(0, i0):i0 + 2 * R, max(0, j0):j0 + 2 * R] |= g[max(0, -i0):, max(0, -j0):]
        s.cases = {}; s.objets = {}
    def sol(s, x, z):
        """Ce que répond le rayon lancé du ciel : hauteur et sorte d'herbe (0 : rien ne pousse)."""
        x, z = np.asarray(x, float), np.asarray(z, float); h = s.d['h']; a, b = (z + MONDE) / 4 - .5, (x + MONDE) / 4 - .5; i, j = np.floor(a).astype(int), np.floor(b).astype(int); u, v = a - i, b - j; q = lambda i, j: h[np.clip(i, 0, 767), np.clip(j, 0, 767)]
        y = (q(i, j) * (1 - v) + q(i, j + 1) * v) * (1 - u) + (q(i + 1, j) * (1 - v) + q(i + 1, j + 1) * v) * u; k = tuple(np.clip(np.floor((w + MONDE) / 4).astype(int), 0, 767) for w in (z, x)); m = s.d['m'][k]; sorte = np.where(m == HERBE, 1, np.where(m == FORET, 2, 0))
        libre = ~s.pris[np.clip(np.floor(z + MONDE).astype(int), 0, 2 * MONDE - 1), np.clip(np.floor(x + MONDE).astype(int), 0, 2 * MONDE - 1)]; return y, np.where((s.d['eau'][k] < y) & libre, sorte, 0)
    def case(s, i, k):
        """Carrés d'une case : (objet, position, normale, lacet, hauteur, proche seulement)."""
        if (i, k) in s.cases: return s.cases[i, k]
        x, z = (i + .5) * CASE, (k + .5) * CASE; P = np.array(COINS, float) + [x, z]; y, g = s.sol(P[:, 0], P[:, 1]); out = []; a = float(np.floor(ampleur(x, z) * 10 + .5) / 10); yaw = np.floor(hasard(i, k, 1) * 4) * 90
        gx, gz = (y[2] + y[4] - y[1] - y[3]) / 8, (y[3] + y[4] - y[1] - y[2]) / 8; plat = max(abs(y[1:].mean() + gx * dx + gz * dz - v) for (dx, dz), v in zip(COINS, y))
        if g[0] and (g == g[0]).all() and plat < .5 and np.hypot(gx, gz) < 1.2:
            q = SORTES[int(g[0])]; n = (-gx, 1., -gz); p = (x, float(y.mean()), z); out = [(q['loin'], p, n, yaw, a, False), (q['pres'][int(hasard(i, k, 2) < .35)], p, n, (yaw + 90) % 360, a, True)]
        else:
            for c in range(1, 5):
                if g[c]:
                    X, Z = P[c]; e = [float(s.sol(X + dx, Z + dz)[0]) for dx, dz in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))]; gx, gz = (e[0] - e[1]) / 3, (e[2] - e[3]) / 3
                    if np.hypot(gx, gz) < 1.5: q = SORTES[int(g[c])]; w = np.floor(hasard(i, k, 2 + c) * 4) * 90; out += [(q['bord'], (X, float(y[c]), Z), (-gx, 1., -gz), w, a, False), (q['petit'], (X, float(y[c]), Z), (-gx, 1., -gz), (w + 90) % 360, a, True)]
        s.cases[i, k] = out; return out
    def autour(s, oeil, pres=PRES, loin=LOIN):
        """Tout ce qui est affiché pour une caméra donnée."""
        x, y, z = oeil; r = int(loin // CASE) + 1; a, b = int(x // CASE), int(z // CASE)
        for i in range(a - r, a + r + 1):
            for k in range(b - r, b + r + 1):
                if np.hypot((i + .5) * CASE - x, (k + .5) * CASE - z) > loin: continue
                for n, q in enumerate(s.case(i, k)):
                    D = np.linalg.norm(np.subtract(q[1], oeil))
                    if D < (pres if q[5] else loin): yield (i, k, n), q
    # --- pour Blender
    def regler(s, K, oeil, pres=PRES, loin=LOIN, temps=None, vent=(9, -5)):
        import math; from mathutils import Vector, Matrix; from apercu import poser, B
        vus = set()
        for cle, (nom, p, n, yaw, a, _) in s.autour(oeil, pres, loin):
            vus.add(cle)
            if cle not in s.objets: s.objets[cle] = poser(K, nom, p, R=Vector((0, 0, 1)).rotation_difference(B(n).normalized()).to_matrix().to_4x4() @ Matrix.Rotation(math.radians(yaw), 4, 'Z'), ech=(1, a, 1))
        for cle, L in s.objets.items():
            for o in L: o.hide_render = cle not in vus
        if temps is not None:                                      # les mêmes vagues de vent que le script du jeu
            F = np.hypot(*vent); sx, sz = np.array(vent) / F; force = min(F / 10, 1.5); axe = B((sz, 0, -sx))
            for cle in vus:
                nom, p, n, _, _, proche = s.cases[cle[0], cle[1]][cle[2]]; x, z = (cle[0] + .5) * CASE, (cle[1] + .5) * CASE
                if not proche or np.hypot(x - oeil[0], z - oeil[2]) > VENT + CASE: continue
                q = (x * sx + z * sz) * .16; f = force * (.45 + np.sin(temps * 1.5 - q) + .45 * np.sin(temps * 3.3 - q * 2.1 + z * .2))
                for o in s.objets[cle]:
                    if 'repos' not in o: o['repos'] = [v for r in o.matrix_world for v in r]
                    M = Matrix([o['repos'][k:k + 4] for k in range(0, 16, 4)]); c = M.translation.copy(); o.matrix_world = Matrix.Translation(c + B((sx * f * .05, 0, sz * f * .05))) @ Matrix.Rotation(f * .02, 4, axe) @ Matrix.Translation(-c) @ M
        return vus

def exporter(B, sortie, oeils=((0, 24, 150), (-126, 26, -96), (60, 30, 100), (-190, 24, 40))):
    """Écrit ce qu'il faut à essai_prairie.luau : le sol vu par les rayons, et les carrés attendus pour quelques caméras."""
    import glb; d = np.load(B / 'terrain.npz'); d = {k: d[k] for k in ('h', 'eau', 'm')}; K = json.load(open(B / 'kit.json')); p = Prairie(d, json.load(open(B / 'placements.json')), K); sol, vues = {}, []
    for o in oeils:
        r = LOIN + 24; x, z = np.meshgrid(np.arange((o[0] - r) // 8 * 8, o[0] + r), np.arange((o[2] - r) // 8 * 8, o[2] + r)); k = np.isin(x % 8, (2, 4, 6)) & np.isin(z % 8, (2, 4, 6)); x, z = x[k], z[k]; y, g = p.sol(x, z); e = [p.sol(x + a, z + b)[0] for a, b in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))]; n = np.c_[-(e[0] - e[1]) / 3, np.ones(len(x)), -(e[2] - e[3]) / 3]; n /= np.linalg.norm(n, axis=1, keepdims=True)
        sol.update({f'{int(a)}|{int(b)}': [round(float(c), 4), int(s), *(round(float(v), 5) for v in w)] for a, b, c, s, w in zip(x, z, y, g, n)}); L = []; tout = list(p.autour(o))
        for _, (nom, q, nn, _, a, proche) in tout:
            D = np.linalg.norm(np.subtract(q, o)); R = PRES if proche else LOIN
            if D > R - 8: continue                                     # la lisière se joue à un arrondi près
            q_ = next(iter(K[nom]['pieces'].values())); u = np.array(nn) / np.linalg.norm(nn); L.append([nom, *np.round(np.add(q, u * q_['c'][1] * a), 3).tolist(), round(q_['t'][1] * a, 3)])
        vues.append(dict(oeil=o, carres=L, max=len(tout)))
    m = {n: next(iter(K[n]['pieces'].values())) for s in SORTES.values() for n in (*s['pres'], s['petit'], s['bord'], s['loin'])}; json.dump(dict(sol=sol, vues=vues, modeles={n: dict(c=[0, q['c'][1], 0], t=q['t']) for n, q in m.items()}), open(sortie, 'w'))
if __name__ == '__main__':
    import sys; from pathlib import Path; exporter(Path(sys.argv[1]), sys.argv[2])
