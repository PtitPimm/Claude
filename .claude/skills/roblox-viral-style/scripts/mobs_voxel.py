"""Famille B, style « voxel a tenons » (Snipe For Animals) : 1 cube = 1 tenon = 1 stud, contour noir, couleurs saturees.
Creatures originales. Corps de largeur paire, symetriques autour de x = -0.5. Regardent vers +Y."""
import math
from studkit import Builder, Vox, STUD, PLAIN, GLOW, greedy, shade
K, W = "#15151b", "#ffffff"
G = lambda c: (c, GLOW)


def eyes(v, x, y, z, h=2, white=True):
    for i in range(h): v[(x, y, z + i)] = K
    if white: v[(x + 1, y, z + h - 1)] = W


def poussin():
    v = Vox(); y, o = "#ffd42e", "#ff8a1c"
    v.box(0, 2, -3, 2, 1, 4, y); v.box(0, 1, -4, -4, 2, 4, y); v.box(0, 1, -5, -5, 4, 5, y); v.box(0, 2, 0, 3, 5, 9, y); v.box(3, 3, -2, 1, 2, 3, shade(y, .86)); v.box(0, 1, -2, 2, 1, 1, "#ffe884")
    v.box(0, 0, 4, 5, 6, 6, o); v[(2, 3, 7)] = K; v[(2, 3, 8)] = K; v[(3, 3, 6)] = "#ff9d9d"; v.box(0, 0, 1, 1, 10, 10, y); v.box(1, 1, 0, 0, 0, 0, o); v.box(1, 1, 1, 1, 0, 0, o); return v.sym()


def cochon():
    v = Vox(); p, d = "#ff9fc0", "#e8709b"
    v.box(0, 3, -6, 4, 2, 8, p); v.box(0, 3, 3, 8, 4, 10, p); v.box(0, 1, 9, 9, 5, 7, d); v[(1, 9, 6)] = "#8d3558"; v.box(3, 3, 8, 8, 8, 9, K); v[(3, 8, 9)] = W
    v.box(3, 4, 4, 5, 10, 11, d); v.box(2, 3, 2, 3, 0, 1, d); v.box(2, 3, -5, -4, 0, 1, d); v.box(0, 0, -7, -7, 6, 7, d); v.box(4, 4, -3, -1, 4, 6, "#ffb6d0"); return v.sym()


def vache():
    v = Vox(); w, k, p = "#f7f4ee", "#26242b", "#ff9fb4"
    v.box(0, 3, -8, 4, 4, 11, w); v.box(0, 3, 4, 9, 8, 14, w); v.box(0, 2, 10, 11, 8, 10, p); v[(1, 11, 9)] = "#a34a63"; v.box(2, 3, 9, 9, 12, 13, K); v[(3, 9, 13)] = W
    v.box(2, 3, 2, 3, 0, 3, w); v.box(2, 3, -7, -6, 0, 3, w); v.box(2, 3, 2, 3, 0, 0, k); v.box(2, 3, -7, -6, 0, 0, k); v.box(4, 5, 6, 6, 12, 13, k); v.box(3, 3, 6, 6, 15, 17, "#e5cf9c"); v.box(0, 0, -9, -9, 6, 11, w); v[(0, -9, 5)] = k; v.box(0, 1, -5, -3, 3, 3, p)
    v.sym()
    for a in ((-1, 4, -5, -1, 8, 11), (-4, -2, 0, 4, 9, 11), (-4, -4, -8, -5, 5, 9), (3, 3, -8, -7, 4, 7), (3, 3, 1, 3, 4, 7), (-4, -1, 4, 9, 12, 14)):
        for x in range(a[0], a[1] + 1):
            for y in range(a[2], a[3] + 1):
                for z in range(a[4], a[5] + 1):
                    if (x, y, z) in v and v[(x, y, z)] == w: v[(x, y, z)] = k
    v[(-3, 9, 12)] = W; v[(-4, 9, 12)] = K; return v


def champi():
    v = Vox(); r, w, c = "#ef2f3c", W, "#f6e3c3"
    v.box(0, 2, -2, 2, 1, 6, c); v.box(0, 3, -3, 3, 2, 4, c); v.ball(-.5, 0, 8, 6.4, 6.4, 5, r, 2.4, lambda x, y, z: z >= 7); v.box(1, 2, 0, 1, 0, 0, "#a8683c"); v[(1, 3, 5)] = K; v[(1, 4, 4)] = K; v[(1, 4, 3)] = K; v.box(0, 0, 4, 4, 2, 2, "#c9546a")
    v.box(4, 4, 0, 1, 3, 3, c); v.sym()
    for cx, cy, cz in ((0, 3, 12), (-4, 2, 10), (4, 0, 11), (-1, -4, 11), (1, 6, 8), (5, 4, 8), (-6, -2, 8), (-5, 5, 8), (4, -5, 9)):
        for k in v:
            if v[k] == r and sum((a - b) ** 2 for a, b in zip(k, (cx, cy, cz))) <= 2.2: v[k] = w
    return v


