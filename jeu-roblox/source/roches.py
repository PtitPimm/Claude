"""LES ROCHES, sculptées en volume : strates, blocs, fissures, arêtes usées.
Méthode des grands jeux : on sculpte une version très fine (des dizaines de milliers de triangles), puis on la simplifie.
La version légère garde l'ombrage de la version fine (normales) et ses creux sombres (couleurs par sommet) :
aucune image propre à chaque rocher, toutes les roches partagent la même petite texture.
Demande scikit-image et fast-simplification."""
import numpy as np
from scipy import ndimage as nd
from formes import nrm, uv_boite, CARREAU

def _bruit3(forme, s, r):
    a = nd.gaussian_filter(r.standard_normal(forme).astype(np.float32), s, mode='wrap'); return a / a.std()

def sculpter(t, graine, tri, faces=11, strate=1.5, saillie=.9, pendage=(.12, .05), bloc=4.2, fissure=.5, grain=.16, plat=.9, bas=0., epaule=9., n=76):
    """t : largeur, hauteur, profondeur en studs, posé sur y = -bas. Renvoie sommets, faces, normales, couleurs.
    strate : épaisseur moyenne des couches ; saillie : leur décalage ; bloc : taille des blocs entre deux fissures."""
    from skimage.measure import marching_cubes
    import fast_simplification
    r = np.random.default_rng(graine); t = np.array(t, float); pas = max(t) / n; m = 4; dim = np.ceil((t + 2 * saillie) / pas).astype(int) + 2 * m
    ax = [(np.arange(d) - d / 2 + .5) * pas for d in dim]; X, Y, Z = np.meshgrid(*ax, indexing='ij', copy=False); q = np.stack([X / t[0], Y / t[1], Z / t[2]], -1) * 2          # -1..1
    # 1. la masse : une boîte irrégulière taillée par des plans, au pied plus large que le sommet
    N = nrm(r.normal(size=(faces, 3)) * [1, .45, 1]); H = r.uniform(.72, 1.02, faces); N = np.vstack([N, [[0, 1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]]]); H = np.r_[H, plat, .98, .98, .98, .98]
    q[..., [0, 2]] *= (1 + .16 * np.clip(q[..., 1:2], -1, 1)) ; d = (H - q @ N.T) * (t @ np.abs(N).T / 2); f = -np.log(np.exp(-np.clip(d, -8, 30) * epaule / t.min() * 2).sum(-1)) * t.min() / epaule / 2
    # 2. les strates : des couches inclinées, chacune avance ou recule
    y = Y + pendage[0] * X + pendage[1] * Z + _bruit3(dim, 14, r) * .35; ep = r.uniform(.5, 1.6, 60) * strate; bord = np.cumsum(ep) - ep.sum() / 2; k = np.searchsorted(bord, y); dessous = np.clip((y - bord[np.clip(k - 1, 0, 59)]) / .22, 0, 1)
    dec = r.uniform(-1, .45, 62) * saillie; haut = np.clip((t[1] / 2 - Y) / (t[1] * .3), .2, 1); f = f + np.where(k > 0, dec[np.clip(k - 1, 0, 61)], dec[0]) * (1 - dessous) * haut + dec[k] * dessous * haut
    # 3. les blocs : des fissures verticales, décalées d'une couche à l'autre
    dx, dz = r.uniform(-1, 1, 62)[k // 2] * bloc, r.uniform(-1, 1, 62)[k // 2] * bloc; wx, wz = X + dx + _bruit3(dim, 9, r) * .5, Z + dz + _bruit3(dim, 9, r) * .5
    i, j = np.floor(wx / bloc).astype(int), np.floor(wz / bloc).astype(int); G = r.uniform(.12, .88, (32, 32, 2)); av = r.uniform(-1, .6, (32, 32)) * saillie * .75; d1 = np.full(dim, 1e9); d2 = d1.copy(); c1 = np.zeros(dim)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            g = G[(i + a) % 32, (j + b) % 32]; e = np.hypot((i + a + g[..., 0]) * bloc - wx, (j + b + g[..., 1]) * bloc - wz); p = e < d1; d2 = np.where(p, d1, np.minimum(d2, e)); c1 = np.where(p, av[(i + a) % 32, (j + b) % 32], c1); d1 = np.where(p, e, d1)
    f = f + c1 - fissure * np.exp(-((d2 - d1) / .38)**2)
    # 4. l'usure : un grain, puis un adoucissement général
    f = f + grain * _bruit3(dim, 1.3 / pas * .5, r) + grain * 1.4 * _bruit3(dim, 3 / pas * .5, r); f = nd.gaussian_filter(f, .13 / pas); f = np.minimum(f, Y + t[1] / 2 + .02)
    R = min(.55, t.min() * .11); coeur = nd.distance_transform_edt(f > 0) * pas > R; f = np.minimum(f, R + .3 - nd.distance_transform_edt(~coeur) * pas)                       # aucune lame fragile : tout ce qui dépasse est épais
    f = nd.gaussian_filter(f, .1 / pas)
    f[[0, -1]] = f[:, [0, -1]] = f[:, :, [0, -1]] = -1
    lab, nb = nd.label(f > 0); f = np.where((lab > 0) & (lab != 1 + np.argmax(nd.sum(f > 0, lab, range(1, nb + 1)))), -.2, f) if nb > 1 else f               # aucun éclat détaché
    V, F, _, _ = marching_cubes(f, 0); fin = len(F); base = V[F].mean(1)[:, 1] > m + saillie / pas + .6; F = F[base]                                                     # la semelle, enterrée, est retirée
    V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), target_count=tri, agg=7)
    a = V[F]; a = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); F = F[a > 1e-4]
    lire = lambda c, P: nd.map_coordinates(c, P.T, order=1, mode='nearest'); doux = nd.gaussian_filter(f, .16 / pas); gr = np.stack([-lire(g_, V) for g_ in np.gradient(doux)], -1); no = nrm(gr); P = V[F]; g_ = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    if (g_ * no[F].mean(1)).sum() < 0: F = F[:, ::-1]
    plein = (f > 0).astype(np.float32); plein[:, :m + 2] = 1; ao = 0                                                                                                         # le sol compte : le pied du rocher est sombre
    for R, p in ((.5, .35), (1.3, .4), (3., .25)): ao = ao + p * np.clip(1.62 - 1.9 * lire(nd.gaussian_filter(plein, R / pas), V + no * R / pas * .75), 0, 1)
    W = (V - np.array(dim) / 2 + .5) * pas + [0, t[1] / 2 - bas, 0]; tache = lire(_bruit3(dim, 1.6 / pas, r), V); mousse = np.clip((no[:, 1] + .16 * tache - .62) / .22, 0, 1)[:, None] * np.clip(ao * 1.5, 0, 1)[:, None]
    nuance = 1 + .07 * np.clip(lire(_bruit3(dim, 2.6 / pas, r), V), -1.5, 1.5)[:, None] * [1, .85, .6]; c = (.34 + .66 * np.clip(ao, 0, 1))[:, None] * nuance; c = c * (1 - mousse) + c * np.array([.66, .82, .36]) * mousse
    return W, F, no, np.clip(c, 0, 1), fin

