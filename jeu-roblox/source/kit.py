"""LE KIT : une fonction par objet. Origine = le sol, au centre. La façade regarde -Z (l'avant, chez Roblox)."""
import numpy as np
from formes import *
import plantes, roches

KIT = {}
def objet(collision='Coque', graine=0, **info):
    """collision : Boite, Coque (enveloppe), Precis (on passe dessous ou dessus) ou Non (décor traversable)."""
    def d(f): KIT[f.__name__] = dict(f=f, collision=collision, graine=graine, **info); return f
    return d
P = lambda c: 'Peinture:' + c
def cercle(n, r, y=0, a0=0): a = np.linspace(0, 2 * np.pi, n, endpoint=False) + a0; return np.c_[np.cos(a) * r, np.full(n, y), np.sin(a) * r], np.degrees(a)

# ------------------------------------------------------------------ morceaux communs
def arrondi_haut(m, w, h, ep, mat, z=0.):
    """Panneau à sommet en plein cintre (porte, vitre), face vers -Z."""
    a = np.linspace(0, np.pi, 11); X = np.r_[w / 2, np.cos(a) * w / 2, -w / 2, w / 2]; Y = np.r_[0, h - w / 2 + np.sin(a) * w / 2, 0, 0]            # le contour se referme en bas : sans le dernier point, il manque un triangle au pied
    def f(u, v): i = u * (len(X) - 1); x = np.interp(i, range(len(X)), X); y = np.interp(i, range(len(Y)), Y); return x * v, h * .4 + (y - h * .4) * v, np.full_like(u, z - ep)
    g = 8.; nappe(m, lambda u, v: f(1 - u, v * .999 + .001), len(X) - 1, 1, mat, uv=lambda u, v: (f(1 - u, v)[0] / g, f(1 - u, v)[1] / g), dos=False)
    nappe(m, lambda u, v: (f(1 - u, np.ones_like(u))[0], f(1 - u, np.ones_like(u))[1], z - ep + v * ep), len(X) - 1, 1, mat, dos=False)
def cadre(m, w, h, r, mat, z=0., seuil=False):
    a = np.linspace(0, np.pi, 7); pts = [(w / 2, 0, z)] + [(np.cos(t) * w / 2, h - w / 2 + np.sin(t) * w / 2, z) for t in a] + [(-w / 2, 0, z)]; tube(m, pts, r, mat, n=6, k=1)
    if seuil: boite(m, (0, -.05, z - .1), (w + 1.1, .5, .9), mat, r=.18, fil=0)
def porte(m, w=4.2, h=7., ferr=True):
    arrondi_haut(m, w, h, .25, 'Bois'); cadre(m, w + .3, h + .2, .42, 'Pierre', -.15)
    if ferr:
        for y in (h * .25, h * .62): boite(m, (0, y, -.32), (w * .86, .32, .16), P('fer'), r=.07)
    boule(m, (w * .32, h * .42, -.45), (.45, .45, .45), P('or'), det=1)
def fenetre(m, w=2.6, h=3.6, bac=None):
    arrondi_haut(m, w, h, .1, P('lueur')); cadre(m, w + .1, h + .05, .26, 'Bois', -.15, True)
    tube(m, [(0, 0, -.18), (0, h, -.18)], .12, 'Bois', n=5, k=1, bouts=False); tube(m, [(-w / 2, h * .5, -.18), (w / 2, h * .5, -.18)], .12, 'Bois', n=5, k=1, bouts=False)
    if bac:
        boite(m, (0, -.75, -.75), (w + .7, .9, 1.1), 'Bois', r=.18, fil=0)
        for i in range(5): boule(m, (-w / 2 + i * w / 4, -.05 + (i % 2) * .2, -.8), (.95, .85, .95), P(bac if i % 2 else 'pousse'), det=1, bosse=.12, graine=i)
def chapeau(m, r, h, y, mat='Tuiles', n=28, pli=.0, boule_='or', deb=.8):
    """Toit conique galbé, au bord relevé."""
    t = np.linspace(0, 1, 9); prof = [(r * (1 - s)**1.45 + .12, y + h * s) for s in t]
    def onde(V, a): V[..., 0] += pli * ((V[..., 1] - y) / h).clip(0, 1)**2.2; return V
    tour(m, prof, mat, n=n, lisse=70, onde=onde); tour(m, [(r * .55, y + .35), (r - .15, y - deb * .35), (r + .1, y + .05)], 'Bois', n=n, onde=None); boule(m, (pli, y + h + .35, 0), (1., 1.2, 1.), P(boule_), det=1)
def herbes_pied(m, r, nb, y=0.):
    for a in np.linspace(0, 360, nb, endpoint=False) + m.r.uniform(-15, 15, nb):
        with m.pose((np.sin(np.radians(a)) * r, y, np.cos(np.radians(a)) * r), rot(0, a)): touffe(m, 1.6 * m.r.uniform(.7, 1.2), 2)
def touffe(m, h, nb=3): plantes.bouquet(m, 6 * nb, (h * .75, h * 1.2), (.05 * h + .08, .07 * h + .12), h * .24)

# ------------------------------------------------------------------ arbres et plantes
def tronc(m, h, r, courbe_=1., racines=4, mat='Ecorce', bras=0):
    dx, dz = m.r.normal(0, .5, 2) * courbe_; pts = [(0, -.8, 0), (0, h * .1, 0), (dx, h * .45, dz), (dx * .6, h * .8, dz * 1.4), (dx * .9, h, dz * 1.2)]; tube(m, pts, [r * 1.7, r * 1.12, r * .82, r * .66, r * .4], mat, n=8, k=2)
    for i in range(racines): a = i * 2 * np.pi / racines + m.r.uniform(-.3, .3); d = np.array([np.cos(a), 0, np.sin(a)]); tube(m, [d * r * .3 + [0, r * 1.5, 0], d * r * 1.35 + [0, r * .5, 0], d * r * 2.5 + [0, -r * .35, 0]], [r * .55, r * .42, r * .1], mat, n=6, k=3, bouts=False)
    return np.array(pts[-1])
def branche(m, a, b, r, mat='Ecorce'): a, b = np.array(a, float), np.array(b, float); tube(m, [a, (a + b) / 2 + [0, -.12 * np.linalg.norm(b - a), 0], b], [r, r * .7, r * .35], mat, n=6, k=3, bouts=False)
@objet('Non', 1)
def Arbre_Rond(m):
    t = tronc(m, 11, 1.05); branche(m, (0, 6.6, 0), (4., 10.4, 1), .55); branche(m, (0, 7.4, 0), (-3.6, 11.2, -1.4), .5)
    houppier(m, [(0, 16.4, 0, 5.2), (4.6, 13.2, 1.4, 3.9), (-4.4, 13.6, -1.6, 4.), (.8, 13.2, -4.4, 3.6), (-.9, 12.9, 4.4, 3.6), (2.2, 19.4, -.8, 3.2)])
@objet('Non', 2)
def Arbre_Large(m):
    tronc(m, 9, 1.25, 1.6)
    for q in ((6.2, 11.5, .6), (-6, 11, 2), (-1, 12, -5.6)): branche(m, (0, 6, 0), q, .65)
    houppier(m, [(0, 14.4, 0, 5.), (6.6, 12.8, .8, 4.), (-6.4, 12.4, 2., 4.2), (-1.4, 13, -5.8, 4.), (2.4, 12.6, 5.4, 3.7), (-3., 16.4, -2., 3.2)], dens=.9)
@objet('Non', 3)
def Arbre_Haut(m):
    tronc(m, 13, .85, .6, 3); houppier(m, [(0, 11.4, 0, 3.4), (.9, 15.4, .5, 3.7), (-.8, 19.4, -.4, 3.3), (.3, 23.2, .2, 2.5), (0, 26, 0, 1.5)], dens=1.)
def sapin(m, h, r, et):
    tube(m, [(0, -.8, 0), (0, h * .3, 0), (0, h * .92, 0)], [r * .2, r * .13, .15], 'Ecorce', n=8, k=2)
    for i in range(et):
        f = i / (et - 1); R = r * (1 - f)**.85 + r * .16; y = h * (.2 + .68 * f); H = h * .3 * (1 - .35 * f); n = 16; ph = m.r.random() * 6
        def fn(u, v): a = u * 2 * np.pi; k = (1 - v); rr = R * k**.8 * (1 + .1 * np.cos(a * 6 + ph) * k) + .05; return np.sin(a) * rr, y + H * v**1.15 - R * .16 * k**3 * (1 + .5 * np.cos(a * 6 + ph)), np.cos(a) * rr
        c = np.array([0, y, 0]); nappe(m, fn, n, 2, 'Feuillage', uv=lambda u, v: (.02 + .46 * u, .04 + .7 * v), N=lambda V: nrm((V - c) * [1, .4, 1] + [0, R * .55, 0]), dos=True)
        nb = int(7 + 6 * (1 - f)); L = r * .5 * (1 - f * .45)
        for a in np.arange(nb) * 2 * np.pi / nb + ph:                # touffes tombantes sur le bord
            d = np.array([np.sin(a), 0, np.cos(a)]); u = np.array([d[2], 0, -d[0]]) * L * .62; p = d * R * .98 + [0, y - R * .1, 0]; q = d * R * .5 + [0, y + H * .52, 0]; ex = (p - q) * .3; hb = m.r.integers(2) * .5
            carte(m, np.array([p - u + ex, p + u + ex, q + u, q - u]), [[.505, hb + .01], [.995, hb + .01], [.995, hb + .49], [.505, hb + .49]], 'Feuillage', nrm(d + [0, .55, 0]), lum=[.95, .95, .62, .62], dos=False)
