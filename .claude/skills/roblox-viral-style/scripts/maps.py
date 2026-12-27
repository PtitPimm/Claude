"""Les deux maps de demonstration : couloir() (style Steal An Egg) et allee() (style Snipe For Animals)."""
import math
from boxscene import Scene, fence, awning, panneau
from studkit import shade
import random


# =============================================================== A : LE COULOIR
BIOMES_A = [  # nom, sol clair, sol fonce, mur clair, mur fonce, liseré, vitesse, gardien, familier
    ("FORET", "#9ae43c", "#90dc36", "#cf985b", "#bf8450", "#57c81f", "0", "Ourson", "Renard"),
    ("LAC", "#3fd06a", "#38c562", "#8a5a3c", "#7b4e33", "#35b93c", "900", "Poulpe", "Grenouille"),
    ("DESERT", "#d9bb68", "#cfb05f", "#a98b34", "#99802f", "#e9e27a", "10K", "TRex", "TRex"),
    ("NEIGE", "#eef6ff", "#dfebfb", "#8fb4dc", "#7fa4cf", "#ffffff", "170K", "Mammouth", "Mammouth"),
    ("VOLCAN", "#5a4654", "#4f3d49", "#43343f", "#382b35", "#ff6a1f", "700K", "Drake", "Drake")]


def haie(S, x, y, z, c, R):
    a, b = R.choice((8, 10, 12)), R.choice((5, 6)); S.on("Haie", x, y, z, (a, b, 3), c); S.on("Haie", x + R.choice((-1, 1)), y + .5, z + 3, (a * .6, b * .7, 2.4), shade(c, 1.08))


