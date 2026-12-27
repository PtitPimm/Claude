"""Famille A, style « couloir » (Steal An Egg) : petits familiers en blocs chanfreines, gardiens lisses, tenons partout.
Creatures originales. Chaque fonction renvoie un Builder pose au sol (z = 0), tourne vers +Y."""
import math
from mathutils import Vector, Matrix, Euler
from studkit import Builder, STUD, PLAIN, GLOW, shade

K, W = "#17171c", "#ffffff"


def T(x, y, z, rx=0, ry=0, rz=0):
    return Matrix.Translation((x, y, z)) @ Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix().to_4x4()


def eye(b, x, y, z, s=1.0, iris="#5fc8ff", rot=0):
    """oeil carre noir, reflet blanc en haut, reflet colore en bas : la signature des familiers"""
    b.box((x, y, z), (.75 * s, .16, 1.15 * s), K, (0, 0, rot), .05, PLAIN)
    b.box((x - .12 * s, y + .07, z + .28 * s), (.34 * s, .12, .36 * s), W, (0, 0, rot), 0, PLAIN)
    b.box((x + .16 * s, y + .07, z - .34 * s), (.24 * s, .12, .22 * s), iris, (0, 0, rot), 0, PLAIN)


def poule():
    b = Builder("Poule"); c, d, r, y = "#c9743a", "#8d4524", "#e02a2a", "#f7b52c"
    b.box((0, -.6, 3.4), (4, 5, 3.4), c, ch=.35); b.box((0, -.2, 1.75), (3, 3.6, .8), "#f3dcb4", ch=.2)
    b.box((0, 1.5, 5.6), (3, 3, 4.4), "#f3dcb4", ch=.35); b.box((0, 1.5, 7.3), (3.05, 3.05, 1.2), c, ch=.3)
    b.box((0, 3.35, 5.9), (1.5, 1.2, .8), y, ch=.18); b.box((0, 3.25, 5.3), (1.1, .9, .5), shade(y, .8), ch=.12); b.box((0, 3.1, 4.6), (.7, .6, 1), r, ch=.15)
    for i, (yy, h) in enumerate(((2.3, 1.1), (1.4, 1.6), (.5, 1.2))): b.box((0, yy, 7.8 + h / 2), (.7, .9, h), r, ch=.15)
    for x in (-.85, .85): eye(b, x, 3.02, 6.75, .85)
    def side():
        b.box((2.25, -.8, 3.6), (.7, 3.6, 2.4), d, ch=.2); b.box((2.35, -1.9, 3.1), (.7, 2.2, 1.6), shade(d, .8), ch=.2)
        b.box((.95, -.4, .85), (.5, .5, 1.5), y, mat=PLAIN); b.box((.95, .05, .18), (1.3, 1.6, .36), y, ch=.1, mat=PLAIN)
    b.mirror_x(side)
    for i, (rx, h, col) in enumerate(((-55, 2.4, d), (-35, 3, "#1f7f78"), (-15, 2.6, "#2fa79a"))): b.box((0, -3.3 + i * .35, 4.8 + i * .45), (1.4, .7, h), col, (-rx, 0, 0), .2)
    return b


def renard():
    b = Builder("Renard"); o, w, k = "#f26a1b", "#fff4e6", "#3a2430"
    b.box((0, -.8, 3), (3, 5.4, 2.8), o, ch=.35); b.box((0, 1.6, 2.9), (2.4, 1.2, 2.4), w, ch=.3)
    b.box((0, 2.3, 5.6), (4.4, 3.4, 3.4), o, ch=.45); b.box((0, 4.3, 4.85), (1.8, 1.8, 1.4), w, ch=.3); b.box((0, 5.2, 5.35), (.8, .5, .6), k, ch=.12, mat=PLAIN)
    for x in (-1, 1): eye(b, x * 1.2, 4.03, 6, 1, "#7be07b")
    def side():
        b.box((1.75, 3.2, 4.6), (1.2, 1.6, 1.5), w, (0, 0, 0), .3)
        b.prism([(-.95, 0), (.95, 0), (.55, 2.5)], 1, o, T(1.35, 2.2, 7.1, 0, 8, 0)); b.prism([(-.5, .1), (.5, .1), (.3, 1.6)], .3, k, T(1.38, 2.72, 7.1, 0, 8, 0), PLAIN)
        for y in (.9, -2.6): b.box((.95, y, 1.7), (1.05, 1.15, 1.6), o, ch=.18); b.box((.95, y + .06, .6), (1.15, 1.3, 1.2), k, ch=.18)
    b.mirror_x(side)
    L = b.loft([((0, -3.2, 3.6), .9, .9), ((0, -4.4, 4.3), 1.9, 1.9), ((0, -5.6, 5.6), 2.6, 2.6), ((0, -6.2, 7.2), 2.3, 2.3), ((0, -6, 8.6), 1.4, 1.4), ((0, -5.4, 9.5), .3, .3)], lambda u, a: w if u > .62 else o, n=8, p=3.2)
    return b


