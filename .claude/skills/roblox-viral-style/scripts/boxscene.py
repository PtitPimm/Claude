"""boxscene : une map = une liste de paves + etiquettes + emplacements de mobs.
La meme liste donne l'apercu Blender ET la place Roblox (.rbxlx), donc l'image montre bien ce qui est dans le fichier."""
import math, random, base64, struct
from xml.sax.saxutils import escape
import bpy  # a charger avant mathutils
import numpy as np
from mathutils import Vector, Matrix, Euler
from studkit import Builder, STUD, PLAIN, GLOW, rgb, shade, greedy

MATS = {"stud": STUD, "smooth": PLAIN, "glow": GLOW}


class Scene:
    def __init__(self, name, stud=1.0, seed=1):
        self.name, self.stud, self.R = name, stud, random.Random(seed); self.parts, self.labels, self.spots = [], [], []; self.group = "Decor"

    def box(self, name, c, s, color, rot=(0, 0, 0), mat="stud", tr=0.0, collide=True):
        """c = centre, s = taille, Z vers le haut, en studs Roblox"""
        self.parts.append(dict(name=name, c=tuple(c), s=tuple(s), color=rgb(color), rot=tuple(rot), mat=mat, tr=tr, collide=collide, group=self.group))

    def on(self, name, x, y, z, s, color, **k):
        """pave pose sur la hauteur z"""
        self.box(name, (x, y, z + s[2] / 2), s, color, **k)

    def checker(self, name, x0, x1, y0, y1, z, light, dark, cell=8, thick=2):
        """sol a damier : une dalle claire + une case foncee sur deux, a peine plus haute"""
        self.box(name, ((x0 + x1) / 2, (y0 + y1) / 2, z - thick / 2), (x1 - x0, y1 - y0, thick), light)
        nx, ny = round((x1 - x0) / cell), round((y1 - y0) / cell)
        for i in range(nx):
            for j in range(ny):
                if (i + j) % 2: self.box("Case", (x0 + (i + .5) * cell, y0 + (j + .5) * cell, z - .5 + .04), (cell - .04, cell - .04, 1), dark)

    def label(self, text, pos, color="#ffffff", size=3.0):
        """texte flottant, toujours tourne vers la camera"""
        self.labels.append(dict(text=text, pos=tuple(pos), color=rgb(color), size=size, group=self.group))

    def ecrit(self, text, pos, rz, w, h, color="#ffffff"):
        """texte a plat sur un panneau, dans un cadre w x h. rz = 0 : lisible depuis +Y ; \\n = nouvelle ligne"""
        L = text.split("\n"); size = min(h / len(L) * .8, w / (max(map(len, L)) * .52))
        self.labels.append(dict(text=text, pos=tuple(pos), color=rgb(color), size=size, group=self.group, plat=(rz, w, h)))

    def mob(self, kind, name, pos, rz=0, scale=1.0, **k):
        self.spots.append(dict(kind=kind, name=name, pos=tuple(pos), rz=rz, scale=scale, **k))

    # ---------------------------------------------------------------- controle
    def faces_confondues(self, tol=.004, aire=.3):
        """Paires de pieces de couleurs differentes dont une face visible est au meme endroit : elles scintillent dans Roblox."""
        P = [p for p in self.parts if not any(p["rot"]) and p["tr"] < 1]; c, s = (np.array([p[k] for p in P], float) for k in ("c", "s")); lo, hi = c - s / 2, c + s / 2; out = []
        for ax in range(3):
            u, v = [a for a in range(3) if a != ax]
            for sens, F in ((1, hi), (-1, lo)):
                if ax == 2 and sens < 0: continue                         # le dessous ne se voit pas
                ordre = np.argsort(F[:, ax]); val = F[ordre, ax]
                for n, i in enumerate(ordre):
                    m = n + 1
                    while m < len(ordre) and val[m] - val[n] < tol:
                        j = ordre[m]; m += 1
                        if P[i]["color"] == P[j]["color"]: continue
                        a0, a1 = max(lo[i, u], lo[j, u]), min(hi[i, u], hi[j, u]); b0, b1 = max(lo[i, v], lo[j, v]), min(hi[i, v], hi[j, v])
                        if a1 - a0 < .05 or b1 - b0 < .05 or (a1 - a0) * (b1 - b0) < aire: continue
                        vu = 0                                            # la zone commune est-elle cachee par une autre piece ?
                        for fu in (.1, .5, .9):
                            for fv in (.1, .5, .9):
                                q = np.zeros(3); q[ax] = F[i, ax] + sens * .06; q[u] = a0 + (a1 - a0) * fu; q[v] = b0 + (b1 - b0) * fv
                                vu += not np.any(np.all((lo < q) & (hi > q), axis=1))
                        if vu: out.append((P[i], P[j], ax, sens, round((a1 - a0) * (b1 - b0), 1)))
        return out

    def decoller(self, pas=.03, tours=8):
        """Recule de quelques centiemes de stud la plus grosse piece de chaque paire confondue. A appeler en fin de map."""
        for _ in range(tours):
            R = self.faces_confondues()
            if not R: return self
            fait = set()
            for p, q, ax, sens, _a in R:
                g = max(p, q, key=lambda k: math.prod(k["s"])); cle = (id(g), ax, sens)
                if cle in fait: continue
                fait.add(cle); c, t = list(g["c"]), list(g["s"]); t[ax] -= pas; c[ax] -= sens * pas / 2; g["c"], g["s"] = tuple(c), tuple(t)
        return self

    # ---------------------------------------------------------------- Blender
    def to_blender(self, coll=None):
        b = Builder(self.name, self.stud)
        for p in self.parts:
            if p["tr"] >= 1: continue
            b.box(p["c"], p["s"], p["color"], p["rot"], 0, MATS[p["mat"]])
        return b.build(0, coll)

    # ---------------------------------------------------------------- Roblox
    def to_rbxlx(self, path, voxel_models=None, lighting=None):
        """voxel_models : {nom: dict voxel} pour ecrire les mobs en cubes directement en Parts."""
        out, n = [], [0]
        C = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
        def ref(): n[0] += 1; return f"RBX{n[0]:08X}"
        def cf(m, t): r = C @ m @ C.transposed(); return "<X>%.4f</X><Y>%.4f</Y><Z>%.4f</Z>" % (t[0], t[2], -t[1]) + "".join(f"<R{i}{j}>{r[i][j]:.6g}</R{i}{j}>" for i in range(3) for j in range(3))
        def part(name, c, s, col, m, mat, tr, collide):
            stud = mat == "stud"; surf = "".join(f'<token name="{f}Surface">{3 if stud else 0}</token>' for f in ("Top", "Bottom", "Front", "Back", "Left", "Right"))
            rm = {"stud": 256, "smooth": 272, "glow": 288}[mat]
            r, g, b_ = col; u = 0xFF000000 | r << 16 | g << 8 | b_
            return (f'<Item class="Part" referent="{ref()}"><Properties><string name="Name">{escape(name)}</string><bool name="Anchored">true</bool><bool name="CanCollide">{str(bool(collide)).lower()}</bool>'
                    f'<CoordinateFrame name="CFrame">{cf(m, c)}</CoordinateFrame><Color3uint8 name="Color3uint8">{u}</Color3uint8><token name="Material">{rm}</token>'
                    f'<float name="Transparency">{tr:g}</float>{surf}<Vector3 name="size"><X>{s[0]:.4f}</X><Y>{s[2]:.4f}</Y><Z>{s[1]:.4f}</Z></Vector3></Properties></Item>')
        def folder(cls, name, inner, props=""): return f'<Item class="{cls}" referent="{ref()}"><Properties><string name="Name">{escape(name)}</string>{props}</Properties>{inner}</Item>'
        eul = lambda r: Euler([math.radians(a) for a in r]).to_matrix()
        groups = {}
        for p in self.parts: groups.setdefault(p["group"], []).append(part(p["name"], p["c"], p["s"], p["color"], eul(p["rot"]), p["mat"], p["tr"], p["collide"]))
        for l in self.labels:
            r, g, b_ = (v / 255 for v in l["color"]); w = l["size"] * max(4, len(l["text"])) * .75
            plat = l.get("plat")
            cadre = (f'<Item class="SurfaceGui" referent="{ref()}"><Properties><string name="Name">Etiquette</string><token name="Face">5</token><token name="SizingMode">1</token><float name="PixelsPerStud">40</float></Properties>' if plat else
                     f'<Item class="BillboardGui" referent="{ref()}"><Properties><string name="Name">Etiquette</string><UDim2 name="Size"><XS>{w:.1f}</XS><XO>0</XO><YS>{l["size"]:.1f}</YS><YO>0</YO></UDim2><bool name="AlwaysOnTop">false</bool><float name="MaxDistance">400</float></Properties>')
            ui = (cadre +
                  f'<Item class="TextLabel" referent="{ref()}"><Properties><string name="Name">Texte</string><string name="Text">{escape(l["text"])}</string><bool name="TextScaled">true</bool><float name="BackgroundTransparency">1</float><UDim2 name="Size"><XS>1</XS><XO>0</XO><YS>1</YS><YO>0</YO></UDim2>'
                  f'<Color3 name="TextColor3"><R>{r:.4f}</R><G>{g:.4f}</G><B>{b_:.4f}</B></Color3><Font name="FontFace"><Family><url>rbxasset://fonts/families/FredokaOne.json</url></Family><Weight>400</Weight><Style>Normal</Style></Font></Properties>'
                  f'<Item class="UIStroke" referent="{ref()}"><Properties><string name="Name">Contour</string><Color3 name="Color"><R>0</R><G>0</G><B>0</B></Color3><float name="Thickness">3</float></Properties></Item></Item></Item>')
            t = part("Etiquette_" + l["text"][:20].replace("\n", " "), l["pos"], (plat[1], .1, plat[2]) if plat else (1, 1, 1), (255, 255, 255), eul((0, 0, plat[0] if plat else 0)), "smooth", 1, False)
            groups.setdefault(l["group"], []).append(t[:-len("</Item>")] + ui + "</Item>")
        ws = "".join(folder("Folder", g, "".join(ps)) for g, ps in groups.items())
        mobs = []
        for i, s in enumerate(self.spots):
            M = eul((0, 0, s["rz"])); base = Vector(s["pos"]); k = s["scale"]
            vm = (voxel_models or {}).get(s["name"]) if s["kind"] == "voxel" else None
            if vm:
                z0 = min(q[2] for q in vm); inner = []
                for x, y, z, sx, sy, sz, c in greedy(vm):
                    glow = isinstance(c, tuple) and len(c) == 2; col = rgb(c[0] if glow else c); ctr = Vector((x + sx / 2, y + sy / 2, z - z0 + sz / 2)) * k
                    inner.append(part("Cube", base + M @ ctr, (sx * k, sy * k, sz * k), col, M, "glow" if glow else "stud", 0, False))
                hl = f'<Item class="Highlight" referent="{ref()}"><Properties><string name="Name">ContourNoir</string><float name="FillTransparency">1</float><float name="OutlineTransparency">0</float><Color3 name="OutlineColor"><R>0</R><G>0</G><B>0</B></Color3><token name="DepthMode">1</token></Properties></Item>'
                mobs.append(folder("Model", s["name"], "".join(inner) + hl))
            else:                                         # repere : le .glb importe s'y pose avec PlacerMobs.luau
                r_ = part("Emplacement_" + s["name"], base + Vector((0, 0, .05)), (4, 4, .1), (255, 200, 40), M, "glow", .5, False)
                att = base64.b64encode(struct.pack("<I", 1) + struct.pack("<I", 7) + b"Echelle" + b"\x06" + struct.pack("<d", k)).decode()
                mobs.append(r_.replace("</Properties>", f'<BinaryString name="AttributesSerialize">{att}</BinaryString></Properties>', 1))
        ws += folder("Folder", "Mobs", "".join(mobs))
        lg = lighting or {}; amb = lg.get("ambient", (150, 150, 160)); oa = lg.get("outdoor", (170, 175, 190))
        c3 = lambda n_, c: f'<Color3 name="{n_}"><R>{c[0] / 255:.4f}</R><G>{c[1] / 255:.4f}</G><B>{c[2] / 255:.4f}</B></Color3>'
        light = folder("Lighting", "Lighting", folder("Atmosphere", "Atmosphere", "", f'<float name="Density">{lg.get("density", .22)}</float><float name="Haze">0</float>' + c3("Color", lg.get("haze", (150, 190, 255))))
                       + folder("ColorCorrectionEffect", "Couleurs", "", f'<float name="Saturation">{lg.get("saturation", .25)}</float><float name="Contrast">0.08</float>'),
                       c3("Ambient", amb) + c3("OutdoorAmbient", oa) + f'<float name="Brightness">{lg.get("brightness", 2.6)}</float><string name="TimeOfDay">14:00:00</string><bool name="GlobalShadows">true</bool>')
        spawn = f'<Item class="SpawnLocation" referent="{ref()}"><Properties><string name="Name">Depart</string><bool name="Anchored">true</bool><float name="Transparency">1</float><bool name="CanCollide">false</bool><CoordinateFrame name="CFrame">{cf(eul((0, 0, 0)), self.spawn)}</CoordinateFrame><Vector3 name="size"><X>8</X><Y>1</Y><Z>8</Z></Vector3></Properties></Item>'
        with open(path, "w", encoding="utf8") as f:
            f.write('<roblox version="4">' + folder("Workspace", "Workspace", ws + spawn, '<bool name="StreamingEnabled">true</bool>') + light + "</roblox>")
        return n[0]


