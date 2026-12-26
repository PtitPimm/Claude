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
    """Longues plaques verticales séparées par des sillons doux."""
    yy, xx = np.mgrid[0:n, 0:n] + .5; r = np.random.default_rng(53); nb = 34
    p = np.c_[r.random(nb) * n, r.random(nb) * n]; w = (bruit(n, 2, 51) - .5) * 70; best = np.full((n, n), 1e9); sec = best.copy(); ids = np.zeros((n, n), int)
    for i, (py, px) in enumerate(p):                              # voronoï étiré en hauteur
        dy = np.abs((yy - py + n / 2) % n - n / 2) * .2; dx = np.abs((xx + w - px + n / 2) % n - n / 2); d = np.hypot(dx, dy)
        q = d < best; sec = np.where(q, best, np.minimum(sec, d)); ids = np.where(q, i, ids); best = np.where(q, d, best)
    d = (sec - best) / 2; g = pinceau(lire(bruit(n, 1.3, 52, (5, 1)), yy, (xx + w * .5) % n), 5); h = lisse(0, 11, d + (g - .5) * 7) * (.7 + .2 * r.random(nb)[ids]) + (g - .5) * .3
    c = rampe(np.clip(h * .62 + g * .42, 0, 1), (.12, (92, 62, 50)), (.5, (142, 102, 76)), (.95, (184, 142, 106)))
    ecrire('Ecorce', varier(c, ids, 54, .08, .015), np.clip(h, 0, 1), 6, .92, creux=.35)

def roche(n=1024, nom='Roche', clair=(214, 204, 192), moyen=(172, 160, 154), sombre=(118, 108, 114)):
    """Grandes facettes adoucies, comme taillées puis usées."""
    e = n / 1024; w = [(bruit(n, 2, 60 + i) - .5) * 150 * e for i in range(2)]; yy, xx = np.mgrid[0:n, 0:n] + .5
    h = np.zeros((n, n)); tot = 0
    for nb, p, gr in ((9, 1., 61), (34, .45, 62), (120, .16, 63)):
        ids, d1, d2, pts = voronoi(n, nb, gr, 3); r = np.random.default_rng(gr); dirs = r.normal(size=(nb, 2)); ini = r.random(nb)
        oy = (yy - pts[ids, 0] + n / 2) % n - n / 2; ox = (xx - pts[ids, 1] + n / 2) % n - n / 2; t = n / np.sqrt(nb)
        f = .5 * ini[ids] + .3 * (oy * dirs[ids, 0] + ox * dirs[ids, 1]) / t + .25 * lisse(0, .22 * t, d2 - d1)
        h += p * lire(G(f, 3.5 * e), (yy + w[0]) % n, (xx + w[1]) % n); tot += p
    h = (h - h.min()) / (h.max() - h.min()); g = pinceau(bruit(n, 1.35, 66), 7)
    lx = np.roll(G(h, 3 * e), -3, 0) - np.roll(G(h, 3 * e), 3, 0)      # faces tournées vers le haut : plus claires
    t = np.clip(.5 + (h - .5) * .7 + (g - .5) * .7 + np.clip(lx * 9 / e**0, -.3, .3), 0, 1)
    ecrire(nom, rampe(t, (.05, sombre), (.5, moyen), (.95, clair)), h, 9, .9, arete=.7)

# ---------------------------------------------------------------- feuillages (avec transparence)
def feuille(img, z, cx, cy, ang, L, larg, coul, prof, n):
    """Dessine une feuille arrondie avec nervure ; z = profondeur pour l'empilement."""
    R = int(L * 1.1) + 2; ys = np.arange(int(cy) - R, int(cy) + R); xs = np.arange(int(cx) - R, int(cx) + R)
    ys = ys[(ys >= 0) & (ys < n)]; xs = xs[(xs >= 0) & (xs < n)]
    if not len(ys) or not len(xs): return
    Y, X = np.meshgrid(ys, xs, indexing='ij'); a, b = np.cos(ang), np.sin(ang)
    u = ((X - cx) * a + (Y - cy) * b) / L; v = (-(X - cx) * b + (Y - cy) * a) / larg
    w = np.sqrt(np.clip(u, 0, 1)) * np.clip(1 - u, 0, 1)**.55 * 1.55
    d = w - np.abs(v); ok = (u > 0) & (u < 1) & (d > 0)
    if not ok.any(): return
    t = np.clip(.55 + .35 * u - .28 * np.sign(v) * (np.abs(v) > .05) * .5 + .12 * (d > .12) - .25 * (np.abs(v) < .05), 0, 1.2)
    sl = np.ix_(ys, xs); s = img[sl]; s[ok] = np.c_[(coul * t[ok][:, None]), np.ones(ok.sum())]; img[sl] = s
    zz = z[sl]; zz[ok] = prof + d[ok] * .12; z[sl] = zz

