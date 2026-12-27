"""studkit : petite boite a outils Blender (module bpy) pour le style des jeux Roblox viraux a tenons.
Repere : Z vers le haut, les creatures regardent vers +Y (= avant -Z dans Roblox). 1 unite = 1 stud Roblox."""
import bpy, math, os, random
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "assets", "textures")


def lin(c):
    """'#rrggbb' ou (r,g,b) 0-255 -> lineaire RGBA."""
    if isinstance(c, str):
        c = c.lstrip("#"); c = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c)


def shade(c, k):
    return tuple(max(0, min(255, int(round(v * k)))) for v in rgb(c))


# ------------------------------------------------------------------ materiaux
def materials():
    """stud = couleur de sommet x texture de tenons ; plain = lisse ; glow = lumineux ; outline = contour noir."""
    if "stud" in bpy.data.materials:
        return [bpy.data.materials[n] for n in ("stud", "plain", "glow")]
    out = []
    for name in ("stud", "plain", "glow"):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; p = nt.nodes["Principled BSDF"]
        p.inputs["Roughness"].default_value = 0.55
        p.inputs["Specular IOR Level"].default_value = 0.3
        vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
        if name == "stud":
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, "stud_color.png"), check_existing=True)
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
            nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(vc.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], p.inputs["Base Color"])
            nm = nt.nodes.new("ShaderNodeTexImage"); nm.image = bpy.data.images.load(os.path.join(TEX, "stud_normal.png"), check_existing=True); nm.image.colorspace_settings.name = "Non-Color"
            nn = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nm.outputs[0], nn.inputs["Color"]); nt.links.new(nn.outputs[0], p.inputs["Normal"])
        else:
            nt.links.new(vc.outputs[0], p.inputs["Base Color"])
            if name == "glow":
                nt.links.new(vc.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 1.6
        out.append(m)
    return out


STUD, PLAIN, GLOW = 0, 1, 2


# ------------------------------------------------------------------ constructeur
class Builder:
    """Accumule des faces colorees. Les tenons sont poses par projection en boite, comme un MaterialVariant Roblox."""

    def __init__(self, name, stud=1.0):
        self.name, self.stud = name, stud          # stud = ecart entre deux tenons, en studs Roblox
        self.v, self.f, self.c, self.m, self.uv = [], [], [], [], []
        self.M = Matrix.Identity(4)

    # -- bas niveau
    def add(self, verts, faces, colors, mats, uvs, M=None):
        T = self.M @ (M or Matrix.Identity(4)); b = len(self.v)
        self.v += [T @ Vector(p) for p in verts]
        flip = T.determinant() < 0
        for f, c, m, u in zip(faces, colors, mats, uvs):
            f = [i + b for i in f]
            if flip: f, u = f[::-1], u[::-1]
            self.f.append(f); self.c.append(lin(c)); self.m.append(m); self.uv.append(u)

    def _boxuv(self, pts, normal):
        k = 1 / (4 * self.stud); a = [abs(x) for x in normal]
        if a[2] >= a[0] and a[2] >= a[1]: return [(p[0] * k, p[1] * k) for p in pts]
        if a[0] >= a[1]: return [(p[1] * k, p[2] * k) for p in pts]
        return [(p[0] * k, p[2] * k) for p in pts]

    # -- pave chanfreine ; un nombre entier de tenons par face
    def box(self, c, s, color, rot=(0, 0, 0), ch=0.0, mat=STUD, taper=None, colors=None):
        """c centre, s taille, rot en degres, ch chanfrein, taper=(kx,ky) reduction de la face du haut."""
        hx, hy, hz = (x / 2 for x in s); ch = min(ch, hx * .9, hy * .9, hz * .9)
        M = Matrix.Translation(c) @ Euler([math.radians(r) for r in rot]).to_matrix().to_4x4()
        tx, ty = taper or (1, 1)
        def T(p):
            t = (p[2] + hz) / (2 * hz); return (p[0] * (1 + (tx - 1) * t), p[1] * (1 + (ty - 1) * t), p[2])
        V, F, C, MM, U = [], [], [], [], []
        ax = [((1, 0, 0), 1, 2), ((0, 1, 0), 0, 2), ((0, 0, 1), 0, 1)]
        h = (hx, hy, hz); idx = {}
        def vert(p):
            key = tuple(round(x, 5) for x in p)
            if key not in idx: idx[key] = len(V); V.append(T(p))
            return idx[key]
        def quad(ps, n, col, m, uv):
            # oriente la face vers n
            a, b, d = Vector(ps[0]), Vector(ps[1]), Vector(ps[2])
            if (b - a).cross(d - a).dot(Vector(n)) < 0: ps, uv = ps[::-1], uv[::-1]
            F.append([vert(p) for p in ps]); C.append(col); MM.append(m); U.append(uv)
        side = {"+x": 0, "-x": 1, "+y": 2, "-y": 3, "+z": 4, "-z": 5}
        for a in range(3):
            u, w = [i for i in range(3) if i != a]
            nu, nw = max(1, round(s[u] / self.stud)), max(1, round(s[w] / self.stud))
            for sg in (1, -1):
                ps, uv = [], []
                for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = [0, 0, 0]; p[a] = sg * h[a]; p[u] = su * (h[u] - ch); p[w] = sw * (h[w] - ch); ps.append(tuple(p))
                    eu, ew = (p[u] + h[u]) / (2 * h[u]), (p[w] + h[w]) / (2 * h[w]); uv.append((eu * nu / 4, ew * nw / 4))
                n = [0, 0, 0]; n[a] = sg
                key = ("+" if sg > 0 else "-") + "xyz"[a]
                quad(ps, n, (colors or {}).get(key, color), mat, uv)
        if ch > 0:
            m2 = PLAIN if mat == STUD else mat; e = [(0, 0)] * 4
            for a in range(3):
                u, w = [i for i in range(3) if i != a]
                for su in (1, -1):
                    for sw in (1, -1):
                        ps = []
                        for sa, which in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                            p = [0, 0, 0]; p[a] = sa * (h[a] - ch)
                            p[u] = su * (h[u] - (0 if which else ch)); p[w] = sw * (h[w] - (ch if which else 0)); ps.append(tuple(p))
                        n = [0, 0, 0]; n[u] = su; n[w] = sw; quad(ps, n, color, m2, list(e))
            for sx in (1, -1):
                for sy in (1, -1):
                    for sz in (1, -1):
                        ps = [(sx * hx, sy * (hy - ch), sz * (hz - ch)), (sx * (hx - ch), sy * hy, sz * (hz - ch)), (sx * (hx - ch), sy * (hy - ch), sz * hz)]
                        quad(ps, (sx, sy, sz), color, m2, [(0, 0)] * 3)
        self.add(V, F, C, MM, U, M)

    # -- prisme (forme plate extrudee) : oreilles, ailes, plaques, flammes
    def prism(self, poly, thick, color, M=None, mat=STUD, edge=None):
        """poly : points (x, z) dans le sens anti-horaire, extrude selon Y et centre."""
        n = len(poly); t = thick / 2
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        if area < 0: poly = poly[::-1]
        V = [(x, -t, z) for x, z in poly] + [(x, t, z) for x, z in poly]
        k = 1 / (4 * self.stud)
        F = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
        U = [[(V[i][0] * k, V[i][2] * k) for i in f] for f in F]; C = [color, color]; MM = [mat, mat]
        for i in range(n):
            j = (i + 1) % n; F.append([j, i, i + n, j + n]); U.append([(0, 0)] * 4); C.append(edge or color); MM.append(PLAIN if mat == STUD else mat)
        self.add(V, F, C, MM, U, M)

    # -- corps lisse : anneaux relies le long d'une colonne vertebrale
    def loft(self, secs, color, n=12, mat=STUD, caps=True, p=2.5):
        """secs : [(centre, largeur, hauteur[, p])]. color : couleur ou fonction(u 0..1, angle en degres, 90 = dos, 270 = ventre)."""
        L = Loft(secs, n, p); V = [v for r in L.rings for v in r]; F, C, MM, U = [], [], [], []
        m = len(L.rings)
        def put(f, u, a):
            pts = [V[i] for i in f]; nr = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[-1]) - Vector(pts[0]))
            col = color(u, a) if callable(color) else color
            F.append(f); C.append(col); MM.append(mat); U.append(self._boxuv(pts, nr))
        for i in range(m - 1):
            for k in range(n):
                k2 = (k + 1) % n
                put([i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k], (i + .5) / (m - 1), ((k + .5) / n * 360) % 360)
        if caps:
            put(list(range(n))[::-1], 0, 0); put([(m - 1) * n + k for k in range(n)], 1, 0)
        # verifie l'orientation avec le premier quadrilatere
        a, b, c = (Vector(V[i]) for i in F[0][:3]); mid = (a + c) / 2
        if (b - a).cross(c - a).dot(mid - Vector(L.c[0]) * .5 - Vector(L.c[1]) * .5) < 0:
            F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
        self.add(V, F, C, MM, U); return L

    # -- rayure arrondie posee sur un loft (motif net, comme peint)
    def stripe(self, L, u, a0, a1, width, color, off=0.07, slant=0.0, mat=STUD, seg=14):
        """u position 0..1 ; a0->a1 angles en degres ; width en studs ; slant decale u le long de la rayure."""
        length = sum((L.at(u, a0 + (a1 - a0) * i / 20) - L.at(u, a0 + (a1 - a0) * (i + 1) / 20)).length for i in range(20))
        du = width / 2 / max(L.length, 1e-6); r = min(.5, width / 2 / max(length, 1e-6)); V, F = [], []
        for i in range(seg + 1):
            t = i / seg; t2 = t
            e = min(t, 1 - t); k = math.sqrt(max(0, 1 - (1 - min(1, e / r)) ** 2)) if r > 0 else 1
            k = max(k, .12); uu = u + slant * (t2 - .5); a = a0 + (a1 - a0) * t2
            V += [tuple(L.at(uu - du * k, a, off)), tuple(L.at(uu, a, off * 1.25)), tuple(L.at(uu + du * k, a, off))]
        for i in range(seg):
            for q in (0, 1): F.append([i * 3 + q, i * 3 + q + 1, (i + 1) * 3 + q + 1, (i + 1) * 3 + q])
        U = []
        for f in F:
            ps = [V[i] for i in f]; nr = (Vector(ps[1]) - Vector(ps[0])).cross(Vector(ps[2]) - Vector(ps[0])); U.append(self._boxuv(ps, nr))
        c0 = Vector(L.at(u, (a0 + a1) / 2)); out = c0 - Vector(L.center(u)); f = F[seg]
        if (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]])).dot(out) < 0:
            F = [x[::-1] for x in F]; U = [x[::-1] for x in U]
        self.add(V, F, [color] * len(F), [mat] * len(F), U)

    # -- cone / griffe / dent / corne courbe
    def horn(self, pts, r0, color, n=6, r1=0.02, mat=PLAIN, flat=1.0):
        m = len(pts); self.loft([(p, 2 * (r0 + (r1 - r0) * i / (m - 1)), 2 * flat * (r0 + (r1 - r0) * i / (m - 1))) for i, p in enumerate(pts)], color, n=n, mat=mat, p=2)

    def flame(self, c, s, cols=("#ff5a1f", "#ffb02e"), rot=0, tilt=0, mat=GLOW):
        """Flamme plate a trois pointes, coeur clair."""
        shape = [(-.5, 0), (-.62, .45), (-.35, .9), (-.28, .55), (-.05, 1.35), (.12, .75), (.34, 1.05), (.6, .4), (.45, 0)]
        for k, col, th in ((1, cols[0], .28), (.6, cols[1], .42)):
            M = Matrix.Translation(c) @ Euler((math.radians(tilt), 0, math.radians(rot))).to_matrix().to_4x4()
            self.prism([(x * s * k, z * s * k) for x, z in shape], th * s, col, M, mat)

    # -- voxels : un tenon par cube
    def voxels(self, vox, size=1.0, origin=(0, 0, 0)):
        """vox : {(x,y,z): couleur ou (couleur, materiau)}"""
        D = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ((-1, 0, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]),
             ((0, 1, 0), [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]), ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
             ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), ((0, 0, -1), [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)])]
        V, F, C, MM, U = [], [], [], [], []; o = origin
        for (x, y, z), col in vox.items():
            col, mt = col if isinstance(col, tuple) and len(col) == 2 else (col, STUD)
            for d, q in D:
                if (x + d[0], y + d[1], z + d[2]) in vox: continue
                b = len(V); V += [((x + a) * size + o[0], (y + e) * size + o[1], (z + g) * size + o[2]) for a, e, g in q]
                s = (x * 7 + y * 3 + z) % 4 / 4, (x + y * 5 + z * 3) % 4 / 4
                F.append([b, b + 1, b + 2, b + 3]); C.append(col); MM.append(mt); U.append([(s[0], s[1]), (s[0] + .25, s[1]), (s[0] + .25, s[1] + .25), (s[0], s[1] + .25)])
        self.add(V, F, C, MM, U)

    # -- finition
    def mirror_x(self, fn):
        """execute fn puis son miroir gauche/droite."""
        fn(); keep = self.M; self.M = keep @ Matrix.Scale(-1, 4, (1, 0, 0)); fn(); self.M = keep

    def build(self, smooth=35, coll=None):
        me = bpy.data.meshes.new(self.name); me.from_pydata([tuple(v) for v in self.v], [], self.f)
        for m in materials(): me.materials.append(m)
        me.polygons.foreach_set("material_index", self.m)
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); uv = me.uv_layers.new(name="UVMap")
        cs, us = [], []
        for c, u in zip(self.c, self.uv):
            for q in u: cs += c; us += q
        ca.data.foreach_set("color", cs); uv.data.foreach_set("uv", us)
        me.update()
        if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
        ob = bpy.data.objects.new(self.name, me); (coll or bpy.context.scene.collection).objects.link(ob); return ob