def crocodile():
    v = Vox(); g, d, l = "#3aa844", "#1f7a35", "#d8e58a"
    v.box(0, 3, -8, 4, 2, 5, g); v.box(0, 3, -8, 4, 1, 1, l); v.box(0, 2, 5, 14, 2, 3, g); v.box(0, 2, 5, 14, 1, 1, l); v.box(0, 3, 4, 8, 2, 5, g); v.box(2, 3, 6, 7, 6, 7, g); v[(3, 8, 7)] = K; v[(3, 8, 6)] = "#ffe14a"; v[(2, 8, 6)] = K
    v.box(1, 1, 14, 14, 4, 4, d)
    for y in range(6, 15, 2): v[(3, y, 2)] = W; v[(3, y - 1, 3)] = g
    for i, (w, h) in enumerate(((3, 5), (2, 5), (2, 4), (1, 4), (1, 3), (0, 3), (0, 2))): v.box(0, w, -10 - 2 * i, -9 - 2 * i, 2, h, g)
    for y in range(-20, 4, 2):
        zs = [k[2] for k in v if k[0] == 0 and k[1] == y]
        if zs: v[(0, y, max(zs) + 1)] = d
    for y in (2, -7): v.box(4, 5, y, y + 1, 0, 3, d); v.box(4, 5, y + 2, y + 2, 0, 0, d)
    return v.sym()


def elephant():
    v = Vox(); g, d, l, p, iv = "#8f9bb3", "#74809a", "#aab5c9", "#f0a0b4", "#fff4d8"
    v.ball(-.5, -4, 12, 7.2, 9.5, 7.4, g, 3.4); v.ball(-.5, 8, 15, 5.4, 5.2, 6, g, 3.2)
    v.box(2, 5, 1, 4, 0, 7, g); v.box(2, 5, -11, -8, 0, 7, g); v.box(2, 5, 1, 4, 0, 0, d); v.box(2, 5, -11, -8, 0, 0, d)
    for x in (2, 4): v[(x, 5, 0)] = W; v[(x, -7, 0)] = W
    v.box(0, 1, 13, 14, 9, 15, g); v.box(0, 1, 14, 15, 4, 9, g); v.box(0, 1, 15, 17, 2, 4, g); v.box(0, 1, 17, 18, 3, 6, l); 
    for z in (6, 8, 10, 12): v[(0, 15, z)] = d; v[(1, 15, z)] = d
    v.box(3, 3, 12, 15, 9, 10, iv); v.box(3, 3, 15, 17, 10, 11, iv); v.box(3, 3, 17, 17, 12, 12, iv)
    v.box(6, 10, 5, 6, 10, 19, g); v.box(7, 9, 7, 7, 11, 18, p); v.box(10, 11, 5, 6, 12, 18, d); v.box(6, 9, 5, 6, 20, 20, g); v[(4, 12, 17)] = K; v[(4, 12, 16)] = K; v[(3, 12, 17)] = W; v.box(0, 0, -14, -14, 9, 14, d)
    v.sym(); r, o = "#d8232f", "#ffc928"
    for (x, y, z), c in list(v.items()):
        if -9 <= y <= 0 and z >= 12 and c == g and ((x + 1, y, z) not in v or (x - 1, y, z) not in v or (x, y, z + 1) not in v): v[(x, y, z)] = o if (z == 12 or y in (-9, 0)) else r
    v.box(-4, 3, -7, -2, 20, 20, o); v.box(-3, 2, -6, -3, 21, 21, r); return v


def araignee():
    v = Vox(); k, p, e = "#241a33", "#7a2fd0", G("#ff2e4d")
    v.ball(-.5, -7, 8, 6, 6.4, 5.6, k, 2.4); v.ball(-.5, 1.5, 6.5, 4, 3.8, 3.4, k, 2.6)
    for k0, c in list(v.items()):
        x, y, z = k0
        if y < -2 and (abs(x + .5) + abs(((y + 7) % 6) - 3) < 2.1) and z > 9: v[k0] = p
    v.box(1, 1, 5, 5, 7, 8, e); v[(2, 4, 9)] = e; v[(0, 5, 9)] = e; v.box(1, 1, 5, 6, 3, 4, W); v[(1, 6, 2)] = W
    for i, (y0, dy) in enumerate(((3, 6), (1, 2), (0, -3), (-1, -8))):
        pts = [(3, y0, 6), (6, y0 + dy * .35, 10), (9, y0 + dy * .7, 11), (12, y0 + dy, 6), (13, y0 + dy * 1.15, 0)]
        for a, b in zip(pts, pts[1:]):
            n = int(max(abs(b[j] - a[j]) for j in range(3))) + 1
            for t in range(n + 1):
                q = [round(a[j] + (b[j] - a[j]) * t / n) for j in range(3)]; v.box(q[0], q[0], q[1], q[1] + 1, max(0, q[2]), max(0, q[2]), p if q[2] in (6, 7) else k)
    return v.sym()