def ourson():
    b = Builder("Ourson"); c, l, k = "#7a4a2b", "#d9a96c", K
    b.box((0, -.6, 3.2), (4.2, 5, 3.8), c, ch=.5); b.box((0, 1.95, 3), (2.8, .4, 2.6), l, ch=.15)
    b.box((0, 1.7, 6.4), (4.8, 4, 4), c, ch=.55); b.box((0, 4, 5.6), (2.4, 1.2, 1.8), l, ch=.3); b.box((0, 4.62, 6.15), (1, .4, .7), k, ch=.12, mat=PLAIN); b.box((0, 4.62, 5.35), (.16, .1, .8), k, mat=PLAIN)
    for x in (-1, 1): eye(b, x * 1.45, 3.73, 6.9, .95, "#ffb347")
    def side():
        b.loft([((1.85, 1.2, 8.7), 2, 2), ((1.85, 2.1, 8.7), 2, 2)], c, n=12, p=2.2); b.loft([((1.85, 2.05, 8.7), 1.2, 1.2), ((1.85, 2.25, 8.7), 1.2, 1.2)], l, n=12, p=2.2, mat=PLAIN)
        for y in (1, -2.2):
            b.box((1.25, y, 1), (1.6, 1.8, 2), shade(c, .88), ch=.3)
            for i in (-1, 0, 1): b.box((1.25 + i * .45, y + .92, .3), (.26, .3, .4), W, mat=PLAIN)
    b.mirror_x(side); b.box((0, -3.3, 4.2), (1.2, .8, 1.2), l, ch=.3); return b


def grenouille():
    b = Builder("Grenouille"); g, l, k = "#3fbf3a", "#e9f58f", K
    b.box((0, -.4, 2), (5, 5, 2.6), g, ch=.5); b.box((0, 1, 1.4), (4.2, 2.6, 1.6), l, ch=.35); b.box((0, 1.2, 3.6), (5.4, 3.8, 1.6), g, ch=.45)
    b.box((0, 3.12, 3.2), (4.2, .12, .22), "#1d6b26", mat=PLAIN); b.box((0, 3.3, 2.75), (1.2, .5, .5), "#ff7fa5", ch=.12, mat=PLAIN)
    def side():
        b.box((1.65, 1.5, 5), (1.9, 1.8, 1.8), g, ch=.4); b.box((1.65, 2.45, 5.1), (1.4, .2, 1.3), W, ch=.08, mat=PLAIN); b.box((1.55, 2.58, 5.05), (.7, .14, .95), k, ch=.05, mat=PLAIN); b.box((1.4, 2.68, 5.3), (.26, .08, .28), W, mat=PLAIN)
        b.box((2.7, -1.6, 1.5), (1.6, 3, 2.4), shade(g, .85), (0, 0, -12), .4); b.box((3.1, .2, .3), (1.9, 2.4, .6), "#f2a52b", ch=.2); b.box((1.9, 2.4, .9), (1, 1, 1.5), shade(g, .85), ch=.2); b.box((2, 2.9, .22), (1.5, 1.5, .44), "#f2a52b", ch=.15)
        for y, z, s in ((-1.6, 3.35, .9), (-.4, 3.38, .6)): b.box((1.2, y, z), (s, s, .2), "#1d8a2a", ch=.08)
    b.mirror_x(side); return b