def feuillage(n=1024):
    """Moitié gauche : feuillage dense opaque (cœur des arbres). Moitié droite : 2 touffes découpées.
    Gris clair volontaire : la teinte (vert, rose, orange) se choisit dans Roblox."""
    r = np.random.default_rng(70); m = n // 2; img = np.zeros((n, n, 4)); z = np.zeros((n, n))
    def paquet(x0, y0, t, nb, dense):
        im = np.zeros((t * 2, m, 4)) + (np.array([.34, .35, .33, 1]) if dense else 0) if dense else np.zeros((t, t, 4)); zz = np.zeros(im.shape[:2]); H, W = zz.shape
        for i in range(nb):
            f = i / nb; val = .52 + .46 * f + r.uniform(-.06, .06); c = np.array([val * 1.0, val, val * .93])
            if dense:
                x, y, a = r.random() * W, r.random() * H, r.random() * 7
                for ddx in (-W, 0, W):
                    for ddy in (-H, 0, H): feuille_rect(im, zz, x + ddx, y + ddy, a, r.uniform(.12, .16) * W, .055 * W, c, f * .8)
            else:
                a = r.random() * 2 * np.pi; rad = (1 - f)**.55 * .3 * t * r.uniform(.35, 1.05)
                feuille_rect(im, zz, W / 2 + np.cos(a) * rad, H / 2 + np.sin(a) * rad, a * .45 + .55 * (np.pi / 2 if np.sin(a) > -.3 else a) + r.normal(0, .8), r.uniform(.15, .21) * t, .07 * t, c, f * .8)
        img[y0:y0 + H, x0:x0 + W] = im; z[y0:y0 + H, x0:x0 + W] = zz
    def feuille_rect(im, zz, cx, cy, ang, L, larg, coul, prof):
        H, W = zz.shape; R = int(L * 1.1) + 2; ys = np.arange(max(0, int(cy) - R), min(H, int(cy) + R)); xs = np.arange(max(0, int(cx) - R), min(W, int(cx) + R))
        if not len(ys) or not len(xs): return
        Y, X = np.meshgrid(ys, xs, indexing='ij'); a, b = np.cos(ang), np.sin(ang)
        u = ((X - cx) * a + (Y - cy) * b) / L; v = (-(X - cx) * b + (Y - cy) * a) / larg
        w = np.clip(u, 0, 1)**.5 * np.clip(1 - u, 0, 1)**.5 * 1.9; d = w - np.abs(v); ok = (u > 0) & (u < 1) & (d > 0)
        if not ok.any(): return
        t = .72 + .3 * u + np.where(v > 0, .07, -.05) - .16 * np.exp(-(v / .07)**2) + .1 * lisse(.0, .3, d)
        sl = np.ix_(ys, xs); s = im[sl]; s[ok] = np.c_[np.clip(coul * t[ok][:, None], 0, 1), np.ones(ok.sum())]; im[sl] = s
        q = zz[sl]; q[ok] = prof + lisse(0, .5, d[ok]) * .16; zz[sl] = q
    paquet(0, 0, m, 900, True); paquet(m, 0, m, 120, False); paquet(m, m, m, 104, False)
    a = img[..., 3]; c = img[..., :3]
    trou = a < .5; idx = nd.distance_transform_edt(trou, return_distances=False, return_indices=True); c = c[idx[0], idx[1]]   # déborde la couleur : pas de liseré noir
    ecrire('Feuillage', c, z, 3.2, .8, alpha=a, creux=.35, arete=.2)

