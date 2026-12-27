"""Construit tout. Exemples :
  python build.py glb  <dossier>                    -> un .glb par mob, oeuf et nid
  python build.py place <couloir|allee> <dossier>   -> la place Roblox .rbxlx
  python build.py vue <couloir|allee> <n> <image.png> [largeur hauteur echantillons]
  python build.py apercus <dossier> [0/3]            -> toutes les images (lot 0 sur 3, pour partager le travail)
  python build.py planche <nom> <image.png>         -> planche de mobs (familiers, gardiens, voxel1, voxel2, variantes)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studkit import *
import studkit, mobs_couloir as A, mobs_voxel as V, maps

FONT = os.environ.get("POLICE")          # .ttf arrondi pour les etiquettes des apercus (facultatif)
VUES = {
    "couloir": [((0, 30, 24), (0, 330, 6), 72), ((-40, 372, 30), (18, 430, 6), 62), ((0, 150, 120), (0, 520, -20), 60), ((-10, 505, 13), (34, 552, 7), 62), ((-22, 92, 22), (-88, 28, 3), 62), ((-8, 652, 16), (30, 712, 9), 62), ((34, 742, 22), (-20, 830, 12), 66)],
    "allee": [((0, -16, 17), (0, 260, 4), 72), ((-60, -8, 34), (40, -110, 4), 66), ((-84, -20, 60), (20, 190, -4), 62), ((-18, 118, 26), (4, 250, 6), 68), ((0, 556, 44), (0, 720, 16), 66), ((52, -62, 13), (70, -8, 7), 62)]}


def texte(l, cam):
    c = bpy.data.curves.new("t", "FONT"); c.body = l["text"]; c.size = l["size"]; c.align_x = c.align_y = "CENTER"; c.extrude = .02
    if FONT: c.font = bpy.data.fonts.load(FONT, check_existing=True)
    for k, (col, off, dz) in enumerate(((l["color"], 0, .12), ((8, 8, 12), l["size"] * .05, 0))):
        d = c if k == 0 else c.copy(); d.offset = off; d.materials.clear(); m = bpy.data.materials.new("t"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = lin(col); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); d.materials.append(m)
        ob = bpy.data.objects.new("t", d); q = (Matrix.Rotation(math.radians(l["plat"][0]), 3, "Z") @ Vector((0, 1, 0)) if l.get("plat") else cam.location - Vector(l["pos"])).to_track_quat("Z", "Y"); ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = q; ob.location = Vector(l["pos"]) + q @ Vector((0, 0, dz * (.5 if l.get("plat") else 1))); bpy.context.scene.collection.objects.link(ob); ob.visible_shadow = False


def voxels_de(s):
    v = V.ALL[s["name"]](); return V.variante(v, s["var"]) if s.get("var") else v


def pose(s, cache):
    """place un mob, un oeuf ou un nid dans l'apercu"""
    key = (s["kind"], s["name"], s.get("var")); loc, rz, k = s["pos"], s["rz"], s["scale"]; objs = []
    def inst(key, fn, ol):
        if key not in cache: o = fn(); cache[key] = (o, outline(o, ol) if ol else None); o.hide_render = True; [setattr(c, "hide_render", True) for c in cache[key] if c]
        for src in cache[key]:
            if src: n = bpy.data.objects.new(src.name, src.data); n.location = loc; n.rotation_euler.z = math.radians(rz); n.scale = (k,) * 3; bpy.context.scene.collection.objects.link(n); objs.append(n); n.visible_shadow = "outline" not in src.name; n.visible_diffuse = n.visible_glossy = n.visible_shadow
    if s["kind"] == "voxel": inst(key, lambda: V.mob(s["name"], 1.0, s.get("var")).build(0), .16)
    elif s["kind"] == "glb": inst(key, lambda: A.ALL[s["name"]]().build(), .05)
    elif s["kind"] == "oeuf": inst(key, lambda: A.OEUFS[s["name"]]().build(), .05)
    elif s["kind"] == "nid":
        inst(("nid", "", None), lambda: A.nid().build(), 0); loc = (loc[0], loc[1], loc[2] + .5 * k); k = k * .82; inst(("oeuf", s["name"], None), lambda: A.OEUFS[s["name"]]().build(), 0)
    if s.get("zzz"):
        bb = max(v[2] for v in cache[key][0].bound_box) * k
        return [dict(text="Z", pos=(loc[0] - 5, loc[1] - 6, bb + 3), color=(110, 220, 255), size=5), dict(text="z", pos=(loc[0] - 1, loc[1] - 6, bb + 7), color=(110, 220, 255), size=3.6)]
    return []