class Loft:
    def __init__(self, secs, n, p):
        self.n = n; self.c = [Vector(s[0]) for s in secs]; self.rings = []; m = len(secs); side = Vector((1, 0, 0))
        self.length = sum((self.c[i + 1] - self.c[i]).length for i in range(m - 1))
        for i, s in enumerate(secs):
            t = (self.c[min(i + 1, m - 1)] - self.c[max(i - 1, 0)]).normalized()
            side = side - t * side.dot(t)
            side = side.normalized() if side.length > 1e-4 else t.orthogonal().normalized()
            up = side.cross(t)
            if i == 0 and up.z < 0 and abs(up.z) > .05: pass
            q = s[3] if len(s) > 3 else p; ring = []
            for k in range(n):
                a = 2 * math.pi * k / n; ca, sa = math.cos(a), math.sin(a)
                x = math.copysign(abs(ca) ** (2 / q), ca) * s[1] / 2; z = math.copysign(abs(sa) ** (2 / q), sa) * s[2] / 2
                ring.append(tuple(self.c[i] + side * x + up * z))
            self.rings.append(ring)

    def center(self, u):
        x = max(0, min(.9999, u)) * (len(self.c) - 1); i = int(x); return self.c[i].lerp(self.c[i + 1], x - i)

    def at(self, u, ang, off=0.0):
        x = max(0, min(.9999, u)) * (len(self.rings) - 1); i = int(x); f = x - i
        y = (ang % 360) / 360 * self.n; k = int(y) % self.n; g = y - int(y); k2 = (k + 1) % self.n
        A, B = self.rings[i], self.rings[i + 1]
        p = Vector(A[k]).lerp(Vector(A[k2]), g).lerp(Vector(B[k]).lerp(Vector(B[k2]), g), f)
        if off:
            d = p - self.center(u); d.normalize(); p = p + d * off
        return p