def poulpe():
    b = Builder("Poulpe"); c, d, l = "#a13be0", "#6b1fae", "#ffb3f0"
    L = b.loft([((0, 0, 3.6), 6, 5.4), ((0, 0, 4.6), 7.6, 6.8), ((0, -.2, 6.2), 8, 7.4), ((0, -.6, 8.6), 9.2, 8.6), ((0, -1.4, 11.2), 9, 8.6), ((0, -2.4, 13.4), 7, 6.6), ((0, -3.2, 14.6), 3, 3)], c, n=12, p=2.6)
    for a, u in ((-90, .62), (-55, .74), (-125, .74), (-90, .86), (-20, .6), (-160, .6), (180 - 90, .75), (55, .66), (125, .66)):
        p = L.at(u, a, .02); q = L.at(u, a, .5); d0 = (q - p).normalized(); M = Matrix.Translation(p) @ d0.to_track_quat("Y", "Z").to_matrix().to_4x4(); keep = b.M; b.M = keep @ M
        b.box((0, 0, 0), (1.7 if u > .7 else 2.1, .5, 1.7 if u > .7 else 2.1), d, (0, 45, 0), .2); b.M = keep
    def side():
        b.box((1.7, 3.55, 5.9), (1.9, .5, 1.7), W, (-6, 0, -14), .15, PLAIN); b.box((1.5, 3.86, 5.75), (.8, .2, 1.25), K, (-6, 0, -14), .08, PLAIN); b.box((1.32, 3.98, 6.1), (.3, .1, .32), W, (-6, 0, -14), 0, PLAIN)
        b.box((1.7, 3.72, 6.95), (2.4, .7, .7), d, (-6, 18, -14), .15)
        for i, ang in enumerate((18, 55, 95, 140)):
            A = math.radians(90 - ang); r = lambda s: (math.cos(A) * s, math.sin(A) * s); S = []
            for j, (s, z, w) in enumerate(((1.8, 3.6, 2.5), (3.8, 2.7, 2.3), (6, 1.3, 2), (8.2, .85, 1.7), (10.2, 1.1, 1.3), (11.6, 2.2, .95), (11.9, 3.6, .55), (11.2, 4.5, .2))):
                x, y = r(s); wob = math.sin(j * 1.1 + i) * .7; S.append(((x - math.sin(A) * wob, y + math.cos(A) * wob, z), w, w))
            b.loft(S, c, n=8, p=2.6)
    b.mirror_x(side); return b


def mammouth():
    b = Builder("Mammouth"); c, d, l, iv = "#7b4b34", "#54301f", "#a9714b", "#fff3d6"
    L = b.loft([((0, -7.6, 7.2), 5, 5), ((0, -6.6, 7.6), 8, 8), ((0, -3, 8.6), 9.6, 10), ((0, .8, 9.6), 9.8, 11), ((0, 3, 9.8), 8.4, 9.6)], lambda u, a: d if 215 < a < 325 else c, n=12, p=3)
    b.loft([((0, 1.6, 11.6), 7, 7), ((0, 3.4, 12), 7.8, 8.2), ((0, 5.8, 11.8), 7.4, 7.6), ((0, 7.2, 11.2), 5.4, 5.6)], c, n=12, p=3)
    b.loft([((0, 1.8, 15), 4.6, 3), ((0, 3.8, 16.2), 4.8, 3.6), ((0, 5.8, 15), 4.2, 2.6)], d, n=8, p=2.8)
    b.loft([((0, 6.6, 10.6), 3.6, 3.6), ((0, 8.4, 9.2), 3, 3), ((0, 9.3, 7), 2.5, 2.5), ((0, 9.4, 4.8), 2.1, 2.1), ((0, 9.9, 3), 1.8, 1.8), ((0, 11.2, 2.2), 1.6, 1.6), ((0, 12.3, 2.9), 1.3, 1.3)], lambda u, a: shade(c, .9) if int(u * 14) % 2 else c, n=8, p=2.8)
    def zig(w, n, h): return [(-w / 2, 0), (w / 2, 0)] + [(w / 2 - w * (i + .5) / n, -h * (1 if i % 2 == 0 else .55)) for i in range(n)]
    def side():
        b.prism(zig(8.6, 6, 2.8), 1.2, d, T(4.1, -2.6, 6.9, 0, 0, 90)); b.prism(zig(8, 5, 2), 1.2, l, T(4.35, -2.4, 8.1, 0, 0, 90))
        for y in (1.6, -5.2):
            b.box((2.9, y, 2.8), (3.1, 3.2, 5.6), c, ch=.45, taper=(1.08, 1.08)); b.box((2.9, y + .1, .5), (3.5, 3.6, 1), d, ch=.25)
            for i in (-1, 0, 1): b.box((2.9 + i * 1, y + 1.85, .4), (.75, .3, .7), iv, ch=.08, mat=PLAIN)
        b.horn([(2.2, 7, 9.4), (3.1, 8.9, 7.8), (3.7, 11.2, 7), (3.5, 13.2, 7.6), (2.5, 14.4, 9.2), (1.5, 14.6, 10.6)], .85, iv, n=8, r1=.12, mat=STUD)
        b.prism([(0, 1.7), (1.6, 2.1), (2.9, .8), (2.7, -1.2), (1.3, -2.3), (0, -1.3)], .7, c, T(3.5, 4, 12, 0, 0, -28)); b.prism([(.4, 1), (1.4, 1.3), (2.2, .4), (2, -.8), (1.2, -1.4), (.4, -.8)], .2, l, T(3.68, 4.35, 12, 0, 0, -28), PLAIN)
        b.box((3.3, 6.65, 12.2), (1.3, .5, 1.6), K, (0, 0, -52), .06, PLAIN); b.box((3.36, 6.98, 12.55), (.46, .3, .5), W, (0, 0, -52), 0, PLAIN); b.box((3.2, 6.7, 13.5), (2.4, .9, .7), d, (0, -12, -52), .15)
    b.mirror_x(side); b.loft([((0, -8, 8), .9, .9), ((0, -9.2, 6.6), .7, .7), ((0, -9.6, 5), .6, .6), ((0, -9.7, 4), 1.3, 1.3), ((0, -9.7, 3), .3, .3)], d, n=6); return b