def couloir():
    S = Scene("Map_Couloir", 1.0, 3); R = S.R; HW, HH, W, WH, L = 112, 176, 64, 44, 136     # demi-largeur hub, profondeur hub, demi-largeur couloir, hauteur mur, longueur biome
    S.spawn = (0, 40, 1); g1, g2, w1, w2, cap = BIOMES_A[0][1:6]
    def wall(x, y, lx, ly, h, c1, c2, cp, inner, capw=5):
        """mur droit a damier doux + fine corniche ; inner = direction de la face visible"""
        S.box("Mur", (x, y, h / 2 - 1), (lx, ly, h + 2), c1); horiz = lx > ly; n = round((lx if horiz else ly) / 8); m = round(h / 8); cw = (lx if horiz else ly) / n
        for i in range(n):
            for k in range(m):
                if (i + k) % 2:
                    a = -((lx if horiz else ly) / 2) + (i + .5) * cw; zz = (k + .5) * h / m
                    S.box("Case", (x + a, y + inner[1] * (ly / 2 - .46), zz) if horiz else (x + inner[0] * (lx / 2 - .46), y + a, zz), (cw - .04, 1, h / m) if horiz else (1, cw - .04, h / m), c2)
        S.box("Corniche", (x + inner[0] * .8, y + inner[1] * .8, h + 1.4), (lx + (1.6 if not horiz else 0), ly + (1.6 if horiz else 0), 3), cp)
    S.group = "Hub"; S.checker("Sol", -HW, HW, 0, HH, 0, g1, g2)
    wall(0, -4, 2 * HW + 16, 8, WH, w1, w2, cap, (0, 1))
    for s in (-1, 1): wall(s * (HW + 4), HH / 2, 8, HH, WH, w1, w2, cap, (-s, 0)); wall(s * ((HW + W + 8) / 2 + .3), HH + 3.7, HW - W + 7.4, 8, WH, w1, w2, cap, (0, -1))
    S.box("LigneSure", (0, HH - 5, .1), (2 * W, 1.4, .3), "#e8262d", mat="glow"); S.box("BandeSure", (0, HH - 9, .06), (2 * W, 6, .2), "#ffffff", mat="smooth"); S.label("ZONE SURE", (0, HH - 9, 5), "#ffffff", 4)
    # enclos : 3 de chaque cote, tapis de course et panneau devant
    pets = (("Poule", "Renard"), ("Ourson", "Grenouille"), ("Renard", "Ourson"), ("Grenouille", "Poule"), ("Ourson", "Renard"), ("Poule", "Grenouille"))
    for i in range(6):
        s = -1 if i < 3 else 1; yc = 32 + (i % 3) * 54; S.group = f"Enclos{i + 1}"; x0, x1 = sorted((s * 60, s * 106)); fence(S, x0, x1, yc - 21, yc + 21, 0, "#4e3941", "#b8561c", gap=("x1" if s < 0 else "x0", yc, 13))
        panneau(S, s * 57, yc + 12, 0, 9, 6, "#26304c", "#33406a", "#e5322f", "OEUF : $1K", rz=90 * s); tapis(S, s * 45, yc - 6, s, ("#dfe4f2", "#8fc4ec") if i % 3 == 0 else ("#f5b81f", "#6b4a16") if i % 3 == 1 else ("#4a7fe0", "#1d3f96"))
        for j, p in enumerate(pets[i]): S.mob("glb", p, (s * (74 + 18 * j), yc + (-8 if j else 7), 0), 90 * s + (40 if j else -30), 1); 
        S.mob("oeuf", pets[i][0], (s * 97, yc + 10, 0), 0)
    S.group = "Boutiques"; awning(S, -26, 14, 0, 18, 9, "#f7c92b", label="TRAINEES", lab_col="#ffe14a"); awning(S, 26, 14, 0, 18, 9, "#e5322f", label="VENDRE", lab_col="#ff5a52"); machine(S, 0, 13, 0)
    for x, y in ((-40, 158), (38, 160), (-14, 60), (16, 118)): haie(S, x, y, 0, "#4fb82a", R)
    # biomes
    for bi, (nom, a, b, c, d, cp, v, gard, pet) in enumerate(BIOMES_A):
        S.group = "Biome_" + nom; y0 = HH + bi * L; y1 = y0 + L; ym = (y0 + y1) / 2; S.checker("Sol", -W, W, y0, y1, 0, a, b); h = WH + (4 if bi % 2 else 0)
        for s in (-1, 1): wall(s * (W + 4), ym, 8, L, h, c, d, cp, (-s, 0))
        S.box("Seuil", (0, y0 + 1.5, .08), (2 * W, 3, .24), cp)
        side = -1 if bi % 2 else 1; gx, gy = side * 34, y0 + 84
        S.mob("glb", gard, (gx + side * 2, gy, 0), {"Ourson": -90 * -side, "TRex": 90 * side}.get(gard, 90 * side), {"Ourson": 2.4, "Poulpe": 1.15}.get(gard, 1), zzz=gard == "TRex"); panneau_bois(S, gx - side * 24, gy - 22, v)
        for k, (dx, dy, q) in enumerate(((-26, 26, 1), (-34, 6, .62), (-12, 34, .7), (8, 30, .55))): S.mob("nid", pet, (gx + side * (dx - (32 if nom == "LAC" else 0)), gy + dy, 0), k * 40, q)
        deco_a(S, nom, y0, y1, W, side, R)
    S.group = "Fond"; y = HH + 5 * L; wall(0, y + 4, 2 * W + 16, 8, WH + 12, "#2a2238", "#221b2e", "#8a5cff", (0, -1))
    return S.decoller()


def tapis(S, x, y, s, cols):
    """tapis de course : cadre a tenons, bande noire, chevrons lumineux"""
    c, d = cols; S.on("Chassis", x, y, 0, (15, 8, 1.4), c); S.on("Bande", x + s * -.6, y, 1.4, (13, 5.4, .4), "#1c1f2b", mat="smooth")
    for i in (-1, 0, 1):
        for q in (-1, 1): S.box("Chevron", (x + s * -.6 + i * 3.6, y + q * 1.05, 1.9), (.8, 2.8, .16), "#35dfff", (0, 0, 40 * q * s), "glow", collide=False)
    for q in (-1, 1):
        S.on("Rail", x, y + q * 3.5, 1.4, (15, 1, .9), d); S.box("Montant", (x + s * 6.3, y + q * 3.5, 5.6), (1.3, 1.1, 8.6), c, (0, s * 10, 0)); S.box("Bras", (x + s * 3, y + q * 3.5, 5), (7, .9, 1), d, (0, s * -24, 0))
    S.box("Ecran", (x + s * 7, y, 10.4), (1.2, 8.2, 3.6), c, (0, s * 10, 0)); S.box("Affichage", (x + s * 6.3, y, 10.5), (.3, 6.4, 2.4), "#35dfff", (0, s * 10, 0), "glow"); S.label("+10 / pas", (x, y, 15), "#54ff5a", 2)