@objet('Non', 4)
def Sapin(m): sapin(m, 24, 7, 6)
@objet('Non', 5)
def Sapin_Petit(m): sapin(m, 14, 4.8, 4)
@objet('Non', 6)
def Palmier(m):
    pts = [(0, -1, 0), (.3, 4, 0), (1.6, 9, .3), (4., 14, .5), (5.6, 17, .6)]; tube(m, pts, [1.25, .85, .7, .62, .7], 'Ecorce', n=9, k=4); s = np.array(pts[-1])
    for i in range(10):
        a = i * 2.399 + .3; L = 9.2 - (i % 3) * 1.1; mo = .95 if i < 6 else .45; d = np.array([np.cos(a), 0, np.sin(a)]); e = np.array([-d[2], 0, d[0]])
        def fn(u, v): t = u; w = (v - .5) * 2; r = L * t; return [s[k] + d[k] * r * (1 - .2 * t**2) + e[k] * w * L * .2 + (0, 1, 0)[k] * (L * (mo * .55 * t - .85 * t**2.1) - abs(w) * L * .07) for k in range(3)]
        nappe(m, fn, 6, 2, 'Palmes', uv=lambda u, v, b=.5 * (i % 2 == 0): (.015 + .94 * u, b + .015 + .47 * v), N=lambda V: nrm((V - s) * [.6, .3, .6] + [0, 4, 0]))
    for a in range(4): boule(m, s + [np.cos(a * 1.6) * .8, -.6, np.sin(a * 1.6) * .8], (1.2, 1.3, 1.2), P('brun'), det=1)
@objet('Non', 7)
def Arbre_Geant(m):
    tube(m, [(0, -2, 0), (0, 6, 0), (1.4, 18, .8), (-.6, 30, 0), (0, 40, 0)], [8.4, 5.6, 4.4, 3.5, 2], 'Ecorce', n=16, k=5)
    for i in (0, 1, 2, 3, 4, 5, 7): a = i * np.pi / 4; d = np.array([np.cos(a), 0, np.sin(a)]); tube(m, [d * 3 + [0, 9, 0], d * 7 + [0, 3., 0], d * (12 + i % 3 * 2) + [0, -1.4, 0]], [2.5, 1.8, .5], 'Ecorce', n=8, k=4, bouts=False)
    br = [(17, 33, 5), (-17, 31, 4), (4, 34, -17), (-5, 32, 17), (13, 40, -11), (-12, 41, -10)]
    for q in br: branche(m, (0, 20 + (q[1] - 31) * .8, 0), q, 2., 'Ecorce')
    houppier(m, [(0, 51, 0, 13), (16, 39, 5, 10), (-16, 38, 4, 10.5), (4, 40, -16, 10), (-5, 38, 16, 9.5), (12, 47, -10, 9), (-11, 48, -9, 9), (7, 46, 11, 8.5)], dens=.9, taille=1.)
    with m.pose((0, .3, -7.75), rot(15)): porte(m, 4.4, 7.4)
    with m.pose((3.4, 13, -4.1), rot(0, -38)): fenetre(m, 2.6, 3.6, 'rose')
    for q in ((12, 28, 2), (-12, 26, 2), (2, 28, -13), (-3, 26, 12)): lampion(m, q)
def lampion(m, p, l=3.): p = np.array(p, float); tube(m, [p + [0, l, 0], p + [0, .9, 0]], .07, P('corde'), n=4, k=1, bouts=False); tour(m, [(.14 + .68 * np.cos(t) ** .8, .95 * np.sin(t)) for t in np.linspace(-1.5, 1.5, 11)], P('braise'), n=18, c=p, lisse=80)
@objet('Non', 8)
def Buisson(m): houppier(m, [(0, 1.2, 0, 2.1), (1.9, .9, .5, 1.5), (-1.7, .9, -.5, 1.6)], dens=1.6, bas=-.05)
@objet('Non', 9)
def Buisson_Haut(m): houppier(m, [(0, 1.6, 0, 2.3), (.3, 3.7, .2, 1.7), (1.8, 1.1, -1., 1.5)], dens=1.5, bas=-.05)
@objet('Non', 10)
def Fleurs_Roses(m): plantes.fleurs(m, 8, ('rose', 'mauve', 'rose'), 'coeur', .56, 5)
@objet('Non', 11)
def Fleurs_Jaunes(m): plantes.fleurs(m, 9, 'jaune', 'ocre', .44, 6)
@objet('Non', 12)
def Fleurs_Bleues(m): plantes.fleurs(m, 9, 'bleuet', 'blanc', .46, 6)
@objet('Non', 40)
def Marguerites(m): plantes.fleurs(m, 8, 'blanc', 'coeur', .5, 7, (.9, 1.7), creux=.08)
@objet('Non', 41)
def Coquelicots(m): plantes.fleurs(m, 7, 'coquelicot', 'nuit', .62, 5, (1.2, 2.), creux=.2)
@objet('Non', 42)
def Lavande(m): plantes.lavande(m)
@objet('Non', 43)
def Trefles(m): plantes.trefles(m)
@objet('Non', 44)
def Grandes_Feuilles(m): plantes.grandes_feuilles(m)
@objet('Non', 45)
def Lierre(m): plantes.lierre(m)
@objet('Non', 13)
def Herbe_Haute(m): plantes.gazon(m, 2.1, 30, h=(1.9, 3.1), w=(.2, .32), touffes=3, epis=5)
@objet('Non', 14)
def Fougere(m): plantes.fougere(m)

# ------------------------------------------------------------------ la prairie : carrés de brins, semés autour du joueur par « Nature »
@objet('Non', 50, semis=True)
def Gazon_A(m): plantes.gazon(m, 8.4, 330, fond=210)
@objet('Non', 51, semis=True)
def Gazon_B(m): plantes.gazon(m, 8.4, 300, fond=200, epis=9, fleurs=(('blanc', 'coeur', 5, 6, .27), ('jaune', 'ocre', 4, 5, .23)), feuilles=3)
@objet('Non', 52, semis=True)
def Gazon_Petit(m): plantes.gazon(m, 4.3, 86, touffes=5, fond=54)
@objet('Non', 57, semis=True)
def Gazon_Bord(m): plantes.gazon(m, 4.4, 60, h=(1.1, 2.), w=(.26, .4), seg=1, touffes=4)
@objet('Non', 58, semis=True)
def Foret_Bord(m): plantes.gazon(m, 4.4, 32, plantes.FORET, (.7, 1.5), (.24, .38), seg=1, touffes=4)
@objet('Non', 53, semis=True)
def Gazon_Loin(m): plantes.gazon(m, 8.6, 230, h=(1.1, 2.), w=(.26, .4), seg=1)
@objet('Non', 54, semis=True)
def Foret_A(m): plantes.gazon(m, 8.4, 170, plantes.FORET, (.7, 1.6), touffes=11, feuilles=6, fond=90)
@objet('Non', 55, semis=True)
def Foret_Petit(m): plantes.gazon(m, 4.3, 44, plantes.FORET, (.7, 1.6), touffes=4, feuilles=1, fond=24)
@objet('Non', 56, semis=True)
def Foret_Loin(m): plantes.gazon(m, 8.6, 120, plantes.FORET, (.7, 1.5), (.24, .38), seg=1)

@objet('Coque', 15)
def Champignon(m):
    for x, z, e in ((0, 0, 1.), (1.9, .9, .55), (-1.4, 1.3, .4)):
        with m.pose((x, 0, z), rot(m.r.uniform(-7, 7), 0, m.r.uniform(-7, 7)), e):
            tour(m, [(.95, -.4), (.72, .6), (.55, 2.2), (.7, 3.)], P('ivoire'), n=7, lisse=80); tour(m, [(.6, 3.), (2.1, 2.75), (2.35, 3.)], P('creme'), n=10); tour(m, [(2.35, 3.), (2.25, 3.6), (1.65, 4.4), (.8, 4.85), (0, 4.95)], P('corail'), n=10, lisse=80)
            for k in range(7): a = k * 2.4; q = .5 + .22 * k; y = 4.9 - .30 * q**2; boule(m, (np.cos(a) * q, y, np.sin(a) * q), (.62, .3, .62), P('ivoire'), det=0)
