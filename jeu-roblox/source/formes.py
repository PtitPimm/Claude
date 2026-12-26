"""Formes de base, toutes lisses : boîte arrondie, tour, tube, nappe, galet, feuillage.
Repère Roblox (Y vers le haut), unités en studs. Chaque face porte sa matière et ses UV."""
import numpy as np
from textures import COULEURS

# Taille d'un carreau de texture, en studs : la même partout, pour une netteté homogène
CARREAU = dict(Bois=8, Pierre=11, Tuiles=9, Crepi=16, Ecorce=9, Roche=18, Paves=16)
PALETTE = {n: i for i, n in enumerate(['blanc', 'rouge', 'orange', 'jaune', 'vert', 'turquoise', 'bleu', 'violet', 'rose', 'brun', 'encre', 'creme', 'gris', 'sapin', 'marine',
    'bordeaux', 'or', 'fer', 'cuivre', 'lueur', 'verre', 'cristal', 'braise', 'pousse', 'neige', 'corde', 'corail', 'terre', 'ivoire', 'ciel', 'feuille', 'nuit'])}
assert len(PALETTE) == len(COULEURS)
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def rot(ax=0, ay=0, az=0):
    a, b, c = np.radians([ax, ay, az]); Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Ry @ Rx @ Rz

class Modele:
    def __init__(s, graine=0): s.f = {}; s.pile = [(np.eye(3), np.zeros(3))]; s.r = np.random.default_rng(graine)
    # -- repère courant
    def pose(s, t=(0, 0, 0), R=None, e=1.):
        s._suiv = (np.eye(3) if R is None else R) * e, np.array(t, float); return s
    def __enter__(s): A, b = s.pile[-1]; R, t = s._suiv; s.pile.append((A @ R, A @ t + b)); return s
    def __exit__(s, *a): s.pile.pop()
    # -- ajout de faces : V (n,3), F (m,3|4), UV (m,k,2), N (m,k,3) facultatif
    def add(s, V, F, UV, mat, N=None, lisse=55, lum=None):
        A, b = s.pile[-1]; V = np.asarray(V, float) @ A.T + b; F = np.asarray(F); P = V[F]
        if np.linalg.det(A) < 0: F = F[:, ::-1]; P = P[:, ::-1]; UV = UV[:, ::-1]; N = None if N is None else N[:, ::-1]
        if N is None: N = normales(V, F, lisse)
        else:                                                       # normales imposées, ramenées du bon côté de la face
            N = nrm(np.asarray(N) @ np.linalg.inv(A)); g = nrm(np.cross(P[:, 1] - P[:, 0], P[:, -1] - P[:, 0]))[:, None]; N = nrm(N + np.maximum(0, .12 - (N * g).sum(-1, keepdims=True)) * g)
        base, _, coul = mat.partition(':')
        if coul:                                                   # Peinture : pastille + dégradé selon la hauteur de la pièce
            i = PALETTE[coul]; y = P[..., 1]; t = (y - V[:, 1].min()) / max(np.ptp(V[:, 1]), 1e-6)
            UV = np.stack([(i % 8 + .12 + .76 * (np.mod(UV[..., 0].mean(1, keepdims=True) * .37, 1) * .8 + .1 * np.arange(P.shape[1]) / 4)) / 8, 1 - (i // 8 + .06 + .88 * (1 - t)) / 4], -1)
        L = np.ones(P.shape[:2]) if lum is None else lum
        s.f.setdefault(base, []).extend((P[i], UV[i], N[i], L[i]) for i in range(len(P)))

def normales(V, F, angle):
    """Lissage automatique : les faces voisines partagent leur ombrage si l'angle entre elles est faible."""
    P = V[F]; n = np.cross(P[:, 2] - P[:, 0], P[:, -1] - P[:, 1]) if F.shape[1] == 4 else np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    _, w = np.unique(np.round(V, 4), axis=0, return_inverse=True); w = w.ravel()[F]; u = nrm(n); N = np.zeros((*F.shape, 3)); c = np.cos(np.radians(angle))
    vois = {}
    for i, q in enumerate(w):
        for k in set(q.tolist()): vois.setdefault(k, []).append(i)
    for i, q in enumerate(w):
        for j, k in enumerate(q): v = np.array(vois[k]); N[i, j] = n[v[u[v] @ u[i] > c]].sum(0) if np.any(n[i]) else (0, 1, 0)
    return nrm(N)

def boite(m, c, t, mat, r=.18, seg=1, fil=1, R=None, forme=None):
    """Boîte aux arêtes arrondies. `fil` : axe du fil du bois. `forme` : déformation libre des points."""
    t = np.array(t, float) / 2; r = min(r, t.min() * .98); a = np.linspace(0, np.pi / 4, seg + 1); V, F, UV = [], [], []; g = CARREAU.get(mat.split(':')[0], 8)
    for ax in range(3):
        i, j = (ax + 1) % 3, (ax + 2) % 3
        for sg in (1, -1):
            def ligne(d): k = np.r_[-(t[d] - r) - r * np.tan(a[::-1]), (t[d] - r) + r * np.tan(a)]; e = np.r_[np.full(seg + 1, -1), np.full(seg + 1, 1)]; return k, e
            (pi, ei), (pj, ej) = ligne(i), ligne(j); n = len(pi); I, J = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); q = np.zeros((n, n, 3))
            q[..., i] = pi[I]; q[..., j] = pj[J]; q[..., ax] = sg * t[ax]; coeur = np.clip(q, -(t - r), t - r); d = nrm(q - coeur); p = coeur + d * r
            b = len(V) * n * n; V.append(p.reshape(-1, 3)); k = (I * n + J)[:-1, :-1].ravel() + b; f = np.c_[k, k + n, k + n + 1, k + 1]; f = f if sg > 0 else f[:, ::-1]; F.append(f)
            vv = fil if fil != ax else (1 if ax != 1 else 2); uu = 3 - ax - vv; uv = np.stack([p[..., uu], p[..., vv]], -1).reshape(-1, 2) / g + np.array(c)[[uu, vv]] / g; UV.append((uv, f - b))
    V = np.vstack(V); UV = np.vstack([u[f] for u, f in UV])
    if forme: V = forme(V)
    m.add((V if R is None else V @ R.T) + np.array(c, float), np.vstack(F), UV, mat, lisse=50)

def tour(m, prof, mat, n=24, c=(0, 0, 0), a0=0., a1=360., lisse=50, R=None, onde=None):
    """Solide de révolution : prof = [(rayon, hauteur), ...] du bas vers le haut."""
    prof = np.array(prof, float); g = CARREAU.get(mat.split(':')[0], 8); a = np.radians(np.linspace(a0, a1, n + 1)); L = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]
    rr = prof[:, 0].max(); tours = max(1, round(np.radians(a1 - a0) * rr / g)); V = np.stack([prof[:, None, 0] * np.sin(a), np.repeat(prof[:, 1:2], n + 1, 1), prof[:, None, 0] * np.cos(a)], -1)
    if onde: V = onde(V, a)
    F, UV = [], []
    for i in range(len(prof) - 1):
        for j in range(n):
            q = [i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j]; F.append(q); UV.append([[(k % (n + 1)) / n * tours, L[k // (n + 1)] / g] for k in q])
    V = V.reshape(-1, 3); m.add((V if R is None else V @ R.T) + np.array(c, float), F, np.array(UV), mat, lisse=lisse)

def spline(p, k=6):
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:]):
        t = np.linspace(0, 1, k, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.vstack(o + [p[-1:]])

def tube(m, pts, ray, mat, n=8, k=4, bouts=True, plat=1., ferme=False):
    """Tube le long d'une courbe ; `ray` : rayon à chaque point donné. Troncs, cordes, rampes, arches."""
    P = spline(np.c_[np.array(pts, float), np.broadcast_to(ray, len(pts))], k) if k > 1 else np.c_[np.array(pts, float), np.broadcast_to(ray, len(pts))]
    C, r = P[:, :3], np.maximum(P[:, 3], .01); T = nrm(np.gradient(C, axis=0)); g = CARREAU.get(mat.split(':')[0], 8); u = nrm(np.cross(T[0], [0, 0, 1.] if abs(T[0][2]) < .9 else [1., 0, 0])); an = np.linspace(0, 2 * np.pi, n + 1); V = []
    for i in range(len(C)):
        u = nrm(u - T[i] * (u @ T[i])); v = np.cross(T[i], u); V.append(C[i] + r[i] * (np.cos(an)[:, None] * u + np.sin(an)[:, None] * v * plat))
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; to = max(1, round(2 * np.pi * r.max() / g)); F, UV = [], []
    for i in range(len(C) - 1):
        for j in range(n): q = [i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j]; F.append(q); UV.append([[(x % (n + 1)) / n * to, L[x // (n + 1)] / g] for x in q])
    UV = np.array(UV, float)
    if mat.split(':')[0] == 'Bois':        # un poteau est taillé dans une seule planche : ni joint, ni coupe visible (planche du milieu, coupée à mi-hauteur de l'image)
        a = UV[..., 0] / to; UV[..., 0] = .43 + .14 * (1 - np.abs(2 * a - 1)); UV[..., 1] = .56 + UV[..., 1] * min(1, .86 / max(L[-1] / g, .01))
    m.add(np.vstack(V), F, UV, mat, lisse=70)
    if bouts:
        for e, sg in ((0, -1), (-1, 1)):
            if r[e] < .06: continue
            W = np.vstack([C[e] + T[e] * sg * r[e] * .25, V[e][:-1]]); f = [[0, 1 + (j + 1) % n, 1 + j] if sg < 0 else [0, 1 + j, 1 + (j + 1) % n] for j in range(n)]
            uv = np.c_[W @ (V[e][0] - C[e]) / r[e], W @ np.cross(T[e], V[e][0] - C[e]) / r[e]] / g; m.add(W, f, uv[np.array(f)], mat, lisse=70)

def nappe(m, fn, nu, nv, mat, ep=0., uv=None, dos=True, N=None, lisse=50, dosmat=None):
    """Surface souple décrite par fn(u, v) ; `ep` : épaisseur. Toits, voiles, pétales, auvents."""
    U, W = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); P = np.stack(np.broadcast_arrays(*fn(U, W)), -1).astype(float); g = CARREAU.get(mat.split(':')[0], 8)
    if uv is None:
        lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1))]; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1).mean(0))]; T = np.stack([np.repeat(lu[:, None], nv + 1, 1), np.repeat(lv[None], nu + 1, 0)], -1) / g
    else: T = np.stack(np.broadcast_arrays(*uv(U, W)), -1).astype(float)
    I = (np.arange(nu)[:, None] * (nv + 1) + np.arange(nv)).ravel(); F = np.c_[I, I + nv + 1, I + nv + 2, I + 1]; V = P.reshape(-1, 3); T = T.reshape(-1, 2)
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); n = nrm(np.cross(du, dv)).reshape(-1, 3)
    kw = {} if N is None else dict(N=np.broadcast_to(N(V) if callable(N) else N, V.shape)[F])
    m.add(V, F, T[F], mat, lisse=lisse, **kw)
    if ep or dos:
        V2 = V - n * ep; f = F[:, ::-1]; kw = {} if N is None else dict(N=np.broadcast_to(N(V) if callable(N) else N, V.shape)[f]); m.add(V2, f, T[f], dosmat or mat, lisse=lisse, **kw)
    if ep:
        G = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1); b = np.r_[G[:, 0], G[-1, 1:], G[-2::-1, -1], G[0, -2:0:-1]]; b2 = np.roll(b, -1); n0 = len(V)
        s = np.r_[0, np.cumsum(np.linalg.norm(V[b2] - V[b], axis=1))] / g; f = np.c_[b, b2, b2 + n0, b + n0][:, ::-1]; uvb = np.stack([np.c_[s[:-1], s[1:], s[1:], s[:-1]], np.tile([0, 0, ep / g, ep / g], (len(b), 1))], -1)[:, ::-1]
        m.add(np.vstack([V, V2]), f, uvb, dosmat or mat, lisse=40)

