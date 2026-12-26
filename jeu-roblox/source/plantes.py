"""HERBES ET PETITES PLANTES : de vrais brins, en triangles opaques. Aucune image découpée, donc aucune transparence à calculer.
Toutes partagent une seule image de 256 pixels (« Plantes ») : un brin prend une bande de couleur, sombre au pied, claire à la pointe.
Les normales regardent vers le haut : l'herbe reçoit la même lumière que le sol, et les deux se fondent."""
import numpy as np
from formes import nrm, rot
from textures import PLANTES
COL = {n: i for i, (n, *_) in enumerate(PLANTES)}
HAUT = np.array([0., 1, 0])

class Tas:
    """Empile des triangles, puis les verse d'un coup dans le modèle."""
    def __init__(s, m): s.m, s.r, s.P, s.U, s.N = m, m.r, [], [], []
    def tri(s, P, U, col, N, libre=False):
        """P : 3 points ; U : (travers -1..1, hauteur 0..1) par point ; N : une normale. Une face ne se voit que d'un côté : celui de N, sauf si `libre`."""
        P = np.asarray(P, float); U = np.asarray(U, float)
        if not libre and np.cross(P[1] - P[0], P[2] - P[0]) @ N < 0: P, U = P[::-1], U[::-1]
        i = COL[col]; s.P.append(P); s.U.append(np.c_[(i % 16 + .5 + U[:, 0] * .3) / 16, 1 - (i // 16 + 1 - (.02 + .96 * np.clip(U[:, 1], 0, 1))) / 2]); s.N.append(np.broadcast_to(np.asarray(N, float), (3, 3)))
    def quad(s, a, b, c, d, U, col, N, libre=False): s.tri([a, b, c], [U[0], U[1], U[2]], col, N, libre); s.tri([a, c, d], [U[0], U[2], U[3]], col, N, libre)
    def brin(s, p, dir, h, w, courbe=.5, col='vert', seg=2, face=1, t0=0., vert=.8):
        """Un brin : `seg` étages, 2·seg-1 triangles. `dir` : côté où il penche ; `face` : côté visible."""
        d = np.array([np.sin(dir), 0, np.cos(dir)]); l = np.array([d[2], 0, -d[0]]) * w / 2 * face; p = np.asarray(p, float); f = lambda t: p + d * courbe * h * t**1.8 + HAUT * h * t * (1 - .18 * courbe * t); g = d * face; n = nrm(HAUT * vert + g * (1 - vert)); T = [i / seg for i in range(seg + 1)]
        for a, b in zip(T[:-1], T[1:]):
            wa, wb = 1 - .75 * a**1.5, 1 - .75 * b**1.5; ua, ub = t0 + (1 - t0) * a, t0 + (1 - t0) * b
            if b == 1: s.tri([f(a) - l * wa, f(a) + l * wa, f(1)], [(-1, ua), (1, ua), (0, 1)], col, n, True)
            else: s.quad(f(a) - l * wa, f(a) + l * wa, f(b) + l * wb, f(b) - l * wb, [(-1, ua), (1, ua), (1, ub), (-1, ub)], col, n, True)
    def feuille(s, p, dir, L, w, monte=.5, tombe=.6, col='large', pli=.25):
        """Feuille large pliée sur sa nervure : 6 triangles, visible du dessus."""
        d = np.array([np.sin(dir), 0, np.cos(dir)]); l = np.array([d[2], 0, -d[0]]); p = np.asarray(p, float); f = lambda t: p + d * L * t * (1 - .12 * t) + HAUT * L * (monte * t - tombe * t**2.2); A = [(0, 0), (.42, 1), (.74, .74), (1, 0)]
        for sg in (-1, 1):
            q = [f(t) + l * sg * w / 2 * k + HAUT * pli * w * k * .5 for t, k in A]; c = [f(t) for t, _ in A]; n = nrm(HAUT + d * .25 - l * sg * .35)
            for P, U in (((c[0], q[1], c[1]), ((0, .05), (sg, .45), (0, .45))), ((c[1], q[1], q[2]), ((0, .45), (sg, .45), (sg, .75))), ((c[1], q[2], c[3]), ((0, .45), (sg, .75), (0, 1)))): s.tri(P, U, col, n)
    def fleur(s, c, r, nb, petale, coeur, R=None, creux=.25, large=.62):
        """Corolle : 2 triangles par pétale, 3 pour le cœur."""
        R = np.eye(3) if R is None else R; c = np.asarray(c, float); a0 = s.r.random() * 6; n = nrm(R @ HAUT * .7 + HAUT * .5); q = lambda a, k, y: c + R @ np.array([np.sin(a) * k * r, y * r, np.cos(a) * k * r])
        for i in range(nb): a = a0 + i * 2 * np.pi / nb; e = np.pi / nb * large * 1.5; s.quad(q(a, .1, 0), q(a + e, .66, creux * .7), q(a, 1, creux), q(a - e, .66, creux * .7), [(0, .1), (1, .7), (0, 1), (-1, .7)], petale, n)
        for i in range(3): a = a0 + i * 2.0944; s.tri([q(a, .27, .1), q(a + 2.0944, .27, .1), c + R @ (HAUT * r * .3)], [(-.5, .4), (.5, .4), (0, 1)], coeur, n)
    def epi(s, p, d, L, w, col): 
        """Fuseau à trois faces : épi, lavande, massette."""
        d = nrm(np.asarray(d, float)); u = nrm(np.cross(d, [.3, .1, 1])); v = np.cross(d, u); p = np.asarray(p, float); A = [p + d * L * .4 + (u * np.cos(a) + v * np.sin(a)) * w / 2 for a in (0, 2.0944, 4.18879)]
        for i in range(3):
            a, b = A[i], A[(i + 1) % 3]; n = nrm((a + b) / 2 - p - d * L * .4 + HAUT * w * .5); s.tri([a, b, p + d * L], [(-1, .55), (1, .55), (0, 1)], col, n); s.tri([b, a, p], [(1, .55), (-1, .55), (0, .1)], col, n)
    def verse(s):
        P = np.array(s.P).reshape(-1, 3); F = np.arange(len(P)).reshape(-1, 3); s.m.add(P, F, np.array(s.U), 'Plantes', N=np.array(s.N)); return len(F)

def semer(r, taille, nb):
    """Positions régulières mais bousculées : ni rangs, ni trous."""
    k = int(np.ceil(np.sqrt(nb))); i, j = np.divmod(r.permutation(k * k)[:nb], k); return (np.c_[i, j] + r.random((nb, 2))) / k * taille - taille / 2

HERBE = (('vert', .34), ('vif', .24), ('olive', .22), ('sec', .1), ('bleute', .1)); FORET = (('foret', .42), ('foret2', .3), ('bleute', .18), ('sec', .1))
def gazon(m, taille, nb, tons=HERBE, h=(1.05, 2.15), w=(.1, .2), seg=2, touffes=9, epis=0, fleurs=(), feuilles=0, fond=0):
    """Un carré de prairie. Les brins poussent par touffes, comme dans « Ghost of Tsushima » : même penchant, même taille, même ton."""
    s = Tas(m); r = m.r; C = semer(r, taille * 1.15, touffes); ha = r.uniform(.72, 1.22, touffes); dr = r.random(touffes) * 6.283; noms = [t for t, _ in tons]; pr = np.array([p for _, p in tons]); tc = r.choice(len(noms), touffes, p=pr / pr.sum())
    for x, z in semer(r, taille, nb):
        d = np.hypot(*(C - [x, z]).T); c = int(np.argmin(d)); f = ha[c] * (1.1 - .16 * min(d[c], 2)); a = dr[c] + r.normal(0, .95); col = noms[tc[c]] if r.random() < .62 else noms[r.choice(len(noms), p=pr / pr.sum())]
        s.brin((x, -.12, z), a, r.uniform(*h) * f, r.uniform(*w), r.uniform(.3, 1.05), col, seg, face=r.choice((-1, 1)))
    for x, z in semer(r, taille, fond) if fond else (): s.brin((x, -.1, z), r.random() * 6.283, r.uniform(.55, 1.15), r.uniform(.16, .26), r.uniform(.6, 1.3), noms[r.choice(len(noms), p=pr / pr.sum())], 1, r.choice((-1, 1)))      # brins de remplissage, un seul triangle
    for x, z in semer(r, taille * .95, epis) if epis else ():
        a = r.random() * 6.283; H = r.uniform(1.5, 2.3); d = np.array([np.sin(a), 0, np.cos(a)]); s.brin((x, -.1, z), a, H, .07, .3, 'paille', 1, r.choice((-1, 1))); s.epi(np.array([x, -.1 + H * .84, z]) + d * H * .24, d * .5 + HAUT, .5, .13, 'paille')
    for (nom, coeur, nbf, np_, ray) in fleurs:
        for x, z in semer(r, taille * .9, nbf): H = r.uniform(.8, 1.35); a = r.random() * 6.283; s.brin((x, -.1, z), a, H, .07, .2, 'tige', 1, 1); s.fleur((x + np.sin(a) * .2 * H, H * .86, z + np.cos(a) * .2 * H), ray * r.uniform(.8, 1.15), np_, nom, coeur, rot(r.uniform(-28, 28), 0, r.uniform(-28, 28)))
    for x, z in semer(r, taille * .85, feuilles) if feuilles else ():
        a = r.random() * 6.283
        for k in range(4): s.feuille((x, -.05, z), a + k * 1.57 + r.normal(0, .25), r.uniform(.7, 1.05), .42, .55, .5, r.choice(('large', 'large2', 'trefle')))
    return s.verse()

def bouquet(m, nb, h, w=(.16, .3), rayon=.55, tons=HERBE, courbe=(.35, 1.), seg=2, s=None):
    """Touffe isolée : les brins partent du centre et retombent autour."""
    neuf = s is None; s = s or Tas(m); r = m.r; noms = [t for t, _ in tons]; pr = np.array([p for _, p in tons]); pr = pr / pr.sum()
    for i in range(nb): a = i * 2.39996 + r.normal(0, .3); q = np.sqrt((i + .5) / nb); s.brin((np.sin(a) * rayon * q, -.15, np.cos(a) * rayon * q), a, r.uniform(*h) * (1.12 - .35 * q), r.uniform(*w), r.uniform(*courbe) * (.35 + .65 * q), noms[r.choice(len(noms), p=pr)], seg, r.choice((-1, 1)))
    if neuf: s.verse()

def fougere(m, nb=8, L=2.7, ton=('fougere', 'fougere2')):
    s = Tas(m); r = m.r
    for i in range(nb):
        a = i * 2 * np.pi / nb + r.normal(0, .16); d = np.array([np.sin(a), 0, np.cos(a)]); l = np.array([d[2], 0, -d[0]]); l_ = L * r.uniform(.78, 1.08); mo = r.uniform(.75, 1.05); col = ton[i % len(ton)]; f = lambda t: d * l_ * t * (1 - .1 * t) + HAUT * (l_ * (mo * t - .82 * mo * t**2.1) - .05); nb_f = 8
        for k in range(nb_f):
            t = .12 + .86 * k / nb_f; e = l_ * .36 * np.sin(np.pi * min(1, .28 + .72 * t))**.8; b = l_ * .062
            for sg in (-1, 1): c = f(t); n = nrm(HAUT + d * .3 + l * sg * .2); P = [c - d * b, c + d * b, c + l * sg * e + d * e * .42 - HAUT * e * .22]; U = [(-.6, .25 + .5 * t), (.6, .25 + .5 * t), (0, .55 + .45 * t)]; s.tri(P, U, col, n)
        s.tri([f(.84) - l * .05, f(.84) + l * .05, f(1)], [(-1, .8), (1, .8), (0, 1)], col, HAUT)
    return s.verse()

def grandes_feuilles(m, nb=9, L=2.3, ton=('large', 'large2')):
    s = Tas(m); r = m.r
    for i in range(nb): q = i / nb; s.feuille((0, -.05, 0), i * 2.39996, L * r.uniform(.8, 1.1) * (1 - .35 * q), L * .42 * (1 - .25 * q), .55 + .7 * q, .62, ton[i % len(ton)])
    return s.verse()

def fleurs(m, nb, petale, coeur, ray=.36, nbp=6, h=(1.1, 2.), feuilles=9, creux=.25, etale=.95):
    s = Tas(m); r = m.r
    for i in range(nb):
        a = i * 2.39996; q = etale * np.sqrt((i + .4) / nb); x, z = np.sin(a) * q, np.cos(a) * q; H = r.uniform(*h); s.brin((x * .75, -.1, z * .75), a, H, .08, .22, 'tige', 1, 1); s.brin((x * .75, -.1, z * .75), a + 2, H * .9, .08, .1, 'tige', 1, -1)
        s.fleur((x * .75 + np.sin(a) * .22 * H, H * .87, z * .75 + np.cos(a) * .22 * H), ray * r.uniform(.8, 1.15), nbp, petale if isinstance(petale, str) else petale[i % len(petale)], coeur, rot(np.cos(a) * 24 + r.normal(0, 8), 0, -np.sin(a) * 24 + r.normal(0, 8)), creux)
    bouquet(m, feuilles, (.7, 1.3), rayon=etale * .8, s=s); return s.verse()

def lavande(m, nb=15, col='lavande'):
    s = Tas(m); r = m.r
    for i in range(nb): a = i * 2.39996; q = np.sqrt((i + .5) / nb); H = r.uniform(1.25, 1.8); c = .5 * q; d = np.array([np.sin(a), 0, np.cos(a)]); p = d * .4 * q - [0, .1, 0]; s.brin(p, a, H, .07, c, 'tige', 1, r.choice((-1, 1))); s.epi(p + d * c * H * .55 + HAUT * H * .66, d * c * .9 + HAUT, .85, .24, col)
    bouquet(m, 12, (.6, 1.), (.1, .16), .5, (('bleute', 1.),), s=s); return s.verse()

def trefles(m, nb=30, ray=1.7):
    s = Tas(m); r = m.r
    for i in range(nb):
        a = i * 2.39996; q = ray * np.sqrt((i + .5) / nb); x, z, y = np.sin(a) * q + r.normal(0, .1), np.cos(a) * q + r.normal(0, .1), r.uniform(.2, .5) * (1.2 - .5 * q / ray); L = r.uniform(.2, .3); b = r.random() * 6
        for k in range(3): e = b + k * 2.0944; d = np.array([np.sin(e), .12, np.cos(e)]); l = np.array([d[2], 0, -d[0]]); s.tri([(x, y, z), np.array([x, y, z]) + d * L * 1.15 + l * L * .62, np.array([x, y, z]) + d * L * 1.15 - l * L * .62], [(0, .3), (1, .95), (-1, .95)], 'trefle', HAUT + d * .2)
    for i in range(3): a = i * 2.1 + 1; s.epi((np.sin(a) * ray * .5, .3, np.cos(a) * ray * .5), HAUT, .55, .3, 'creme')
    return s.verse()

def roseaux(m):
    s = Tas(m); r = m.r
    for i in range(20): a = i * 2.39996; q = .9 * np.sqrt((i + .5) / 20); s.brin((np.sin(a) * q, -1.4, np.cos(a) * q), a, r.uniform(4.6, 7.2), .27, r.uniform(.12, .42), ('bleute', 'vert', 'olive')[i % 3], 3, r.choice((-1, 1)))
    for i in range(6): a = i * 2.4 + 1; q = .55; H = r.uniform(5.6, 7.4); p = np.array([np.sin(a) * q, -1.4, np.cos(a) * q]); s.brin(p, a, H, .1, .07, 'tige', 1, 1); s.brin(p, a, H, .1, .07, 'tige', 1, -1); s.epi(p + [np.sin(a) * .04 * H, H * .76, np.cos(a) * .04 * H], HAUT, 1.5, .42, 'brun')
    return s.verse()

def lierre(m, l=5., h=7., nb=7):
    """Rideau de lierre à plaquer contre un mur : il tombe de y = 0, face à -Z."""
    s = Tas(m); r = m.r
    for i in range(nb):
        x = (i + .5) / nb * l - l / 2 + r.normal(0, .15); H = h * r.uniform(.45, 1) * (1 - .5 * abs(2 * i / (nb - 1) - 1)**2); y = 0.; k = 0
        while -y < H:
            u = -y / H; t = .46 * (1.15 - .55 * u); c = np.array([x + .22 * np.sin(y * 1.3 + i) + (.16 if k % 2 else -.16), y, -.12 - r.random() * .16]); e = r.normal(0, .5); q = lambda a, b: c + [np.cos(e) * a - np.sin(e) * b, np.sin(e) * a + np.cos(e) * b, 0]
            s.quad(q(0, t * .45) + [0, 0, -.1], q(t * .62, t * .05), q(0, -t * .8) + [0, 0, -.16], q(-t * .62, t * .05), [(0, .2), (1, .6), (0, 1), (-1, .6)], ('lierre', 'foret', 'lierre')[k % 3], nrm(np.array([np.sin(e) * .3, .55, -1]))); y -= t * .62; k += 1
    return s.verse()
