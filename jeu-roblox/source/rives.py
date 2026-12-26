"""L'écume des rives : un liseré blanc qui suit la vraie ligne d'eau, lue dans les voxels du terrain.
Tout est opaque : un ruban de quelques triangles coûte bien moins cher qu'une couche transparente de plus."""
import numpy as np
from pathlib import Path
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent; _cache = {}
def lignes(d, y, pas):
    """Rivages au niveau y : [(points (n,2) en x, z ; normales vers l'eau ; ferme)]. Même calcul que la surface lissée du terrain."""
    from skimage.measure import find_contours
    M, O = d['M'], d['O'].astype(np.float32) / 255; k = y // 4 + 7; S = (np.where(M[k] > 1, O[k], 0) + np.where(M[k + 1] > 1, O[k + 1], 0)) / 2; out = []
    lire = lambda a, P: nd.map_coordinates(a.astype(np.float32), [(P[:, 1] + 1536) / 4 - .5, (P[:, 0] + 1536) / 4 - .5], order=1)
    for c in find_contours(S, .5):
        P = (c[:, ::-1] + .5) * 4 - 1536; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if s[-1] < 30 or not np.allclose(P[0], P[-1]): continue
        n = int(s[-1] / pas); t = np.arange(n) * s[-1] / n; P = np.stack([nd.gaussian_filter1d(np.interp(t, s, P[:, i]), 2.6 / pas, mode='wrap') for i in (0, 1)], 1)
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[T[:, 1], -T[:, 0]]
        if (lire(S, P + 2 * N) - lire(S, P - 2 * N)).mean() > 0: N = -N
        q = P + 3.5 * N; e = d['eau'][np.clip(((q[:, 1] + 1536) // 4).astype(int), 0, 767), np.clip(((q[:, 0] + 1536) // 4).astype(int), 0, 767)]
        prof = y - nd.map_coordinates(d['h'], [(q[:, 1] + 1536) / 4 - .5, (q[:, 0] + 1536) / 4 - .5], order=1); mouille = e == y; m = nd.uniform_filter1d(mouille.astype(float), 5, mode='wrap') > .6
        if m.all(): out.append((P, N, prof, True)); continue
        if not m.any(): continue
        dep = np.flatnonzero(m & ~np.roll(m, 1))                   # morceaux de berge qui touchent vraiment l'eau
        for i in dep:
            j = np.arange(i, i + n) % n; k2 = int(np.argmin(m[j])); 
            if k2 * pas > 9: out.append((P[j[:k2]], N[j[:k2]], prof[j[:k2]], False))
    return out

def festons(n, pas, r):
    """Largeur du liseré : une suite de bosses rondes, toutes différentes."""
    t, w = 0., np.zeros(n)
    while t < n * pas:
        l, a = r.uniform(4, 12), r.uniform(.5, 2.1); i = np.arange(int(np.ceil(t / pas)), min(n, int(np.ceil((t + l) / pas)))); w[i] = .4 + a * np.sin(np.pi * (i * pas - t) / l)**.7; t += l
    return w

def ruban(P, N, w, dedans=2.4, haut=.25, bouts=None):
    """Trois rangs : sous le sable, crête, bord arrondi dans l'eau. `bouts` : 1 au milieu, 0 aux deux pointes."""
    b = np.ones(len(P)) if bouts is None else bouts; w = w * b + .02; bas = -.2 * (1 - b)
    f = lambda o, y: np.c_[P[:, 0] + N[:, 0] * o, np.full(len(P), y) if np.isscalar(y) else y, P[:, 1] + N[:, 1] * o]
    V = np.vstack([f(-dedans * b, (haut + .1) * b + bas), f(w * .55, haut * .8 * b + bas), f(w, -.22)]); n = len(P); i = np.arange(n - 1); F = np.vstack([np.c_[i + a * n, i + 1 + a * n, i + 1 + (a + 1) * n, i + (a + 1) * n] for a in (0, 1)])
    Q = np.c_[N[:, 0], np.zeros(n), N[:, 1]]; nor = np.vstack([Q * 0 + [0, 1, 0], Q * .1 + [0, 1, 0], Q * .35 + [0, 1, 0]]); nor /= np.linalg.norm(nor, axis=1, keepdims=True); return V, F, nor

def lentille(P, N, o, haut=.16):
    """Petite vague au large : une amande fine qui suit la côte."""
    n = len(P); e = .42 * np.sin(np.linspace(0, np.pi, n))**.8 + .02; f = lambda d, y: np.c_[P[:, 0] + N[:, 0] * d, np.broadcast_to(y, n), P[:, 1] + N[:, 1] * d]
    V = np.vstack([f(o - e, -.1), f(np.full(n, o), -.08 + (haut + .08) * np.sin(np.linspace(0, np.pi, n))**.6), f(o + e, -.1)]); i = np.arange(n - 1); F = np.vstack([np.c_[i + a * n, i + 1 + a * n, i + 1 + (a + 1) * n, i + (a + 1) * n] for a in (0, 1)]); return V, F, np.tile([0., 1, 0], (len(V), 1))

def toutes():
    """{nom: (morceaux [(V, F, N)], position (x, y, z), phase)} ; huit tronçons autour de l'île, puis les îlots et la rivière."""
    if _cache: return _cache
    d = np.load(ICI / 'build/terrain.npz'); d = {k: d[k] for k in ('M', 'O', 'h', 'eau')}; r = np.random.default_rng(77); groupes = {}
    def ajoute(nom, *m): groupes.setdefault(nom, []).extend(m)
    centre = {}
    for P, N, prof, ferme in sorted(lignes(d, 0, 1.5), key=lambda l: -len(l[0]) + 1e4 * (np.hypot(*l[0].mean(0)) > 330)):   # l'île d'abord
        n = len(P); c = P.mean(0); loin = np.hypot(*c) > 330
        if loin: P, N, prof = P[::2], N[::2], prof[::2]; n = len(P); nom = 'Rive_Ilot_' + 'ABCD'[sum(k.startswith('Rive_Ilot') for k in groupes)]; q = np.arange(n + 1) % n; w = festons(n, 3, r); w[-1] = w[0]; ajoute(nom, ruban(P[q], N[q], w[q] * 1.6, 4)); continue
        w = festons(n, 1.5, r); w[-2:] = w[0]
        if n < 400:                                                 # rocher en mer : il rejoint le tronçon voisin
            q = np.arange(n + 1) % n; k = min(centre, key=lambda k: np.hypot(*(centre[k] - c))); ajoute(k, ruban(P[q], N[q], w[q])); continue
        for k in range(8):
            a, b = k * n // 8, (k + 1) * n // 8; q = np.arange(a, b + 1) % n; nom = f'Rive_Mer_{k + 1}'; centre[nom] = P[q].mean(0); ajoute(nom, ruban(P[q], N[q], w[q])); s = a + 4
            while s < b - 12:                                       # vagues brisées, sur les plages seulement
                l = int(r.integers(5, 11)); g = np.arange(s, min(s + l, b)) % n
                if len(g) > 4 and prof[g].max() < 5: ajoute(nom, lentille(P[g], nd.gaussian_filter1d(N[g], 2, axis=0), r.uniform(5.2, 8.5)))
                s += l + int(r.integers(5, 14))
    for P, N, _, ferme in lignes(d, 8, 1.5):                        # rivière et bassin : un trait fin. La source, calme, ne mousse pas
        if np.hypot(*P.mean(0)) > 330: continue
        w = festons(len(P), 1.5, r) * .4
        i = np.arange(len(P)); ajoute('Rive_Riviere', ruban(P, N, w, 1.1, .16, None if ferme else np.sin(np.clip(np.minimum(i, i[::-1]) / 7, 0, 1) * np.pi / 2)))
    for i, (nom, G) in enumerate(sorted(groupes.items())):
        A = np.vstack([v for v, _, _ in G]); c = np.array([(A[:, 0].min() + A[:, 0].max()) / 2, 8. if 'Riviere' in nom else 0., (A[:, 2].min() + A[:, 2].max()) / 2]); c = np.round(c, 2)
        _cache[nom] = ([(v - [c[0], 0, c[2]], f, n) for v, f, n in G], c.tolist(), round(i * .83 % 6.28, 2))
    return _cache
if __name__ == '__main__':
    for k, (G, c, _) in toutes().items(): A = np.vstack([v for v, _, _ in G]); print(k, c, 'triangles', 2 * sum(len(f) for _, f, _ in G), 'taille', np.ptp(A, axis=0).round(1).tolist())