def trex(dort=True):
    """Gardien : grand dinosaure couche, long de ~40 studs. Rayures posees en ruban, dents dehors, oeil ferme."""
    b = Builder("TRex_dormeur" if dort else "TRex"); c, s, l, t = "#1fa38a", "#16405c", "#fbeecb", "#ffffff"
    belly = lambda u, a: l if 222 < a < 318 else c
    L = b.loft([((0, -23, 1.6), 1, 1), ((-2.6, -19.6, 1.9), 2.6, 2.6), ((-3.4, -15.4, 2.9), 4.6, 4.8), ((-2, -11, 4.2), 7, 7.6), ((0, -6, 5.6), 9.6, 10.8), ((0, -.6, 6), 10.6, 11.8), ((0, 4.6, 5.8), 9.2, 10.2), ((0, 8.4, 5.6), 7.6, 8.4), ((0, 11, 5.4), 7, 7.6)], belly, n=14, p=2.7)
    H = b.loft([((0, 9.6, 6), 7.4, 7.2), ((0, 12, 6.7), 9, 8), ((0, 15, 6.7), 9, 7.6), ((0, 18, 6), 7.8, 5.8), ((0, 21, 5.3), 6.8, 4.5), ((0, 23.4, 5), 5.6, 3.6), ((0, 24.3, 4.9), 3.6, 2.2)], lambda u, a: s if 60 < a < 120 and u > .28 else c, n=14, p=3)
    b.loft([((0, 10, 2.6), 6.4, 4.2), ((0, 13, 2), 7.8, 3.8), ((0, 17, 1.7), 7.2, 3.2), ((0, 21, 1.6), 6, 2.8), ((0, 23, 1.7), 4, 2)], lambda u, a: l if a > 180 else c, n=12, p=3)
    b.loft([((0, 13, 3.5), 6.6, 1.6), ((0, 18, 3.1), 6.4, 1.4), ((0, 22.6, 3), 4.6, 1.2)], "#7d1f35", n=8, mat=PLAIN, p=4)
    for i, u in enumerate((.18, .26, .34, .42, .5, .58, .66, .74, .82, .9)): 
        big = 34 if i % 2 else 12
        b.stripe(L, u, 90 - 8, big, 1.15, s, .1); b.stripe(L, u, 90 + 8, 180 - big, 1.15, s, .1)
    for u in (.36, .5): b.stripe(H, u, 60, -8, .85, s, .1, .05); b.stripe(H, u, 120, 188, .85, s, .1, .05)
    for i in range(9):
        y = -13 + i * 2.7; p = L.at(.24 + i * .083, 90); h = 1.5 + 1.1 * math.sin(math.pi * i / 8)
        b.prism([(-.95, -.3), (.95, -.3), (-.35, h)], .8, s, T(p.x, p.y, p.z, 0, 0, 90))
    def side():
        for i in range(8):                      # dents, en haut et en bas
            y = 14.2 + i * 1.28; w = 4.05 - max(0, i - 2) * .27; b.prism([(-.52, .3), (.52, .3), (0, -1.5 + i * .05)], .6, t, T(w, y, 4.1 - i * .07, 0, 0, 90), PLAIN)
            if i % 2 == 0: b.prism([(-.45, -.3), (.45, -.3), (0, 1.1)], .5, t, T(w - .45, y + .64, 2.6, 0, 0, 90), PLAIN)
        b.box((3.9, 14.2, 9.6), (2.2, 4.6, 1.3), s, (0, 14, -9), .35); b.horn([(3.7, 12.4, 10), (4.1, 11.3, 11.6), (4, 10, 12.8)], .8, s, 6, .05, STUD)
        if dort: b.box((4.52, 14.6, 7.7), (.3, 2, 1.1), s, (0, 4, 0), .1, PLAIN); b.box((4.64, 14.7, 7.32), (.22, 1.7, .34), "#0d1b28", (0, 4, 0), .06, PLAIN)
        else: b.box((4.5, 14.8, 7.9), (.2, 1.4, 1.5), K, ch=.05, mat=PLAIN); b.box((4.6, 15.05, 8.2), (.1, .45, .45), W, mat=PLAIN)
        b.box((1.3, 23.9, 5.9), (.7, .5, .5), "#0d1b28", (0, 0, 0), .1, PLAIN)
        TH = b.loft([((4.4, -8.6, 5.2), 2.4, 3), ((5.2, -6.8, 5.4), 3.4, 6.6), ((5.6, -4, 5), 3.8, 8), ((5.6, -1.2, 3.8), 3.4, 6.4), ((5.4, .8, 2.6), 2.8, 4)], c, n=10, p=2.8)
        for u in (.34, .52, .7): b.stripe(TH, u, 62, -30, .8, s, .1, .06)
        b.box((5.8, 1.4, .95), (3, 6.4, 1.9), c, ch=.45)
        for i in (-1, 0, 1): b.horn([(5.8 + i * .95, 4.2, .9), (5.8 + i, 5.4, .8), (5.8 + i, 6.2, .15)], .5, t, 6)
        A = b.loft([((4, 7, 4.4), 1.8, 2), ((5, 8.2, 3), 1.6, 1.8), ((5.4, 9.8, 1.7), 1.4, 1.4), ((5.3, 11, .9), 1.5, 1.2)], c, n=8, p=2.8)
        for i in (-1, 1): b.horn([(5.3 + i * .4, 11.4, .8), (5.3 + i * .5, 12.2, .7), (5.3 + i * .5, 12.7, .1)], .32, t, 6)
    b.mirror_x(side); return b