@objet('Non', 16)
def Nenuphars(m):
    for x, z, r in ((0, 0, 1.7), (2.6, 1.2, 1.2), (-1.6, 2.2, 1.35)):
        tour(m, [(0, .1), (r * .85, .12), (r, .24)], P('sapin'), n=16, c=(x, 0, z), a0=15 + x * 40, a1=345 + x * 40)
    with m.pose((.3, .25, .2)):
        for c, n, h, t in (('rose', 8, .7, 1.), ('blanc', 6, .9, .62)):
            for k in range(n):
                with m.pose((0, 0, 0), rot(0, k * 360 / n)): nappe(m, lambda u, v: ((v - .5) * .6 * t * np.sin(np.pi * (u * .85 + .1)), h * u**1.3, .15 + .8 * t * u), 2, 2, P(c), lisse=80)
@objet('Non', 17)
def Roseaux(m): plantes.roseaux(m)
@objet('Coque', 18)
def Souche(m):
    tour(m, [(2.1, -.5), (1.6, .5), (1.4, 1.9), (1.3, 2.1)], 'Ecorce', n=14, lisse=80); tour(m, [(1.3, 2.1), (1.15, 2.2), (0, 2.16)], P('ivoire'), n=14)
    for a in (.5, 2.4, 4.4): d = np.array([np.cos(a), 0, np.sin(a)]); tube(m, [d + [0, 1, 0], d * 2.2 + [0, .3, 0], d * 3.2 + [0, -.4, 0]], [.55, .42, .12], 'Ecorce', n=6, k=3, bouts=False)
    champi = [(1.45, 1.1, .5), (1.4, 1.5, -.1)]
    for q in champi: boule(m, q, (.9, .35, .9), P('orange'), det=1)

# ------------------------------------------------------------------ rochers
def _roches():
    for n, k in roches.MODELES.items(): KIT[n] = dict(f=lambda m, k=k: roches.pose(m, **k), collision='Coque', graine=0)
_roches()
@objet('Coque', 28)
def Cristal(m):
    for i, (x, z, h, r, ax, az) in enumerate(((0, 0, 7, 1.25, 4, 3), (1.7, .5, 4.6, .9, 10, -22), (-1.5, .7, 5, .9, -6, 20), (.4, -1.6, 3.6, .75, -24, 0), (-.5, 1.8, 3., .7, 26, 6))):
        with m.pose((x, -.4, z), rot(ax, i * 23, az)): tour(m, [(r * .75, 0), (r, h * .3), (r * .92, h * .74), (r * .35, h * .95), (0, h)], P('cristal'), n=6, lisse=28)
    roches.pose(m, (6.4, 2.4, 6), 29, 240, bas=1., strate=.7, saillie=.3, bloc=2.6, fissure=.2)

# ------------------------------------------------------------------ bâtiments
@objet('Precis', 30)
def Phare(m):
    tour(m, [(17, -3), (15.4, .6), (14.2, 1.4), (13.8, 4.2), (13.1, 5.), (12, 5.1)], 'Pierre', n=40, lisse=40)
    yy = np.linspace(5, 49, 15); R = lambda y: 7. + 4.6 * ((52 - y) / 47)**1.7
    for i in range(5):
        a, b = 5 + i * 8.8, 5 + (i + 1) * 8.8; tour(m, [(R(y), y) for y in np.linspace(a, b, 5)], 'Crepi' if i % 2 == 0 else 'Crepi_Rouge', n=36, lisse=80)
        if i: tour(m, [(R(a) + .02, a - .28), (R(a) + .28, a - .12), (R(a) + .28, a + .12), (R(a) + .02, a + .28)], 'Bois', n=36, lisse=80)
    tour(m, [(7., 48.2), (7.6, 49.4), (9.6, 50.6), (9.9, 51.1), (9.8, 51.6), (0, 51.7)], 'Pierre', n=36, lisse=35)
    pts, an = cercle(16, 9.2, 51.4)
    for p in pts: tube(m, [p, p + [0, 3, 0]], .16, P('fer'), n=5, k=1, bouts=False)
    for y in (52.9, 54.4): tube(m, np.vstack([pts, pts[:1]]) * [1, 0, 1] + [0, y, 0], .17 if y < 54 else .24, P('fer'), n=6, k=3, bouts=False)
    tour(m, [(5.4, 51.6), (5.4, 53), (5., 53.2)], 'Pierre', n=28); tour(m, [(4.7, 53.1), (4.7, 59)], P('verre'), n=24); tour(m, [(.6, 53), (1.7, 54.6), (1.7, 57.4), (.6, 59)], P('lueur'), n=16, lisse=80)
    for a in np.arange(8) * np.pi / 4: tube(m, [(np.cos(a) * 4.8, 53, np.sin(a) * 4.8), (np.cos(a) * 4.8, 59.1, np.sin(a) * 4.8)], .2, P('fer'), n=5, k=1, bouts=False)
    chapeau(m, 7.2, 8.4, 59., 'Tuiles_Rouge', 32); tube(m, [(0, 67, 0), (0, 71, 0)], [.18, .06], P('or'), n=5, k=1)
    with m.pose((0, 5.1, -R(5.1) - .1), rot(8)): porte(m, 4.8, 8)                      # inclinée comme le mur, qui ne la traverse plus
    for i, (y, a) in enumerate(((19, 0), (28, 150), (36, -20), (43, 200))):
        with m.pose((-np.sin(np.radians(a)) * (R(y) + .04), y, -np.cos(np.radians(a)) * (R(y) + .04)), rot(0, a)): fenetre(m, 2.5, 3.7)
    for i in range(5): t = 1.05 * (4 - i); boite(m, (0, 4.4 - i * 1.02, -15.2 - i * 1.35), (7.6 + i * .9, 1.3, 2.8), 'Pierre', r=.35, fil=0)
@objet('Precis', 31)
def Moulin(m):
    tour(m, [(11, -2.5), (10.2, .4), (9.8, 3.6), (9.3, 4.2), (8.4, 4.3)], 'Pierre', n=32, lisse=40); R = lambda y: 8.4 - .118 * (y - 4)
    tour(m, [(R(y), y) for y in np.linspace(4, 27, 7)], 'Crepi', n=32, lisse=80)
    for y in (13, 21): tour(m, [(R(y) - .05, y - .55), (R(y) + .35, y - .4), (R(y) + .35, y + .4), (R(y) - .05, y + .55)], 'Bois', n=32, lisse=40)
    for a in np.arange(8) * np.pi / 4 + .39: tube(m, [(np.cos(a) * R(4), 4, np.sin(a) * R(4)), (np.cos(a) * R(27), 27, np.sin(a) * R(27))], .42, 'Bois', n=6, k=2, bouts=False)
    chapeau(m, 8.2, 12, 27, 'Tuiles_Bleu', 32, .9); boite(m, (0, 26, -8.2), (2, 2, 6.), 'Bois', r=.4, fil=2); boule(m, (0, 26, -11.6), (2.4, 2.4, 2.4), P('or'), det=2)
    with m.pose((0, 4.2, -R(6) - .1)): porte(m, 4.4, 7)
    for y, a in ((15, 90), (15, -90), (16.5, 180)):
        with m.pose((-np.sin(np.radians(a)) * R(y), y, -np.cos(np.radians(a)) * R(y)), rot(0, a)): fenetre(m, 2.6, 3.6, 'corail')
    for i in range(4): boite(m, (0, 3.5 - i, -10.6 - i * 1.25), (6.6 + i * .7, 1.3, 2.6), 'Pierre', r=.35, fil=0)
@objet('Non', 32)
def Moulin_Ailes(m):
    """Origine = l'axe ; tourne autour de Z."""
    tour(m, [(.3, -1.1), (1.5, -.7), (1.5, .6), (.6, 1.)], 'Bois', n=14, R=rot(90)); 
    for k in range(4):
        with m.pose((0, 0, 0), rot(0, 0, k * 90 + 20)):
            tube(m, [(0, 0, -.2), (0, 9, -.4), (0, 19, -.2)], [.5, .4, .25], 'Bois', n=6, k=2)
            for x in (-.0, 4.4): tube(m, [(x, 4.4, -.35), (x, 18.6, -.25)], .16, 'Bois', n=5, k=1)
            for y in np.linspace(4.4, 18.6, 5): tube(m, [(-.2, y, -.35), (4.5, y, -.2)], .13, 'Bois', n=5, k=1)
            nappe(m, lambda u, v: (.35 + 3.9 * u, 4.8 + 13.4 * v, -.55 - .9 * np.sin(np.pi * u) * np.sin(np.pi * v)), 4, 5, P('ivoire'), lisse=80)
