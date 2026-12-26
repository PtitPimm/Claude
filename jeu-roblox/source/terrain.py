"""Transforme le plan en terrain Roblox lisse : des voxels de 4 studs, remplis en partie (c'est ce
remplissage partiel qui rend la surface courbe), puis encodés au format SmoothGrid."""
import numpy as np, sys
from plan import *
import grille_lisse as gl

V, YB, NY = 4, -8, 40                              # taille d'un voxel, premier étage, nombre d'étages
SOUS = {BASALTE: BASALTE, LAVE: BASALTE, NEIGE: ROCHE, GRES: GRES}      # matière sous la surface (sinon : roche)

def colonnes():
    h, eau, z = relief(); m, pente = matieres(h, eau, z); m = nuances(m, h, eau, z, pente); f = lambda a, g=np.mean: g(np.stack([a[0::2, 0::2], a[1::2, 0::2], a[0::2, 1::2], a[1::2, 1::2]]), 0)
    return dict(h=f(h), eau=f(eau, np.max), m=m[1::2, 1::2], pente=f(pente), h2=h, eau2=eau, m2=m, pente2=pente, z=z)

def voxels(c):
    h, e, m = c['h'], c['eau'], c['m']; sous = np.full(m.shape, ROCHE, np.uint8); prof = np.where(m == SABLE, 9, 5)
    for k, v in SOUS.items(): sous[m == k] = v
    y0 = ((np.arange(NY) + YB) * V)[:, None, None]; o = np.clip((h[None] - y0) / V, 0, 1); o[o < .02] = 0; w = np.clip((e[None] - y0) / V, 0, 1); o = np.round(o * 255).astype(np.uint8); w = np.round(w * 255).astype(np.uint8)
    M = np.where(y0 + V > h[None] - prof, m[None], sous[None]).astype(np.uint8); M[o == 0] = 0; plein = (o == 0) & (w > 0); M[plein] = 1; O = np.where(plein, w, o); W = np.where((o > 0) & (o < 255), w, 0).astype(np.uint8)
    return M, O, W

def encoder(M, O, W):
    n = M.shape[1] // 32; ch = {}; o0 = -(M.shape[1] * V // 2) // (32 * V)
    vide = np.zeros((32, 32, 32), np.uint8)
    for cz in range(n):
        for cx in range(n):
            s = (slice(None), slice(cz * 32, cz * 32 + 32), slice(cx * 32, cx * 32 + 32)); a = [q[s] for q in (M, O, W)]
            for cy, (y1, y2, d) in {-1: (0, 8, 24), 0: (8, 40, 0)}.items():
                if not a[0][y1:y2].any(): continue
                b = [vide.copy() for _ in a]
                for q, t in zip(a, b): t[d:d + y2 - y1] = q[y1:y2]
                ch[(cx + o0, cy, cz + o0)] = tuple(b)
    return gl.encoder(ch)

if __name__ == '__main__':
    import time; t = time.time(); c = colonnes(); M, O, W = voxels(c); b = encoder(M, O, W); open(sys.argv[1], 'wb').write(b)
    d = gl.decoder(b); print(f"terrain : {len(b) / 1e6:.2f} Mo, {len(d)} blocs de 32³, relu à l'identique : {gl.encoder(d) == b}, {time.time() - t:.0f} s")
    if len(sys.argv) > 2: np.savez_compressed(sys.argv[2], M=M, O=O, W=W, **{k: v for k, v in c.items() if k != 'z'}, **{'z_' + k: v for k, v in c['z'].items()})