def drake():
    """Gardien de lave : roche noire, veines lumineuses, criniere et queue en feu."""
    b = Builder("Drake_de_lave"); c, d, g, l = "#2d2c3a", "#1b1a24", "#ff5a1f", "#8e8797"
    belly = lambda u, a: l if 230 < a < 310 else c
    L = b.loft([((0, -8.6, 8), 3.6, 3.6), ((0, -6.6, 8.2), 7, 7), ((0, -2.6, 8.6), 8.4, 8.4), ((0, 1.6, 9.4), 9, 9.6), ((0, 4.4, 10.6), 7.4, 8.2)], belly, n=10, p=2.8)
    N = b.loft([((0, 3, 11), 6.4, 7), ((0, 5.4, 13.6), 5.2, 5.6), ((0, 6.6, 16.6), 4.6, 4.8), ((0, 7.4, 19), 4.6, 4.4)], lambda u, a: l if 230 < a < 310 else c, n=10, p=2.8)
    b.loft([((0, 5.4, 19.8), 4.6, 4.4), ((0, 7.6, 20.6), 6.2, 5.2), ((0, 10, 20.2), 5.8, 4.4), ((0, 12.6, 19.4), 4.4, 3), ((0, 14.4, 19.1), 3.4, 2.2)], c, n=10, p=3)
    b.loft([((0, 7.4, 17.9), 4.4, 2), ((0, 10.4, 17.2), 4.4, 1.7), ((0, 13.6, 16.8), 2.8, 1.3)], d, n=8, p=3); b.loft([((0, 8.6, 18.4), 3.8, .9), ((0, 13.4, 17.7), 2.4, .7)], g, n=8, mat=GLOW, p=4)
    TL = b.loft([((0, -7.6, 8.2), 4, 4), ((0, -10.6, 7.2), 3.4, 3.4), ((0, -13.8, 6.8), 2.7, 2.7), ((0, -16.8, 8), 2.1, 2.1), ((0, -18.6, 10.6), 1.6, 1.6), ((0, -19, 13), 1.2, 1.2)], c, n=8, p=2.8)
    for i, (u, w) in enumerate(((.14, 1), (.32, 1.2), (.5, 1.2), (.68, 1.2), (.86, 1))):
        for sg in (1, -1): b.stripe(L, u, 90 - sg * 34, 90 - sg * 100, .42, g, .09, .07 * (1 if i % 2 else -1), GLOW)
    for k, (y, z, s, t) in enumerate(((8.8, 23, 2.6, 24), (6.8, 23, 3.4, 34), (5, 21.4, 3.4, 48), (4.1, 18.8, 3, 60), (3, 16.2, 2.8, 62), (1.2, 14.2, 2.6, 50))): b.flame((0, y, z - .6), s, rot=90 if k % 2 else 78, tilt=0)
    for i in range(6): p = L.at(.1 + i * .13, 90); b.prism([(-.9, -.3), (.9, -.3), (-.3, 1.7)], .9, d, T(p.x, p.y, p.z, 0, 0, 90))
    for i in range(5): p = TL.at(.15 + i * .17, 90); b.prism([(-.6, -.2), (.6, -.2), (-.2, 1.1 - i * .1)], .6, g, T(p.x, p.y, p.z, 0, 0, 90), GLOW)
    b.flame((0, -19, 13), 2.6, rot=90); b.flame((0, -19, 13), 2.4, rot=0)
    def side():
        b.box((2.75, 9.5, 21.3), (1.1, 1.5, .8), "#ffd23e", (0, -16, -14), .1, GLOW); b.box((2.9, 9.5, 22.2), (1.6, 3.4, .9), d, (-8, 20, -10), .2)
        b.horn([(2.2, 6.6, 22.4), (3.4, 4.8, 24), (4.2, 3.6, 26), (4.2, 3.4, 27.8)], .95, l, 6, .08, STUD)
        for i in range(5): b.prism([(-.4, .3), (.4, .3), (0, -1.1)], .4, W, T(2.35 - i * .22, 10.2 + i * .95, 18.7 - i * .1, 0, 0, 90), PLAIN)
        for y, z0, w in ((2.6, 8.4, 3.4), (-5.6, 7.4, 3.6)):
            b.loft([((3.4, y, z0), w, 4.4), ((4.3, y + .5, 5.4), w * .85, 3.6), ((4.5, y - .3, 3), w * .72, 2.7), ((4.5, y + .1, 1.2), w * .8, 2.9)][:], c, n=8, p=2.8)
            b.box((4.5, y + 1.1, .8), (3.4, 4.2, 1.6), d, ch=.35)
            for i in (-1, 0, 1): b.horn([(4.5 + i * 1.05, y + 3, .8), (4.5 + i * 1.1, y + 4, .75), (4.5 + i * 1.1, y + 4.7, .1)], .45, l, 6)
    b.mirror_x(side); return b