_ico = {}
def icosphere(d):
    if d in _ico: return _ico[d]
    if d == 0:
        p = (1 + 5**.5) / 2; V = nrm(np.array([[-1, p, 0], [1, p, 0], [-1, -p, 0], [1, -p, 0], [0, -1, p], [0, 1, p], [0, -1, -p], [0, 1, -p], [p, 0, -1], [p, 0, 1], [-p, 0, -1], [-p, 0, 1]], float))
        F = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    else:
        V, F = icosphere(d - 1); L = list(V); mem = {}; o = []
        def mi(a, b):
            k = (min(a, b), max(a, b))
            if k not in mem: mem[k] = len(L); L.append(nrm(V[a] + V[b]))
            return mem[k]
        for a, b, c in F: x, y, z = mi(a, b), mi(b, c), mi(c, a); o += [[a, x, z], [b, y, x], [c, z, y], [x, y, z]]
        V, F = np.array(L), np.array(o)
    _ico[d] = V, F; return V, F

def uv_boite(V, F, g):
    """Projette la texture depuis les trois axes, selon l'orientation de chaque face."""
    P = V[F]; n = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); a = n.argmax(1); o = np.zeros((*F.shape, 2))
    for ax, (i, j) in enumerate(((2, 1), (0, 2), (0, 1))): o[a == ax] = P[a == ax][..., [i, j]] / g
    return o