def machine(S, x, y, z):
    b, k = "#2b62e8", "#1d2a55"; S.on("Socle", x, y, z, (15, 11, 1.4), "#b9bfd6"); S.on("Corps", x, y, z + 1.4, (13, 9, 11), b); S.on("Cadre", x, y + 4.6, z + 3, (9.4, .8, 8), k); S.on("Ecran", x, y + 5, z + 3.8, (7.8, .4, 6.4), "#dff4ff", mat="glow")
    for i in (-1, 0, 1): S.on("Cheminee", x + i * 4, y - 1.5, z + 12.4, (2.4, 2.4, 3), k); S.on("Bouchon", x + i * 4, y - 1.5, z + 15.4, (3.2, 3.2, 1), shade(k, 1.5))
    S.box("Tuyau", (x - 7.3, y, z + 6), (1.6, 3, 7), "#e2434b"); S.label("MACHINE A FUSION", (x, y + 2, z + 21), "#5fc2ff", 3.2); S.label("?", (x, y + 5.4, z + 7), "#2b62e8", 5)


def panneau_bois(S, x, y, v): S.on("Pied", x, y, 0, (1.8, 1.4, 3), "#a9501f"); S.on("Planche", x, y, 2.6, (10, 1.5, 5), "#b85a22"); S.ecrit(v + "\nconseillé", (x, y - .83, 5.1), 180, 9, 4.4, "#d8ff3a")


def deco_a(S, nom, y0, y1, W, side, R):
    P = lambda: (R.uniform(-W + 12, W - 12), R.uniform(y0 + 10, y1 - 10)); f = lambda x: -side * abs(x)
    if nom == "FORET":
        for x, y in ((-50, y0 + 24), (46, y0 + 30), (-44, y0 + 104), (20, y0 + 122)): haie(S, x, y, 0, "#4fb82a", R)
        for x, y, n in ((-54, y0 + 60, 3), (-20, y0 + 18, 2), (54, y0 + 118, 3)):
            for i in range(n): S.on("Bambou", x + i * 2.4, y + i % 2 * 2, 0, (1.5, 1.5, 9 + 4 * i), "#3aa02c"); S.on("Bambou", x + i * 2.4, y + i % 2 * 2, 4, (1.8, 1.8, .6), "#2c8424")
        arbre_a(S, -40, y0 + 78, "#4fb82a"); arbre_a(S, 50, y0 + 60, "#63cc2e")
    if nom == "LAC":
        S.box("Eau", (-26, y0 + 60, .12), (56, 78, .5), "#39bdf5", tr=.15, collide=False); S.box("Rive", (-26, y0 + 60, .04), (62, 84, .3), "#e7d58d")
        for x, y, s in ((-34, y0 + 40, 7), (-14, y0 + 72, 6), (-40, y0 + 84, 8), (-8, y0 + 34, 5)): S.on("Nenuphar", x, y, .4, (s, s, .4), "#2fae3f"); S.on("Fleur", x + 1, y, .8, (1.8, 1.8, .9), "#ff8fc6")
        for x, y in ((-56, y0 + 30), (-52, y0 + 96), (4, y0 + 22), (6, y0 + 96)):
            for i in range(3): S.on("Roseau", x + i * 1.7, y + (i % 2) * 1.6, 0, (.9, .9, 7 + i * 2), "#3d9a35"); S.on("Epi", x + i * 1.7, y + (i % 2) * 1.6, 7 + i * 2, (1.3, 1.3, 2.4), "#7a4423")
    if nom == "DESERT":
        px = -36
        for i, s in enumerate((36, 28, 20, 12)): S.on("Pyramide", px, y0 + 66, i * 5, (s, s, 5), "#c9a55a" if i % 2 else "#b98f58")
        for x, y, h in ((-52, y0 + 24, 9), (50, y0 + 22, 12), (-10, y0 + 116, 8)): cactus(S, x, y, h)
        for x, y in ((14, y0 + 26), (-54, y0 + 112)): S.on("Rocher", x, y, 0, (8, 6, 4), "#b57b4d", rot=(0, 0, 0)); S.on("Rocher", x + 2, y, 4, (4, 4, 2.4), "#c78c5a")
    if nom == "NEIGE":
        for x, y in ((-50, y0 + 26), (-30, y0 + 104), (48, y0 + 24), (-54, y0 + 70), (52, y0 + 110)): sapin(S, x, y, "#d9f0ff", "#7db7e8", R)
        for x, y, h in ((-20, y0 + 34, 12), (22, y0 + 112, 15), (-44, y0 + 88, 9)):
            for i, (dx, rr, k) in enumerate(((0, 0, 1), (3, 14, .65), (-3, -16, .55))): S.box("Glace", (x + dx, y + i, h * k / 2), (3 * k + .6, 3 * k + .6, h * k), "#8fe1ff", (0, rr, 20), tr=.12)
    if nom == "VOLCAN":
        for i, s in enumerate((40, 32, 25, 18, 12)): S.on("Cone", -36, y0 + 92, i * 7, (s, s, 7), "#3b2f3a" if i % 2 else "#463845")
        S.on("Cratere", -36, y0 + 92, 35, (8, 8, 1), "#ff8a1f", mat="glow")
        for i, s in enumerate((25, 18.2, 12.2)): S.box("Coulee", (-36 + s / 2 * 0 + (s / 2) + .3, y0 + 92, 14 + i * 7 + 3.5), (.8, 5, 7), "#ff6a1f", mat="glow")
        for x, y, l in ((4, y0 + 40, 30), (-20, y0 + 26, 22), (18, y0 + 116, 26)): S.box("Lave", (x, y, .1), (l, 5, .4), "#ff5a1f", (0, 0, 0), "glow"); S.box("Lave", (x + l * .3, y + 5, .1), (l * .5, 5, .38), "#ff8a2a", (0, 0, 0), "glow")
        for x, y in ((50, y0 + 26), (-54, y0 + 40), (54, y0 + 122)):
            for dx, h in ((0, 12), (3.4, 8), (-3, 6)): S.box("Obsidienne", (x + dx, y, h / 2 - .4), (3, 3, h), "#241c2c", (0, dx * 4, 25))


