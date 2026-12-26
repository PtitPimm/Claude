"""Textures peintes, répétables sans raccord : couleur, relief (normal) et rugosité.
Lancer :  python textures.py        -> écrit ../textures/*.png
Tout part d'une carte de hauteur : le relief, les creux sombres et les arêtes claires en découlent,
donc les trois cartes racontent la même chose."""
import os, sys
import numpy as np
from scipy import ndimage as nd
from PIL import Image

SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures')
G = lambda a, s: nd.gaussian_filter(a, s, mode='wrap')

def bruit(n, pente, graine, aniso=(1, 1)):
    """Bruit fractal périodique (donc répétable), valeurs 0..1."""
    r = np.random.default_rng(graine)
    fy = np.fft.fftfreq(n)[:, None] * n * aniso[0]; fx = np.fft.fftfreq(n)[None, :] * n * aniso[1]
    f = np.sqrt(fx**2 + fy**2); f[0, 0] = 1
    s = np.fft.fft2(r.standard_normal((n, n))) * f**(-pente); s[0, 0] = 0
    a = np.real(np.fft.ifft2(s)); a = (a - a.mean()) / a.std()
    return np.clip(a / 5 + .5, 0, 1)

def lire(a, y, x):
    return nd.map_coordinates(a, [y, x], order=1, mode='grid-wrap')

def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def pinceau(img, r=4):
    """Filtre de Kuwahara à 8 secteurs ronds : transforme un bruit en touches de peinture aux bords nets."""
    f = lambda a, d: np.roll(G(a, r * .42), d, (0, 1)); best = bv = None
    for k in range(8):
        d = (round(np.sin(k * np.pi / 4) * r), round(np.cos(k * np.pi / 4) * r)); m = f(img, d); v = f(img**2, d) - m**2
        if best is None: best, bv = m, v
        else: q = v < bv; best = np.where(q, m, best); bv = np.where(q, v, bv)
    return G(best, .7)

def rampe(t, *cles):
    """Dégradé de couleurs : cles = (position, (r, v, b))."""
    p = [c[0] for c in cles]; c = np.array([c[1] for c in cles], float) / 255
    return np.stack([np.interp(t, p, c[:, i]) for i in range(3)], -1)

def voronoi(n, nb, graine, relax=6, pts=None):
    """Cellules périodiques : renvoie (id, d1, d2) en pixels. `relax` arrondit et égalise les cellules."""
    r = np.random.default_rng(graine); p = r.random((nb, 2)) * n if pts is None else pts
    from scipy.spatial import cKDTree
    yy, xx = np.mgrid[0:n, 0:n]; q = np.c_[yy.ravel(), xx.ravel()] + .5
    for i in range(relax + 1):
        d, k = cKDTree(p % n, boxsize=n).query(q, k=2, workers=-1)
        if i < relax:
            o = q - (p % n)[k[:, 0]]; o = (o + n / 2) % n - n / 2
            c = np.bincount(k[:, 0], minlength=nb)
            p = (p % n) + np.c_[np.bincount(k[:, 0], o[:, 0], nb), np.bincount(k[:, 0], o[:, 1], nb)] / np.maximum(c, 1)[:, None]
    return k[:, 0].reshape(n, n), d[:, 0].reshape(n, n), d[:, 1].reshape(n, n), p % n

def ecrire(nom, coul, h, force=6., rug=.85, alpha=None, metal=None, arete=.5, creux=.55):
    """h : hauteur 0..1. `creux` assombrit les fonds, `arete` éclaire les bords : la « lumière peinte »."""
    n = h.shape[0]; e = n / 512
    fond = np.clip((G(h, 9 * e) - h) * 5, 0, 1); bord = np.clip((h - G(h, 3 * e)) * 9, 0, 1)
    c = coul * (1 - creux * fond)[..., None]; c = c + (1 - c) * (arete * .5 * bord)[..., None]
    if metal is None: c = np.clip(c, .02, .97)
    hs = G(h, .8 * e); dy = (np.roll(hs, -1, 0) - np.roll(hs, 1, 0)); dx = (np.roll(hs, -1, 1) - np.roll(hs, 1, 1))
    k = force * 2 / e**0; nx, ny, nz = -dx * k * (n / 512), dy * k * (n / 512), np.ones_like(h)   # convention OpenGL (Y vers le haut)
    L = np.sqrt(nx**2 + ny**2 + nz**2); nor = np.stack([nx / L, ny / L, nz / L], -1) * .5 + .5
    r = np.clip((rug if np.ndim(rug) else np.full_like(h, rug)) + fond * .1 - bord * .12, .05, 1)
    os.makedirs(SORTIE, exist_ok=True)
    im = Image.fromarray((np.dstack([c] if alpha is None else [c, alpha]) * 255 + .5).astype(np.uint8))
    im.save(f'{SORTIE}/{nom}_couleur.png', optimize=True)
    Image.fromarray((nor * 255 + .5).astype(np.uint8)).save(f'{SORTIE}/{nom}_normal.png', optimize=True)
    Image.fromarray((r * 255 + .5).astype(np.uint8)).save(f'{SORTIE}/{nom}_rugosite.png', optimize=True)
    if metal is not None: Image.fromarray((metal * 255 + .5).astype(np.uint8)).save(f'{SORTIE}/{nom}_metal.png', optimize=True)
    print(nom, 'couleur moyenne', (c.reshape(-1, 3).mean(0) * 255).astype(int).tolist())