def palmes(n=512):
    """Haut : une palme. Bas gauche : brins d'herbe. Bas droite : fougère/fleurs."""
    img = np.zeros((n, n, 4)); z = np.zeros((n, n)); m = n // 2
    for s in range(2):                                            # palme : folioles de part et d'autre d'une nervure
        for i in range(34):
            f = i / 33; x = 10 + f * (n - 60); L = (m * .47) * np.sin(np.pi * (f * .8 + .16))**.8; a = (1.15 - .75 * f) * (1 if s else -1)
            val = .72 + .2 * ((i * 7) % 5) / 4; feuille(img, z, x, m / 2, a, L, L * .14 + 3, np.array([val, val, val * .85]), .4, n)
    img[m // 2 - 4:m // 2 + 4, 8:n - 40] = [.95, .92, .72, 1]; z[m // 2 - 4:m // 2 + 4, 8:n - 40] = .8
    r = np.random.default_rng(80)
    for i in range(46):                                           # touffe d'herbe
        f = i / 46; x = m * (.5 + r.uniform(-.3, .3)); a = -np.pi / 2 + (x / m - .5) * 1.5 + r.normal(0, .12); val = .6 + .38 * f
        sub = img[m:, :m]; sz = z[m:, :m]; feuille(sub, sz, x, m - 3, a, m * r.uniform(.6, .95), 9, np.array([val, val, val * .8]), f * .7, m)
    for i in range(5):                                            # fougère en éventail
        a0 = -np.pi / 2 + (i - 2) * .52; sub = img[m:, m:]; sz = z[m:, m:]
        for j in range(16):
            f = j / 15; px = m / 2 + np.cos(a0) * f * m * .82; py = m - 6 + np.sin(a0) * f * m * .82; L = m * .17 * (1.05 - f)
            for s in (-1, 1): feuille(sub, sz, px, py, a0 + s * 1.05, L + 5, 7, np.array([1, 1, .82]) * (.66 + .3 * f), .4 + .05 * i, m)
    a = img[..., 3]; idx = nd.distance_transform_edt(a < .5, return_distances=False, return_indices=True)
    ecrire('Palmes', img[..., :3][idx[0], idx[1]], z, 2.4, .8, alpha=a, creux=.2, arete=.1)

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

def herbe(n=1024, nom='Herbe', g=100, cles=((.2, (74, 132, 58)), (.55, (116, 178, 72)), (.95, (172, 214, 98)))):
    v, h = touches(n, 5200, g, 64 * n / 1024, 9 * n / 1024, -np.pi / 2, .5); m = bruit(n, 2, g + 1)
    ecrire(nom, rampe(np.clip(v * .8 + (m - .5) * .55 + .12, 0, 1), *cles), h, 4, .92, creux=.35, arete=.25)

def sol_foret(n=1024):
    v, h = touches(n, 2600, 110, 52, 20, 0, 3); m = bruit(n, 1.8, 111); t = np.clip(v * .8 + (m - .5) * .8 + .1, 0, 1)
    c = rampe(t, (.15, (62, 92, 52)), (.5, (94, 134, 66)), (.8, (142, 160, 82)), (1, (186, 168, 96)))
    ecrire('SolForet', c, h, 4.5, .95, creux=.4, arete=.2)

def sable(n=1024):
    yy, xx = np.mgrid[0:n, 0:n] / n; w = bruit(n, 2.1, 120); o = np.sin((yy * 9 + (w - .5) * 2.6) * 2 * np.pi) * .5 + .5; g = pinceau(bruit(n, 1.3, 121), 5)
    grain = (np.random.default_rng(1).random((n, n)) > .9975).astype(float); grain = np.clip(G(grain, 1.6) * 14, 0, 1)
    h = o**1.5 * .22 + g * .35; t = np.clip(.42 + o * .12 + (g - .5) * .7 + (bruit(n, 2, 122) - .5) * .4, 0, 1)
    c = rampe(t, (0, (224, 188, 132)), (.5, (244, 216, 164)), (1, (255, 238, 200))); c = c * (1 - .22 * grain)[..., None]
    ecrire('Sable', c, h + grain * .12, 3.2, .95, creux=.25, arete=.25)

def paves(n=1024, nom='Paves', nb=62, g=130, joint=(176, 150, 108), cles=((.15, (188, 164, 142)), (.5, (222, 202, 172)), (.9, (246, 230, 200))), larg=7, seuil=1.):
    ids, d1, d2, _ = voronoi(n, nb, g, 5); e = n / 1024; r = np.random.default_rng(g); m = ids.max() + 1
    d = (d2 - d1) / 2 - larg * e + (bruit(n, 1.6, g + 1) - .5) * 12 * e; garde = r.random(m)[ids] < seuil; d = np.where(garde, d, -20)
    h = lisse(0, 34 * e, d) * (.62 + .22 * r.random(m)[ids]); gr = pinceau(bruit(n, 1.35, g + 2), 6)
    c = varier(rampe(np.clip(gr, 0, 1), *cles), ids, g, .1, .02); terre = pinceau(bruit(n, 1.5, g + 3), 6)
    cj = rampe(terre, (.2, tuple(int(v * .84) for v in joint)), (.8, tuple(min(255, int(v * 1.14)) for v in joint)))
    k = lisse(-2 * e, 9 * e, d)[..., None]; ecrire(nom, cj * (1 - k) + c * k, h + (gr - .5) * .08 + terre * .12 * (1 - k[..., 0]), 8, .9)

def sentier(n=1024):
    paves(n, 'Sentier', 150, 140, (206, 164, 112), ((.15, (184, 156, 126)), (.5, (212, 186, 152)), (.9, (236, 214, 180))), 20, .3)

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

TOUT = dict(chute=chute, eau=eau, ecume=ecume, brume=brume, pierre=pierre, bois=bois, tuiles=tuiles, crepi=crepi, ecorce=ecorce, roche=roche, feuillage=feuillage, palmes=palmes, peinture=peinture,
            herbe=herbe, solforet=sol_foret, sable=sable, paves=paves, sentier=sentier)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    noms = sys.argv[1:] or list(TOUT)
    with ProcessPoolExecutor(4) as ex:
        for f in [ex.submit(TOUT[k]) for k in noms]: f.result()