def pignon(m, L, l, y0, h, mat='Tuiles', ep=.65, deb=1.6, creux=.9, relev=1.35):
    """Toit à deux pentes, galbé, au faîte légèrement affaissé. L : longueur (X), l : largeur (Z)."""
    H = lambda x, t: y0 - .9 + (h + .9) * t**relev - creux * (1 - (2 * x - 1)**2) * (.35 + .65 * t)
    for s in (1, -1): nappe(m, lambda u, v: (s * (u - .5) * (L + 2 * deb), H(u, v), s * (l / 2 + deb) * (1 - v)), 10, 7, mat, ep=ep, dosmat='Bois', lisse=60)
    x = np.linspace(0, 1, 7); tube(m, np.c_[(x - .5) * (L + 2 * deb + .5), H(x, 1.) + .08, x * 0], .55, 'Bois', n=7, k=2)
    for e in (-1, 1):
        for s in (1, -1): t = np.linspace(0, 1, 6); tube(m, np.c_[np.full(6, e * (L / 2 + deb)), H(0., t) - .3, s * (l / 2 + deb) * (1 - t)], .36, 'Bois', n=6, k=2)
        for s in (0,): nappe(m, lambda u, v: (np.full_like(u, e * (L / 2 - .35)), y0 - 1.2 + (H(.04, 1 - np.abs(2 * u - 1) * (l / 2) / (l / 2 + deb)) - ep * .6 - y0 + 1.2) * v, e * (.5 - u) * l * .97), 10, 1, 'Crepi', dos=False)
def colombage(m, L, l, y0, h):
    for x in (-1, 1):
        for z in (-1, 1): boite(m, (x * L / 2, y0 + h / 2, z * l / 2), (1.15, h + .6, 1.15), 'Bois', r=.28)
    for z in (-1, 1): boite(m, (0, y0 + h - .1, z * (l / 2 + .02)), (L + 1.4, .95, .9), 'Bois', r=.26, fil=0)
    for x in (-1, 1): boite(m, (x * (L / 2 + .02), y0 + h - .1, 0), (.9, .95, l + 1.4), 'Bois', r=.26, fil=2)
@objet('Precis', 33)
def Maison_A(m):
    L, l = 15, 12; boite(m, (0, .3, 0), (L + 1.8, 3.4, l + 1.8), 'Pierre', r=.6, fil=1); boite(m, (0, 5.5, 0), (L, 7.6, l), 'Crepi', r=.5); colombage(m, L, l, 2, 7.1); pignon(m, L, l, 10, 8.6, 'Tuiles_Rouge')
    with m.pose((-2.6, 2, -l / 2)): porte(m)
    with m.pose((3.6, 4.6, -l / 2)): fenetre(m, 3.2, 3.8, 'rose')
    with m.pose((-L / 2, 4.6, 0), rot(0, 90)): fenetre(m, 2.8, 3.6, 'jaune')
    with m.pose((L / 2, 4.6, 0), rot(0, -90)): fenetre(m, 2.8, 3.6, 'jaune')
    with m.pose((0, 4.6, l / 2), rot(0, 180)): fenetre(m, 3.2, 3.8, 'rose')
    for e in (-1, 1):
        with m.pose((e * (L / 2 - .35), 11.6, 0), rot(0, -90 * e)): fenetre(m, 2., 2.8)
    boite(m, (4.6, 15.6, 2.6), (2.6, 9, 2.6), 'Pierre', r=.45, R=rot(0, 6, 2.5)); boite(m, (4.45, 20.1, 2.6), (3.3, .9, 3.3), 'Pierre', r=.35, R=rot(0, 6, 2.5))
    for i in range(2): boite(m, (-2.6, 1.3 - i * .95, -l / 2 - 1.7 - i * 1.3), (6 + i, 1.2, 2.4), 'Pierre', r=.35, fil=0)
@objet('Precis', 34)
def Maison_B(m):
    tour(m, [(8.4, -1.8), (7.9, .4), (7.6, 2.), (6.9, 2.2)], 'Pierre', n=28, lisse=40); tour(m, [(6.7, 2), (6.45, 6), (6.6, 10), (7.1, 13.2)], 'Crepi_Creme', n=28, lisse=80); tour(m, [(6.5, 7.3), (6.95, 7.5), (6.95, 8.3), (6.5, 8.5)], 'Bois', n=28, lisse=40)
    chapeau(m, 9.6, 13.5, 13., 'Tuiles_Vert', 30, 1.6)
    with m.pose((0, 2.1, -6.85)): porte(m, 4., 6.6)                                     # devant la ceinture de bois
    for y, a in ((4.2, 75), (4.2, -75), (9.2, 30), (9.2, 150), (9.2, -120)):
        with m.pose((-np.sin(np.radians(a)) * (6.5 + .12 * (y > 5)), y, -np.cos(np.radians(a)) * (6.5 + .12 * (y > 5))), rot(0, a) @ rot(-8 * (y > 5))): fenetre(m, 2.4, 3.2, 'ciel' if y < 5 else None)      # en haut le mur s'évase : la fenêtre se penche avec lui
    boite(m, (4.4, 17.5, 1.5), (2.2, 8, 2.2), 'Pierre', r=.4, R=rot(0, 12, -3)); boite(m, (4.6, 21.6, 1.5), (2.9, .8, 2.9), 'Pierre', r=.3, R=rot(0, 12, -3))
    for i in range(2): boite(m, (0, 1.35 - i * .95, -8.3 - i * 1.25), (5.8 + i, 1.2, 2.4), 'Pierre', r=.35, fil=0)
def etal(m, coul):
    for x in (-5, 5):
        for z, h in ((-2.8, 8.2), (3, 10)): tube(m, [(x, -.6, z), (x * 1.01, h, z)], .34, 'Bois', n=7, k=2)
    boite(m, (0, 1.75, -1.6), (10.6, 3.2, 2.8), 'Bois', r=.4, fil=1); boite(m, (0, 3.55, -1.8), (11.8, .55, 3.8), 'Bois', r=.24, fil=0); boite(m, (0, 4.6, 3), (9.8, 8, .4), 'Bois', r=.15, fil=1); boite(m, (0, 6.1, 2.4), (9.4, .35, 1.8), 'Bois', r=.14, fil=0)
    n = 9
    for i in range(n):
        a, b = -6.3 + 12.6 * i / n, -6.3 + 12.6 * (i + 1) / n
        def fn(u, v): z = 4.4 - 9.4 * v; y = 10.6 - 2.1 * v - 1.5 * np.clip((v - .8) / .2, 0, 1)**1.6 - .35 * np.sin(np.pi * v) + .16 * np.sin(np.pi * u); return a + (b - a) * u, y - .55 * np.clip((v - .86) / .14, 0, 1) * np.sin(np.pi * u), np.where(v > .8, 4.4 - 9.4 * .8 - 1.5 * np.sin(np.clip((v - .8) / .2, 0, 1) * 1.3), z)
        nappe(m, lambda u, v: fn(1 - u, 1 - v), 2, 6, P(coul if i % 2 == 0 else 'ivoire'), ep=.1, lisse=70)
def panier(m, c, coul, r=1.):
    c = np.array(c, float); tour(m, [(r * .75, 0), (r, .75), (r * 1.06, .85), (r * .9, .8)], P('corde'), n=12, c=c)
    for i in range(7): a = i * 2.4; q = r * .24 * i**.5 * 1.1; boule(m, c + [np.cos(a) * q, .95 - i * .03, np.sin(a) * q], (.62, .62, .62), P(coul), det=1)
def etal_garni(coul, a, b, c):
    def f(m): etal(m, coul); panier(m, (-3.4, 3.8, -1.9), a); panier(m, (0, 3.8, -1.9), b); panier(m, (3.4, 3.8, -1.9), c); [tour(m, [(.35, 0), (.5, .4), (.42, .9), (.2, 1.1), (.24, 1.35)], P(q), n=9, c=(x, 6.25, 2.3), lisse=70) for x, q in ((-3.4, a), (-1.7, 'verre'), (0, c), (1.7, b), (3.4, 'cristal'))]
    return f