ALL = dict(Poule=poule, Renard=renard, Ourson=ourson, Grenouille=grenouille, Poulpe=poulpe, Mammouth=mammouth, TRex=trex, Drake=drake)


# ------------------------------------------------------------------ oeufs et nid
def oeuf(name, base, bandes=(), taches=None, h=6, extra=None, stud=1.0):
    """Oeuf en etages carres. bandes : [(etage, couleur)], taches : couleur ; extra(b, h) ajoute cornes, flammes..."""
    b = Builder("Oeuf_" + name, stud); prof = (.62, .86, 1, 1, .92, .78, .58, .34); n = len(prof); dz = h / n; w = h * .78; cols = dict(bandes)
    for i, k in enumerate(prof): b.box((0, 0, dz * (i + .5)), (w * k, w * k, dz + .001), cols.get(i, base), ch=.05)
    if taches:
        for x, y, z, s in ((.5, .12, .42, .26), (-.5, -.1, .55, .22), (.1, .5, .5, .28), (-.16, .5, .3, .18), (-.1, -.5, .38, .26)):
            fx = abs(x) == .5; b.box((x * w, y * w, z * h), (.24 if fx else s * w, s * w if fx else .24, s * h), taches, ch=.06)
    if extra: extra(b, h, w)
    return b