# ------------------------------------------------------------------ voxels : aides de modelage
class Vox(dict):
    def box(self, x0, x1, y0, y1, z0, z1, c):
        """bornes incluses"""
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1): self[(x, y, z)] = c
        return self

    def ball(self, cx, cy, cz, rx, ry, rz, c, p=2.6, cut=None):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
                for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                    if abs((x - cx) / rx) ** p + abs((y - cy) / ry) ** p + abs((z - cz) / rz) ** p <= 1 and (not cut or cut(x, y, z)): self[(x, y, z)] = c
        return self

    def sym(self, c2=1):
        """miroir gauche/droite autour de x = -0.5 (corps de largeur paire)"""
        for (x, y, z), c in list(self.items()): self.setdefault((-1 - x, y, z), c)
        return self

    def paint(self, fn):
        for k in list(self):
            c = fn(*k, self[k])
            if c is not None: self[k] = c
        return self


def greedy(vox):
    """Fusionne les cubes de meme couleur en paves : [(x0,y0,z0, sx,sy,sz, couleur)] pour faire de simples Parts."""
    left = dict(vox); out = []
    for k in sorted(vox, key=lambda k: (k[2], k[1], k[0])):
        if k not in left: continue
        c = left[k]; x, y, z = k; sx = sy = sz = 1
        while left.get((x + sx, y, z)) == c: sx += 1
        while all(left.get((x + i, y + sy, z)) == c for i in range(sx)): sy += 1
        while all(left.get((x + i, y + j, z + sz)) == c for i in range(sx) for j in range(sy)): sz += 1
        for i in range(sx):
            for j in range(sy):
                for l in range(sz): del left[(x + i, y + j, z + l)]
        out.append((x, y, z, sx, sy, sz, c))
    return out