for i, (n, v) in enumerate(dict(Etal_Rouge=('rouge', 'orange', 'pousse', 'jaune'), Etal_Bleu=('bleu', 'ciel', 'corail', 'neige'), Etal_Violet=('violet', 'cristal', 'verre', 'rose'), Etal_Vert=('vert', 'rouge', 'jaune', 'pousse')).items()): KIT[n] = dict(f=etal_garni(*v), collision='Precis', graine=40 + i)
@objet('Precis', 45)
def Fontaine(m):
    tour(m, [(11.6, -.8), (11.6, .5), (10.9, .8), (10.4, 1.), (10.4, 2.6), (10.9, 2.9), (10.9, 3.4), (9.5, 3.4), (9.3, 3.), (9.3, 1.2), (0, 1.2)], 'Pierre', n=40, lisse=38); tour(m, [(9.35, 2.7), (0, 2.75)], P('ciel'), n=32)
    tour(m, [(2.6, 1.2), (1.5, 2.6), (1.25, 5), (2.2, 6.2), (5.2, 7.3), (5.5, 7.9), (4.8, 7.9), (4.4, 7.4), (0, 7.2)], 'Pierre', n=28, lisse=45); tour(m, [(4.6, 7.62), (0, 7.68)], P('ciel'), n=24)
    tour(m, [(1.2, 7.2), (.8, 8.6), (.75, 10.4), (1.4, 11.2), (2.7, 11.9), (2.8, 12.3), (2.3, 12.3), (0, 11.9)], 'Pierre', n=20, lisse=45); tour(m, [(2.35, 12.1), (0, 12.15)], P('ciel'), n=18)
    tour(m, [(.5, 12), (.45, 13.4), (.8, 13.8), (.2, 14.2)], P('or'), n=12); boule(m, (0, 15, 0), (1.7, 1.7, 1.7), P('lueur'), det=2)
    for a in np.arange(8) * np.pi / 4:                              # filets d'eau
        d = np.array([np.cos(a), 0, np.sin(a)]); tube(m, [d * 4.9 + [0, 7.9, 0], d * 6.1 + [0, 7.6, 0], d * 7. + [0, 5.2, 0], d * 7.3 + [0, 2.7, 0]], [.2, .26, .3, .42], P('neige'), n=5, k=3, bouts=False)
@objet('Precis', 46)
def Portail(m):
    """Arche d'arrivée : elle encadre le phare, sans jamais le couper."""
    for s in (-1, 1):
        tour(m, [(3., -2), (2.8, .8), (2.5, 2.4), (2., 2.8)], 'Pierre', n=16, c=(s * 13.5, 0, 0), lisse=45); tube(m, [(s * 13.5, 1, 0), (s * 13.9, 9, 0), (s * 13, 17, 0), (s * 10.4, 25, 0)], [1.5, 1.15, 1.05, .8], 'Ecorce', n=10, k=4)
        tube(m, [(s * 13.4, 13, 0), (s * 11, 18.6, 0), (s * 6.6, 25.2, 0)], [.7, .6, .5], 'Ecorce', n=7, k=4, bouts=False); lampion(m, (s * 10.2, 17.2, 0), 2.6)
    x = np.linspace(-1, 1, 9); tube(m, np.c_[x * 16.5, 23.4 + 2.2 * (1 - x**2) + .9 * np.abs(x)**6, x * 0], [.55, .85, .95, 1, 1.05, 1, .95, .85, .55], 'Ecorce', n=10, k=3)
    houppier(m, [(-13.4, 23.8, 0, 2.5), (13.2, 24, .3, 2.6), (-10.2, 26, 0, 1.8), (10, 26.2, 0, 1.7), (14.6, 20.8, 0, 1.6)], dens=1.6, bas=-1)
    for s in (-1, 1): houppier(m, [(s * 14.6, 1.6, -1.8, 1.9), (s * 12.2, 1.2, -2.2, 1.4)], dens=1.6, bas=-.1)

# ------------------------------------------------------------------ ouvrages
@objet('Precis', 50)
def Pont_Pierre(m):
    """32 studs le long de Z, 11 de large, dos d'âne doux. Origine = niveau des berges."""
    L, w = 34., 11.; Y = lambda z: 3.4 * (1 - (z / (L / 2))**2) ; A = lambda z: np.where(np.abs(z) < 10.5, -5 + 6.4 * np.sqrt(np.clip(1 - (z / 10.5)**2, 0, 1)), -7.)
    nappe(m, lambda u, v: ((v - .5) * w, Y((u - .5) * L) + .25 - .25 * (2 * v - 1)**2, (u - .5) * L), 16, 4, 'Pierre', dos=False)
    for s in (-1, 1): nappe(m, lambda u, v: (np.full_like(u, s * w / 2), A((u - .5) * L * s) + (Y((u - .5) * L * s) - A((u - .5) * L * s)) * v, -(u - .5) * L * s), 28, 3, 'Pierre', dos=False)
    nappe(m, lambda u, v: ((.5 - v) * w, A((u - .5) * L), (u - .5) * L), 28, 1, 'Pierre', dos=False)
    for s in (-1, 1):
        for i, z in enumerate(np.linspace(-15.6, 15.6, 13)): boite(m, (s * (w / 2 - .25), Y(z) + 1.1, z), (1.5, 2.7 if i % 6 else 4.2, 2.72), 'Pierre', r=.42, fil=1, R=rot(np.degrees(np.arctan(2 * 3.4 * z / (L / 2)**2))))
        for z in (-15.6, 0, 15.6): boule(m, (s * (w / 2 - .25), Y(z) + 3.9, z), (1.5, 1.5, 1.5), 'Pierre', det=1)
        for i in range(11): a = np.pi * (i + .5) / 11; boite(m, (s * (w / 2 + .05), -5 + 7. * np.sin(a), 11.1 * np.cos(a)), (.9, 1.7, 2.7), 'Pierre', r=.3, R=rot(np.degrees(np.arctan2(np.cos(a) * 7, np.sin(a) * 11.1))))
def planche(m, z, w, dz=2., t=0., y=0., R=None): boite(m, (m.r.normal(0, .12), y + m.r.normal(0, .05), z), (w + m.r.uniform(-.5, .5), .55, dz * .93), 'Bois', r=.18, fil=0, R=R if R is not None else rot(0, m.r.normal(0, 1.2), t))
@objet('Precis', 51)
def Pont_Casse(m):
    """Part vers -Z et s'arrête net : la suite reste à découvrir."""
    for i in range(12): planche(m, -1 - 2 * i, 8, y=.5 - .012 * (i - 1)**2, t=m.r.normal(0, 1.2) if i < 9 else m.r.uniform(-12, 12))
    boite(m, (1.4, -3, -25), (7, .55, 1.8), 'Bois', r=.18, fil=0, R=rot(58, 8, 20))
    for s in (-1, 1):
        tube(m, [(s * 3, -.2, 2), (s * 3, .1, -12), (s * 3, -1.4, -22.5)], .42, 'Bois', n=6, k=3)
        for z, h in ((.6, 4.6), (-8, 4.4), (-16, 4.), (-22, 2.2)): tube(m, [(s * 4.1, -12 if z < -2 else -3, z), (s * 4.15, h, z)], [.62, .48], 'Ecorce', n=8, k=1)
        tube(m, [(s * 4.1, 4.1, .6), (s * 4.1, 3., -3.6), (s * 4.1, 3.9, -8), (s * 4.1, 2.7, -12), (s * 4.1, 3.5, -16), (s * 4.1, 1.6, -19), (s * 4.1, 1.7, -22)], .16, P('corde'), n=5, k=4)
@objet('Precis', 52)
def Ponton(m):
    """Module de quai : 16 studs le long de Z, 9 de large. Origine = dessus des planches."""
    for i in range(8): planche(m, -7 + 2 * i, 9, y=-.28)
    for s in (-1, 1):
        tube(m, [(s * 3.2, -.95, -8), (s * 3.2, -.95, 8)], .5, 'Bois', n=6, k=1)
        for z in (-5.5, 5.5): tube(m, [(s * 4.5, -14, z), (s * 4.5, -4, z), (s * 4.45, 2, z)], [.85, .72, .62], 'Ecorce', n=9, k=2); tour(m, [(.7, .55), (.82, .7), (.82, 1.25), (.7, 1.4)], P('corde'), n=9, c=(s * 4.45, 0, z))
def coque(m, L, w, h, mat='Bois', ep=.35):
    S = lambda u: np.clip(1 - np.abs(2 * u - 1)**2.4, 0, 1)**.62; top = lambda u: h * (.92 + .5 * (2 * u - 1)**2 + .18 * (2 * u - 1).clip(0, 1)**2)
    def fn(u, v): a = (v - .5) * np.pi; ww = w / 2 * S(u) + .12; q = np.sign(np.sin(a)) * np.abs(np.sin(a))**.8; return -q * ww, top(u) - (top(u) + h * .1 * S(u)) * np.cos(a)**.62 * (S(u) * .9 + .1), -(u - .5) * L * (1 + .06 * np.sin(np.abs(a)))
    nappe(m, fn, 18, 10, mat, ep=ep, lisse=70, uv=lambda u, v: (v * 2.2, u * L / 8)); t = np.linspace(.0, 1, 13)
    for v in (0., 1.): tube(m, np.c_[fn(t, np.full(13, v))], .3 if L > 15 else .2, 'Bois', n=6, k=2)
    return top