def varier(coul, ids, graine, val=.10, teinte=.04):
    """Décale légèrement la couleur de chaque pierre, planche ou tuile."""
    r = np.random.default_rng(graine); m = ids.max() + 1
    return np.clip(coul * (1 + r.uniform(-val, val, m)[ids][..., None]) + r.uniform(-teinte, teinte, (m, 3))[ids], 0, 1)

# ---------------------------------------------------------------- matières de construction
def rangs(n, nr, larg, graine, jeu=.28):
    """Appareil de blocs en rangs décalés : id, distance au bord (px)."""
    r = np.random.default_rng(graine); yy, xx = np.mgrid[0:n, 0:n] + .5
    onde = (bruit(n, 1.8, graine + 9) - .5) * n * .035
    y = (yy + onde) % n; x = (xx + (bruit(n, 1.8, graine + 5) - .5) * n * .03) % n
    hr = n / nr; k = (y // hr).astype(int) % nr; dy = np.minimum(y % hr, hr - y % hr)
    ids = np.zeros((n, n), int); dx = np.zeros((n, n)); base = 0
    for i in range(nr):
        c = np.sort((np.arange(larg) + (i % 2) * .5 + r.uniform(-jeu, jeu, larg) * .7) / larg * n % n); m = k == i; xi = x[m]
        j = np.searchsorted(c, xi) ; g = c[(j - 1) % larg]; d = c[j % larg]
        dx[m] = np.minimum((xi - g) % n, (d - xi) % n); ids[m] = base + (j % larg); base += larg
    return ids, dx, dy

def coin(dx, dy, rayon):
    """Distance au bord d'un rectangle aux coins arrondis."""
    a = np.maximum(rayon - dx, 0); b = np.maximum(rayon - dy, 0); return rayon - np.hypot(a, b)

def pierre(n=1024):
    ids, dx, dy = rangs(n, 5, 4, 3); r = np.random.default_rng(1); m = ids.max() + 1
    d = coin(dx, dy, 46 * n / 1024) - 7 * n / 1024 + (bruit(n, 1.5, 4) - .5) * 14 * n / 1024
    h = lisse(0, 30 * n / 1024, d); grain = pinceau(bruit(n, 1.35, 8), 7)
    h = h * (.72 + .12 * r.random(m)[ids]) + h * (grain - .5) * .22 + .04 * grain
    c = rampe(np.clip(grain * 1.1 - .05, 0, 1), (.2, (150, 140, 138)), (.5, (186, 175, 166)), (.8, (214, 203, 188)))
    c = varier(c, ids, 2, .09, .025)
    j = (1 - lisse(0, 14 * n / 1024, d))[..., None]; mousse = lisse(.5, .62, bruit(n, 1.7, 21))[..., None]
    c = c * (1 - j) + j * (np.array([128, 112, 104]) / 255 * (1 - mousse) + np.array([122, 138, 84]) / 255 * mousse)
    ecrire('Pierre', c, h, 9, .88)

def bois(n=1024):
    nb = 5; r = np.random.default_rng(5); yy, xx = np.mgrid[0:n, 0:n] + .5
    x = (xx + (bruit(n, 2, 31) - .5) * 14 * n / 1024) % n; lp = n / nb; k = (x // lp).astype(int) % nb
    dx = np.minimum(x % lp, lp - x % lp); coupe = r.random(nb)[k] * n; dy = np.abs((yy - coupe + n / 2) % n - n / 2)
    ids = k * 2; h = lisse(2, 16, np.minimum(dx, dy) * 1024 / n)
    dec = r.random((nb, 2)) * n; g = bruit(n, 1.25, 12, (9, 1)); t = bruit(n, 1.9, 14, (3, 1))
    yv = yy + dec[k, 0]; xv = xx * 1.4 + dec[k, 1] + (lire(t, yv % n, xx % n) - .5) * 90 * n / 1024
    veine = lire(g, yv % n, xv % n)
    noeuds = np.zeros((n, n))
    for i in range(nb):                                         # un ou deux nœuds par planche
        for _ in range(r.integers(1, 3)):
            cx, cy = (i + r.uniform(.35, .65)) * lp, r.random() * n
            a = np.abs((xx - cx + n / 2) % n - n / 2) / 26; b = np.abs((yy - cy + n / 2) % n - n / 2) / 46
            noeuds = np.maximum(noeuds, np.exp(-(a**2 + b**2) * (1024 / n)**2 * .8))
    veine = pinceau(np.clip(veine - noeuds * .35, 0, 1), 4)
    c = rampe(veine, (.18, (98, 58, 38)), (.42, (150, 94, 60)), (.6, (182, 122, 78)), (.85, (212, 156, 104)))
    c = varier(c, ids, 6, .13, .02); h2 = h * .8 + (veine - .5) * .28 * h
    ecrire('Bois', c, h2, 7, .78)

def tuiles(n=1024):
    """Tuiles en écailles, claires : elles se teintent ensuite dans Roblox (SurfaceAppearance.Color)."""
    nr, nc = 8, 8; yy, xx = np.mgrid[0:n, 0:n] + .5; r = np.random.default_rng(3); lt = n / nc; ht = n / nr
    haut = np.full((n, n), -1.); ids = np.zeros((n, n), int); bord = np.zeros((n, n))
    for i in range(-1, nr + 2):                                  # chaque rang recouvre celui du dessous
        x = xx - (i % 2) * lt / 2; j = np.floor(x / lt).astype(int); u = (x / lt - j - .5) * 2
        v = (yy - i * ht) / ht                                   # 0 en haut de la tuile, ~1.5 à la pointe
        fin = .95 + .55 * np.sqrt(np.clip(1 - (np.abs(u) / .97)**2.4, 0, 1)); d = np.minimum((fin - v) * ht, (1 - np.abs(u)) * lt / 2)
        ok = (v >= 0) & (d > 0); bomb = (1 - u**2) * .3; z = .25 + v * .32 + bomb
        z = z * lisse(0, 13 * n / 1024, d); q = ok & (v < fin) & ((v > .0))
        prio = q & (v >= 0) & (np.where(v < 1.5, 1, 0) == 1)
        neuf = prio & (haut < 0) if i == -1 else prio & (v > 0) & ((v <= 1) | (haut < 0))
        # le rang i (plus haut) passe au-dessus du rang i+1 : on garde la première tuile qui couvre le pixel
        neuf = prio & (haut < 0)
        haut = np.where(neuf, z, haut); ids = np.where(neuf, (i % nr) * nc + j % nc, ids); bord = np.where(neuf, v / fin, bord)
    h = np.clip(haut, 0, 1); g = pinceau(bruit(n, 1.4, 17), 6)
    c = rampe(np.clip(.25 + bord * .55 + (g - .5) * .9, 0, 1), (0, (150, 140, 142)), (.45, (206, 198, 194)), (1, (244, 238, 228)))
    ecrire('Tuiles', varier(c, ids, 9, .10, .015), h + (g - .5) * .06, 8, .7, creux=.75)

def crepi(n=512):
    g = pinceau(bruit(n, 1.5, 41), 8); g2 = pinceau(bruit(n, 1.1, 42), 4); t = np.clip(.5 + (g - .5) * 1.2 + (g2 - .5) * .5, 0, 1)
    ecrire('Crepi', rampe(t, (0, (228, 215, 194)), (.5, (243, 233, 214)), (1, (252, 246, 232))), .5 + (g - .5) * .35 + (g2 - .5) * .2, 3, .9)

def ecorce(n=512):
    """Longues plaques verticales crevassées, gris-brun, un peu de mousse dans les creux."""
    yy, xx = np.mgrid[0:n, 0:n] + .5; r = np.random.default_rng(53); nb = 60
    p = np.c_[r.random(nb) * n, r.random(nb) * n]; w = (bruit(n, 1.8, 51) - .5) * 80; best = np.full((n, n), 1e9); sec = best.copy(); ids = np.zeros((n, n), int)
    for i, (py, px) in enumerate(p):                              # voronoï étiré en hauteur
        dy = np.abs((yy - py + n / 2) % n - n / 2) * .24; dx = np.abs((xx + w - px + n / 2) % n - n / 2); d = np.hypot(dx, dy)
        q = d < best; sec = np.where(q, best, np.minimum(sec, d)); ids = np.where(q, i, ids); best = np.where(q, d, best)
    d = (sec - best) / 2; fil = lire(bruit(n, .95, 52, (6, 1)), yy, (xx + w * .6) % n); g = pinceau(fil, 2); h = lisse(-1, 9, d + (g - .5) * 8) * (.6 + .2 * r.random(nb)[ids]) + (fil - .5) * .5
    c = rampe(np.clip(h * .6 + (fil - .5) * .7 + .2, 0, 1), (.08, (66, 52, 42)), (.45, (106, 87, 70)), (.8, (136, 116, 95)), (1, (164, 144, 120)))
    mo = lisse(.56, .7, bruit(n, 1.7, 55)) * lisse(.75, .3, h); c = c * (1 - .5 * mo)[..., None] + np.array([92, 108, 52]) / 255 * (.5 * mo)[..., None]
    ecrire('Ecorce', varier(c, ids, 54, .07, .01), np.clip(h, 0, 1), 7, .94, creux=.4, arete=.3)

def roche(n=1024):
    """Pierre naturelle : strates discrètes, éclats, fines fissures, grain et lichens. Les grandes formes viennent des modèles sculptés, pas d'ici."""
    e = n / 1024; yy, xx = np.mgrid[0:n, 0:n] + .5; w = [(bruit(n, 2.3, 60 + i) - .5) * 60 * e for i in range(2)]
    gros = bruit(n, 1.7, 62); lits = lire(bruit(n, 1.15, 63, (1, 3)), (yy + w[0]) % n, (xx + w[1]) % n); grain = bruit(n, .75, 64); ec = np.zeros((n, n))
    for nb, p, gr in ((46, .6, 65), (170, .4, 66)):                                                       # éclats : petites facettes inclinées
        ids, d1, d2, pts = voronoi(n, nb, gr, 2); r = np.random.default_rng(gr); dirs = r.normal(size=(nb, 2)); t = n / np.sqrt(nb); oy = (yy - pts[ids, 0] + n / 2) % n - n / 2; ox = (xx - pts[ids, 1] + n / 2) % n - n / 2
        ec += p * lire(G(.5 + .28 * (oy * dirs[ids, 0] + ox * dirs[ids, 1]) / t + .3 * (r.random(nb)[ids] - .5), 1.5 * e), (yy + w[0] * .8) % n, (xx + w[1] * .8) % n)
    ids, d1, d2, _ = voronoi(n, 15, 67, 1); f = lire(d2 - d1, (yy + w[1] * 1.3 + (bruit(n, 1.5, 71) - .5) * 60 * e) % n, (xx + w[0] * 1.3) % n); fiss = np.exp(-(f / (5.5 * e))**2) * lisse(.42, .56, bruit(n, 1.6, 68))
    h = np.clip(.5 + (lits - .5) * .3 + (ec - .5) * 1.25 + (gros - .5) * .3 + (grain - .5) * .16 - .1 * fiss, 0, 1); t = np.clip(.54 + (h - .5) * .62 + (pinceau(grain, 4) - .5) * .5 + (gros - .5) * .45, 0, 1)
    c = rampe(t, (.08, (84, 78, 74)), (.35, (128, 120, 112)), (.6, (160, 152, 141)), (.95, (202, 194, 180))); oc = lisse(.52, .72, bruit(n, 1.8, 69))[..., None] * .4; c = c * (1 - oc) + c * np.array([1.12, .97, .76]) * oc
    li = lisse(.61, .66, bruit(n, 1.25, 70) * .75 + gros * .25)[..., None] * .6; c = c * (1 - li) + li * (np.array([172, 174, 142]) / 255 * (.7 + .5 * (grain[..., None] - .2))); c = c * (1 - .5 * fiss)[..., None]
    ecrire('Roche', c, h, 6, .92, arete=.3, creux=.25)

# ---------------------------------------------------------------- feuillages (avec transparence)
def feuille(img, z, cx, cy, ang, L, larg, coul, prof, n):
    """Dessine une feuille arrondie avec nervure ; z = profondeur pour l'empilement."""
    R = int(L * 1.1) + 2; ys = np.arange(int(cy) - R, int(cy) + R); xs = np.arange(int(cx) - R, int(cx) + R)
    ys = ys[(ys >= 0) & (ys < img.shape[0])]; xs = xs[(xs >= 0) & (xs < img.shape[1])]
    if not len(ys) or not len(xs): return
    Y, X = np.meshgrid(ys, xs, indexing='ij'); a, b = np.cos(ang), np.sin(ang)
    u = ((X - cx) * a + (Y - cy) * b) / L; v = (-(X - cx) * b + (Y - cy) * a) / larg
    w = np.sqrt(np.clip(u, 0, 1)) * np.clip(1 - u, 0, 1)**.55 * 1.55
    d = w - np.abs(v); ok = (u > 0) & (u < 1) & (d > 0)
    if not ok.any(): return
    t = np.clip(.55 + .35 * u - .28 * np.sign(v) * (np.abs(v) > .05) * .5 + .12 * (d > .12) - .25 * (np.abs(v) < .05), 0, 1.2)
    sl = np.ix_(ys, xs); s = img[sl]; s[ok] = np.c_[(coul * t[ok][:, None]), np.ones(ok.sum())]; img[sl] = s
    zz = z[sl]; zz[ok] = prof + d[ok] * .12; z[sl] = zz

def feuillage(n=512):
    """Moitié gauche : feuillage dense opaque (cœur des arbres). Moitié droite : 2 rameaux découpés, à petites feuilles.
    Gris clair volontaire : la teinte (vert, rose, orange) se choisit dans Roblox."""
    r = np.random.default_rng(70); n2 = n * 2; m = n2 // 2; img = np.zeros((n2, n2, 4)); z = np.zeros((n2, n2))
    def feuille_rect(im, zz, cx, cy, ang, L, larg, coul, prof):
        H, W = zz.shape; R = int(L * 1.1) + 2; ys = np.arange(max(0, int(cy) - R), min(H, int(cy) + R)); xs = np.arange(max(0, int(cx) - R), min(W, int(cx) + R))
        if not len(ys) or not len(xs): return
        Y, X = np.meshgrid(ys, xs, indexing='ij'); a, b = np.cos(ang), np.sin(ang); u = ((X - cx) * a + (Y - cy) * b) / L; v = (-(X - cx) * b + (Y - cy) * a) / larg
        w = np.clip(u, 0, 1)**.55 * np.clip(1 - u, 0, 1)**.8 * 1.95; d = w - np.abs(v); ok = (u > 0) & (u < 1) & (d > 0)
        if not ok.any(): return
        t = .7 + .3 * u + np.where(v > 0, .08, -.07) - .12 * np.exp(-(v / .1)**2); sl = np.ix_(ys, xs); s = im[sl]; s[ok] = np.c_[np.clip(coul * t[ok][:, None], 0, 1), np.ones(ok.sum())]; im[sl] = s; q = zz[sl]; q[ok] = prof + lisse(0, .5, d[ok]) * .14; zz[sl] = q
    ton = lambda f: (lambda v: np.array([v * r.uniform(.94, 1.06), v, v * r.uniform(.8, .95)]))(.4 + .58 * f + r.uniform(-.09, .09))
    im = np.zeros((n2, m, 4)) + [.27, .28, .25, 1]; zz = np.zeros((n2, m))                                  # dense
    for i in range(2600):
        f = i / 2600; x, y, a, c, L = r.random() * m, r.random() * n2, r.random() * 7, ton(f), r.uniform(.075, .105) * m
        for dx in (-m, 0, m):
            for dy in (-n2, 0, n2): feuille_rect(im, zz, x + dx, y + dy, a, L, L * .3, c, f * .8)
    img[:, :m] = im; z[:, :m] = zz
    for y0, g in ((0, 71), (m, 72)):                                                                       # rameaux : des tiges en étoile, garnies de feuilles
        r2 = np.random.default_rng(g); im = np.zeros((m, m, 4)); zz = np.zeros((m, m)); F = []
        for k in range(15):
            a = k * 2 * np.pi / 15 + r2.normal(0, .16); L = m * r2.uniform(.3, .43); cr = r2.normal(0, .5)
            for j in range(14): t = (j + 1) / 14; b = a + cr * t * .5; F.append((t, m / 2 + np.cos(b) * L * t, m / 2 + np.sin(b) * L * t, b + (1 if j % 2 else -1) * r2.uniform(.5, 1.1) * (1.1 - t * .6)))
        F += [(r2.uniform(-.3, .1), m / 2 + r2.normal(0, .1) * m, m / 2 + r2.normal(0, .1) * m, r2.random() * 7) for _ in range(46)]
        for t, x, y, a in sorted(F, key=lambda q: -q[0] + r2.normal(0, .12)): L = m * r2.uniform(.088, .125) * (1.08 - .3 * max(t, 0)); feuille_rect(im, zz, x, y, a, L, L * .3, ton(np.clip(1.02 - .6 * max(t, 0) + r2.normal(0, .12), 0, 1)), np.clip(.8 - .6 * t, 0, .85))
        img[y0:y0 + m, m:] = im; z[y0:y0 + m, m:] = zz
    red = lambda a: a.reshape(n, 2, n, 2, -1).mean((1, 3)); a = red(img[..., 3:])[..., 0]; idx = nd.distance_transform_edt(img[..., 3] < .5, return_distances=False, return_indices=True); c = red(img[..., :3][idx[0], idx[1]]); z = red(z[..., None])[..., 0]      # la couleur déborde : pas de liseré noir
    ecrire('Feuillage', c, z, 2.6, .85, alpha=lisse(.3, .7, a), creux=.3, arete=.1)

def palmes(n=512):
    """Deux palmes : une fournie en haut, une plus sèche et ajourée en bas."""
    img = np.zeros((n, n, 4)); z = np.zeros((n, n)); m = n // 2; r = np.random.default_rng(81)
    for q, (nb, fin, bas) in enumerate(((46, .085, .62), (36, .08, .55))):
        sub, sz = img[q * m:(q + 1) * m], z[q * m:(q + 1) * m]
        for s in range(2):
            for i in range(nb):
                f = i / (nb - 1); x = 10 + f * (n - 46); L = (m * .5) * np.sin(np.pi * (f * .8 + .16))**.7 * r.uniform(.86, 1.02); a = (1.12 - .8 * f + r.normal(0, .06 + .05 * q)) * (1 if s else -1); val = bas + .3 * r.random(); feuille(sub, sz, x, m / 2, a, L, L * fin + 2, np.array([val, val * (1 - .04 * q), val * (.8 - .12 * q)]), .3 + .3 * r.random(), n)
        sub[m // 2 - 3:m // 2 + 3, 8:n - 34] = [.86, .8, .56, 1]; sz[m // 2 - 3:m // 2 + 3, 8:n - 34] = .9
    a = img[..., 3]; idx = nd.distance_transform_edt(a < .5, return_distances=False, return_indices=True); ecrire('Palmes', img[..., :3][idx[0], idx[1]], z, 2.4, .8, alpha=a, creux=.2, arete=.1)

PLANTES = [  # l'image unique de toutes les herbes et petites plantes : 16 x 2 bandes, sombre au pied (en bas), claire à la pointe
    ('vert', (40, 56, 20), (104, 131, 45), (172, 183, 84)), ('vif', (44, 64, 22), (120, 154, 52), (189, 207, 97)), ('olive', (48, 56, 20), (124, 129, 47), (200, 189, 95)), ('sec', (70, 66, 28), (167, 149, 70), (233, 209, 128)),
    ('bleute', (34, 54, 28), (84, 120, 61), (141, 167, 95)), ('foret', (26, 42, 18), (66, 97, 41), (117, 143, 64)), ('foret2', (32, 42, 18), (86, 99, 41), (150, 150, 70)), ('paille', (98, 82, 42), (208, 179, 102), (255, 233, 165)),
    ('fougere', (32, 52, 20), (88, 129, 43), (156, 185, 77)), ('fougere2', (40, 50, 20), (113, 133, 47), (187, 189, 86)), ('large', (32, 60, 28), (81, 127, 54), (134, 169, 84)), ('large2', (40, 62, 26), (104, 140, 54), (165, 187, 90)),
    ('tige', (54, 70, 30), (95, 120, 50), (119, 141, 62)), ('lierre', (24, 46, 22), (56, 95, 41), (101, 134, 62)), ('trefle', (30, 58, 24), (75, 124, 50), (132, 172, 84)), ('brun', (58, 36, 22), (96, 62, 38), (136, 96, 60)),
    ('blanc', (226, 214, 176), (246, 242, 230), (252, 250, 244)), ('jaune', (206, 132, 30), (240, 190, 56), (252, 220, 104)), ('coquelicot', (70, 18, 22), (204, 52, 38), (232, 92, 62)), ('bleuet', (58, 62, 138), (86, 110, 204), (140, 166, 232)),
    ('lavande', (88, 70, 140), (136, 112, 194), (184, 164, 226)), ('rose', (190, 92, 124), (232, 146, 172), (248, 198, 212)), ('orange', (184, 78, 26), (236, 134, 48), (250, 184, 96)), ('coeur', (150, 92, 20), (222, 160, 40), (244, 200, 80)),
    ('mauve', (120, 60, 120), (176, 104, 172), (220, 164, 214)), ('creme', (190, 180, 120), (232, 224, 176), (246, 242, 214)), ('ocre', (120, 74, 30), (186, 124, 54), (226, 172, 96)), ('terre', (48, 38, 28), (86, 68, 48), (120, 98, 70)),
    ('gris', (92, 90, 84), (142, 138, 128), (184, 180, 168)), ('mousse', (40, 56, 20), (84, 104, 38), (132, 146, 62)), ('nuit', (30, 34, 40), (52, 60, 70), (82, 92, 100)), ('neige', (214, 224, 236), (236, 242, 248), (252, 253, 255))]
def plantes(n=256):
    c = np.zeros((n, n, 3)); l = n // 16; H = n // 2; u = (np.arange(l) + .5) / l; t = 1 - (np.arange(H) + .5) / H
    for i, (_, pied, milieu, pointe) in enumerate(PLANTES):
        b = rampe(t, (0, pied), (.48, milieu), (1, pointe)); nerv = 1 - .13 * np.exp(-((u - .5) / .09)**2) + .07 * (u > .5) - .03; c[(i // 16) * H:(i // 16 + 1) * H, (i % 16) * l:(i % 16 + 1) * l] = b[:, None] * nerv[None, :, None]
    ecrire('Plantes', np.clip(c, 0, 1), np.full((n, n), .5), 1, .88, creux=0, arete=0)

COULEURS = [  # palette « Peinture » : 8 x 4 pastilles en dégradé (sombre en bas, clair en haut) ; (couleur, métal, rugosité)
    ((250, 246, 236), 0, .7), ((226, 74, 66), 0, .6), ((247, 164, 74), 0, .6), ((252, 212, 92), 0, .6), ((108, 184, 92), 0, .7), ((66, 178, 176), 0, .6), ((72, 134, 214), 0, .6), ((146, 104, 204), 0, .6),
    ((244, 146, 176), 0, .7), ((120, 72, 52), 0, .8), ((70, 62, 78), 0, .6), ((222, 206, 178), 0, .9), ((168, 156, 156), 0, .9), ((62, 122, 74), 0, .8), ((36, 78, 128), 0, .6), ((178, 58, 64), 0, .7),
    ((255, 214, 122), 1, .3), ((150, 146, 158), 1, .45), ((206, 126, 84), 1, .4), ((255, 236, 170), 0, .4), ((160, 232, 246), 0, .15), ((206, 162, 255), 0, .2), ((255, 190, 120), 0, .4), ((190, 226, 120), 0, .7),
    ((255, 255, 255), 0, .5), ((206, 180, 140), 0, .9), ((236, 120, 104), 0, .7), ((92, 78, 66), 0, .9), ((246, 226, 196), 0, .8), ((130, 200, 226), 0, .6), ((96, 150, 60), 0, .8), ((48, 44, 58), 0, .7)]
def peinture(n=512):
    c = np.zeros((n, n, 3)); mt = np.zeros((n, n)); rg = np.zeros((n, n)); g = pinceau(bruit(n, 1.4, 90), 6); w, H = n // 8, n // 4
    for i, (rgb, me, ru) in enumerate(COULEURS):
        y0, x0 = (i // 8) * H, (i % 8) * w; t = np.linspace(1.08, .72, H)[:, None]; b = np.array(rgb) / 255
        ombre = b * np.array([.86, .84, 1.0]); mix = np.clip((1.08 - t) / .36, 0, 1)[..., None]
        s = (b * (1 - mix) + ombre * mix) * t[..., None] * (1 + (g[y0:y0 + H, x0:x0 + w] - .5) * .28)[..., None]
        c[y0:y0 + H, x0:x0 + w] = np.clip(s, 0, 1); mt[y0:y0 + H, x0:x0 + w] = me; rg[y0:y0 + H, x0:x0 + w] = ru
    ecrire('Peinture', c, .5 + (g - .5) * .15, 1.5, rg, metal=mt, creux=0, arete=0)

# ---------------------------------------------------------------- sols
def touches(n, nb, graine, L, larg, ang, f_ang):
    """Coups de pinceau orientés, empilés : renvoie (valeur 0..1, hauteur)."""
    r = np.random.default_rng(graine); val = np.full((n, n), .3); h = np.zeros((n, n))
    for i in range(nb):
        cy, cx = r.random(2) * n; a = ang + r.normal(0, f_ang); l = L * r.uniform(.7, 1.3); w = larg * r.uniform(.7, 1.3); R = int(l) + 2
        ys = np.arange(int(cy) - R, int(cy) + R); xs = np.arange(int(cx) - R, int(cx) + R); Y, X = np.meshgrid(ys, xs, indexing='ij')
        u = ((X - cx) * np.cos(a) + (Y - cy) * np.sin(a)) / l; v = (-(X - cx) * np.sin(a) + (Y - cy) * np.cos(a)) / w
        ok = (u > 0) & (u < 1) & (np.abs(v) < np.clip(1 - u, 0, 1)**.7 * np.minimum(1, u * 6)); q = np.ix_(ys % n, xs % n); f = i / nb
        s = val[q]; s[ok] = (.35 + .45 * f + .2 * u[ok]) * r.uniform(.88, 1.08); val[q] = s
        s = h[q]; s[ok] = .25 + .6 * f + (1 - np.abs(v[ok])) * .15; h[q] = s
    return np.clip(val, 0, 1), h

def brindilles(n, nb, graine, L, larg):
    """Brins fins couchés dans tous les sens : renvoie (valeur, hauteur)."""
    return touches(n, nb, graine, L, larg, 0, 9)

def herbe(n=512):
    """Le dessous de la prairie : terre sombre, brins couchés, touffes. Volontairement calme : les vrais brins sont en 3D par-dessus."""
    v, h = brindilles(n, 5200, 100, 34, 2.6); m = bruit(n, 1.9, 101); s = bruit(n, 1.6, 102); t = np.clip(v * .72 + (m - .5) * .5 + .1, 0, 1)
    c = rampe(t, (.1, (52, 62, 26)), (.45, (94, 112, 44)), (.75, (134, 148, 62)), (1, (172, 174, 88))); k = lisse(.52, .72, s)[..., None] * .55; c = c * (1 - k) + c * np.array([1.2, 1.02, .82]) * k
    ecrire('Herbe', c, h, 3, .95, creux=.3, arete=.12)

def sol_foret(n=512):
    """Humus brun, aiguilles, feuilles mortes et plaques de mousse."""
    v, h = brindilles(n, 3000, 110, 26, 1.7); m = bruit(n, 1.7, 111); g = bruit(n, 1., 112); t = np.clip(v * .6 + (g - .5) * .7 + .14, 0, 1); c = rampe(t, (.1, (46, 36, 26)), (.45, (92, 70, 46)), (.75, (134, 104, 66)), (1, (176, 142, 92)))
    vf, hf = touches(n, 90, 113, 17, 6, 0, 9); f = hf > .2; h = np.where(f, .55 + hf * .35, h * .6); cf = rampe(np.clip(hf, 0, 1), (.2, (128, 74, 34)), (.6, (170, 112, 48)), (1, (146, 134, 60))); c = np.where(f[..., None], cf * (.62 + .5 * vf)[..., None], c)
    mo = lisse(.5, .62, m + (g - .5) * .3); vm, hm = brindilles(n, 3600, 114, 11, 2.4); cm = rampe(np.clip(vm * .9 + (g - .5) * .5, 0, 1), (.15, (52, 64, 26)), (.55, (96, 110, 46)), (1, (146, 152, 72))); c = c * (1 - mo)[..., None] + cm * mo[..., None]; h = h * (1 - mo) + (.45 + hm * .45) * mo
    ecrire('SolForet', c, h, 4, .95, creux=.35, arete=.15)

def sable(n=512):
    """Sable fin : rides de vent serrées et irrégulières, grains sombres, éclats de coquillage."""
    yy, xx = np.mgrid[0:n, 0:n] / n; w = bruit(n, 2.1, 120); amp = lisse(.36, .62, bruit(n, 1.9, 123)); o = np.sin((yy * 15 + (w - .5) * 5.2) * 2 * np.pi) * .5 + .5; o = o**1.6 * amp; g = bruit(n, .7, 121); gm = bruit(n, 1.7, 122); r = np.random.default_rng(1)
    grain = np.clip(G((r.random((n, n)) > .994).astype(float), .7) * 5, 0, 1); coq = np.clip(G((r.random((n, n)) > .9996).astype(float), 1.4) * 12, 0, 1)
    t = np.clip(.42 + o * .22 + (g - .5) * .6 + (gm - .5) * .6, 0, 1); c = rampe(t, (0, (176, 148, 108)), (.45, (212, 186, 144)), (1, (240, 222, 188))); c = c * (1 - .3 * grain)[..., None]; c = c * (1 - .7 * coq)[..., None] + np.array([.97, .93, .88]) * (.7 * coq)[..., None]
    ecrire('Sable', c, o * .4 + g * .3 + coq * .3, 3, .96, creux=.2, arete=.15)

def paves(n=1024, nom='Paves', nb=62, g=130, joint=(176, 150, 108), cles=((.15, (188, 164, 142)), (.5, (222, 202, 172)), (.9, (246, 230, 200))), larg=7, seuil=1.):
    ids, d1, d2, _ = voronoi(n, nb, g, 5); e = n / 1024; r = np.random.default_rng(g); m = ids.max() + 1
    d = (d2 - d1) / 2 - larg * e + (bruit(n, 1.6, g + 1) - .5) * 12 * e; garde = r.random(m)[ids] < seuil; d = np.where(garde, d, -20)
    h = lisse(0, 34 * e, d) * (.62 + .22 * r.random(m)[ids]); gr = pinceau(bruit(n, 1.35, g + 2), 6)
    c = varier(rampe(np.clip(gr, 0, 1), *cles), ids, g, .1, .02); terre = pinceau(bruit(n, 1.5, g + 3), 6)
    cj = rampe(terre, (.2, tuple(int(v * .84) for v in joint)), (.8, tuple(min(255, int(v * 1.14)) for v in joint)))
    k = lisse(-2 * e, 9 * e, d)[..., None]; ecrire(nom, cj * (1 - k) + c * k, h + (gr - .5) * .08 + terre * .12 * (1 - k[..., 0]), 8, .9)

def sentier(n=512):
    """Terre battue : gravier de toutes tailles à demi enfoncé, traces sèches, brins d'herbe couchés."""
    g = bruit(n, 1., 140); m = bruit(n, 1.8, 141); t = np.clip(.45 + (g - .5) * 1. + (m - .5) * .8, 0, 1); c = rampe(t, (.05, (92, 72, 50)), (.5, (142, 114, 80)), (1, (188, 160, 118))); h = .3 + (g - .5) * .35 + (m - .5) * .2
    for nb, garde, e, gr in ((900, .3, .8, 142), (240, .26, .72, 143), (90, .14, .66, 144)):              # trois tailles de cailloux
        ids, d1, d2, _ = voronoi(n, nb, gr, 1); r = np.random.default_rng(gr); ta = n / np.sqrt(nb); d = (d2 - d1) / 2 - ta * .16 + (bruit(n, 1.3, gr + 9) - .5) * ta * .3; k = lisse(0, ta * .13, d) * (r.random(nb)[ids] < garde); to = rampe(np.clip(r.random(nb) * .8 + .1, 0, 1), (0, (112, 100, 90)), (.5, (152, 138, 122)), (1, (190, 178, 160)))[ids] * (.86 + .3 * (g - .3))[..., None]
        c = c * (1 - k)[..., None] + to * k[..., None]; h = h * (1 - k) + (.45 + .35 * lisse(0, ta * .3, d) * e) * k; b = np.clip(lisse(-ta * .14, 0, d) * (r.random(nb)[ids] < garde) - k, 0, 1); c = c * (1 - .0 * b)[..., None]
    v, hb = touches(n, 60, 145, 20, 1.6, 0, 9); f = (hb > .2)[..., None]; c = np.where(f, np.array([164, 146, 84]) / 255 * (.7 + .5 * v)[..., None], c); ecrire('Sentier', c, h + f[..., 0] * .1, 6, .95, creux=.45, arete=.2)

def gouttes(n, nb, graine, larg, long, ond=10, tete=1.7):
    """Longues mèches d'eau en forme de goutte, peintes une à une, répétables dans les deux sens. Renvoie 0..1 (1 : cœur de la mèche)."""
    r = np.random.default_rng(graine); yy, xx = np.mgrid[0:n, 0:n] + .5; e = n / 512; t = ond * e * (np.sin(2 * np.pi * yy / n + r.random() * 6) + .5 * np.sin(4 * np.pi * yy / n + r.random() * 6)); out = np.zeros((n, n)); rang = (np.arange(nb) + r.uniform(-.35, .35, nb)) / nb
    for x0, y0 in zip(rang * n, r.permutation(nb) / nb * n + r.uniform(0, n / nb, nb)):
        w, l = r.uniform(*larg) * e, r.uniform(*long) * e; dy = (yy - y0 + n / 2) % n - n / 2; dx = (xx + t - x0 + n / 2) % n - n / 2; u = np.clip(dy / l * .5 + .5, 0, 1)      # 0 : pointe du haut, 1 : tête ronde
        prof = w * np.sin(np.pi * np.clip(u, 0, 1)**tete)**.75; out = np.maximum(out, lisse(-1.6 * e, 2.4 * e, prof - np.abs(dx)) * lisse(.4 * e, 2 * e, prof))
    return out

def chute(n=512):
    """La cascade : opaque, des mèches peintes du bleu profond au blanc. Aucune transparence, donc aucun surcoût."""
    v = pinceau(np.repeat(G(bruit(n, 1.4, 150)[:1], 5), n, 0) * .7 + bruit(n, 2, 151, (2.5, .6)) * .3, 5); c = rampe(lisse(.38, .62, v), (0, (92, 178, 222)), (1, (138, 208, 236))); h = v * .3 + .2
    for nb, g, w, l, ton, k, dh in ((9, 152, (7, 15), (120, 210), (62, 152, 208), .75, -.12), (12, 153, (8, 17), (110, 220), (178, 228, 244), .85, .2), (11, 154, (4, 10), (80, 190), (250, 254, 255), .95, .4)):
        q = gouttes(n, nb, g, w, l); c = c * (1 - k * q[..., None]) + np.array(ton) / 255 * k * q[..., None]; h = h + dh * q
    ecrire('Chute', c, np.clip(h, 0, 1), 3, .3, creux=.1, arete=.15)

def eau(n=512):
    """Le voile qui coule devant la chute : des mèches blanches, vides entre elles, fondues sur les bords (image étirée en hauteur dans le jeu).
    Les mèches sont symétriques (`tete=1`) : elles restent justes même si Roblox pose l'image tête en bas."""
    a = np.maximum(gouttes(n, 6, 160, (11, 26), (60, 125), 22, 1), .6 * gouttes(n, 4, 161, (28, 42), (60, 100), 22, 1)); x = (np.arange(n) + .5) / n
    ecrire('Eau', np.ones((n, n, 3)) * np.array([244, 252, 255]) / 255, a * 0 + .5, 1, .4, alpha=a * lisse(0, .09, np.minimum(x, 1 - x))[None], creux=0, arete=0)

def disque(n):
    yy, xx = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1; return np.hypot(xx, yy), np.arctan2(yy, xx)
def ecume(n=256):
    """Rond dans l'eau : deux anneaux d'écume irréguliers, percés, qui s'élargissent autour du pied de la cascade."""
    r, a = disque(n); w = .05 * np.sin(5 * a + 1) + .035 * np.sin(9 * a + 2.2) + .02 * np.sin(17 * a); b = bruit(n, 2.3, 171); f = r * 0
    for R, l, k in ((.76, .085, 1), (.5, .05, .7)): f = np.maximum(f, k * (1 - lisse(l * .35, l, np.abs(r - R - w * R))) * lisse(.4, .5, b))
    ecrire('Ecume', np.ones((n, n, 3)) * .97, r * 0 + .5, 1, .8, alpha=f * (1 - lisse(.94, 1, r)), creux=0, arete=0)
def brume(n=256):
    """Bouffée ronde et douce, à trois lobes : embruns, éclats et fumée."""
    yy, xx = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1; b = bruit(n, 2.4, 181) - .5; f = 0
    for x, y, s in ((-.22, .16, .5), (.26, .1, .46), (.02, -.24, .5)): f = f + np.exp(-((xx - x)**2 + (yy - y)**2) / (s * .62)**2)
    al = lisse(.3, 1.5, f + b * .6 * lisse(.1, .8, f)) * (1 - lisse(.72, 1, np.hypot(xx, yy))); ecrire('Brume', np.ones((n, n, 3)) * .97, xx * 0 + .5, 1, .9, alpha=al, creux=0, arete=0)

TOUT = dict(chute=chute, eau=eau, ecume=ecume, brume=brume, pierre=pierre, bois=bois, tuiles=tuiles, crepi=crepi, ecorce=ecorce, roche=roche, feuillage=feuillage, palmes=palmes, plantes=plantes, peinture=peinture,
            herbe=herbe, solforet=sol_foret, sable=sable, paves=paves, sentier=sentier)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    noms = sys.argv[1:] or list(TOUT)
    with ProcessPoolExecutor(4) as ex:
        for f in [ex.submit(TOUT[k]) for k in noms]: f.result()