def galet(m, c, t, mat, det=2, faces=14, dur=9., graine=0, plat=-.75, R=None):
    """Rocher taillé puis poli : une sphère coupée par des plans, aux arêtes fondues."""
    r = np.random.default_rng(graine); D, F = icosphere(det); n = nrm(r.normal(size=(faces, 3)) * [1, .8, 1]); h = r.uniform(.62, 1., faces); n = np.vstack([n, [[0, -1, 0]]]); h = np.r_[h, -plat]
    q = np.maximum(D @ n.T, 1e-3) / h; s = 1 / (np.sum(q**dur, 1)**(1 / dur)); V = D * s[:, None]; V *= 1 + .03 * np.sin(D @ r.normal(size=3) * 6 + 1)[:, None]; V = V * np.array(t, float) / 2
    if R is not None: V = V @ R.T
    V = V + np.array(c, float); m.add(V, F, uv_boite(V, F, CARREAU.get(mat.split(':')[0], 8)), mat, lisse=38)

def boule(m, c, t, mat, det=2, bosse=0., graine=0):
    r = np.random.default_rng(graine); D, F = icosphere(det); V = D * (1 + bosse * np.sin(D @ r.normal(size=(3, 3)) * 2.4 + r.random(3) * 6).mean(1))[:, None] * np.array(t, float) / 2 + np.array(c, float)
    m.add(V, F, uv_boite(V, F, CARREAU.get(mat.split(':')[0], 8)), mat, lisse=80)