@objet('Precis', 53)
def Barque(m):
    coque(m, 11, 4.6, 2.); [boite(m, (0, 1.35, z), (3.9 - abs(z) * .2, .3, 1.2), 'Bois', r=.12, fil=0) for z in (-2.2, 1.6)]
    for s in (-1, 1): tube(m, [(s * .6, 1.7, 2.5), (s * 3.9, 2.4, -1.5)], .13, 'Bois', n=5, k=1); boule(m, (s * 4.3, 2.5, -2.), (.95, .2, 1.7), 'Bois', det=1)
@objet('Precis', 54)
def Voilier(m):
    coque(m, 38, 12, 6.4, 'Bois', .5)
    nappe(m, lambda u, v: ((v - .5) * 11 * np.clip(1 - np.abs(2 * u - 1)**2.4, 0, 1)**.62, np.full_like(u, 4.7) + .4 * (2 * u - 1)**2, (u - .5) * 35.5), 14, 4, 'Bois', dos=False, uv=lambda u, v: (v * 1.4, u * 4.4))
    boite(m, (0, 6.4, 9.5), (7.4, 4, 8), 'Crepi_Creme', r=.6); boite(m, (0, 8.7, 9.5), (8.6, .7, 9.4), 'Bois', r=.3, fil=2)
    for s in (-1, 1):
        for z in (7.6, 11.4): boule(m, (s * 3.7, 6.6, z), (.5, 1.7, 1.7), P('lueur'), det=1)
    tube(m, [(0, 1, -1), (0, 20, -.6), (0, 44, 0)], [.85, .65, .25], 'Bois', n=9, k=2); tube(m, [(0, 11, -.6), (0, 10.4, 17)], .32, 'Bois', n=6, k=1); tube(m, [(0, 7., -17), (0, 10, -27)], [.5, .22], 'Bois', n=7, k=1)
    for i in range(5):                                             # grand-voile : laizes ivoire et rouge, gonflées
        a, b = i / 5, (i + 1) / 5
        def gv(u, v): t = a + (b - a) * v; l = 16 * (1 - t)**.85; z = u * l; return 4.6 * np.sin(np.pi * u**.8) * (1 - t)**.7 * np.sin(np.pi * (t * .8 + .12)), 12 + 30 * t - u * .4, z + .3
        nappe(m, gv, 8, 3, P('rouge' if i in (1, 3) else 'ivoire'), lisse=80)
    nappe(m, lambda u, v: (3.4 * np.sin(np.pi * u) * (1 - v)**.8, 9.8 + 26 * v + 1.6 * (1 - v) * (0 - u) + 1.4 * u, -25.5 * (1 - v) * (1 - u) - 1.2 * u - .6), 7, 8, P('ivoire'), lisse=80)
    tube(m, [(0, 38, -.3), (0, 10, -26.8)], .09, P('corde'), n=4, k=1, bouts=False)
    for s in (-1, 1): tube(m, [(0, 40, 0), (s * 5.6, 6.4, 1.5)], .09, P('corde'), n=4, k=1, bouts=False)
    nappe(m, lambda u, v: (.5 * np.sin(u * 7) * u, 41.5 + 2.4 * (v - .5) * (1 - u * .75) + 1.2, .2 + 5.5 * u), 8, 2, P('corail'), lisse=80)
    for z in (-10, -6.5): tour(m, [(.95, 0), (1.2, .8), (1.2, 1.7), (.95, 2.5), (0, 2.5)], 'Bois', n=12, c=(2.6, 4.7, z), lisse=60)

# ------------------------------------------------------------------ ruines
def bloc(m, c, t, R=None):
    """Pierre taillée puis usée par le vent : arêtes très rondes, faces un peu bombées."""
    def usure(V): q = V / (np.array(t) / 2); return V * (1 + .05 * (1 - np.roll(q, 1, 1)**2) * (1 - np.roll(q, 2, 1)**2)) + .06 * np.sin(V[:, [1, 2, 0]] * 1.7 + np.array(c))
    boite(m, c, t, 'Pierre_Claire', r=min(t) * .34, seg=1, R=R, forme=usure)
@objet('Precis', 60)
def Arche_Ruine(m):
    r = m.r; R = 12.
    for s in (-1, 1):
        for i in range(7): bloc(m, (s * R + r.normal(0, .12), 1.2 + i * 2.5, r.normal(0, .1)), (4.7 - i * .06, 2.44, 5.3), R=rot(0, r.normal(0, 2.4), r.normal(0, .8)))
        bloc(m, (s * R, 18.6, 0), (6., 1.5, 6.4)); bloc(m, (s * R, -.2, 0), (6.6, 1.9, 7.))
    n = 13
    for i in range(n):
        if i in (3, 4): continue                                    # deux pierres tombées : l'arche raconte son âge
        a = np.pi * (i + .5) / n; k = 1.35 if i == 6 else 1.; bloc(m, (np.cos(a) * R, 19.4 + np.sin(a) * R, 0), (4.7 * k, 2.95, 5.2 * k), R=rot(0, 0, np.degrees(a)) @ rot(r.normal(0, 1.), r.normal(0, 1.5), 0))
    bloc(m, (4.4, .7, -5.6), (4.6, 2.9, 5), R=rot(12, 34, 8)); bloc(m, (8.4, .5, -7.4), (4.4, 2.8, 4.6), R=rot(-8, -20, -6))
    houppier(m, [(-12.6, 21.4, -1, 2.), (-14, 18.8, 0, 1.6), (-10.4, 28.6, 0, 1.7), (13.4, 20.4, .8, 1.7), (-14.2, 1.2, -2., 1.9)], dens=1.6, bas=-1)
def colonne(m, h, casse):
    tour(m, [(2.7, -.8), (2.7, .8), (2.4, 1.), (2.5, 1.5), (2.1, 1.9)], 'Pierre_Claire', n=24, lisse=45)
    def cann(V, a): k = 1 - .055 * (np.cos(a * 10) * .5 + .5); V[..., 0] *= k; V[..., 2] *= k; return V
    def cas(V, a): V = cann(V, a); V[-1, :, 1] += np.sin(a * 1 + .6) * 1.5 + np.sin(a * 3) * .5; V[-2, :, 1] += np.sin(a * 1 + .6) * .8; return V
    t = np.linspace(0, 1, 6); tour(m, [(1.85 - .3 * s, 1.8 + (h - 1.8) * s) for s in t], 'Pierre_Claire', n=40, onde=cas if casse else cann, lisse=60)
    if casse: tour(m, [(1.55, 0), (0, .3)], 'Pierre_Claire', n=40, c=(0, h - .5, 0), onde=lambda V, a: V + np.stack([V[..., 0] * 0, (np.sin(a + .6) * 1.4) * (np.hypot(V[..., 0], V[..., 2]) / 1.55), V[..., 0] * 0], -1))
    else: tour(m, [(1.55, h - .1), (1.9, h + .3), (2.5, h + .9), (2.6, h + 1.5), (0, h + 1.5)], 'Pierre_Claire', n=24, lisse=45); bloc(m, (0, h + 1.9, 0), (5.4, 1., 5.4))
@objet('Coque', 61)
def Colonne(m): colonne(m, 15, False)
@objet('Coque', 62)
def Colonne_Cassee(m): colonne(m, 8.5, True); bloc(m, (3.4, .5, 1.5), (2.2, 1.6, 2), R=rot(10, 30, 14))
@objet('Precis', 63)
def Mur_Ruine(m):
    r = m.r
    for j, h in enumerate((7, 7, 6, 4, 3)):
        for i in range(h):
            a = np.radians(-28 + (i + (j % 2) * .5) * 8.6); bloc(m, (np.sin(a) * 26, 1.1 + j * 2.35, 26 - np.cos(a) * 26), (3.7 + r.uniform(-.2, .1), 2.3, 2.7 + r.uniform(-.2, .3)), R=rot(0, -np.degrees(a) + r.normal(0, 1.6), r.normal(0, .8)))
    houppier(m, [(-11, 10.8, 3, 1.7), (-9, 12, 2.4, 1.4), (6, 5.4, 1., 1.3)], dens=1.6, bas=-1)

# ------------------------------------------------------------------ mobilier
@objet('Coque', 70)
def Cloture_Ronde(m):
    """Un huitième de cercle de rayon 18 (les parcelles sont rondes). Origine = centre du cercle."""
    a = np.radians(np.linspace(0, 45, 5))
    for y in (1.4, 2.8): tube(m, np.c_[np.sin(a) * 18, y + np.sin(a * 8) * .08, np.cos(a) * 18], .24, 'Bois', n=6, k=2)
    for t in a[:4:2]: tube(m, [(np.sin(t) * 18, -.8, np.cos(t) * 18), (np.sin(t) * 18.05, 3.7, np.cos(t) * 18.05)], [.48, .4], 'Ecorce', n=8, k=1); boule(m, (np.sin(t) * 18.05, 3.75, np.cos(t) * 18.05), (.95, .6, .95), P('ivoire'), det=1)
