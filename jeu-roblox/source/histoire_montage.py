"""Montage du court vertical : `python histoire_montage.py DOSSIER sortie.mp4 [plan ...]` (sans le son : voir histoire_son.py).
Un petit moteur de « shaders » : le décor et les personnages sont recalés à 60 images par seconde (on connaît la place exacte de chaque point), puis viennent, comme dans un jeu : ombres portées (shadow map),
occlusion au contact, mer qui monte (reflet, réfraction, écume), flou de profondeur, rayons du soleil, halo, étalonnage. Enfin les sous-titres."""
import sys, os, json, math, subprocess as sp, numpy as np, cv2, OpenEXR
from numba import njit, prange
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import trailer_montage as tm
from histoire import secousse; from histoire2 import META

IPS = 60; W, H = SORTIE = (1080, 1920); tm.CLE = tm.IPS = IPS; ICI = Path(__file__).resolve().parent; POLICE = str(ICI.parent / 'trailer/police/Fredoka-Bold.ttf')
SOLEIL = np.array([math.sin(math.radians(214)) * math.cos(math.radians(36)), math.cos(math.radians(214)) * math.cos(math.radians(36)), math.sin(math.radians(36))])       # vers le soleil, repère Blender
lin = lambda x: np.where(x <= .04045, x / 12.92, ((np.maximum(x, 0) + .055) / 1.055) ** 2.4).astype(np.float32)

# ------------------------------------------------------------------ pièces rigides : dessin exact à l'instant voulu
@njit(cache=True, fastmath=True, parallel=True)
def mondes(V, dv, ids, M, vu, out):
    for a in prange(len(ids)):
        if vu[a]:
            m = M[a]
            for i in range(dv[ids[a]], dv[ids[a] + 1]):
                x, y, z = V[i, 0], V[i, 1], V[i, 2]
                for c in range(3): out[i, c] = m[c, 0] * x + m[c, 1] * y + m[c, 2] * z + m[c, 3]