# ------------------------------------------------------------------ scene et rendu
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def outline(ob, t=0.09):
    """Contour noir facon Highlight de Roblox : coque retournee."""
    m = bpy.data.materials.get("outline")
    if not m:
        m = bpy.data.materials.new("outline"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        o = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader"); g = nt.nodes.new("ShaderNodeNewGeometry")
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.004, .004, .008, 1); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        nt.links.new(g.outputs["Backfacing"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(e.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o.inputs[0])
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.normal_update()
    # poussee le long de la moyenne des normales uniques : les coins des paves restent fermes
    push = {}
    for v in bm.verts:
        ns = []
        for f in v.link_faces:
            if all((f.normal - q).length > .05 for q in ns): ns.append(f.normal.copy())
        d = sum(ns, Vector()); push[v.index] = d.normalized() * t * min(1.8, max(1, 1 / max(.35, d.length / max(1, len(ns))))) if d.length > 1e-6 else Vector()
    for v in bm.verts: v.co += push[v.index]
    me = bpy.data.meshes.new(ob.name + "_outline"); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(m)
    me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    o2 = bpy.data.objects.new(me.name, me); ob.users_collection[0].objects.link(o2); o2.matrix_world = ob.matrix_world.copy(); o2.parent = ob; o2.matrix_parent_inverse = ob.matrix_world.inverted()
    o2.visible_shadow = o2.visible_diffuse = o2.visible_glossy = False; return o2


def world(sky=("#0b68f0", "#7fc4ff"), sun=3.2, sun_rot=(42, 0, 35), ambient=1.0):
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); mix = nt.nodes.new("ShaderNodeMixShader"); lp = nt.nodes.new("ShaderNodeLightPath")
    amb = nt.nodes.new("ShaderNodeBackground"); amb.inputs[0].default_value = lin("#e6eeff"); amb.inputs[1].default_value = ambient
    cam = nt.nodes.new("ShaderNodeBackground"); g = nt.nodes.new("ShaderNodeValToRGB"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    g.color_ramp.elements[0].color = lin(sky[1]); g.color_ramp.elements[1].color = lin(sky[0]); g.color_ramp.elements[1].position = .45
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], g.inputs[0]); nt.links.new(g.outputs[0], cam.inputs[0])
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); nt.links.new(amb.outputs[0], mix.inputs[1]); nt.links.new(cam.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    l = bpy.data.lights.new("sun", "SUN"); l.energy = sun; l.angle = math.radians(1.2); l.color = (1, .97, .9)
    o = bpy.data.objects.new("sun", l); o.rotation_euler = [math.radians(a) for a in sun_rot]; sc.collection.objects.link(o)


def camera(loc, target, fov=50):
    sc = bpy.context.scene; c = bpy.data.cameras.new("cam"); c.angle = math.radians(fov); c.clip_end = 6000
    o = bpy.data.objects.new("cam", c); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o; return o


def render(path, w=1280, h=720, samples=32):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = os.path.abspath(path); sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)


def export_glb(obs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_apply=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