def arbre_a(S, x, y, c):
    S.on("Tronc", x, y, 0, (3, 3, 10), "#8a4a24")
    for z, s in ((8, 11), (12, 13), (16, 10), (19.4, 6)): S.on("Feuillage", x + (z % 3) - 1, y, z, (s, s, 4 if z < 19 else 2.6), c if z != 12 else shade(c, 1.07))


def cactus(S, x, y, h):
    g = "#57b63a"; S.on("Cactus", x, y, 0, (3, 3, h), g)
    for s, z in ((1, .35), (-1, .55)): S.on("Bras", x + s * 2.7, y, h * z, (2.6, 2, 2), g); S.on("Bras", x + s * 3.6, y, h * z + 2, (2, 2, h * .3), g)
    S.on("Fleur", x, y, h, (1.6, 1.6, 1), "#ff6fb0")


def sapin(S, x, y, c, d, R):
    S.on("Tronc", x, y, 0, (2.6, 2.6, 4), "#6a4326"); z = 3.4
    for s, h in ((12, 3), (10, 2.6), (10.6, 3), (7.6, 2.6), (7.8, 2.8), (4.6, 2.6), (2, 2.4)): S.on("Etage", x, y, z, (s, s, h), c if h > 2.7 else d); z += h


# =============================================================== B : L'ALLEE DE TIR
BIOMES_B = [  # nom, sol clair/fonce, touffe claire/foncee, roche claire/foncee, cadre de grotte, animaux
    ("FERME", "#58ff1c", "#45eb16", "#48ec0d", "#2cc106", "#764c43", "#5b3933", "#73c8f0", ("Poussin", "Cochon", "Vache", "Poussin", "Cochon")),
    ("FORET", "#b8d62e", "#a3c026", "#c3d52f", "#a4b625", "#9a6a5c", "#855a4e", "#9aa7c9", ("Champi", "Champi", "Cochon", "Champi")),
    ("SAVANE", "#ffd23a", "#f0bd2c", "#e0b32c", "#c79a22", "#c98a4c", "#b3763f", "#ffe3a0", ("Elephant", "Vache")),
    ("MARAIS", "#3fae5a", "#36994e", "#2f9a55", "#258146", "#4b5a4a", "#3e4b3e", "#8fd694", ("Crocodile", "Crocodile", "Champi")),
    ("NEIGE", "#f2f9ff", "#dcecff", "#ffffff", "#d5e8ff", "#7fa6d8", "#6c92c6", "#c9f1ff", ("Vache", "Elephant")),
    ("HANTE", "#8a3fd6", "#7932c2", "#a24bef", "#8236cf", "#463063", "#392652", "#ff8a2a", ("Araignee", "Araignee")),
    ("VOLCAN", "#c23a24", "#a92f1d", "#ff7a26", "#e85f16", "#3a2a33", "#2e2129", "#ffcf4a", ("Dragon", "Dragon"))]