def nid(r=4.2):
    b = Builder("Nid")
    import random; R = random.Random(4)
    for ring, (rr, z, n) in enumerate(((r, .5, 11), (r * .92, 1.2, 10))):
        for i in range(n):
            a = 360 / n * i + ring * 17; A = math.radians(a)
            b.box((math.cos(A) * rr, math.sin(A) * rr, z), (1, r * .78, .8), R.choice(("#7a3f1d", "#93532a", "#5f2f16")), (R.uniform(-9, 9), R.uniform(-8, 8), a + R.uniform(-14, 14)), .1)
    b.box((0, 0, .3), (r * 1.6, r * 1.6, .5), "#d8a953", ch=.1); return b


def _corn(col):
    def f(b, h, w):
        for sg in (1, -1): b.horn([(sg * w * .36, 0, h * .72), (sg * w * .62, 0, h * .9), (sg * w * .6, 0, h * 1.18)], h * .09, col, 6, .03, STUD)
    return f


def _feu(b, h, w):
    b.flame((0, 0, h * .9), h * .42, rot=0); b.flame((0, 0, h * .9), h * .36, rot=90)
    for i, (x, z) in enumerate(((-.24, .3), (.02, .5), (.26, .38))): b.box((x * w, w * .49, z * h), (.24, .3, h * .3), "#ff5a1f", (0, 24 * (-1) ** i, 0), .05, GLOW)


OEUFS = dict(
    Poule=lambda: oeuf("Poule", "#c9743a", ((0, "#f3dcb4"), (1, "#f3dcb4")), "#f3dcb4", 5),
    Renard=lambda: oeuf("Renard", "#f26a1b", ((0, "#3a2430"), (3, "#fff4e6"), (4, "#fff4e6"), (7, "#fff4e6")), None, 5),
    Ourson=lambda: oeuf("Ourson", "#7a4a2b", ((0, "#d9a96c"), (7, "#d9a96c")), "#d9a96c", 5),
    Grenouille=lambda: oeuf("Grenouille", "#3fbf3a", ((0, "#e9f58f"), (1, "#e9f58f")), "#1d8a2a", 5),
    Poulpe=lambda: oeuf("Poulpe", "#a13be0", ((2, "#6b1fae"), (5, "#6b1fae")), "#ffb3f0", 6),
    Mammouth=lambda: oeuf("Mammouth", "#7b4b34", ((0, "#54301f"), (1, "#54301f"), (4, "#a9714b")), None, 7, _corn("#fff3d6")),
    TRex=lambda: oeuf("TRex", "#1fa38a", ((0, "#fbeecb"), (1, "#fbeecb"), (3, "#16405c"), (5, "#16405c"), (7, "#16405c")), None, 8),
    Drake=lambda: oeuf("Drake", "#2d2c3a", ((0, "#1b1a24"),), None, 8, _feu))


# ------------------------------------------------------------------ personnage-repere (5 studs)
def perso(corps="#2b6fd6", jambes="#26324f", peau="#f5cd30"):
    b = Builder("Echelle_joueur"); 
    b.box((0, 0, 3), (2, 1, 2), corps, ch=.06, mat=PLAIN); b.box((-.5, 0, 1), (.98, 1, 2), jambes, ch=.05, mat=PLAIN); b.box((.5, 0, 1), (.98, 1, 2), jambes, ch=.05, mat=PLAIN)
    b.box((-1.5, 0, 3), (.98, 1, 2), peau, ch=.05, mat=PLAIN); b.box((1.5, 0, 3), (.98, 1, 2), peau, ch=.05, mat=PLAIN); b.box((0, 0, 4.6), (1.2, 1.2, 1.2), peau, ch=.22, mat=PLAIN)
    for x in (-.22, .22): b.box((x, .61, 4.72), (.12, .04, .3), K, mat=PLAIN)
    b.box((0, .61, 4.38), (.5, .04, .09), K, mat=PLAIN); return b