# -------------------------------------------------------------------- accessoires communs
def fence(S, x0, x1, y0, y1, z, post, rail, step=11, h=4.4, gap=None, cross=True, pw=1.5):
    """cloture : poteaux fonces, deux lisses, croisillon. gap = ('y0'|'y1'|'x0'|'x1', centre, largeur) pour l'entree."""
    for key, a0, a1, fixed, horiz in (("y0", x0, x1, y0, True), ("y1", x0, x1, y1, True), ("x0", y0, y1, x0, False), ("x1", y0, y1, x1, False)):
        spans = [(a0, a1)]
        if gap and gap[0] == key: spans = [(a0, gap[1] - gap[2] / 2), (gap[1] + gap[2] / 2, a1)]
        for s0, s1 in spans:
            n = max(1, round((s1 - s0) / step)); d = (s1 - s0) / n
            for i in range(n + 1):
                a = s0 + i * d
                if (i == 0 and s0 == a0 or i == n and s1 == a1) and not horiz: continue
                p = (a, fixed) if horiz else (fixed, a); S.on("Poteau", p[0], p[1], z, (pw, pw, h + .5), post)
            for i in range(n):
                m = s0 + (i + .5) * d; L = d - pw + .3
                for zz in (h - .7, 1.0): S.box("Lisse", (m, fixed, z + zz) if horiz else (fixed, m, z + zz), (L, .7, .9) if horiz else (.7, L, .9), rail)
                if cross:
                    ang = math.degrees(math.atan2(h - 2.2, L)); LL = math.hypot(L, h - 2.2)
                    for sg, o in ((1, .06), (-1, -.06)):
                        S.box("Croisillon", (m, fixed + o, z + h / 2 + .15) if horiz else (fixed + o, m, z + h / 2 + .15), (LL, .5, .6) if horiz else (.5, LL, .6), shade(rail, .86), (0, sg * ang, 0) if horiz else (sg * ang, 0, 0))