@njit(cache=True, fastmath=True, parallel=True)
def dessiner(P, F, df, ids, vu, C, ortho, Z, I, bandes=8):
    """Triangles -> profondeur et numéro de pièce. C : caméra (œil, droite, haut, avant, focale, cx, cy). ortho : vue parallèle (soleil, dessus)."""
    H, W = Z.shape
    for b in prange(bandes):
        h0, h1 = H * b // bandes, H * (b + 1) // bandes; sx, sy, sz = np.empty(3), np.empty(3), np.empty(3)
        for a in range(len(ids)):
            if not vu[a]: continue
            for t in range(df[ids[a]], df[ids[a] + 1]):
                bon = True
                for k in range(3):
                    p = P[F[t, k]]; x, y, z = p[0] - C[0], p[1] - C[1], p[2] - C[2]; d = x * C[9] + y * C[10] + z * C[11]
                    if not ortho and d < .25: bon = False; break
                    q = C[12] if ortho else C[12] / d; sx[k] = C[13] + (x * C[3] + y * C[4] + z * C[5]) * q; sy[k] = C[14] - (x * C[6] + y * C[7] + z * C[8]) * q; sz[k] = d if ortho else 1. / d
                if not bon: continue
                y0, y1 = max(h0, int(np.ceil(min(sy[0], sy[1], sy[2]) - .5))), min(h1 - 1, int(np.floor(max(sy[0], sy[1], sy[2]) - .5)))
                if y1 < y0: continue
                A = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0])
                if abs(A) < 1e-9: continue
                x0, x1 = max(0, int(np.ceil(min(sx[0], sx[1], sx[2]) - .5))), min(W - 1, int(np.floor(max(sx[0], sx[1], sx[2]) - .5))); u = 1. / A
                for i in range(y0, y1 + 1):
                    for j in range(x0, x1 + 1):
                        X, Y = j + .5, i + .5; w1 = ((X - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (Y - sy[0])) * u; w2 = ((sx[1] - sx[0]) * (Y - sy[0]) - (X - sx[0]) * (sy[1] - sy[0])) * u; w0 = 1 - w1 - w2
                        if w0 < 0 or w1 < 0 or w2 < 0: continue
                        d = w0 * sz[0] + w1 * sz[1] + w2 * sz[2]; d = d if ortho else 1. / d
                        if d < Z[i, j]: Z[i, j] = d; I[i, j] = a
@njit(cache=True, fastmath=True, parallel=True)
def dilater(Z, I, n):
    """Prolonge les pièces d'un pixel dans le vide, pour que les bords aient une couleur."""
    H, W = Z.shape; Z2, I2 = Z.copy(), I.copy()
    for i in prange(H):
        for j in range(W):
            if I[i, j] >= 0: continue
            for di in range(-n, n + 1):
                for dj in range(-n, n + 1):
                    x, y = i + di, j + dj
                    if 0 <= x < H and 0 <= y < W and I[x, y] >= 0 and Z[x, y] < Z2[i, j]: Z2[i, j] = Z[x, y]; I2[i, j] = I[x, y]
    return Z2, I2
@njit(cache=True, fastmath=True, parallel=True)
def relire(ZT, IT, CT, R, CK, IK, ZK, mu, mv, ok):
    """Où se trouvait, dans l'image clé, chaque point visible maintenant ? R[pièce] : matrice instant voulu -> image clé."""
    H, W = ZT.shape; h, w = IK.shape
    for i in prange(H):
        for j in range(W):
            ok[i, j] = 0.; a = IT[i, j]
            if a < 0: mu[i, j] = mv[i, j] = -9.; continue
            D = ZT[i, j]; x = (j + .5 - CT[13]) / CT[12] * D; y = -(i + .5 - CT[14]) / CT[12] * D; p = CT[0] + CT[3] * x + CT[6] * y + CT[9] * D; q = CT[1] + CT[4] * x + CT[7] * y + CT[10] * D; r = CT[2] + CT[5] * x + CT[8] * y + CT[11] * D; m = R[a]
            X, Y, Z = m[0, 0] * p + m[0, 1] * q + m[0, 2] * r + m[0, 3] - CK[0], m[1, 0] * p + m[1, 1] * q + m[1, 2] * r + m[1, 3] - CK[1], m[2, 0] * p + m[2, 1] * q + m[2, 2] * r + m[2, 3] - CK[2]; d = X * CK[9] + Y * CK[10] + Z * CK[11]
            if d < .2: mu[i, j] = mv[i, j] = -9.; continue
            k = CK[12] / d; u = CK[13] + (X * CK[3] + Y * CK[4] + Z * CK[5]) * k - .5; v = CK[14] - (X * CK[6] + Y * CK[7] + Z * CK[8]) * k - .5; mu[i, j] = u; mv[i, j] = v; n = 0
            for di in range(-1, 2):
                for dj in range(-1, 2):
                    g, l = int(v + .5) + di, int(u + .5) + dj
                    if 0 <= g < h and 0 <= l < w and IK[g, l] == a and abs(ZK[g, l] - d) < .02 * d + .06: n += 1
            ok[i, j] = max(0., (n - 2) / 7.)
@njit(cache=True, fastmath=True, parallel=True)
def voisins(I, P, A, R=10):
    """Une zone jamais vue nettement reprend la couleur de sa propre pièce, tout près."""
    H, W = P.shape; J = I.copy()
    for i in prange(H):
        for j in range(W):
            if A[i, j] < 0 or P[i, j] >= .12: continue
            a = b = c = s = 0.
            for r in range(1, R + 1):
                for x in range(max(0, i - r), min(H, i + r + 1)):
                    for y in range(max(0, j - r), min(W, j + r + 1)):
                        if max(abs(x - i), abs(y - j)) == r and P[x, y] >= .12 and A[x, y] == A[i, j]: w = 1. / ((x - i) ** 2 + (y - j) ** 2); a += w * I[x, y, 0]; b += w * I[x, y, 1]; c += w * I[x, y, 2]; s += w
                if s > .6: break
            if s > 0: J[i, j, 0], J[i, j, 1], J[i, j, 2] = a / s, b / s, c / s
    return J
@njit(cache=True, fastmath=True, parallel=True)
def lisser(I, J, A):
    """Entre deux pièces : chaque pixel mélange ses quatre sous-pixels, chacun avec la couleur de sa pièce (l'équivalent du MSAA d'un jeu)."""
    H, W = A.shape; S = I.copy()
    for i in prange(H):
        for j in range(W):
            m = J[0, i, j]
            if J[1, i, j] == m and J[2, i, j] == m and J[3, i, j] == m: continue
            r = g = b = 0.; n = 0
            for k in range(4):
                a = J[k, i, j]
                if a < 0: continue
                c0 = c1 = c2 = p = 0.
                if a == A[i, j]: c0, c1, c2, p = I[i, j, 0], I[i, j, 1], I[i, j, 2], 1.
                else:
                    for x in range(max(0, i - 1), min(H, i + 2)):
                        for y in range(max(0, j - 1), min(W, j + 2)):
                            if A[x, y] == a: c0 += I[x, y, 0]; c1 += I[x, y, 1]; c2 += I[x, y, 2]; p += 1.
                if p > 0: r += c0 / p; g += c1 / p; b += c2 / p; n += 1
            if n > 0: S[i, j, 0], S[i, j, 1], S[i, j, 2] = r / n, g / n, b / n
    return S

def vue(o, avant, ech, w, h):
    f = np.asarray(avant, float) / np.linalg.norm(avant); d = np.cross(f, [0, 0, 1] if abs(f[2]) < .99 else [0, 1, 0]); d /= np.linalg.norm(d); return np.r_[o, d, np.cross(d, f), f, ech, w / 2, h / 2]
class Acteurs:
    """Les personnages d'un plan : images calculées une fois sur trois, le reste recalé pièce par pièce."""
    def __init__(s, dossier, p, G):
        z = np.load(dossier / f"poses_{p['nom']}.npz"); s.M, s.O, s.ids, s.cles = z['M'].astype(np.float64), z['O'], z['ids'].astype(np.int64), z['cles'].tolist(); s.p, s.d, s.G = p, dossier, G; s.vide = len(s.ids) == 0; s.lire = lru_cache(6)(s._lire); s.P = np.zeros((len(G['V']), 3)); s.petit = ~G['tortue'][s.ids] if not s.vide else None; s.lampes = z['lampes'] if 'lampes' in z else None; s.secs = z['secs'] if 'secs' in z else None
    def geo(s, i): mondes(s.G['V'], s.G['dv'], s.ids, s.M[i], s.O[i], s.P); return s.P
    def tampon(s, i, C, w, h, ortho=False, vu=None): Z = np.full((h, w), 1e9); I = np.full((h, w), -1, np.int32); dessiner(s.P, s.G['F'], s.G['df'], s.ids, s.O[i] if vu is None else vu, C, ortho, Z, I); return Z, I
    def _lire(s, k):
        f = s.d / 'persos' / f"{s.p['nom']}_{k:03d}.exr"
        if not f.exists(): return None
        L = OpenEXR.File(str(f)).parts; c = {}; [c.update({q.name().split('.')[-1] + '.' + n: v.pixels for n, v in q.channels.items()}) for q in L]; a = next(v for n, v in c.items() if n.startswith('Combined')); a = a.astype(np.float32); x0, y0, x1, y1 = json.load(open(f.with_suffix('.json'))); im = np.zeros((H, W, 4), np.float32); h, w = min(a.shape[0], H - y0), min(a.shape[1], W - x0); im[y0:y0 + h, x0:x0 + w] = a[:h, :w]
        al = im[..., 3:]; c = np.where(al > .03, im[..., :3] / np.maximum(al, .03), 0); m = (al[..., 0] > .5).astype(np.float32)[..., None]; e = cv2.blur(c * m, (7, 7)); q = cv2.blur(m[..., 0], (7, 7))[..., None]; c = np.where(m > 0, c, e / np.maximum(q, 1e-3)).astype(np.float32)          # couleur prolongée hors du contour
        C = tm.camera(s.p, k, W, H); s.geo(k); Z, I = s.tampon(k, C, W, H); return np.clip(c, 0, 4), Z, I, C
    def image(s, i):
        """Renvoie couleur (linéaire), couverture, profondeur."""
        C = tm.camera(s.p, i, W, H); s.geo(i); C2 = C.copy(); C2[12:] *= 2; Z2, I2 = s.tampon(i, C2, 2 * W, 2 * H); al = cv2.resize((I2 >= 0).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA); a = np.minimum(np.minimum(Z2[::2, ::2], Z2[1::2, ::2]), np.minimum(Z2[::2, 1::2], Z2[1::2, 1::2])); Q = np.stack([Z2[::2, ::2], Z2[1::2, ::2], Z2[::2, 1::2], Z2[1::2, 1::2]]); J = np.stack([I2[::2, ::2], I2[1::2, ::2], I2[::2, 1::2], I2[1::2, 1::2]]); w = Q.argmin(0)[None]; I = np.take_along_axis(J, w, 0)[0]; Z, I = dilater(a, I, 1)
        if not (I >= 0).any(): return None
        cles = [k for k in s.cles if (s.d / 'persos' / f"{s.p['nom']}_{k:03d}.exr").exists()]; av = [k for k in cles if k <= i][-1:]; ap = [k for k in cles if k > i][:1]; U = ([(av[0], 1.)] if av and av[0] == i else [(k, 1 / max(.3, abs(k - i))) for k in av + ap]) or [(cles[0], 1.)]; som = np.zeros((H, W, 3), np.float32); pds = np.zeros((H, W), np.float32); mu, mv, ok = (np.zeros((H, W), np.float32) for _ in range(3)); E = np.zeros((len(s.ids), 4, 4)); E[:, 3, 3] = 1; E[:, :3] = s.M[i]; vu = s.O[i]
        inv = np.zeros_like(E); inv[vu] = np.linalg.inv(E[vu])
        for k, w in U:
            c, ZK, IK, CK = s.lire(k); K = np.zeros_like(E); K[:, 3, 3] = 1; K[:, :3] = s.M[k]; R = (K @ inv)[:, :3]; relire(Z, I, C, R, CK, IK, ZK, mu, mv, ok); r = cv2.remap(c, mu, mv, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); q = w * (cv2.blur(ok, (3, 3)) * ok + 1e-4); som += np.clip(r, 0, 4) * q[..., None]; pds += q
        som /= pds[..., None] + 1e-9; som = lisser(voisins(som, pds, I), J, I); return som, al, Z.astype(np.float32), I

# ------------------------------------------------------------------ lumière du jeu
@njit(cache=True, fastmath=True, parallel=True)
def ombrer(D, C, S, ZS, U, ZU, soleil, out, cont):
    """Shadow map : chaque point du décor regarde vers le soleil (pénombre douce) et vers le haut (contact des pieds)."""
    H, W = D.shape; h, w = ZS.shape; hu, wu = ZU.shape
    for i in prange(H):
        for j in range(W):
            d = D[i, j]; out[i, j] = 1.; cont[i, j] = 1.
            if d > 900: continue
            x = (j + .5 - C[13]) / C[12] * d; y = -(i + .5 - C[14]) / C[12] * d; X = C[0] + C[3] * x + C[6] * y + C[9] * d; Y = C[1] + C[4] * x + C[7] * y + C[10] * d; Z = C[2] + C[5] * x + C[8] * y + C[11] * d
            a, b, c = X - S[0], Y - S[1], Z - S[2]; u = S[13] + (a * S[3] + b * S[4] + c * S[5]) * S[12]; v = S[14] - (a * S[6] + b * S[7] + c * S[8]) * S[12]; p = a * S[9] + b * S[10] + c * S[11]
            if 4 < u < w - 5 and 4 < v < h - 5:
                m = ZS[int(v), int(u)]; e = 0.; n = 0
                for di in range(-3, 4):
                    for dj in range(-3, 4):
                        z = ZS[int(v) + di, int(u) + dj]
                        if z < p - .12: e += p - z; n += 1
                if n:
                    r = 1. + min(3., e / n * S[12] * .011); s = 0.; t = 0.
                    for di in range(-3, 4):
                        for dj in range(-3, 4):
                            f, g = v + di * r * .55, u + dj * r * .55; k0, l0 = int(f), int(g)
                            if 0 <= k0 < h and 0 <= l0 < w: t += 1; s += ZS[k0, l0] < p - .12
                    out[i, j] = 1 - s / max(t, 1.)
            a, b = X - U[0], Y - U[1]; u = U[13] + (a * U[3] + b * U[4]) * U[12]; v = U[14] - (a * U[6] + b * U[7]) * U[12]
            if 6 < u < wu - 7 and 6 < v < hu - 7:
                s = 0.
                for di in range(-6, 7, 2):
                    for dj in range(-6, 7, 2):
                        z = U[2] - Z + ZU[int(v) + di, int(u) + dj]           # hauteur du dessous du personnage au-dessus de ce point
                        if -.3 < z < 2.2: s += 1 - max(z, 0.) / 2.2
                cont[i, j] = 1 - .62 * min(1., s / 34.)
def ombres(act, i, D, C):
    """Couleur du décor à multiplier. Ombre bleutée, comme le ciel."""
    v = act.O[i] & act.petit
    if not v.any(): return None
    act.geo(i)
    pts = act.M[i][v][:, :3, 3]; c = (pts.min(0) + pts.max(0)) / 2; r = max(7., np.abs(pts - c).max() + 5.); n = 1536; S = vue(c + SOLEIL * 200, -SOLEIL, n / (2.3 * r), n, n); ZS, _ = act.tampon(i, S, n, n, True, v); m = 768; U = vue(np.r_[c[:2], 0.], [0, 0, 1], m / (2.2 * r), m, m); ZU, _ = act.tampon(i, U, m, m, True, v); ZU = np.where(ZU > 1e8, 1e6, ZU)
    o, k = np.ones(D.shape, np.float32), np.ones(D.shape, np.float32); ombrer(D, C, S, ZS, U, ZU, SOLEIL, o, k); return cv2.GaussianBlur(o, (0, 0), 1.1), cv2.GaussianBlur(k, (0, 0), 2.2)

def bruit(x, y, g): x, y = x + 7. * np.sin(y * .13 + g), y + 5. * np.sin(x * .17 - g); return np.sin(x * 1.0 + g) * np.sin(y * 1.27 - g * 1.3) + .5 * np.sin(x * 2.3 - y * 1.7 + g * 2.1) + .25 * np.sin(x * 4.9 + y * 3.7 + g * 3.3)
_g = np.random.default_rng(5); _l = np.geomspace(17, 1.1, 22); _a = 1.1 + _g.normal(0, .75, 22); VAGUES = np.stack([2 * np.pi / _l * np.cos(_a), 2 * np.pi / _l * np.sin(_a), np.sqrt(9.8 * 2 * np.pi / _l) * .9, _g.uniform(0, 6.28, 22), _l * .0125, _l], 1)      # 22 houles de tailles et de directions mêlées : aucune rayure régulière
@njit(cache=True, fastmath=True, parallel=True)
def houle(X, Y, grain, t, V, h, nx, ny):
    """Hauteur et pente de l'eau. Une vague plus fine que le pixel s'efface : pas de moiré au loin."""
    for i in prange(X.shape[0]):
        for j in range(X.shape[1]):
            a = b = c = 0.
            for k in range(V.shape[0]):
                p = min(1., max(0., V[k, 5] / (3.5 * grain[i, j]) - .4))
                if p <= 0: continue
                f = V[k, 0] * X[i, j] + V[k, 1] * Y[i, j] + V[k, 2] * t + V[k, 3]; e = V[k, 4] * p; a += e * math.sin(f); g = e * math.cos(f); b += g * V[k, 0]; c += g * V[k, 1]
            h[i, j] = a; nx[i, j] = b; ny[i, j] = c
def maree(I, D, C, niveau, t):
    """La mer monte : pour chaque pixel, le rayon touche-t-il l'eau avant le décor ? Puis réfraction, couleur selon l'épaisseur, reflet du ciel, éclats et écume (seulement là où l'eau touche la terre)."""
    v, u = np.mgrid[0:H, 0:W].astype(np.float32); x = (u + .5 - C[13]) / C[12]; y = -(v + .5 - C[14]) / C[12]; d = np.stack([C[3 + a] * x + C[6 + a] * y + C[9 + a] for a in range(3)], -1).astype(np.float32); bas_ = np.maximum(-d[..., 2], 1e-4); q = np.minimum((C[2] - niveau) / bas_, 4000.); eau = d[..., 2] < -1e-3
    X, Y = C[0] + d[..., 0] * q, C[1] + d[..., 1] * q; a, nx, ny = (np.zeros((H, W), np.float32) for _ in range(3)); houle(X.astype(np.float32), Y.astype(np.float32), (q / C[12] / np.maximum(bas_, .02) ** .8).astype(np.float32), t * 1.5, VAGUES, a, nx, ny); q2 = q - a / np.maximum(bas_, .08); terre = np.clip((C[2] + d[..., 2] * D - .12) / .5, 0, 1); terre = cv2.GaussianBlur(terre.astype(np.float32), (0, 0), 1.5); ep = D - q2; m = eau & (ep > 0) & (q2 > .3); ep = ep * np.linalg.norm(d, axis=-1)
    f = 60 * np.clip(ep / 6, 0, 1); R = cv2.remap(I, (u + nx * f).astype(np.float32), (v + ny * f).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); ep = ep + 9 * (1 - terre); k = 1 - np.exp(-ep / 7.)[..., None]; bas = R * (1 - k) * np.array([.72, .96, .98], np.float32) + k * (np.array([.03, .36, .46], np.float32) * (1 - np.clip(ep / 60, 0, 1))[..., None] + np.array([.01, .17, .34], np.float32) * np.clip(ep / 60, 0, 1)[..., None])
    n = np.stack([-nx, -ny, np.ones_like(nx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); d /= np.linalg.norm(d, axis=-1, keepdims=True); c = np.clip(-(d * n).sum(-1), 0, 1); F = (.03 + .97 * (1 - c) ** 5)[..., None]; r = d + 2 * c[..., None] * n; h = np.clip(r[..., 2], 0, 1)[..., None]; ciel = np.array([.62, .80, .92], np.float32) * (1 - h) + np.array([.10, .32, .72], np.float32) * h; spec = np.clip((r * SOLEIL).sum(-1), 0, 1)[..., None] ** 300 * 4
    J = bas * (1 - F) + ciel * F + spec * np.array([1, .9, .7], np.float32); g = a * 2.2 + bruit(X * 2.1, Y * 2.1, t * 1.7) * .5; w = np.clip(1.25 - ep / (1.1 + .6 * g), 0, 1) ** .8 + .55 * np.clip(1 - np.abs(ep - 3.6 - .9 * g - .6 * math.sin(t * 5)) / .4, 0, 1) * np.clip(g + .6, 0, 1); w = (np.clip(w, 0, 1) * terre * np.clip(t / .15, 0, 1))[..., None]; J = J * (1 - w) + np.array([.93, .97, .98], np.float32) * w; return np.where(m[..., None], J, I).astype(np.float32), np.where(m, q2, D).astype(np.float32)

def _disque(r): n = int(math.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1); return (k / k.sum()).astype(np.float32)
def flou(I, D, net, force, seuil=1.):
    """Flou de profondeur à disque : net à la distance `net`, bulles de lumière derrière."""
    f = np.abs(1 - net / np.maximum(D, .1)) * force; f = np.clip(f - seuil * .4, 0, 13); f = cv2.GaussianBlur(cv2.erode(f.astype(np.float32), np.ones((3, 3))), (0, 0), 1.4); h = I * (1 + 1.6 * np.clip(I.max(-1, keepdims=True) - .72, 0, 1)); p = cv2.resize(h, (W // 2, H // 2), interpolation=cv2.INTER_AREA); N = [I]; R = [0.]
    for r in (1.6, 3.4, 6.6): b = cv2.filter2D(p, -1, _disque(r)); N.append(cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)); R.append(r * 2)
    out = I.copy()
    for a in range(3): k = np.clip((f - R[a]) / (R[a + 1] - R[a]), 0, 1)[..., None]; out = out * (1 - k) + N[a + 1] * k
    return out
def rayons(I, D, C, force):
    """Rayons du soleil : la lumière du ciel « bave » à l'opposé du soleil, sauf là où un objet la cache."""
    f = SOLEIL @ C[9:12]
    if f < .05: return I
    k = C[12] / f; sx, sy = float(C[13] + SOLEIL @ C[3:6] * k), float(C[14] - SOLEIL @ C[6:9] * k); w, h = W // 4, H // 4; m = cv2.resize((D > 1500).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA); v, u = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot(u - sx / 4, v - sy / 4); s = m * np.exp(-(r / (h * .42)) ** 2)
    for e in (.045, .09, .18):
        a = np.zeros_like(s)
        for i in range(8): q = 1 - e * i / 2; a += cv2.remap(s, sx / 4 + (u - sx / 4) * q, sy / 4 + (v - sy / 4) * q, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        s = a / 8
    s = cv2.resize(cv2.GaussianBlur(s, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]; return I + force * s * np.array([1., .80, .50], np.float32)
def halo(I, force):
    p = cv2.resize(np.clip(I - .68, 0, 3), (W // 4, H // 4), interpolation=cv2.INTER_AREA); s = sum(k * cv2.GaussianBlur(p, (0, 0), e) for e, k in ((3, .5), (9, .32), (26, .28))); return I + force * cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR) * np.array([1.05, 1., .9], np.float32)
_y, _x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; VIGNETTE = (1 - .24 * np.clip((_x ** 2 * .7 + _y ** 2) / 1.7, 0, 1) ** 1.7)[..., None].astype(np.float32)
@njit(cache=True, fastmath=True, parallel=True)
def eclairer(I, D, C, L, coul):
    """Lampes portées par les personnages : le décor autour d'elles s'éclaire (plus fort de face que de loin)."""
    H, W = D.shape
    for i in prange(H):
        for j in range(W):
            d = D[i, j]
            if d > 400: continue
            x = (j + .5 - C[13]) / C[12] * d; y = -(i + .5 - C[14]) / C[12] * d; X = C[0] + C[3] * x + C[6] * y + C[9] * d; Y = C[1] + C[4] * x + C[7] * y + C[10] * d; Z = C[2] + C[5] * x + C[8] * y + C[11] * d; k = 0.
            for a in range(L.shape[0]):
                if L[a, 3] > 0: q = (X - L[a, 0]) ** 2 + (Y - L[a, 1]) ** 2 + (Z - L[a, 2]) ** 2; k += L[a, 3] / (18. + 4.2 * q)
            for c in range(3): I[i, j, c] *= 1. + k * coul[c]
@njit(cache=True, fastmath=True, parallel=True)
def etoiles(I, D, C, t):
    """Ciel de nuit : une étoile au hasard dans chaque petite case du ciel, qui scintille."""
    H, W = D.shape
    for i in prange(H):
        for j in range(W):
            if D[i, j] < 3000: continue
            x = (j + .5 - C[13]) / C[12]; y = -(i + .5 - C[14]) / C[12]; a = C[3] * x + C[6] * y + C[9]; b = C[4] * x + C[7] * y + C[10]; c = C[5] * x + C[8] * y + C[11]; r = math.sqrt(a * a + b * b + c * c); el = c / r
            if el < .02: continue
            u = math.atan2(b, a) * 26. * 57.3 / 60.; v = math.asin(el) * 26. * 57.3 / 60.; m, n = math.floor(u), math.floor(v); h = math.sin(m * 127.1 + n * 311.7) * 43758.5453; h -= math.floor(h); g = math.sin(m * 269.5 + n * 183.3) * 43758.5453; g -= math.floor(g); f = math.sin(m * 419.2 + n * 371.9) * 43758.5453; f -= math.floor(f)
            if f < .35: continue
            d2 = (u - m - .1 - .8 * h) ** 2 + (v - n - .1 - .8 * g) ** 2; e = (f - .3) ** 3 * 9. * (1. + .35 * math.sin(t * (2 + 5 * g) + 40 * h)) * math.exp(-d2 / (.0007 + .0012 * f)) * min(1., (el - .02) * 6.)
            I[i, j, 0] += e * (.85 + .15 * h); I[i, j, 1] += e * .92; I[i, j, 2] += e * (1.1 - .15 * h)
@njit(cache=True, fastmath=True, parallel=True)
def faisceau(I, D, C, L, a, force):
    """Le rayon du phare tourne : pour chaque pixel, distance entre le regard et l'axe du rayon, si rien ne le cache."""
    H, W = D.shape; bx, by, bz = math.cos(a), math.sin(a), -.045
    for i in prange(H):
        for j in range(W):
            x = (j + .5 - C[13]) / C[12]; y = -(i + .5 - C[14]) / C[12]; p, q, r = C[3] * x + C[6] * y + C[9], C[4] * x + C[7] * y + C[10], C[5] * x + C[8] * y + C[11]; n = math.sqrt(p * p + q * q + r * r); p /= n; q /= n; r /= n; ox, oy, oz = C[0] - L[0], C[1] - L[1], C[2] - L[2]; prof = D[i, j] * n; e = 0.
            for g in (1., -1.):
                ux, uy = bx * g, by * g; b = p * ux + q * uy + r * bz; d1 = p * ox + q * oy + r * oz; d2 = ux * ox + uy * oy + bz * oz; den = 1 - b * b
                if den < 1e-5: continue
                t = (b * d2 - d1) / den; s = (d2 - b * d1) / den
                if t < .5 or s < 0 or t > prof: continue
                X, Y, Z = ox + p * t - ux * s, oy + q * t - uy * s, oz + r * t - bz * s; l = 1.6 + .055 * s; e += math.exp(-(X * X + Y * Y + Z * Z) / (l * l)) * math.exp(-s / 190.) * min(3., 1.6 / math.sqrt(den) / (1 + .02 * s))
            I[i, j, 0] += force * e * 1.; I[i, j, 1] += force * e * .86; I[i, j, 2] += force * e * .58
def etalonner(I, chaud=1.):
    """Linéaire -> écran : contraste filmique doux, ombres froides, lumières chaudes, couleurs franches."""
    J = tm.srgb(np.clip(I, 0, 8) / (1 + np.clip(I - .8, 0, 8) * .55)); J = J + .16 * (J * J * (3 - 2 * J) - J) * 2; g = (J @ np.array([.3, .59, .11], np.float32))[..., None]; J = g + (J - g) * 1.17; J = J + (1 - g) ** 3 * np.array([-.012, .004, .026], np.float32) + chaud * g ** 1.5 * np.array([.034, .012, -.03], np.float32); return np.clip(J, 0, 1) * VIGNETTE

# ------------------------------------------------------------------ sous-titres
@lru_cache(None)
def mot(texte, taille, couleur):
    F = ImageFont.truetype(POLICE, taille); l = int(F.getlength(texte)); m = 40; b = max(9, taille // 9); im = Image.new('RGBA', (l + 2 * m, int(taille * 1.5) + 2 * m), 0); d = ImageDraw.Draw(im); d.text((m, m), texte, font=F, fill=(12, 16, 34, 255), stroke_width=b, stroke_fill=(12, 16, 34, 255)); o = np.asarray(im, np.float32) / 255; s = cv2.GaussianBlur(np.roll(o[..., 3], 9, 0), (0, 0), 7) * .55; im2 = Image.new('RGBA', im.size, 0); ImageDraw.Draw(im2).text((m, m), texte, font=F, fill=(*couleur, 255)); c = np.asarray(im2, np.float32) / 255
    a = np.maximum(o[..., 3], s); rgb = np.where(o[..., 3:] > 0, np.array([12, 16, 34]) / 255, 0) * o[..., 3:] ; rgb = rgb * (1 - c[..., 3:]) + c[..., :3] * c[..., 3:]; return np.dstack([rgb, np.maximum(a, c[..., 3])]).astype(np.float32), l, m
def coller(I, S, cx, cy, ech):
    """Pose une image prémultipliée, centrée, à l'échelle voulue."""
    h, w = S.shape[:2]; A = np.float32([[ech, 0, cx - w * ech / 2], [0, ech, cy - h * ech / 2]]); x0, x1, y0, y1 = max(0, int(cx - w * ech / 2) - 1), min(W, int(cx + w * ech / 2) + 2), max(0, int(cy - h * ech / 2) - 1), min(H, int(cy + h * ech / 2) + 2)
    if x1 <= x0 or y1 <= y0: return
    A[0, 2] -= x0; A[1, 2] -= y0; q = cv2.warpAffine(S, A, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); I[y0:y1, x0:x1] = I[y0:y1, x0:x1] * (1 - q[..., 3:]) + q[..., :3]
JAUNE, BLANC, ROUGE = (255, 214, 52), (255, 255, 255), (255, 92, 70); CLES = {'JUMPS': JAUNE, 'NOON': JAUNE, 'ME': JAUNE, 'NEW': JAUNE, 'BAKER': JAUNE, 'FISHERMAN': JAUNE, 'CHICKEN': JAUNE, 'WHY': JAUNE, 'NEVER': ROUGE, 'STILL': JAUNE, 'TURNED': ROUGE, 'MOVED': ROUGE, 'GONE': ROUGE, 'LIGHTHOUSE': JAUNE, 'SAW': JAUNE, 'TURTLE': JAUNE, 'COUNTS': ROUGE, 'JUMPED': JAUNE, 'TWICE': JAUNE}; CLES |= {m: JAUNE for m in 'HOUSE MONDAY TUESDAY WEDNESDAY JUMPING BABY TRACKS FOUNTAIN SMILED THREE TWO ONE TABLE BREAD SUN'.split()} | {m: ROUGE for m in 'MISSING STOPPED STARED LONG LOOKS BREATHED BLINKED STOOD FLYING BACK'.split()}
def sous_titres(I, t, mots, y=1270, taille=104):
    """Deux ou trois mots à la fois, chacun arrive quand la voix le dit."""
    for bloc in mots:
        if not bloc[0][1] - .02 <= t < bloc[-1][2]: continue
        L = [mot(m.upper(), taille, CLES.get(m.upper().strip('.,!'), BLANC)) for m, _, _ in bloc]; e = taille * .30; larg = sum(l for _, l, _ in L) + e * (len(L) - 1); k = min(1, 940 / larg); x = W / 2 - larg * k / 2
        for (S, l, m), (_, a, b) in zip(L, bloc):
            u = t - a
            if u >= -.02: z = 1 + min(.28, 1.1 * e / l) * math.exp(-max(u, 0) * 16) * math.cos(max(u, 0) * 26); coller(I, S, x + l * k / 2, y, k * z)
            x += (l + e) * k
    return I
def decouper(L, D, plans):
    """Répliques -> blocs de mots datés (secondes dans la vidéo). La durée d'un mot suit sa longueur."""
    out = []
    for p in plans:
        for r, dep in p['voix']:
            M = L[r].replace('...', '').split(); d = D[r]; P = [len(m) + 1.6 + (2.2 if m[-1] in '.,' else 0) for m in M]; c = np.cumsum([0] + P) / sum(P) * d + p['debut'] / IPS + dep; W_ = [[m, c[i], c[i + 1]] for i, m in enumerate(M)]; fin = min((p['debut'] + p['n']) / IPS, c[-1] + .5); b = []
            for i, w in enumerate(W_):
                b.append(w)
                if len(b) == 3 or sum(len(q[0]) for q in b) >= 12 or w[0][-1] in '.,' or i == len(W_) - 1: out.append(b); b = []
            out[-1][-1][2] = max(out[-1][-1][2], fin)
    for a, b in zip(out, out[1:]): a[-1][2] = min(a[-1][2], b[0][1] - .021) if b[0][1] > a[0][1] else a[-1][2]
    return out

REGLAGES = {n: dict(net=n_, flou=f, rayons=r, halo=h) for n, n_, f, r, h in (('place', 17., 9, 0, .5), ('sauf', None, 17, 0, .5), ('boulanger', None, 9, 0, .5), ('pecheur', None, 10, 0, .55), ('poule', None, 13, 0, .5), ('question', None, 14, 0, .5), ('ancien', None, 17, 0, .5), ('midi', None, 7, 0, .5), ('regards', 13., 12, 0, .5), ('tremble', None, 15, 0, .5), ('plage', 40., 3, 0, .6), ('course', None, 9, 0, .55), ('choc', None, 14, 0, .5), ('tete', 400., 7, .38, .8), ('ile', 500., 0, 0, .7), ('oeil', None, 0, .35, .8), ('saute', None, 9, 0, .5), ('boucle', None, 14, 0, .5))}
def brume_lointaine(I, D, force): k = (force * (1 - np.exp(-np.maximum(D - 120, 0) / 1400)) * (D < 4000))[..., None].astype(np.float32); return I * (1 - k) + np.array([.62, .78, .92], np.float32) * k

for _n, _m in META.items():                                                      # deuxième partie : réglages du plan modèle, ou les siens
    REGLAGES[_n] = dict(REGLAGES[_m['comme']]) if 'comme' in _m and _m['comme'] in REGLAGES else dict(net=None, flou=9 if not _m.get('nuit') else 7, rayons=0, halo=.95 if _m.get('nuit') else .5)
for _n, _k in dict(lundi=dict(net=150., flou=4), mardi=dict(net=150., flou=4), mercredi=dict(net=95., flou=4), droit=dict(flou=6), cligne=dict(flou=0), foule2=dict(flou=4), saut=dict(flou=3), final=dict(flou=3), vol=dict(flou=4), fin=dict(net=36., flou=4, rayons=0, expo=1.6), traces=dict(expo=1.9), deux=dict(flou=16), sourire=dict(rayons=.20), zero=dict(halo=.9)).items(): REGLAGES[_n].update(_k)
def eclabousser(I, D, C, c, u):
    """Le plongeon : une gerbe de fines gouttes étirées par leur vitesse, et des ronds d'écume sur l'eau. Repère Blender ; u : secondes depuis l'entrée dans l'eau."""
    if u <= 0 or u > 1.25: return I
    g = np.random.default_rng(5); n = 520; a = g.uniform(0, 2 * math.pi, n); q = g.uniform(0, 1, n); v = 9 + 15 * (1 - q) * g.uniform(.35, 1, n); l = .8 + 8.5 * q * g.uniform(.3, 1, n); d = g.uniform(.022, .095, n) * (1 + .9 * (g.uniform(0, 1, n) > .9)); A = np.zeros(I.shape[:2], np.float32)
    def ecran(P): q = P - C[:3]; z = q @ C[9:12]; return np.stack([C[13] + C[12] * (q @ C[3:6]) / z, C[14] - C[12] * (q @ C[6:9]) / z], -1), z
    def place(w): w = np.maximum(w, 0); return np.stack([c[0] + np.cos(a) * l * w, c[1] + np.sin(a) * l * w, c[2] + v * w - 19 * w * w], -1)
    pt = lambda p: tuple(int(round(x * 16)) for x in p)
    P1, P0 = place(u), place(u - .022); (e1, z1), (e0, _) = ecran(P1), ecran(P0)
    for k in np.argsort(-z1):
        x, y = e1[k].astype(int)
        if P1[k, 2] < c[2] - .1 or z1[k] < .5 or not (0 <= x < W and 0 <= y < H) or D[y, x] < z1[k] - .1: continue
        cv2.line(A, pt(e0[k]), pt(e1[k]), float(.92 - .35 * bool(d[k] < .07)), max(1, int(round(2 * d[k] * C[12] / z1[k]))), cv2.LINE_AA, 4)
    M = np.zeros_like(A); t = np.linspace(0, 2 * math.pi, 73)
    for k, dep in enumerate((0., .16, .34)):
        w = u - dep
        if w <= 0: continue
        ray = .5 + 4.4 * w ** .7; e, z = ecran(np.stack([c[0] + ray * np.cos(t), c[1] + ray * np.sin(t), np.full(73, c[2])], -1)); cv2.polylines(M, [np.round(e * 16).astype(np.int32)], True, float(max(0, .75 * (1 - w / 1.1))), max(2, int(.20 * C[12] / z.mean())), cv2.LINE_AA, 4)
    b, z = ecran(np.array([c])); r0 = int(1.25 * C[12] / z[0])
    if u < .55: cv2.ellipse(M, pt(b[0]), (r0 * 16, int(r0 * 16 * .35)), 0, 0, 360, float(.8 * (1 - u / .55)), -1, cv2.LINE_AA, 4)
    M = cv2.GaussianBlur(M, (0, 0), 3) * (D > z[0] - 7); A = np.maximum(A, cv2.GaussianBlur(A, (0, 0), 5) * .5) * (D > z[0] - 7); k = np.clip(A + M * (1 - A), 0, 1)[..., None]
    return I * (1 - k) + np.array([.80, .93, 1.0], np.float32) * k
class Scene:
    def __init__(s, dossier, p, G): s.p, s.a, s.f = p, Acteurs(dossier, p, G), tm.Plan(dossier / 'fonds', p, 0); s.r = REGLAGES[p['nom']]; s.i0 = None
    def image(s, i, t_abs):
        n = s.p['nom']; nuit = s.p.get('nuit'); I = lin(s.f.image(i)); D = s.f.DT.astype(np.float32); C = tm.camera(s.p, i, W, H); t = i / IPS; act = None if s.a.vide else s.a.image(i); net = s.r['net']
        if n == 'plage': I, D = maree(I, D, C, -.1 + 7.4 * (max(0, t - .12) / 1.1) ** 1.5, t)
        if nuit:
            I = I * s.r.get('expo', 1.18); etoiles(I, D, C, t_abs)
            if s.a.lampes is not None and s.a.lampes[i, :, 3].any(): eclairer(I, D, C, (s.a.lampes[i] * np.array([1, 1, 1, .42 / 1.4])).astype(np.float64), np.array([1., .62, .26]))
        if act is not None:
            o = ombres(s.a, i, D.astype(np.float64), C)
            if o: g = (o[0] * 1)[..., None]; I = I * (g + (1 - g) * np.array([.34, .42, .58] if nuit else [.22, .29, .43], np.float32)) * o[1][..., None]
            c, al, Z, ids = act; dev = np.clip((D * 1.004 + .05 - Z) / (.02 * np.maximum(Z, 1)) * .5 + .5, 0, 1).astype(np.float32); al = al * (cv2.GaussianBlur(dev, (0, 0), .7) if (dev < 1).any() else 1)
            if n in ('tete', 'ile', 'sourire', 'fin'): u = s.a.G['tortue'][s.a.ids][np.maximum(ids, 0)] & (ids >= 0); k = (u * dict(ile=.10, fin=.10, sourire=.12).get(n, .20)).astype(np.float32)[..., None]; c = c * (1 - k) + np.array([.05, .09, .20] if nuit else [.62, .78, .92], np.float32) * k          # la tortue est loin : un peu d'air entre elle et nous
            I = I * (1 - al[..., None]) + c * al[..., None]; D = np.where(al > .5, Z, D)
        if n == 'pech2': I = eclabousser(I, D, C, np.array([191.1, 5.2, -.1]), t - 1.97).astype(np.float32)
        if nuit: faisceau(I, D.astype(np.float64), C, np.array([0., 190., 97.]), 1.9 + t_abs * .85, .17)
        if net is None: net = 20. if s.a.vide else s.net(i)
        if s.r['flou']: I = flou(I, D, net, s.r['flou'])
        if s.r['rayons']: I = rayons(I, D, C, s.r['rayons'])
        return etalonner(halo(I, s.r['halo']), .15 if nuit else 1.6 if s.p.get('aube') else 1.)
    def net(s, i):
        """Distance du héros du plan (celui qui est le plus près du centre et le plus proche)."""
        C = tm.camera(s.p, i, W, H); q = s.a.M[i][s.a.O[i] & s.a.petit][:, :3, 3] - C[:3]; z = q @ C[9:12]; return float(np.percentile(z[z > 1], 25)) if len(z) else 20.

ZOOMS = dict(lundi=(1.45, 2.6, 1.22, .40, .36), mardi=(.0, 1.2, 1.18, .24, .50), mercredi=(.55, 1.0, 1.30, .45, .40), droit=(1.35, 1.6, 1.12, .5, .33), montre=(0, 1.5, 1.04, .5, .5), essai1=(0, 1.3, 1.06, .5, .5), essai2=(.9, 1.2, 1.12, .5, .5), essai91=(0, 2.2, 1.08, .5, .55), aube=(0, 1.7, 1.06, .5, .5), un=(0, .9, 1.25, .5, .42), saut=(1.72, 1.8, 1.06, .5, .5))      # début, fin, grossissement, point visé
VERT = (120, 236, 130)
def finir(I, p, i, t_abs, mots, total, secs=None):
    """Secousse, sous-titres, petits gags et éclair d'impact."""
    n, t = p['nom'], i / IPS; f = {'tremble': 26 * min(1, max(0, (t - .3) / .2)), 'tete': 13 * (1 - .5 * t / 1.7), 'plage': 5, 'oeil': 7 * math.exp(-max(0, t - .1) * 5)}.get(n, 0) if secs is None or n in ('tremble', 'tete', 'plage', 'oeil') else min(62, 47 * float(secs[i])); ch = 14 * math.exp(-t * 11) if n in ('ile', 'choc') else 0; f += ch
    if n in ZOOMS: a, b, q, cx, cy = ZOOMS[n]; u = min(1, max(0, (t - a) / (b - a))); z = 1 + (q - 1) * u * u * (3 - 2 * u); I = cv2.warpAffine(I, np.float32([[z, 0, W * cx * (1 - z)], [0, z, H * cy * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if f > .2: dx, dy = secousse(t_abs, f); z = 1 + f / 300; I = cv2.warpAffine(I, np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if n in ('ile', 'choc', 'oeil') and t < .16: I = I + (1 - I) * .5 * (1 - t / .16) ** 2
    if n == 'saut' and 0 <= t - 1.73 < .14: I = I + (1 - I) * .55 * (1 - (t - 1.73) / .14) ** 2
    if n == 'regards' and t > .42: k = .22 * min(1, (t - .42) / .1); g = I.mean(-1, keepdims=True); I = I * (1 - k * 2) + g * k * 2 * .92
    I = np.ascontiguousarray(np.clip(I, 0, 1).astype(np.float32))
    for q, a, b, texte, c in (('oeil', .95, 9, 'MISSED: 2', ROUGE), ('compte', .62, 9, 'MISSED: 1', ROUGE), ('zero', .35, 2.12, 'MISSED: 1', ROUGE), ('zero', 2.12, 9, 'MISSED: 0', VERT)):
        if n == q and a < t <= b: u = t - a; S, _, _ = mot(texte, 92, c); coller(I, S, W / 2, 470, 1 + .6 * math.exp(-u * 14) * math.cos(u * 22))
    return sous_titres(I, t_abs, mots)

def pieces(dossier): z = np.load(dossier / 'pieces.npz'); G = {k: z[k] for k in z}; G['V'] = G['V'].astype(np.float64); G['F'] = G['F'].astype(np.int64) + np.repeat(G['dv'][:-1], np.diff(G['df']))[:, None]; return G      # triangles numérotés sur l'ensemble des pièces
if __name__ == '__main__':
    dossier, sortie, *choix = sys.argv[1:]; dossier = Path(dossier); plans = json.load(open(dossier / 'plans.json')); G = pieces(dossier); L, D = json.load(open(dossier / 'voix/l.json')); mots = decouper(L, D, plans); total = sum(p['n'] for p in plans); pas = int(os.environ.get('PASF', 0))
    ff = None if pas else sp.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % SORTIE, '-r', str(IPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', sortie], stdin=sp.PIPE)
    for p in plans:
        if choix and p['nom'] not in choix: continue
        s = Scene(dossier, p, G)
        for i in range(0, p['n'], pas or 1):
            J = finir(s.image(i, (p['debut'] + i) / IPS), p, i, (p['debut'] + i) / IPS, mots, total, s.a.secs); B = tm.octets(np.ascontiguousarray(J).astype(np.float32), tm.GRAIN, i)
            if ff: ff.stdin.write(B.tobytes())
            else: Image.fromarray(B).save(f"{sortie}/r_{p['nom']}_{i:03d}.jpg", quality=92)
        print(p['nom'], p['n'], flush=True)
    if ff: ff.stdin.close(); sys.exit(ff.wait())