def dragon():
    v = Vox(); c, d, l, w = "#19b7a6", "#0e7f86", "#ffe08a", "#ff7a2e"
    v.ball(-.5, -3, 9, 5, 8, 5.2, c, 3); v.box(0, 2, -8, 3, 4, 5, l)
    for i, (y, z) in enumerate(((4, 11), (5, 13), (6, 15), (7, 17), (7, 19), (7, 21))): v.box(0, 2, y - 1, y + 2, z, z + 1, c); v.box(0, 1, y + 3, y + 3, z, z + 1, l)
    v.box(0, 3, 6, 11, 22, 26, c); v.box(0, 2, 12, 16, 22, 24, c); v.box(0, 2, 11, 15, 21, 21, l); v[(1, 17, 24)] = K; v.box(3, 3, 11, 11, 25, 26, K); v[(3, 12, 25)] = G("#ffef5a"); v[(3, 11, 26)] = d
    for y in (12, 14, 16): v[(3, y, 22)] = W
    v.box(2, 2, 5, 6, 27, 29, l); v.box(2, 2, 3, 4, 29, 31, l); v.box(4, 5, 6, 7, 24, 25, d)
    for y, z in ((8, 27), (5, 23), (4, 20), (3, 17), (2, 15), (-1, 15), (-4, 15), (-7, 14), (-10, 13)): v.box(0, 0, y - 1, y, z, z + 1, w)
    v.box(3, 5, 1, 3, 0, 6, c); v.box(3, 5, -10, -7, 0, 6, c)
    for y in (4, -6): v[(3, y, 0)] = W; v[(5, y, 0)] = W
    for i in range(12): z = max(1, 9 - i) if i < 8 else i - 6; r = 2 if i < 4 else 1 if i < 9 else 0; v.box(0, r, -12 - i, -11 - i, z, z + r + 1, c)
    v.box(0, 0, -26, -24, 6, 9, w); v.box(1, 1, -25, -24, 7, 8, w)
    # ailes : membrane en escalier, bras fonce
    for i in range(15):
        zt = 14 + int(i * .9) if i < 9 else 22 - (i - 9); x = 5 + i; zb = 11 + (i % 5) + i // 3
        for z in range(min(zb, zt), zt + 1): v[(x, -2, z)] = d if z >= zt - 1 or i % 5 == 0 else w
        v[(x, -1, zt)] = d; v[(x, -3, zt)] = d
    return v.sym()


ALL = dict(Poussin=poussin, Cochon=cochon, Vache=vache, Champi=champi, Crocodile=crocodile, Elephant=elephant, Araignee=araignee, Dragon=dragon)


def mob(name, size=1.0, recolor=None):
    """Builder du mob. recolor : variante unie (or, rubis, argent) comme les « variants » de ces jeux."""
    v = variante(ALL[name](), recolor) if recolor else ALL[name]()
    b = Builder(name + ("_" + recolor if recolor else ""), size); z0 = min(k[2] for k in v); b.voxels(v, size, (0, 0, -z0 * size)); return b


VAR = dict(Or=("#ffd91f", "#b88a08"), Argent=("#eef4ff", "#7f8ea8"), Rubis=("#ff2470", "#8d0b3a"))


def variante(v, nom):
    """Une seule teinte, on garde seulement les valeurs claires / foncees."""
    from studkit import rgb
    a, b = (rgb(c) for c in VAR[nom]); o = Vox()
    for k, c in v.items():
        if c == K: o[k] = K; continue          # les yeux restent noirs : c'est eux qui donnent la vie
        base = c[0] if isinstance(c, tuple) and len(c) == 2 else c; r = rgb(base); l = round((.3 * r[0] + .59 * r[1] + .11 * r[2]) / 255 * 3) / 3; l = .35 + .65 * l
        o[k] = tuple(int(b[i] + (a[i] - b[i]) * l) for i in range(3))
    return o


def oeuf(name, r=5, h=13):
    """Oeuf voxel : reprend les 3 couleurs dominantes de l'animal en bandes."""
    from collections import Counter
    v = ALL[name](); top = [c for c, _ in Counter(c if not (isinstance(c, tuple) and len(c) == 2) else c[0] for c in v.values()).most_common(4) if c != K][:3]
    while len(top) < 3: top.append(top[0])
    e = Vox(); R = r + .5
    for z in range(h):
        t = (z + .5) / h; rad = R * (math.sin(math.pi * min(1, t ** .78)) ** .62)
        for x in range(-r - 1, r + 1):
            for y in range(-r - 1, r + 1):
                if (x + .5) ** 2 + (y + .5) ** 2 <= rad * rad + .4:
                    a = math.atan2(y + .5, x + .5); zz = z + (1 if math.sin(a * 5) > 0 else 0); e[(x, y, z)] = top[1] if zz in (h // 2 - 1, h // 2) else top[2] if zz in (h // 2 + 1, h // 2 - 2) else top[0]
    return e