def pose(m, t, graine, tri, c=(0, 0, 0), **k):
    """Ajoute une roche sculptée au modèle `m`."""
    V, F, N, C, _ = sculpter(t, graine, tri, **k); V = V + np.array(c, float); m.add(V, F, uv_boite(V, F, CARREAU['Roche']), 'Roche', N=N[F], lum=C[F])

MODELES = dict(                     # largeur, hauteur, profondeur, graine, triangles
    Rocher_A=dict(t=(7.4, 5.2, 6.4), graine=101, tri=640, bas=1., strate=1.1, saillie=.7, bloc=3.2, fissure=.55),
    Rocher_B=dict(t=(8.6, 9.8, 7.2), graine=102, tri=760, bas=1.6, strate=1.5, saillie=.95, bloc=3.4, fissure=.7, pendage=(.22, .1)),
    Rocher_C=dict(t=(3.8, 2.6, 3.2), graine=103, tri=280, bas=.6, strate=.7, saillie=.32, bloc=2., fissure=.28, grain=.08),
    Rocher_Plat=dict(t=(6.4, 2.2, 5.2), graine=104, tri=320, bas=.8, strate=.6, saillie=.42, bloc=2.8, fissure=.35, grain=.08, plat=.8),
    Falaise=dict(t=(27, 27, 16), graine=105, tri=1150, bas=6, strate=2.4, saillie=1.9, bloc=6, fissure=1.2, grain=.22, faces=9),
    Paroi_A=dict(t=(21, 17, 10), graine=106, tri=850, bas=3, strate=1.9, saillie=1.7, bloc=5, fissure=1.1, faces=8, pendage=(.1, 0)),
    Paroi_B=dict(t=(13, 23, 10), graine=107, tri=660, bas=3, strate=2.3, saillie=1.6, bloc=4.6, fissure=1.1, faces=8, pendage=(-.14, 0)),
    Paroi_C=dict(t=(17, 10, 11), graine=108, tri=800, bas=3, strate=1.4, saillie=1.5, bloc=4.4, fissure=.9, faces=7, pendage=(.06, .08), plat=.8),
    Affleurement=dict(t=(12, 5.4, 8), graine=109, tri=560, bas=2, strate=.9, saillie=1., bloc=3.6, fissure=.7, faces=7, pendage=(.2, -.1), plat=.75))

if __name__ == '__main__':
    import time
    for n, k in MODELES.items(): a = time.time(); V, F, N, C, fin = sculpter(**k); print(f'{n:13s} {fin:6d} -> {len(F):5d} triangles, taille {np.ptp(V, 0).round(1)}, y {V[:, 1].min():.1f}..{V[:, 1].max():.1f}, ao {C.mean():.2f}, {time.time() - a:.1f} s')