@objet('Coque', 71)
def Cloture(m):
    for y in (1.4, 2.8): tube(m, [(-4.2, y, 0), (0, y - .12, .05), (4.2, y + .05, 0)], .24, 'Bois', n=6, k=2)
    for x in (-3.8, 0): tube(m, [(x, -.8, 0), (x, 3.7, 0)], [.48, .4], 'Ecorce', n=8, k=1); boule(m, (x, 3.75, 0), (.95, .6, .95), P('ivoire'), det=1)
@objet('Coque', 72)
def Lanterne(m):
    tour(m, [(1.05, -.6), (.95, .4), (.6, .8)], 'Pierre', n=12); tube(m, [(0, .4, 0), (0, 5, 0), (.1, 8.4, 0), (.9, 9.8, 0), (2.1, 9.7, 0)], [.36, .27, .24, .2, .12], 'Bois', n=6, k=3); c = np.array([2.1, 7.7, 0])
    tube(m, [c + [0, 2, 0], c + [0, 1.2, 0]], .07, P('fer'), n=4, k=1, bouts=False); tour(m, [(.95, 1.), (.5, 1.35), (.12, 1.6)], P('fer'), n=10, c=c); tour(m, [(.5, -.75), (.72, -.3), (.72, .5), (.6, 1.)], P('lueur'), n=10, c=c, lisse=80); tour(m, [(0, -.95), (.62, -.85), (.6, -.65)], P('fer'), n=10, c=c)
@objet('Coque', 73)
def Banc(m):
    for z in (-.55, .25, 1.05): boite(m, (0, 1.75, z), (7, .4, .72), 'Bois', r=.15, fil=0)
    for y in (2.9, 3.8): boite(m, (0, y, 1.55), (7, .7, .35), 'Bois', r=.14, fil=0, R=rot(-10))
    for x in (-2.7, 2.7): tube(m, [(x, -.3, -.7), (x, 1.5, -.5), (x, 1.5, 1.2), (x, 4.2, 1.8)], .24, 'Ecorce', n=6, k=3); tube(m, [(x, -.3, 1.6), (x, 1.5, 1.2)], .24, 'Ecorce', n=6, k=1)
@objet('Coque', 74)
def Panneau(m):
    tube(m, [(0, -.8, 0), (.1, 4, 0), (0, 8.4, 0)], [.42, .36, .3], 'Ecorce', n=8, k=2); boule(m, (0, 8.5, 0), (.9, .7, .9), P('or'), det=1)
    for y, a, c in ((7.2, 12, 'corail'), (5.5, 165, 'turquoise'), (3.8, -8, 'jaune')):
        with m.pose((0, y, 0), rot(0, a)):
            def pt(V): V = V.copy(); k = V[:, 0] > 1.9; V[k, 1] *= .25; return V
            boite(m, (1.4, 0, -.35), (4.9, 1.3, .35), 'Bois', r=.14, fil=0, forme=pt); boule(m, (-.7, 0, -.55), (.5, .5, .25), P(c), det=1)
@objet('Coque', 75)
def Tonneau(m):
    tour(m, [(1.05, 0), (1.35, .8), (1.45, 1.6), (1.35, 2.4), (1.05, 3.2), (.95, 3.2), (.95, 3.05), (0, 3.05)], 'Bois', n=16, lisse=45)
    for y, r in ((.55, 1.27), (2.65, 1.27), (1.6, 1.46)): tour(m, [(r, y - .16), (r + .07, y - .12), (r + .07, y + .12), (r, y + .16)], P('fer'), n=16)
@objet('Boite', 76)
def Caisse(m):
    boite(m, (0, 1.6, 0), (3, 3, 3), 'Bois', r=.16)
    for x in (-1.4, 1.4):
        for z in (-1.4, 1.4): boite(m, (x, 1.6, z), (.55, 3.3, .55), 'Bois', r=.14)
    for y in (2.95,):
        for s in (-1.42, 1.42): boite(m, (0, y, s), (3.1, .5, .5), 'Bois', r=.13, fil=0); boite(m, (s, y, 0), (.5, .5, 3.1), 'Bois', r=.13, fil=2)
@objet('Boite', 77)
def Coffre(m):
    boite(m, (0, 1.05, 0), (4.4, 2.2, 2.8), 'Bois', r=.25, fil=0); tour(m, [(0, -2.2), (1.4, -2.2), (1.4, 2.2), (0, 2.2)], 'Bois', n=14, a0=-90, a1=90, c=(0, 2.15, 0), R=np.array([[0, 1, 0], [0, 0, 1.], [1, 0, 0]]).T @ np.eye(3) if False else np.array([[0., 1, 0], [0, 0, 1], [1, 0, 0]]), lisse=40)
    for x in (-1.6, 1.6): boite(m, (x, 1.05, 0), (.5, 2.4, 3.), P('or'), r=.1); a = np.linspace(0, np.pi, 9); tube(m, np.c_[np.full(9, x), 2.15 + np.sin(a) * 1.44, np.cos(a) * 1.44], .2, P('or'), n=5, k=1)
    boite(m, (0, 2.1, -1.5), (.9, 1.1, .35), P('or'), r=.14); boule(m, (0, 1.95, -1.7), (.35, .35, .25), P('encre'), det=1)
@objet('Non', 78)
def Guirlande(m):
    """Fanions entre deux points distants de 24 studs, en X. Origine = la corde, au milieu."""
    x = np.linspace(-12, 12, 13); f = lambda x: -2.6 * (1 - (x / 12)**2); tube(m, np.c_[x, f(x), x * 0], .09, P('corde'), n=4, k=1, bouts=False)
    for i, c in enumerate(['corail', 'jaune', 'turquoise', 'rose', 'ciel', 'orange', 'pousse', 'corail', 'jaune', 'turquoise', 'rose']):
        q = -10.4 + i * 2.08; nappe(m, lambda u, v: (q + (u - .5) * 1.5 * (1 - v), f(q) - 1.9 * v, .22 * np.sin(v * 3) * (1 + 0 * u)), 2, 3, P(c), lisse=80)
@objet('Coque', 79)
def Mat_Fanions(m): tour(m, [(1.2, -.6), (1.1, .5), (.6, .9)], 'Pierre', n=12); tube(m, [(0, 0, 0), (0, 13.5, 0)], [.42, .3], 'Bois', n=8, k=1); boule(m, (0, 13.9, 0), (1, 1, 1), P('or'), det=1)
@objet('Coque', 80)
def Pot_Fleurs(m):
    tour(m, [(.85, 0), (1.25, 1.5), (1.45, 1.7), (1.45, 2.05), (1.15, 2.05), (0, 1.9)], P('cuivre'), n=14, lisse=45)
    houppier(m, [(0, 2.7, 0, 1.25)], dens=1.8, bas=-.2)
    for i in range(6): a = i * 2.4; boule(m, (np.cos(a) * .9, 3.1 + (i % 3) * .25, np.sin(a) * .9), (.55, .45, .55), P(('rose', 'jaune', 'corail')[i % 3]), det=1)
@objet('Precis', 81)
def Puits(m):
    tour(m, [(3.2, -.8), (3.1, .4), (2.9, 2.6), (3.2, 2.9), (3.2, 3.4), (2.3, 3.4), (2.2, .8), (0, .8)], 'Pierre', n=24, lisse=40)
    for s in (-1, 1): tube(m, [(s * 2.7, 2.6, 0), (s * 2.7, 8.4, 0)], .32, 'Bois', n=7, k=1)
    tube(m, [(-3.1, 6.4, 0), (3.1, 6.4, 0)], .28, 'Bois', n=7, k=1); tube(m, [(0, 6.2, 0), (0, 3.9, 0)], .08, P('corde'), n=4, k=1, bouts=False); tour(m, [(.5, 0), (.7, 1.1), (.55, 1.05), (0, .4)], 'Bois', n=10, c=(0, 3., 0))
    with m.pose((0, 0, 0), None): pignon(m, 5.6, 5.6, 8.4, 3.4, 'Tuiles_Ocre', ep=.4, deb=.7, creux=.3)