def houppier(m, boules, mat='Feuillage', dens=1., taille=.95, bas=-.35, centre=None):
    """Feuillage : des cœurs opaques couverts de touffes découpées. Les normales sont celles d'une boule,
    ce qui donne une lumière douce et ronde (technique « transfert de normales » des arbres stylisés)."""
    B = np.array(boules, float); C = B[:, :3]; Rb = B[:, 3]; cc = np.average(C, axis=0, weights=Rb**2) if centre is None else np.array(centre, float); ymin = (C[:, 1] - Rb).min(); ymax = (C[:, 1] + Rb).max()
    def lum(P): return np.clip(.62 + .44 * np.clip((P[..., 1] - ymin) / (ymax - ymin), 0, 1)**.8, 0, 1)
    def nor(P, c): return nrm(.62 * nrm(P - c) + .38 * nrm(P - cc) + [0, .22, 0])
    for (x, y, z, r) in B:
        c = np.array([x, y, z]); D, F = icosphere(1); V = c + D * r * .9 * [1, .88, 1]; P = V[F]; n = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])).argmax(1); uv = np.zeros((len(F), 3, 2)); q = (P - c) / (2.1 * r) + .5
        for ax, (i, j) in enumerate(((2, 1), (0, 2), (0, 1))): uv[n == ax] = q[n == ax][..., [i, j]]
        m.add(V, F, uv * [.46, .96] + .02, mat, N=nor(P, c), lum=lum(P) * .86)
        nb = int(max(9, 8.5 * dens * r**.8 * max(1, r / 5)**1.1)); k = np.arange(nb) + .5; ph = np.arccos(1 - 2 * k / nb); th = np.pi * (1 + 5**.5) * k + m.r.random() * 6; dirs = np.c_[np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)]
        for d in dirs:
            p = c + d * r * [1, .9, 1] * .97
            if d[1] < bas or any(np.linalg.norm((p - C[o]) / [1, .9, 1]) < Rb[o] * .86 for o in range(len(B)) if not np.allclose(C[o], c)): continue
            pique = m.r.random() < .34; n0 = nrm(d + m.r.normal(0, .75 if pique else .3, 3)); u = nrm(np.cross(n0, [0, 1, .01])); v = np.cross(u, n0); a = m.r.normal(0, .5); u, v = u * np.cos(a) + v * np.sin(a), v * np.cos(a) - u * np.sin(a)
            s = (min(r, 4.6) if r > 3 else r * 1.2) * taille * m.r.uniform(.66, .86); V = np.array([p - u * s - v * s, p + u * s - v * s, p + u * s + v * s, p - u * s + v * s]) + d * r * .06
            f = np.array([[0, 1, 2, 3]]); hb = m.r.integers(2) * .5; uv = np.array([[[.505, hb + .01], [.995, hb + .01], [.995, hb + .49], [.505, hb + .49]]]); N = nor(V, c)
            if np.cross(V[1] - V[0], V[3] - V[0]) @ d < 0: f = f[:, ::-1]; uv = uv[:, ::-1]
            m.add(V, f, uv, mat, N=N[f], lum=lum(V[f]))
            if pique: m.add(V, f[:, ::-1], uv[:, ::-1], mat, N=N[f[:, ::-1]], lum=lum(V[f[:, ::-1]]))

def carte(m, V, uv, mat, N, lum=None, dos=True):
    """Un panneau à 4 coins avec transparence (herbes, fougères)."""
    f = np.array([[0, 1, 2, 3]]); uv = np.array([uv], float); N = np.broadcast_to(np.array(N, float), (4, 3)); L = np.array([[.62, .62, 1, 1]]) if lum is None else np.array([lum]); m.add(V, f, uv, mat, N=N[f], lum=L)
    if dos: m.add(V, f[:, ::-1], uv[:, ::-1], mat, N=N[f[:, ::-1]], lum=L[:, ::-1])