def vue(nom, n, out, w=1280, h=720, sp=16):
    reset(); S = getattr(maps, nom)(); S.to_blender(); cache = {}; loc, tgt, fov = VUES[nom][n]; cam = camera(loc, tgt, fov); L = list(S.labels)
    fwd = (Vector(tgt) - Vector(loc)).normalized()
    for s in S.spots:
        if (Vector(s["pos"]) - Vector(loc)).dot(fwd) > -30: L += pose(s, cache)
    for l in L:
        d = Vector(l["pos"]) - Vector(loc)
        if 4 < d.dot(fwd) and d.length < 420: texte(l, cam)
    sol = lambda q: (-10 + 4 * int((q.y - 2) // 112)) if nom == "allee" and q.y > 2 else 0      # hauteur du sol sous le personnage
    for t in (34, 26, 42, 20, 52):          # premier endroit libre devant la camera
        q = Vector((loc[0] + fwd.x * t + 5, loc[1] + fwd.y * t, 0))
        if all((Vector((s["pos"][0], s["pos"][1], 0)) - q).length > (26 if s["name"] in ("TRex", "Drake", "Dragon", "Elephant", "Araignee") else 10) for s in S.spots): break
    p = A.perso().build(); p.location = (q.x, q.y, sol(q)); p.rotation_euler.z = math.atan2(-fwd.x, fwd.y)
    world(("#1e8be6", "#a6dcf4") if nom == "couloir" else ("#0b62ec", "#64b4ff"), sun=1.55, sun_rot=(34, 0, 150) if nom == "couloir" else (27, 0, 165), ambient=.8); render(out, w, h, sp); return len(S.parts)


def planche(nom, out, w=1440, h=540, sp=20):
    reset(); x = 0; H = 0
    G = dict(familiers=("A", ["Poule", "Renard", "Ourson", "Grenouille"], 35), gardiens=("A", ["TRex", "Mammouth", "Poulpe", "Drake"], 48), voxel1=("B", ["Poussin", "Cochon", "Vache", "Champi", "Crocodile"], 35), voxel2=("B", ["Elephant", "Araignee", "Dragon"], 35), variantes=("B", ["Vache", "Vache:Or", "Vache:Argent", "Vache:Rubis"], 35))
    fam, names, ang = G[nom]
    for n in names:
        a, _, var = n.partition(":"); o = A.ALL[a]().build() if fam == "A" else V.mob(a, 1.0, var or None).build(0); outline(o, .07 if fam == "A" else .13); bb = [Vector(c) for c in o.bound_box]
        wd, dp = (max(b[i] for b in bb) - min(b[i] for b in bb) for i in (0, 1)); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); r = (wd * c + dp * s) / 2; cy = (max(b.y for b in bb) + min(b.y for b in bb)) / 2
        o.rotation_euler.z = math.radians(-ang); x += r; o.location = (x - cy * s, -cy * c, 0); x += r + 2.5; H = max(H, max(b.z for b in bb))
        if fam == "A" and nom == "familiers": e = A.OEUFS[a]().build(); outline(e, .07); e.location = (x + 1.5, 3, 0); x += 6.5
    g = Builder("sol", 1.0 if fam == "A" else 2.0); c1, c2 = ("#8fdc3a", "#99e83f") if fam == "A" else ("#43eb15", "#58ff1c")
    for i in range(-26, int(x / 8) + 26):
        for j in range(-44, 9): g.box((i * 8 + 4, j * 8 + 4, -.5), (8, 8, 1), c1 if (i + j) % 2 else c2)
    g.build(0); p = A.perso().build(); p.location = (-4, 4, 0); outline(p, .06); W = x + 6
    world(("#2f8fe0", "#a8dcf5") if fam == "A" else ("#0b68f0", "#5fb0ff"), sun=1.8, sun_rot=(48, 0, 150), ambient=.68); cx = x / 2 - 3.5; D = max(W * 1.08, H * 1.3 * w / h) / (2 * math.tan(math.radians(17))); camera((cx, D, H * .5 + D * .24), (cx, 0, H * .46), 34); render(out, w, h, sp)      # cadre serre sur les mobs


def glb(d):
    os.makedirs(d, exist_ok=True); tot = []
    J = [("couloir_" + k, lambda f=f: f().build()) for k, f in A.ALL.items()] + [("couloir_oeuf_" + k, lambda f=f: f().build()) for k, f in A.OEUFS.items()] + [("couloir_nid", lambda: A.nid().build())]
    J += [("couloir_TRex_debout_yeux", lambda: A.trex(False).build())] + [("voxel_" + k, lambda k=k: V.mob(k).build(0)) for k in V.ALL] + [("voxel_oeuf_" + k, lambda k=k: oeuf_b(k)) for k in V.ALL]
    for n, f in J:
        reset(); o = f(); o.name = o.data.name = n; o.data.calc_loop_triangles(); tot.append((n, len(o.data.loop_triangles))); export_glb([o], os.path.join(d, n + ".glb"))
    return tot


def oeuf_b(k):
    b = Builder("oeuf"); b.voxels(V.oeuf(k)); return b.build(0)


def place(nom, d):
    S = getattr(maps, nom)(); vm = {}
    for s in S.spots:
        if s["kind"] == "voxel":
            key = s["name"] + ("_" + s["var"] if s.get("var") else ""); vm[key] = voxels_de(s); s["name"] = key
        elif s["kind"] in ("oeuf", "nid"): s["name"] = "oeuf_" + s["name"] if s["kind"] == "oeuf" else "nid"
    lg = dict(density=.18, haze=(150, 215, 255), saturation=.15) if nom == "couloir" else dict(density=.24, haze=(110, 150, 255), saturation=.3)
    n = S.to_rbxlx(os.path.join(d, S.name + ".rbxlx"), vm, lg); return len(S.parts), n


def apercus(d, lot):
    J = [(planche, (n, "planche_%s.png" % n, 1440, 540, 16)) for n in ("familiers", "gardiens", "voxel1", "voxel2", "variantes")] + [(vue, ("couloir", i, "map_couloir_%d.png" % (i + 1), 1280, 720, 14)) for i in range(7)] + [(vue, ("allee", i, "map_allee_%d.png" % (i + 1), 1280, 720, 14)) for i in range(6)]
    k, n = map(int, lot.split("/")); os.makedirs(d, exist_ok=True)
    for f, a in J[k::n]: a = list(a); i = 2 if f is vue else 1; a[i] = os.path.join(d, a[i]); f(*a); print("fait", a[i], flush=True)


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    if c == "glb": [print("%6d triangles  %s" % (t, n)) for n, t in glb(a[0])]
    elif c == "place": print("pieces de decor %d, instances %d" % place(a[0], a[1]))
    elif c == "apercus": apercus(a[0], a[1] if len(a) > 1 else "0/1")
    elif c == "vue": print("pieces", vue(a[0], int(a[1]), a[2], *map(int, a[3:])))
    elif c == "planche": planche(a[0], a[1], *map(int, a[2:]))