def tree_b(S, x, y, z, c, trunk, R, k=1.0, fruit=None, kind="feuillu"):
    r = R.random
    if kind == "mort":
        S.on("Tronc", x, y, z, (3, 3, 13), trunk); 
        for sx, zz in ((1, 7), (-1, 9)): S.on("Branche", x + sx * 3.4, y, z + zz, (5, 2, 2), trunk); S.on("Branche", x + sx * 5.4, y, z + zz + 2, (2, 2, 5), trunk)
        return
    if kind == "acacia":
        S.on("Tronc", x, y, z, (3, 3, 6), trunk); S.on("Tronc", x + 1.5, y, z + 6, (3, 3, 6), trunk); S.on("Branche", x - 3, y, z + 7, (5, 2, 2), trunk); S.on("Feuillage", x + 1, y, z + 11, (20 * k, 15 * k, 3), c); S.on("Feuillage", x + 2, y, z + 14, (13 * k, 10 * k, 2.4), shade(c, 1.08)); S.on("Feuillage", x - 6, y, z + 9, (9, 8, 2.4), shade(c, .94)); return
    if kind == "sapin":
        S.on("Tronc", x, y, z, (3, 3, 3), trunk); zz = z + 2.5
        for s in (15, 11, 12, 8, 9, 5, 3): S.on("Etage", x, y, zz, (s * k, s * k, 2.6), c if s in (15, 12, 9, 3) else shade(c, .9)); zz += 2.6
        return
    h = 7 * k; S.on("Racine", x, y, z, (6, 6, 1.4), shade(trunk, .9)); S.on("Tronc", x, y, z, (3.2, 3.2, h + 2), trunk); S.on("Branche", x + 2.6, y, z + h * .55, (3, 2, 2), trunk); zz = z + h
    for i, (s, t) in enumerate(((11, 3), (16, 3), (14, 3), (9, 2.6))): S.on("Feuillage", x + (r() - .5) * 2.4, y + (r() - .5) * 2.4, zz, (s * k, (s - 1) * k, t), c if i % 2 else shade(c, .93)); zz += t
    for sx in (-1, 1): S.on("Touffe", x + sx * 8 * k, y + (r() - .5) * 5, z + h + 1 + r() * 2, (6 * k, 7 * k, 3), shade(c, 1.04))
    if fruit:
        for sx, sy, q in ((1, 1, 3), (-1, .6, 5), (.2, 1, 7)): S.on("Fruit", x + sx * 6 * k, y - sy * 7.6 * k, z + h + q - 2, (2, 2, 2), fruit)


def grotte(S, x, y, z, s, frame):
    """entree de grotte en escalier, cadre clair, fond noir. s = cote (-1 gauche, +1 droite)"""
    for w, h in ((14, 9), (12, 12), (9, 14.5), (5, 16)): S.box("Noir", (x + s * .2, y, z + h / 2), (2.4, w, h), "#060608", mat="smooth")
    for q in (-1, 1):
        for dy, zz, hh in ((8, 0, 10), (7, 10, 3), (5.4, 13, 2.6), (3.2, 15.4, 2.2)): S.on("Cadre", x - s * .6, y + q * dy, z + zz, (3.2, 2.6, hh), frame)
    S.on("Cadre", x - s * .6, y, z + 16.8, (3.2, 6, 2.2), frame)