# --- eau vive : la chute est un volume opaque, fermé sur les côtés et sur le dessus. On ne voit jamais l'envers d'une feuille d'eau.
CHUTES = dict(                                                            # courbe de Bézier (z, y) : la trajectoire d'une eau qui tombe
    Cascade=dict(c=((7, 32.2), (.2, 32.2), (-.6, 16), (-1.2, -.9)), entree=((12.5, 30.4), (10, 31.8)), l=(6.3, 7.4), rangs=13, prof=([0, 13, 18, 27, 31, 32.3], [7, 8, 8.4, 7.4, 6, 5]), filets=((-3.2, 3.2, 3.7, .74), (0, 3.6, 4.2, .9), (3.2, 3.2, 3.7, .81)), tuile=26),
    Cascade_Basse=dict(c=((5, 8.2), (.6, 8.2), (-.3, 5), (-.8, -.9)), entree=((10, 6.6), (7.6, 7.85)), l=(9.4, 10), rangs=8, prof=([0, 8.3], [6, 4.2]), filets=((-5.2, 3.2, 3.4, .5), (0, 3.4, 3.6, .6), (5.2, 3.2, 3.4, .54)), tuile=22))
def bezier(c, t): a, b, d, e = (np.array(p, float) for p in c); t = np.asarray(t, float)[..., None]; return a * (1 - t)**3 + 3 * b * t * (1 - t)**2 + 3 * d * t**2 * (1 - t) + e * t**3
def bosse_eau(x, w): return .42 * np.sin(x * 1.25 + 1.1 * np.sin(w * 4)) + .24 * np.sin(x * 2.5 + 1.7 - w * 3)
def chute_eau(m, q):
    """L'eau arrive de +Z, passe la lèvre et tombe vers -Z. Origine = pied de la chute."""
    haut = q['c'][0][1]; t = np.linspace(0, 1, q['rangs'])**1.15; C = np.vstack([q['entree'], bezier(q['c'], t)]); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); dedans = np.c_[-d[:, 1], d[:, 0]]; dedans *= np.sign(dedans[:, :1] - dedans[:, 1:2])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; h = np.maximum(0, haut - C[:, 1]); temps = np.where(h > .05, np.sqrt(h) * .52, 0) + s * .022      # l'eau accélère : la texture s'étire vers le bas
    prof = np.interp(C[:, 1], *q['prof']); nu0 = int(q['l'][0] * 2.4) | 1; u = np.r_[-1, -1, np.sin(np.linspace(-1, 1, nu0) * np.pi / 2), 1, 1]; cote = np.r_[1, .4, np.zeros(nu0), .4, 1]; V = []
    for i in range(len(C)):
        w = i / (len(C) - 1); L = q['l'][0] + (q['l'][1] - q['l'][0]) * w**1.6; k = np.clip((haut - C[i, 1]) / 6, .1, 1); b = (1.05 * (1 - np.abs(u)**4) + bosse_eau(u * q['l'][0], w) * (1 - np.abs(u)**6)) * k
        p = C[i] - dedans[i] * b[:, None] + dedans[i] * (cote * prof[i])[:, None]; V.append(np.c_[u * L * (1 - .03 * cote), p[:, 1], p[:, 0]])
    V = np.array(V); nv, nu = V.shape[:2]; lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[nv // 2], axis=0), axis=1))] / 13; T = np.stack(np.broadcast_arrays(lu[None], -temps[:, None]), -1)
    i = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).ravel(); F = np.c_[i, i + nu, i + nu + 1, i + 1]; P0 = V.reshape(-1, 3)[F]; n = np.cross(P0[:, 1] - P0[:, 0], P0[:, 3] - P0[:, 0])
    if n[len(n) // 2][2] > 0: F = F[:, ::-1]
    m.add(V.reshape(-1, 3), F, T.reshape(-1, 2)[F], 'Chute', lisse=80)
def voiles():
    """Les filets animés : la même courbe que la chute, un demi-stud devant. Lu par l'Assembleur et par les aperçus."""
    out = {}
    for nom, q in CHUTES.items():
        P = [np.array(p, float) for p in q['c']]; t0 = .2; a, b, c = (P[i] + (P[i + 1] - P[i]) * t0 for i in range(3)); d, e = a + (b - a) * t0, b + (c - b) * t0; S = [d + (e - d) * t0, e, c, P[3]]; out[nom] = []
        for x, l0, l1, v in q['filets']:
            r = abs(x) / q['l'][0]; av = 1.05 * (1 - (r + .2)**4) + .4 if r else 1.45; Q = [S[i] + av * k * np.array(n) for i, (k, n) in enumerate(((.45, (-.45, .9)), (.8, (-.9, .45)), (1, (-1, .1)), (1, (-1, 0))))]; ta, tb = Q[1] - Q[0], Q[3] - Q[2]; la, lb = np.linalg.norm(ta), np.linalg.norm(tb)
            r3 = lambda v: [round(float(n), 3) for n in v]; out[nom].append(dict(a=r3((x, Q[0][1], Q[0][0])), ta=r3((0, ta[1] / la, ta[0] / la)), ca=round(float(la), 2), b=r3((x * q['l'][1] / q['l'][0], Q[3][1], Q[3][0])), tb=r3((0, tb[1] / lb, tb[0] / lb)), cb=round(float(lb), 2), l0=l0, l1=l1, v=v, tuile=q['tuile']))
    return out
@objet('Non', 82)
def Cascade(m): chute_eau(m, CHUTES['Cascade'])
@objet('Non', 84)
def Cascade_Basse(m): chute_eau(m, CHUTES['Cascade_Basse'])
@objet('Non', 83)
def Nuage_Ecume(m):
    """Le pied de la chute : un bourrelet d'écume bosselé, puis deux ronds ébréchés. Tout est opaque."""
    for i, x in enumerate(np.linspace(-7.4, 7.4, 9)): e = (1.7 + .5 * np.cos(i * 2.1)) * (1.25 - abs(x) / 16); boule(m, (x, .1 + .12 * (i % 2), -.2 - .035 * x * x + .35 * np.sin(i * 1.7)), (e * 2.1, e * .85, e * 1.7), P('neige'), det=2 if i in (3, 4, 5) else 1, bosse=.12, graine=i)
    for i in range(9): a = np.radians(8 + i * 20.5 + 5 * np.sin(i * 3)); r = 5.2 + .9 * np.sin(i * 2.3); e = 1.05 + .4 * np.sin(i * 1.3 + 1); boule(m, (np.cos(a) * r * 1.5, -.06, np.sin(a) * r * .82 + .4), (e * 2.2, e * .3, e * 1.5), P('neige'), det=1, bosse=.16, graine=20 + i)
    for r, a0, a1, l, g in ((8.4, 12, 74, .7, 1), (8.8, 88, 128, .6, 2), (8.3, 138, 170, .7, 3), (11.6, 30, 62, .5, 4), (12, 78, 112, .55, 5), (11.4, 124, 150, .5, 6)):
        a = np.radians(np.linspace(a0, a1, 14)); q = np.random.default_rng(g); w = l * np.sin(np.linspace(0, np.pi, 14))**.6 * (1 + .3 * np.sin(np.arange(14) * .7 + g)); N = nrm(np.c_[np.cos(a) / 1.45, np.sin(a) / .85]); L = np.c_[np.cos(a) * r * 1.45, np.sin(a) * r * .85]
        f = lambda o, y: np.c_[L[:, 0] + N[:, 0] * o, np.broadcast_to(y, 14), L[:, 1] + N[:, 1] * o]; V = np.vstack([f(-w, -.12), f(w * 0, -.1 + .34 * np.sin(np.linspace(0, np.pi, 14))**.5), f(w, -.12)]); j = np.arange(13); F = np.vstack([np.c_[j + k * 14, j + 1 + k * 14, j + 1 + (k + 1) * 14, j + (k + 1) * 14] for k in (0, 1)]); plat(m, V, F)
def plat(m, V, F, N=None):
    """Écume posée sur l'eau : faces tournées vers le ciel."""
    P0 = V[F]; n = np.cross(P0[:, 2] - P0[:, 0], P0[:, 3] - P0[:, 1])[:, 1]; F = np.where((n < 0)[:, None], F[:, ::-1], F); m.add(V, F, np.zeros((len(F), 4, 2)), P('neige'), N=(np.tile([0., 1, 0], (len(V), 1)) if N is None else N)[F])
def _rives():
    import rives
    try: R = rives.toutes()
    except FileNotFoundError: return                                     # terrain pas encore calculé : lancer terrain.py d'abord
    for nom, (G, c, _) in R.items(): KIT[nom] = dict(f=lambda m, G=G: [plat(m, V, F, N) for V, F, N in G], collision='Non', graine=0)
_rives()

ECHANTILLONS = ['Herbe', 'SolForet', 'Sable', 'Roche', 'Sentier', 'Paves', 'Eau', 'Ecume', 'Brume']   # boules témoins : elles transportent les textures du terrain, puis les images des effets d'eau
def construire(nom):
    k = KIT[nom]; m = Modele(k['graine']); k['f'](m); return m