def awning(S, x, y, z, w, d, c1, c2="#ffffff", wood="#7b5636", counter="#c9a468", face=1, label=None, lab_col="#ffffff"):
    """echoppe a auvent raye : 4 poteaux, comptoir, 7 bandes inclinees. face = +1 : devanture vers +Y"""
    S.on("Socle", x, y, z, (w + 3, d + 3, .8), shade(wood, 1.15)); z += .8
    for sx in (-1, 1):
        for sy, h in ((1, 8), (-1, 10.5)): S.on("Poteau", x + sx * w / 2, y + face * sy * d / 2, z, (1.4, 1.4, h), wood)
    S.on("Comptoir", x, y + face * d / 2, z, (w - 1.4, 1.2, 3), counter); S.on("Plateau", x, y + face * (d / 2 + .2), z + 3, (w - .6, 2.2, .5), shade(counter, 1.12))
    S.on("Fond", x, y - face * d / 2, z, (w - 1.4, .8, 9), shade(wood, .85))
    for sx in (-1, 1): S.on("Cote", x + sx * w / 2, y, z, (.8, d - 1.4, 3), counter)
    n = 7; bw = (w + 4) / n; ang = math.degrees(math.atan2(2.6, d + 3))
    for i in range(n): S.box("Auvent", (x + (i - (n - 1) / 2) * bw, y + face * .4, z + 9.7), (bw, d + 5, .9), c1 if i % 2 == 0 else c2, (-ang * face, 0, 0))
    if label: S.label(label, (x, y + face * 1, z + 14.5), lab_col, 3.4)


def panneau(S, x, y, z, w, h, frame, fill, btn, lines, rz=0):
    """panneau d'amelioration : cadre epais, fond clair, bouton lumineux"""
    M = Matrix.Rotation(math.radians(rz), 3, "Z"); P = lambda a, b, c: tuple(Vector((x, y, z)) + M @ Vector((a, b, c)))
    for sx in (-1, 1): S.box("Montant", P(sx * w / 2, 0, (h + 2.4) / 2), (1.5, 1.5, h + 2.4), frame, (0, 0, rz))
    S.box("Traverse", P(0, 0, h + 2), (w + 3, 1.8, 1.2), frame, (0, 0, rz)); S.box("Traverse", P(0, 0, 2.2), (w - 1.5, 1.3, 1), frame, (0, 0, rz)); S.box("Fond", P(0, 0, h / 2 + 2.05), (w - 1.5, .7, h - 1.2), fill, (0, 0, rz))
    S.box("Bouton", P(0, .5, 3.7), (w - 4, .5, 1.5), btn, (0, 0, rz), mat="smooth")
    if lines: S.ecrit(lines, P(0, .45, h / 2 + 2.95), rz, w - 2, h - 3.6)