def allee():
    S = Scene("Map_Allee_de_tir", 2.0, 7); R = S.R; W, L, WH = 48, 112, 40; HX, HY = 96, 128; S.spawn = (0, -56, 1)
    def paroi(y0, y1, x, s, z, c, topz):
        """falaise a damier de terre + herbe qui pend en creneaux + terrasses plantees au-dessus"""
        nom, g1, g2, t1, t2, r1, r2, fr, an = c; n = round((y1 - y0) / 8); h = topz - z; S.box("Falaise", (x + s * 6, (y0 + y1) / 2, z + h / 2 - 2), (12, y1 - y0, h + 4), r1); m = round(h / 8)
        prev = 0
        for i in range(n):
            y = y0 + (i + .5) * 8
            for k in range(m):
                if (i + k) % 2: S.box("Case", (x + s * .42, y, topz - (k + .5) * 8), (1, 8, 8), r2)
            d = R.choice([q for q in (8, 12, 16, 20) if q != prev]); prev = d; nb = math.ceil(d / 8)
            for k in range(nb):
                hh = min(8, d - k * 8); S.box("Herbe", (x + s * (1.5 - .5 * (k == 0)), y, topz - k * 8 - hh / 2), (5 - .7 * k + (i % 2) * .6, 8, hh), t1 if (i + k) % 2 else t2)
        for t, (dep, up) in enumerate(((10, 0), (12, 6), (16, 13))):
            xx = x + s * (sum((10, 12, 16)[:t]) + dep / 2 - .9)
            for i in range(round((y1 - y0) / 16)): S.box("Terrasse", (xx, y0 + (i + .5) * 16, topz + up / 2 + R.choice((0, 0, 2)) - 1), (dep, 16, up + 8), (t1, t2)[(i + t) % 2])
    # hub
    S.group = "Hub"; f = BIOMES_B[0]; S.checker("Sol", -HX, HX, -HY, 0, 0, f[1], f[2])
    for s in (-1, 1): paroi(-HY, 0, s * HX, s, 0, f, WH)
    n = round(2 * HX / 8)
    S.box("Falaise", (0, -HY - 6, WH / 2 - 2), (2 * HX, 12, WH + 4), f[5])
    for i in range(n):
        x = -HX + (i + .5) * 8; d = R.choice((8, 12, 16, 20))
        for k in range(5):
            if (i + k) % 2: S.box("Case", (x, -HY - .42, WH - (k + .5) * 8), (8, 1, 8), f[6])
        for k in range(math.ceil(d / 8)): hh = min(8, d - k * 8); S.box("Herbe", (x, -HY - 1.4, WH - k * 8 - hh / 2), (8, 5 - k + (i % 2) * .6, hh), f[3] if (i + k) % 2 else f[4])
        S.box("Terrasse", (x, -HY - 8.4, WH + 3.1), (8, 14, 8), f[3] if i % 2 else f[4])
    for s in (-1, 1): 
        S.box("Falaise", (s * (W + HX) / 2, 6, WH / 2 - 8.15), (HX - W - .6, 12, WH + 15.7), f[5])
        for i in range(6):
            x = s * (W + (i + .5) * 8); d = R.choice((8, 12, 16)); 
            for k in range(5):
                if (i + k) % 2: S.box("Case", (x, .42, WH - (k + .5) * 8), (8, 1, 8), f[6])
            for k in range(math.ceil(d / 8)): hh = min(8, d - k * 8); S.box("Herbe", (x + s * .1 * (i == 0), 1.4, WH - k * 8 - hh / 2), (8 - .2 * (i == 0), 5 - k + (i % 2) * .6, hh), f[3] if (i + k) % 2 else f[4])
    # ligne de tir
    S.group = "LigneDeTir"
    for i in range(24):
        for j in range(2): S.box("Bordure", (-W + (i + .5) * 4, -6 + (j + .5) * 4, 0), (4, 4, 2.6), "#ffc21f" if (i + j) % 2 else "#f58f12")
    S.box("LigneNeon", (0, -6.9, .25), (2 * W, 1, .5), "#ffffff", mat="glow"); S.box("FaceQuai", (0, 1.2, -6), (2 * W, 2, 10), "#5b3933")
    # enclos au fond du hub
    cl = (("#d9d2c0", "#cbbf9f"), ("#6d86d8", "#8aa4ee"), ("#ffd23a", "#e8b41f"), ("#8a35e8", "#6f22c9")); dm = (("Vache", None), ("Elephant", "Or"), ("Dragon", "Rubis"), ("Araignee", None)); q = 46
    for i in range(4):
        x = (i - 1.5) * q; S.group = f"Enclos{i + 1}"; fence(S, x - 21, x + 21, -122, -76, 0, shade(cl[i][0], .9), cl[i][1], gap=("y1", x, 12), cross=False, step=10, h=5, pw=2)
        panneau(S, x - 13, -72, 0, 11, 7, "#7a5038", "#c98a1f", "#5ee03a", "8 > 10"); panneau(S, x + 13, -72, 0, 11, 7, "#7a5038", "#c98a1f", "#e5322f", "OR : $1M")
        S.mob("voxel", dm[i][0], (x, -103, 0), 0, {"Dragon": 1.25}.get(dm[i][0], 1.0), var=dm[i][1]); S.mob("voxel", ("Poussin", "Cochon", "Champi", "Poussin")[i], (x + (13 if i % 2 else -13), -86, 0), 25)
        mannequin(S, x, -58, 0, ("#c9995a", "#8b5a2e") if i % 2 else ("#ffd23a", "#c0392b"))
    S.group = "Boutiques"; boutique(S, 76, -13, 0); boutique(S, -72, -13, 0, "#e5322f", "VENDRE")
    S.group = "Coffre"; coffre(S, 54, -15, 0)
    # couloir de tir
    for bi, c in enumerate(BIOMES_B):
        nom = c[0]; S.group = "Zone_" + nom; y0 = 2 + bi * L; y1 = y0 + L; z = -10 + bi * 4; S.checker("Sol", -W, W, y0, y1, z, c[1], c[2], thick=6)
        for s in (-1, 1):
            paroi(y0, y1, s * W, s, z, c, z + 50 if bi == 0 else z + 44)
            for yy in (y0 + 30, y0 + 82): grotte(S, s * W, yy, z, s, c[7])
        top = (z + 50 if bi == 0 else z + 44)
        yd = y0 + L - 7; S.box("LigneDistance", (0, yd, z + .07), (2 * W, 1.6, .24), "#ffffff", mat="smooth", collide=False); S.label(f"{(bi + 1) * 100}m", (15 * (1 if bi % 2 else -1), yd - 2, z + 4.5), "#ffffff", 8)      # repere de distance
        kind, col, tr, fr = {"FERME": ("feuillu", "#5be01f", "#8a3f17", "#ffd52b"), "FORET": ("feuillu", "#a83aa0", "#f1ede6", None), "SAVANE": ("acacia", "#8fc42e", "#8a5228", None), "MARAIS": ("feuillu", "#2f8f4d", "#4f4030", None),
                             "NEIGE": ("sapin", "#bfe6ff", "#6a4326", None), "HANTE": ("mort", "#1c1426", "#1c1426", None), "VOLCAN": ("mort", "#241a22", "#241a22", None)}[nom]
        for s in (-1, 1):
            for yy in (y0 + 12, y0 + 56, y0 + 102): tree_b(S, s * (W - 13 + R.uniform(-3, 3)), yy + R.uniform(-4, 4), z, col, tr, R, .9, fr, kind)
            for yy in (y0 + 20, y0 + 64, y0 + 98): tree_b(S, s * (W + 26 + R.uniform(-3, 3)), yy, top + 17, col, tr, R, 1.5 if bi == 0 else 1.25, fr, kind)
        petits(S, nom, y0, z, W, R)
        for k, a in enumerate(c[8]): S.mob("voxel", a, (((-1) ** k) * (6 + 5 * (k % 3)) + (4 if k % 3 == 0 else -4), y0 + 16 + k * (L - 34) / max(1, len(c[8]) - 1), z), 180 + (-1) ** k * 38, {"Dragon": 1.2}.get(a, 1.0))
    S.group = "Fond"; y = 2 + len(BIOMES_B) * L; S.box("MurFond", (0, y + 6, 40), (2 * W + 24, 12, 110), "#2e2129"); S.label("TIRE SUR UN ANIMAL !", (0, 40, 44), "#ffffff", 7)
    return S.decoller()


def petits(S, nom, y0, z, W, R):
    for k in range(5):
        x, y = R.choice((-1, 1)) * R.uniform(20, 38), y0 + 10 + k * 22
        if nom == "FERME" and k % 2: S.on("Caisse", x, y, z, (6, 6, 6), "#a5471b"); S.on("Couvercle", x, y, z + 6, (6.8, 6.8, 1), "#8a3a14")
        elif nom in ("FERME", "MARAIS"): c = "#79e52b" if nom == "FERME" else "#2f8f4d"; S.on("Buisson", x, y, z, (9, 7, 3), c); S.on("Buisson", x + 1, y, z + 3, (6, 5, 2.4), shade(c, 1.07))
        elif nom == "FORET": S.on("Pied", x, y, z, (2, 2, 3), "#f6e3c3"); S.on("Chapeau", x, y, z + 3, (6, 6, 2), "#ef2f3c"); S.on("Chapeau", x, y, z + 5, (4, 4, 1.2), "#ef2f3c"); S.on("Point", x + 1, y - 2.9, z + 3.6, (1.4, .6, 1), "#ffffff")
        elif nom == "SAVANE": S.on("Rocher", x, y, z, (9, 7, 4), "#d6975a"); S.on("Rocher", x + 2, y, z + 4, (5, 5, 3), "#c5854b")
        elif nom == "NEIGE":
            for dx, h, a in ((0, 11, 0), (3, 7, 14), (-3, 6, -16)): S.box("Glace", (x + dx, y, z + h / 2 - .4), (3, 3, h), "#7fdcff", (0, a, 20), tr=.1)
        elif nom == "HANTE": S.on("Citrouille", x, y, z, (6, 6, 5), "#ff8a1f"); S.on("Queue", x, y, z + 5, (1.6, 1.6, 1.6), "#3b7a2a"); [S.box("Oeil", (x + q * 1.4, y - 3, z + 3), (1.2, .4, 1.4), "#ffef5a", mat="glow") for q in (-1, 1)]
        else: S.box("Lave", (x * .5, y, z + .15), (16, 9, .5), "#ffb01f", mat="glow"); S.on("Cristal", x, y, z, (3, 3, 9), "#ff5a1f", mat="glow"); S.on("Cristal", x + 3, y, z, (2.4, 2.4, 5), "#ff8a2a", mat="glow")


def mannequin(S, x, y, z, c):
    a, b = c; S.on("Socle", x, y, z, (8, 8, 1.2), b); S.on("Socle", x, y, z + 1.2, (6, 6, 1), a); S.on("Cou", x, y, z + 2.2, (2, 2, 2), b); S.on("Buste", x, y, z + 4.2, (6, 4, 5), a); S.on("Epaule", x, y, z + 7.6, (9, 3, 2), a); S.on("Tete", x, y, z + 9.6, (5, 5, 4.6), a)
    for q in (-1, 1): S.box("Oeil", (x + q * 1.2, y + 2.6, z + 12), (1.3, .3, .4), "#15151b", (0, 45, 0), "smooth"); S.box("Oeil", (x + q * 1.2, y + 2.61, z + 12), (1.3, .3, .4), "#15151b", (0, -45, 0), "smooth")
    for i in range(18): t = 2 * math.pi * i / 18; S.box("Cercle", (x + math.cos(t) * 10, y + math.sin(t) * 10, .15), (2.3, .7, .3), "#ffffff", (0, 0, math.degrees(t) + 90), "glow", collide=False)
    S.label("+1 / tir", (x, y, z + 17), "#ff4d42", 2.4)


def boutique(S, x, y, z, col="#1fae4c", nom="ARMURERIE"):
    awning(S, x, y, z, 24, 13, col, face=-1, label=nom, lab_col=shade(col, 1.5)); 
    if col == "#1fae4c":
        for i, (dx, zz, c) in enumerate(((-6, 4.4, "#4fd6ff"), (0, 4.4, "#ff5aa8"), (6, 4.4, "#ffd23a"), (-4, 7, "#8a35e8"), (4, 7, "#5ee03a"))):
            yy = y - (6.8 if zz < 5 else -5.2); S.box("Fusil", (x + dx, yy, zz + .5), (5, .7, .8), c); S.box("Crosse", (x + dx - 2, yy, zz + .1), (1.4, .7, 1.2), "#3a2a22"); S.box("Lunette", (x + dx + .4, yy, zz + 1.2), (1.8, .5, .5), "#20222c", mat="smooth")


def coffre(S, x, y, z):
    a, b = "#ffc928", "#c98a12"; S.on("Base", x, y, z, (12, 8, 5), a); S.on("Couvercle", x, y, z + 5, (12.6, 8.6, 3.4), a); S.on("Bande", x, y, z + 4.4, (13, 9, 1), b); S.on("Serrure", x, y - 4.4, z + 3.4, (2.6, .8, 3), "#5b3933")
    for q in (-1, 1): S.on("Coin", x + q * 5.6, y, z, (1.8, 8.8, 8.8), b)
    S.label("GRATUIT", (x, y, z + 13), "#ffe14a", 3.4)
