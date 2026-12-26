"""Personnages du court « In this town » : villageois aux formes rondes, poule, tortue géante. Repère Blender (z vers le haut), un perso regarde vers -y (le sud de la map).
Chaque perso est un petit squelette d'« articulations » (objets vides) ; `poser` lui donne une attitude, sans image clé."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Euler
from skimage.measure import marching_cubes
from apercu import lin

_m = {}
def mat(c, rug=.62, emi=0.):
    k = (c, rug, emi)
    if k not in _m:
        t = bpy.data.materials.new('P_%02x%02x%02x' % tuple(c)); t.use_nodes = True; b = t.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(c), 1); b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = .3; b.inputs['Coat Weight'].default_value = .12 if rug < .7 else 0
        if emi: b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = emi
        _m[k] = t
    return _m[k]
def maille(nom, V, F, m, parent=None, pos=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(nom); me.from_pydata(np.asarray(V).tolist(), [], [list(map(int, f)) for f in F]); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.append(m)
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = pos; o.rotation_euler = rot; return o
def os_(nom, parent=None, pos=(0, 0, 0)):
    o = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = pos; return o
def bloc(r, e1=.6, e2=.6, nu=28, nv=18, forme=None):
    """Superellipsoïde : e = 1 donne une boule, e petit un pavé très arrondi. `forme(V)` déforme ensuite."""
    p = lambda a, e: np.sign(a) * np.abs(a) ** e; v = np.linspace(-np.pi / 2, np.pi / 2, nv + 1); u = np.linspace(0, 2 * np.pi, nu, endpoint=False); v, u = np.meshgrid(v, u, indexing='ij')
    V = np.stack([r[0] * p(np.cos(v), e1) * p(np.cos(u), e2), r[1] * p(np.cos(v), e1) * p(np.sin(u), e2), r[2] * p(np.sin(v), e1)], -1).reshape(-1, 3); V = forme(V) if forme else V
    F = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv) for j in range(nu)]; return V, F
def tuyau(P, r, n=8):
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, [0, 1, 0]); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; C = np.cross(T, A); a = np.linspace(0, 2 * np.pi, n, endpoint=False); r = np.broadcast_to(r, len(P))
    V = (P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * C[:, None])).reshape(-1, 3); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]; return V, F
def tourne(prof, n=28):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = [(r * np.cos(t), r * np.sin(t), z) for r, z in prof for t in a]; return V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]

def pave(h, r, k=4):
    """Pavé aux arêtes rondes, normales exactes : la forme d'un membre Roblox, sans arête vive."""
    h = np.array(h, float); r = min(r, *(h * .98)); a = np.linspace(-np.pi / 4, 0, k + 1); L = []
    for d in range(3): t = np.tan(np.linspace(0, np.pi / 4, k + 1)); L.append(np.r_[-h[d] + r * (1 - t[::-1]), np.linspace(-h[d] + r, h[d] - r, 3)[1:-1], h[d] - r * (1 - t)])
    V, N, F = [], [], []
    for d in range(3):
        for g in (-1, 1):
            a, b = (d + 1) % 3, (d + 2) % 3; U, W = np.meshgrid(L[a], L[b], indexing='ij'); P = np.zeros(U.shape + (3,)); P[..., d] = g * h[d]; P[..., a] = U; P[..., b] = W; Q = np.clip(P, -(h - r), h - r); D = P - Q; D /= np.linalg.norm(D, axis=-1, keepdims=True); b0 = len(V); V += (Q + r * D).reshape(-1, 3).tolist(); N += D.reshape(-1, 3).tolist(); n, m = U.shape
            for x in range(n - 1):
                for y in range(m - 1): q = [b0 + x * m + y, b0 + (x + 1) * m + y, b0 + (x + 1) * m + y + 1, b0 + x * m + y + 1]; F.append(q if g > 0 else q[::-1])
    return V, F, N
def tissu(c, sorte='maille', rug=.86):
    """Étoffe : trame en relief, légère usure, velouté sur les bords."""
    k = (c, sorte, 'tissu')
    if k not in _m:
        t = bpy.data.materials.new('T_%02x%02x%02x_%s' % (*c, sorte)); t.use_nodes = True; nt = t.node_tree; N, L = nt.nodes, nt.links.new; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = .25; b.inputs['Sheen Weight'].default_value = .35; b.inputs['Sheen Roughness'].default_value = .4
        g = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'DIAGONAL' if sorte == 'jean' else 'X'; w.inputs['Scale'].default_value = 16 if sorte == 'jean' else 11; w.inputs['Distortion'].default_value = .6; w.inputs['Detail'].default_value = 1; L(g.outputs['Object'], w.inputs['Vector']); v = N.new('ShaderNodeTexWave'); v.bands_direction = 'Z'; v.inputs['Scale'].default_value = 13; v.inputs['Distortion'].default_value = .5; L(g.outputs['Object'], v.inputs['Vector'])
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 4; L(g.outputs['Object'], n.inputs['Vector']); a = N.new('ShaderNodeMath'); a.operation = 'ADD'; L(w.outputs['Fac'], a.inputs[0]); L(v.outputs['Fac'], a.inputs[1]); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .22; bu.inputs['Distance'].default_value = .03; L(a.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
        r = N.new('ShaderNodeValToRGB'); s, h = .80 if sorte != 'jean' else .66, 1.14 if sorte != 'jean' else 1.3; r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .72; r.color_ramp.elements[0].color = (*[x * s for x in lin(c)], 1); r.color_ramp.elements[1].color = (*[min(1, x * h) for x in lin(c)], 1); L(n.outputs['Fac'], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); _m[k] = t
    return _m[k]
def peau(c):
    k = (c, 'peau')
    if k not in _m: t = mat(c, .5).copy(); b = t.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.3, .12, .08); b.inputs['Coat Weight'].default_value = .1; _m[k] = t
    return _m[k]
def chevelure(c):
    k = (c, 'cheveux')
    if k not in _m:
        t = mat(c, .46).copy(); nt = t.node_tree; N, L = nt.nodes, nt.links.new; b = N['Principled BSDF']; b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .35; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'meche'; w = N.new('ShaderNodeMath'); w.operation = 'SINE'; m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = 44; L(a.outputs['Fac'], m.inputs[0]); L(m.outputs[0], w.inputs[0]); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .3; bu.inputs['Distance'].default_value = .03; L(w.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); _m[k] = t
    return _m[k]
def meches(nom, L, m, parent):
    """Coiffure en mèches sculptées : chaque mèche est une lame épaisse, courbée, qui s'affine. L = [(points, largeur, épaisseur)]"""
    V, F, A = [], [], []; n = 10; a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for P, l, e in L:
        P = np.array(P, float); t = np.linspace(0, 1, len(P)); u = np.linspace(0, 1, 9); P = np.stack([np.interp(u, t, P[:, d]) for d in range(3)], 1)
        for _ in range(2): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; O = P - np.array([0, 0, .62]); S = np.cross(T, O); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-6; O = np.cross(S, T); g = np.sin((u * .72 + .28) * np.pi).clip(0) ** .7; g[-1] = .004; b0 = len(V)
        for q in range(9): V += (P[q] + g[q] * (l * np.cos(a)[:, None] * S[q] + e * np.sin(a)[:, None] * O[q])).tolist(); A += (np.cos(a) * l).tolist()
        F += [(b0 + i * n + j, b0 + i * n + (j + 1) % n, b0 + (i + 1) * n + (j + 1) % n, b0 + (i + 1) * n + j) for i in range(8) for j in range(n)] + [tuple(b0 + j for j in range(n))[::-1]]
    o = maille(nom, V, F, m, parent); o.data.attributes.new('meche', 'FLOAT', 'POINT').data.foreach_set('value', np.array(A, np.float32)); return o
RT, HT = .70, 1.28                                                     # tête : cylindre aux bords ronds
def coiffure(style, graine=1):
    r = np.random.default_rng(graine); L = []; som = np.array([0, .08, HT + .05]); R = RT + .05
    def tombe(az, z, l, e, bouffe=.1, dev=0.):                          # du sommet vers le bas, en épousant la tête
        d = np.array([math.sin(az), -math.cos(az), 0]); L.append(([som + d * .05 + [0, 0, .06], som + d * R * .62 + [0, 0, .10 + bouffe * .5], d * (R + bouffe) + [0, .04, HT - .16], d * (R + bouffe * 1.1) + [math.cos(az) * dev, math.sin(az) * dev, (HT + z) / 2], d * (R + bouffe * .6) + [math.cos(az) * dev * 1.6, math.sin(az) * dev * 1.6, z]], l, e))
    if style in ('court', 'epis'):
        for az in np.linspace(.95, 2 * np.pi - .95, 17): tombe(az, .34 + .22 * abs(math.cos(az / 2)) + r.uniform(-.06, .06), .19, .09, .07)
        for az in np.linspace(-.95, .95, 7): tombe(az, .93 + r.uniform(-.05, .05), .17, .09, .12, .10)
    if style == 'epis':
        for _ in range(26): az, k = r.uniform(0, 6.28), r.uniform(.1, .62); d = np.array([math.sin(az), -math.cos(az), 0]); b = d * k + [0, .05, HT + .02]; L.append(([b, b + d * .16 + [0, -.05, .26], b + d * .36 + [r.uniform(-.08, .08), -.16, r.uniform(.38, .58)]], .15, .10))
    if style == 'long':
        for az in np.linspace(.8, 2 * np.pi - .8, 19): tombe(az, -.75 + r.uniform(-.16, .1) + .5 * max(0, math.cos(az)), .2, .1, .14, r.uniform(-.06, .06))
        for az in np.linspace(-.85, .85, 6): tombe(az, .92 + .06 * abs(az), .19, .09, .12, .14)
    if style == 'chignon':
        for az in np.linspace(.8, 2 * np.pi - .8, 17): tombe(az, .42, .19, .08, .05)
        for az in np.linspace(-.9, .9, 7): tombe(az, .98, .17, .08, .08, .16)
        for az in np.linspace(0, 2 * np.pi, 11): d = np.array([math.cos(az), math.sin(az), 0]); L.append(([[0, .25, HT + .10], d * .36 + [0, .25, HT + .22], d * .38 + [0, .25, HT + .48], [0, .25, HT + .66]], .17, .10))
    if style == 'barbe':
        for az in np.linspace(-1.25, 1.25, 11): d = np.array([math.sin(az), -math.cos(az), 0]); L.append(([d * (RT + .02) + [0, 0, .52], d * (RT + .16) + [0, 0, .2], d * (RT + .10) * .8 + [0, -.1, -.25], d * .38 + [0, -.36, -.62 + .3 * abs(az)]], .17, .10))
        for g in (-1, 1): L.append(([[0, -RT - .06, .56], [g * .2, -RT - .1, .54], [g * .42, -RT + .06, .40]], .09, .07))
    return L

PEAUX = [(255, 214, 180), (236, 178, 132), (198, 134, 92), (142, 90, 62), (255, 224, 196)]; NOIR = (26, 22, 28)
class Perso:
    """Proportions d'un avatar Roblox : jambes 2, torse 2 x 2 x 1, bras 1 x 2 x 1, tête en cylindre arrondi ; 5,3 studs de haut."""
    def __init__(s, haut, bas, peau_=0, cheveux=(92, 58, 38), coiffe='court', extra=(), taille=1., chaussures=(74, 56, 50), graine=1, revers=None):
        P = peau(PEAUX[peau_]); H, J, N, C = tissu(haut), tissu(bas, 'jean'), mat(NOIR, .18), chevelure(cheveux); clair = tuple(min(255, int(x * 1.12 + 18)) for x in haut); sombre = tuple(int(x * .72) for x in haut); HC, HS = tissu(revers or clair), tissu(sombre); s.k = taille; s.racine = os_('perso'); s.corps = os_('corps', s.racine, (0, 0, 2.)); T = s.corps
        def bl(nom, h, r, m, parent, pos=(0, 0, 0), rot=(0, 0, 0)):
            V, F, Nn = pave(h, r); o = maille(nom, V, F, m, parent, pos, rot); return o
        s.bl = bl; bl('torse', (1., .5, .98), .17, H, T, (0, 0, 1.)); bl('ceinture', (1.015, .515, .11), .06, mat((70, 48, 36), .45), T, (0, 0, .13)); bl('boucle', (.14, .04, .1), .03, mat((226, 184, 84), .25), T, (0, -.52, .13)); s.jambes, s.bras, s.coudes, s.genoux = [], [], [], []
        for g in (-1, 1):
            j = os_('hanche', T, (g * .5, 0, .02)); bl('cuisse', (.485, .485, .56), .15, J, j, (0, 0, -.50)); q = os_('genou', j, (0, 0, -.98)); bl('mollet', (.47, .47, .42), .15, J, q, (0, 0, -.30)); bl('ourlet', (.505, .505, .10), .05, tissu(tuple(min(255, int(x * 1.35 + 20)) for x in bas), 'jean'), q, (0, 0, -.60))
            bl('chaussure', (.5, .64, .21), .15, mat(chaussures, .5), q, (0, -.13, -.76)); bl('semelle', (.525, .67, .075), .06, mat((244, 240, 232), .6), q, (0, -.13, -.945)); [bl('lacet', (.2, .035, .03), .02, mat((250, 250, 250), .7), q, (0, -.48 - .09 * i, -.585 - .03 * i), (.5, 0, 0)) for i in range(3)]; s.jambes.append(j); s.genoux.append(q)
            b = os_('epaule', T, (g * 1.5, 0, 1.55)); b.rotation_mode = 'YXZ'; court = 'court' in extra; bl('manche', (.485, .485, .56), .16, H, b, (0, 0, -.13)); c = os_('coude', b, (0, 0, -.62)); bl('avant', (.47, .47, .40), .15, P if court else H, c, (0, 0, -.24)); bl('bord', (.505, .505, .08), .05, HC if court else HS, b if court else c, (0, 0, -.62 if court else -.58)); bl('main', (.44, .45, .28), .17, P, c, (0, 0, -.80)); s.bras.append(b); s.coudes.append(c)
        if 'tshirt' not in extra: maille('col', *tourne([(.40, 1.9), (.50, 1.98), (.53, 2.07), (.46, 2.12), (.38, 2.04)]), HC, T).scale = (1.15, .92, 1)
        s.tete = t = os_('tete', T, (0, 0, 2.02)); a = np.linspace(0, np.pi / 2, 7); prof = [(0, HT)] + [(RT - .2 + .2 * math.sin(x), HT - .2 + .2 * math.cos(x)) for x in a] + [(RT - .2 + .2 * math.cos(x), .2 - .2 * math.sin(x)) for x in a] + [(0, 0)]; maille('crane', *tourne(prof[::-1], 48), P, t)
        dev = lambda x, e=.0: -math.sqrt(RT * RT - x * x) - e; s.yeux = []
        for g in (-1, 1): o = maille('oeil', *bloc((.095, .035, .175), 1, 1, 24, 16), N, t, (g * .24, dev(.24), .72), (0, 0, g * .35)); s.yeux.append(o); maille('reflet', *bloc((.032, .02, .045), 1, 1, 12, 8), mat((255, 255, 255), .2, .9), o, (.026, -.03, .075))
        s.sourcils = [maille('sourcil', *tuyau([(-.15, .015, -.02), (0, -.015, .035), (.15, .015, -.015)], [.028, .042, .03]), chevelure(tuple(int(x * .8) for x in cheveux)), t, (g * .25, dev(.25, .015), 1.0), (0, 0, g * .35)) for g in (-1, 1)]
        arc = lambda w, h: [(x * w, dev(x * w, .004), h * (x * x)) for x in np.linspace(-1, 1, 15)]; bs = lambda *k, **q: maille(*k, **q)
        s.visages = dict(sourire=bs('b1', *tuyau(arc(.24, .11), .03), N, t, (0, 0, .36)), plat=bs('b2', *tuyau(arc(.17, 0.), .028), N, t, (0, 0, .40)), triste=bs('b3', *tuyau(arc(.18, -.09), .028), N, t, (0, 0, .44)), oh=bs('b4', *bloc((.105, .035, .14), 1, 1, 20, 12), mat((92, 26, 34), .4), t, (0, dev(0), .38)), rire=bs('b5', *bloc((.23, .04, .15), 1, 1, 24, 14, lambda V: np.c_[V[:, 0], V[:, 1] + .3 * V[:, 0] ** 2, np.minimum(V[:, 2], .02)]), mat((120, 34, 44), .4), t, (0, dev(0), .46)))
        if coiffe: s.cheveux = meches('cheveux', coiffure(coiffe, graine), C, t); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); bas_ = 1.10 - .52 * np.clip(.55 + np.sin(a), 0, 1); pr = [(RT + .02, None), (RT + .045, 1.12), (RT - .08, HT + .02), (.3, HT + .07), (.01, HT + .08)]; maille('calotte', [(r * math.cos(x), r * math.sin(x), bas_[q] if z is None else z) for r, z in pr for q, x in enumerate(a)], [(m * 40 + q, m * 40 + (q + 1) % 40, (m + 1) * 40 + (q + 1) % 40, (m + 1) * 40 + q) for m in range(4) for q in range(40)], C, t, (0, .035, 0))
        if 'paille' in extra: pa = mat((238, 198, 104), .8); maille('chapeau', *tourne([(1.5, 1.02), (1.53, 1.06), (.98, 1.16), (.86, 1.2), (.80, 1.62), (.6, 1.74), (0, 1.76)], 48), pa, t); maille('ruban', *tourne([(.89, 1.18), (.90, 1.2), (.86, 1.40), (.83, 1.40)], 48), mat((206, 58, 52)), t)
        if 'toque' in extra: tq = tissu((250, 248, 244)); maille('toque', *tourne([(.75, 1.0), (.77, 1.04), (.77, 1.36), (.72, 1.40)], 48), tq, t); a = np.linspace(0, 2 * np.pi, 72, endpoint=False); pr = [(.70, 1.36), (.98, 1.60), (1.0, 1.86), (.78, 2.06), (.3, 2.12), (0, 2.12)]; maille('plis', [(r * (1 + .05 * math.sin(9 * x)) * math.cos(x), r * (1 + .05 * math.sin(9 * x)) * math.sin(x), z) for r, z in pr for x in a], [(i * 72 + q, i * 72 + (q + 1) % 72, (i + 1) * 72 + (q + 1) % 72, (i + 1) * 72 + q) for i in range(5) for q in range(72)], tq, t)
        if 'bonnet' in extra: bo = tissu((44, 84, 138)); maille('bonnet', *tourne([(RT + .07, .98), (RT + .10, 1.2), (RT - .02, 1.5), (.4, 1.66), (0, 1.70)], 48), bo, t); a = np.linspace(0, 2 * np.pi, 96, endpoint=False); pr = [(RT + .06, .90), (RT + .16, .93), (RT + .16, 1.16), (RT + .06, 1.2)]; maille('cotes', [((r + .02 * math.sin(24 * x)) * math.cos(x), (r + .02 * math.sin(24 * x)) * math.sin(x), z) for r, z in pr for x in a], [(i * 96 + q, i * 96 + (q + 1) % 96, (i + 1) * 96 + (q + 1) % 96, (i + 1) * 96 + q) for i in range(3) for q in range(96)], tissu((60, 108, 168)), t)
        if 'barbe' in extra: meches('barbe', coiffure('barbe'), chevelure((238, 236, 230)), t)
        if 'tablier' in extra: tb = tissu((250, 246, 238)); bl('bavette', (.66, .05, .52), .045, tb, T, (0, -.52, 1.12)); bl('jupe', (.94, .05, .52), .045, tb, T, (0, -.55, .10)); bl('poche', (.34, .04, .2), .035, tissu((226, 214, 196)), T, (0, -.60, .22))
        if 'gilet' in extra: [bl('gilet', (.34, .06, .9), .05, tissu((94, 66, 48)), T, (g * .66, -.49, 1.05)) for g in (-1, 1)]; [maille('bouton', *bloc((.05, .03, .05), 1, 1, 12, 8), mat((226, 184, 84), .25), T, (.36, -.56, .55 + .36 * i)) for i in range(3)]
        if 'salopette' in extra: sa = tissu(bas, 'jean'); bl('plastron', (.62, .05, .46), .045, sa, T, (0, -.51, .98)); [bl('bretelle', (.11, .55, .05), .04, sa, T, (g * .50, 0, 1.985)) for g in (-1, 1)]; [bl('brd', (.11, .045, .36), .04, sa, T, (g * .50, -.50, 1.66)) for g in (-1, 1)]; [maille('bouton', *bloc((.075, .03, .075), 1, 1, 14, 8), mat((226, 184, 84), .25), T, (g * .50, -.56, 1.36)) for g in (-1, 1)]
        if 'sac' in extra: v = tissu((58, 128, 88)); bl('sac', (.72, .34, .78), .2, v, T, (0, .86, 1.12)); bl('rabat', (.74, .30, .22), .14, tissu((44, 104, 72)), T, (0, .92, 1.78)); bl('pochette', (.5, .12, .32), .1, tissu((44, 104, 72)), T, (0, 1.24, .82)); [bl('sangle', (.13, .05, .72), .04, tissu((40, 92, 64)), T, (g * .62, -.52, 1.28)) for g in (-1, 1)]; [bl('sangleh', (.13, .56, .05), .04, tissu((40, 92, 64)), T, (g * .62, 0, 1.99)) for g in (-1, 1)]
        if 'capuche' in extra: maille('capuche', *tourne([(.46, 1.88), (.80, 1.90), (.92, 2.05), (.84, 2.24), (.60, 2.26), (.50, 2.1)], 40), H, T, (0, .10, 0)).scale = (1.02, .78, 1); bl('poche', (.62, .06, .30), .05, H, T, (0, -.52, .52)); [maille('cordon', *tuyau([(g * .2, -.56, 1.92), (g * .23, -.60, 1.6), (g * .21, -.58, 1.24)], .035), mat((250, 246, 238), .7), T) for g in (-1, 1)]; [maille('embout', *bloc((.045, .045, .08), 1, 1, 10, 8), mat((226, 184, 84), .25), T, (g * .21, -.58, 1.2)) for g in (-1, 1)]
        if 'insigne' in extra:                                           # la tortue : tout le village la porte, sauf le nouveau
            v, w = mat((62, 150, 92), .35), mat((128, 204, 120), .35); o = os_('insigne', T, (-.56, -.53, 1.5)); maille('car', *bloc((.17, .05, .13), 1, 1, 18, 10), v, o); maille('tet', *bloc((.06, .035, .05), 1, 1, 12, 8), w, o, (.2, 0, .03)); [maille('pat', *bloc((.05, .03, .045), 1, 1, 10, 8), w, o, p) for p in ((-.12, 0, -.11), (.11, 0, -.11), (-.12, 0, .1), (.11, 0, .1))]
        if 'canne' in extra: maille('canne', *tuyau([(0, 0, -2.2), (0, 0, 1.3)], [.07, .08], 12), mat((126, 78, 44), .5), s.coudes[1], (0, -.5, -.8), (1.45, 0, 0)); maille('pommeau', *bloc((.2, .26, .16), 1, 1, 18, 12), mat((74, 160, 100), .3), s.coudes[1], (0, -1.85, -.62), (0, 0, 0))
        if 'pain' in extra: maille('pain', *bloc((.17, .17, 1.25), .8, 1, 18, 22, lambda V: V * (1 + .03 * np.sin(V[:, 2:3] * 11))), mat((214, 142, 66), .7), s.coudes[1], (0, -.3, -.86), (1.45, .2, 0))
        s.objets = _enfants(s.racine); s.visage(); s.poser((0, 0, 0))
    def visage(s, bouche='sourire', yeux=1., sourcils=0., regard=0.):
        for k, o in s.visages.items(): o.hide_render = k != bouche
        for i, o in enumerate(s.yeux): o.scale.z = max(yeux, .1); x = (-1, 1)[i] * .24 + regard * .09; o.location.x = x; o.location.y = -math.sqrt(RT * RT - x * x)
        for i, o in enumerate(s.sourcils): o.rotation_euler.y = (-1, 1)[i] * sourcils * .4; o.location.z = 1.0 - .07 * max(0, sourcils) + .08 * max(0, -sourcils) - .06 * max(0, 1 - yeux)
    def poser(s, pos, cap=0., bras=((0, 0), (0, 0)), coudes=(.10, .10), jambes=(0, 0), genoux=(0, 0), penche=0., tete=(0, 0, 0), ecrase=1., haut=0., ouvre=(.05, .05), rol=0.):
        """pos : pieds, repère Blender. Angles en radians. bras : (avant, côté). ecrase : 1 = normal, <1 tassé, >1 étiré."""
        w = 1 / math.sqrt(max(ecrase, .2)); s.racine.location = (pos[0], pos[1], pos[2] + haut); s.racine.rotation_euler = (0, rol, cap); s.racine.scale = (s.k * w, s.k * w, s.k * ecrase); s.corps.rotation_euler = (penche, 0, 0)
        for i, g in enumerate((-1, 1)): s.bras[i].rotation_euler = (-bras[i][0], -g * (bras[i][1] + ouvre[i]), 0); s.coudes[i].rotation_euler = (-coudes[i], 0, 0); s.jambes[i].rotation_euler = (-jambes[i], 0, 0); s.genoux[i].rotation_euler = (genoux[i], 0, 0)
        s.tete.rotation_euler = (tete[0], tete[1], tete[2])
    def montrer(s, oui):
        for o in s.objets: o.hide_render = not oui

def _enfants(o):
    L = [o]
    for c in o.children: L += _enfants(c)
    return L

def douce(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def saut(p, pos, u, h=2.6, cap=0., tete=0., **k):
    """u de 0 à 1 : flexion, détente, vol, réception."""
    if u <= 0 or u >= 1: return p.poser(pos, cap, tete=(0, 0, tete), **k)
    if u < .2: f = math.sin(u / .2 * math.pi / 2); return p.poser(pos, cap, bras=((-.7 * f, .1), (-.7 * f, .1)), jambes=(.55 * f, .55 * f), genoux=(1. * f, 1. * f), haut=-.34 * f * p.k, penche=-.16 * f, ecrase=1 - .1 * f, tete=(.1 * f, 0, tete))
    if u < .8: v = (u - .2) / .6; a = math.sin(v * math.pi); m = douce(0, .35, v); return p.poser(pos, cap, bras=((2.75 * m, .35), (2.75 * m, .35)), coudes=(.25, .25), jambes=(.5 * a, -.25 * a), genoux=(.9 * a, .7 * a), haut=h * 4 * v * (1 - v), ecrase=1 + .12 * math.cos(v * math.pi) ** 2 * (1 - .3 * v), tete=(-.18 * a, 0, tete))
    f = math.sin((1 - u) / .2 * math.pi) if u > .9 else 1.; f = math.sin((u - .8) / .2 * math.pi); return p.poser(pos, cap, bras=((2.75 * (1 - douce(.8, 1, u)), .3 * f), (2.75 * (1 - douce(.8, 1, u)), .3 * f)), jambes=(.5 * f, .5 * f), genoux=(.95 * f, .95 * f), haut=-.3 * f * p.k, ecrase=1 - .15 * f, tete=(.12 * f, 0, tete))
def course(p, pos, ph, cap=0., vite=1.):
    a = math.sin(ph); c = math.cos(ph); p.poser(pos, cap, bras=((-1.05 * a, .12), (1.05 * a, .12)), coudes=(1.45, 1.45), jambes=(.95 * a + .15, -.95 * a + .15), genoux=(.25 + 1.1 * max(0, -c), .25 + 1.1 * max(0, c)), penche=-.24, haut=.32 * abs(c), tete=(.12, 0, .05 * a))
def repos(p, pos, t, cap=0., ph=0., tete=(0, 0, 0), **k): b = math.sin(t * 2.4 + ph); p.poser(pos, cap, ecrase=1 + .012 * b, tete=(tete[0] + .02 * b, tete[1], tete[2]), **k)

class Poule:
    def __init__(s):
        s.racine = os_('poule'); B, R, J, N = mat((252, 246, 232), .85), mat((222, 58, 48), .6), mat((244, 170, 52), .5), mat(NOIR, .3); s.corps = os_('c', s.racine, (0, 0, .95))
        maille('corps', *bloc((.72, .95, .72), 1, 1, 28, 18, lambda V: np.c_[V[:, 0], V[:, 1], V[:, 2] + .35 * np.clip(V[:, 1], 0, 1) ** 2]), B, s.corps); maille('queue', *bloc((.16, .42, .55), .9, 1), B, s.corps, (0, .95, .62), (-.5, 0, 0)); s.tete = os_('t', s.corps, (0, -.62, .42)); maille('cou', *bloc((.4, .42, .62), 1, 1), B, s.tete, (0, .02, .22)); maille('tete', *bloc((.42, .44, .42), 1, 1), B, s.tete, (0, -.08, .72))
        maille('bec', *bloc((.13, .3, .12), 1, 1, 14, 8, lambda V: np.c_[V[:, 0] * (1 + V[:, 1] / .32), V[:, 1], V[:, 2] * (1 + V[:, 1] / .4)]), J, s.tete, (0, -.56, .68)); [maille('crete', *bloc((.08, .16, .2), 1, 1, 12, 8), R, s.tete, (0, y, z)) for y, z in ((-.28, 1.12), (-.06, 1.2), (.16, 1.12))]; maille('barbillon', *bloc((.08, .09, .16), 1, 1, 12, 8), R, s.tete, (0, -.5, .44))
        [maille('oeil', *bloc((.05, .07, .09), 1, 1, 12, 8), N, s.tete, (g * .36, -.28, .8)) for g in (-1, 1)]; s.ailes = [os_('aile', s.corps, (g * .66, -.1, .22)) for g in (-1, 1)]; [maille('aile', *bloc((.14, .56, .4), 1, 1), mat((240, 226, 200), .85), a, (0, .16, -.16)) for a in s.ailes]
        s.pattes = [maille('patte', *tuyau([(g * .28, 0, -.5), (g * .28, 0, -.94)], .06), J, s.corps) for g in (-1, 1)]; [maille('doigts', *bloc((.2, .24, .05), 1, 1, 12, 6), J, s.corps, (g * .28, -.1, -.94)) for g in (-1, 1)]; s.objets = _enfants(s.racine)
    def poser(s, pos, cap=0., haut=0., aile=0., tete=0., ecrase=1.):
        s.racine.location = (pos[0], pos[1], pos[2] + haut); s.racine.rotation_euler = (0, 0, cap); w = 1 / math.sqrt(ecrase); s.racine.scale = (1.15 * w, 1.15 * w, 1.15 * ecrase); s.tete.rotation_euler = (tete, 0, 0)
        for a, g in zip(s.ailes, (-1, 1)): a.rotation_euler = (0, -g * aile, 0)
    def montrer(s, oui):
        for o in s.objets: o.hide_render = not oui

def peau_tortue(nom, a, b, c, ech, relief=1.):
    """Écailles peintes : cellules de Voronoï, joints clairs, ventre plus pâle."""
    t = bpy.data.materials.new(nom); t.use_nodes = True; nt = t.node_tree; N, L = nt.nodes, nt.links.new; bs = N['Principled BSDF']; bs.inputs['Roughness'].default_value = .6; bs.inputs['Specular IOR Level'].default_value = .3; g = N.new('ShaderNodeTexCoord'); m = N.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (1 / ech,) * 3; L(g.outputs['Object'], m.inputs[0])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; L(m.outputs[0], n.inputs['Vector']); mx = N.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY_ADD'; L(n.outputs['Color'], mx.inputs[0]); mx.inputs[1].default_value = (.35,) * 3; L(m.outputs[0], mx.inputs[2])
    v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; L(mx.outputs[0], v.inputs['Vector']); w = N.new('ShaderNodeTexVoronoi'); L(mx.outputs[0], w.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .02; r.color_ramp.elements[0].color = (*lin(c), 1); r.color_ramp.elements[1].position = .11; r.color_ramp.elements[1].color = (*lin(a), 1); L(v.outputs['Distance'], r.inputs[0])
    q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; L(r.outputs[0], q.inputs[6]); q.inputs[7].default_value = (*lin(b), 1); s = N.new('ShaderNodeSeparateColor'); L(w.outputs['Color'], s.inputs[0]); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .6; L(s.outputs[0], k.inputs[0]); L(k.outputs[0], q.inputs[0]); L(q.outputs[2], bs.inputs['Base Color'])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = ech * .12 * relief; e = N.new('ShaderNodeMath'); e.operation = 'MINIMUM'; e.inputs[1].default_value = .14; L(v.outputs['Distance'], e.inputs[0]); L(e.outputs[0], bu.inputs['Height']); L(bu.outputs[0], bs.inputs['Normal']); return t

def _sdf(f, bornes, pas, k=1.):
    a = [np.arange(l, h + pas, pas) for l, h in bornes]; G = np.stack(np.meshgrid(*a, indexing='ij'), -1); V, F, _, _ = marching_cubes(f(G), 0.); V = V * pas + np.array([b[0] for b in bornes]); return V * k, F[:, ::-1]
ell = lambda P, c, r: (lambda q: np.linalg.norm(q, axis=-1) * (np.linalg.norm(q, axis=-1) - 1) / (np.linalg.norm(q / np.array(r), axis=-1) + 1e-6))((P - np.array(c)) / np.array(r))
def union(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
class Tortue:
    """Tête d'environ 100 studs de large ; elle regarde vers -y. `poser(monte)` : 0 = sous l'eau, 1 = sortie."""
    def __init__(s, E=75.):
        def tete(P):
            d = ell(P, (0, 0, 0), (1., 1.12, .86)); d = union(d, ell(P, (0, -.92, -.16), (.74, .72, .56)), .28); d = union(d, ell(P, (0, 1.3, -.62), (.72, 1.5, .66)), .5); d = union(d, ell(P, (0, 2.6, -1.35), (.86, 1.3, .8)), .5)
            for g in (-1, 1): d = union(d, ell(P, (g * .62, -.42, .52), (.36, .46, .24)), .16); d = -union(-d, ell(P, (g * .74, -.62, .2), (.34, .36, .31)), .07); d = -union(-d, ell(P, (g * .2, -1.62, .1), (.055, .08, .05)), .04)
            m = P[..., 2] + .36 - .1 * np.clip(-P[..., 1] - .6, 0, 1.2) - .16 * np.abs(P[..., 0]) ** 2; g = np.maximum(np.abs(m) - .022, P[..., 1] + .25); return np.maximum(d, -np.where(d > -.09, g, 1.))
        s.racine = os_('tortue'); s.cou = os_('cou', s.racine); peau = peau_tortue('Tortue', (92, 158, 116), (58, 122, 104), (186, 208, 140), .3); V, F = _sdf(tete, ((-1.35, 1.35), (-1.95, 3.9), (-2.4, 1.15)), .035); s.tete = maille('tete', V, F, peau, s.cou); s.tete.scale = (E,) * 3; s.E = E
        blanc, iris, noir = mat((250, 244, 222), .15), mat((244, 170, 40), .2), mat((20, 16, 22), .1); s.yeux, s.paup = [], []
        for g in (-1, 1):
            o = os_('oeil', s.tete, (g * .665, -.585, .2)); o.rotation_euler = (0, 0, g * .62); maille('globe', *bloc((.31, .31, .31), 1, 1, 48, 32), blanc, o); r = os_('regard', o); s.yeux.append(r)
            for ray, col, dy in ((.205, iris, -.012), (.115, noir, -.02)): a = np.linspace(0, 1, 9) * math.asin(ray / .31); V, F = tourne([(.31 * math.sin(x), .31 * math.cos(x) + (-dy)) for x in a[::-1]], 40); q = maille('iris', V, F, col, r); q.rotation_euler = (math.pi / 2, 0, 0)
            maille('eclat', *bloc((.04, .02, .05), 1, 1, 14, 10), mat((255, 255, 255), .2, 1.5), r, (-.06, -.325, .09)); d = []
            for h in (1, -1): V, F = bloc((.335, .335, .335), 1, 1, 48, 32); V = np.asarray(V); L = maille('paupiere', np.c_[V[:, 0], V[:, 1], np.maximum(V[:, 2], 0.) * h], [f[::h] for f in F], peau_tortue('Paupiere%d' % h, (70, 132, 104), (52, 110, 94), (150, 184, 130), .22), o); d.append(L)
            s.paup.append(d)
        mousse = mat((104, 150, 62), .95); rg = np.random.default_rng(4); s.sus = []
        for _ in range(26): x, y = rg.uniform(-.55, .55), rg.uniform(-.3, 1.1); z = .86 * math.sqrt(max(0, 1 - x * x - (y / 1.12) ** 2)) if y < .75 else None; z and maille('mousse', *bloc((rg.uniform(.07, .16), rg.uniform(.07, .16), .045), 1, 1, 12, 8), mousse, s.tete, (x, y, z - .005))
        ecume = mat((250, 253, 255), .9, .15); a = np.linspace(0, 2 * np.pi, 90, endpoint=False); s.ecume = []
        for r0, r1 in ((1.0, 1.16), (1.24, 1.29)): k = 1 + .045 * np.sin(a * 7) + .03 * np.sin(a * 13 + 1); V = np.r_[np.c_[np.cos(a) * r0 * k, np.sin(a) * r0 * k * 1.35, 0 * a], np.c_[np.cos(a) * r1 * k, np.sin(a) * r1 * k * 1.35, 0 * a]]; o = maille('ecume', V, [(i, i + 90, (i + 1) % 90 + 90, (i + 1) % 90) for i in range(90)], ecume, s.racine); o.scale = (E * .95,) * 3; s.ecume.append(o)
        s.nage = []
        for g in (-1, 1): V, F = bloc((1.9, .72, .17), .9, .9, 48, 16, lambda V: np.c_[V[:, 0], V[:, 1] + .22 * V[:, 0] ** 2 * .5, V[:, 2] + .1 * V[:, 0]]); o = maille('nageoire', V * np.array([g, 1, 1]), [f[::g] for f in F], peau, s.racine); o.scale = (58, 78, 60); s.nage.append(o)
        # bord de la carapace : une couronne de plaques qui sort de l'eau autour de l'île
        n = 96; a = np.linspace(0, 2 * np.pi, n, endpoint=False); prof = [(1.0, -.5), (1.02, .22), (1.07, .34), (1.15, .3), (1.24, .1), (1.30, -.5)]; V = [((r + .012 * (abs(math.sin(t * 13)) ** 6)) * math.cos(t), (r + .012 * (abs(math.sin(t * 13)) ** 6)) * math.sin(t), z - .1 * abs(math.cos(t * 13)) ** 10) for r, z in prof for t in a]
        s.carapace = maille('carapace', np.array(V) * [1, 1, 30], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)], peau_tortue('Carapace', (150, 112, 70), (112, 82, 56), (206, 172, 108), .16, .5), s.racine); s.objets = _enfants(s.racine)
    def poser(s, centre, monte=1., cap=0., pique=0., clin=0., regard=(0, 0), temps=0., cape=0., ile=(0, 0), rayon=(330, 330)):
        """centre : (x, y) Blender de la tête ; clin : 0 ouvert, 1 fermé ; regard : (côté, haut)."""
        E = s.E; s.cou.location = (centre[0], centre[1], (-1.35 + 1.95 * monte) * E + 1.2 * math.sin(temps * 1.6)); s.cou.rotation_euler = (pique, 0, cap)
        for r in s.yeux: r.rotation_euler = (regard[1], 0, regard[0])
        for o in s.objets:
            if o.name.startswith('eclat'): o.hide_render = o.hide_render or clin > .5                    # paupière baissée : plus de reflet
        for g, (h, b) in zip((-1, 1), s.paup): h.rotation_euler = (-.75 + 1.02 * clin, 0, 0); b.rotation_euler = (.62 - .4 * clin, 0, 0)
        for i, o in enumerate(s.ecume): k = 1 + .03 * math.sin(temps * 2.2 + i); o.location = (centre[0], centre[1] + 28, .5 + .1 * i); o.scale = (E * .95 * k * (.55 + .45 * min(1, monte * 1.6)),) * 3; o.hide_render = o.hide_render or monte <= .12
        for g, o in zip((-1, 1), s.nage): o.location = (ile[0] + g * (rayon[0] + 62), ile[1] - rayon[1] * .52, -9 + 17 * monte + 3 * math.sin(temps * 1.3 + g)); o.rotation_euler = (.1, -g * (.02 + .1 * math.sin(temps * 1.3)), g * -.45)
        s.carapace.location = (*ile, -16 + 14 * monte); s.carapace.scale = (rayon[0], rayon[1], 1)
    def montrer(s, oui, reste=True):
        for o in s.objets: o.hide_render = not oui
        if not reste: s.carapace.hide_render = True; [setattr(o, 'hide_render', True) for o in s.nage]

ORANGE = (244, 118, 34)
def enfant(): return Perso(ORANGE, (52, 74, 120), 0, (112, 66, 38), 'epis', ('capuche', 'sac'), .94, (246, 244, 240), 3)
def village():
    I = ('insigne',); return dict(boulanger=Perso((236, 232, 226), (84, 86, 104), 1, (64, 42, 32), 'court', ('toque', 'tablier', 'court') + I, 1.04, graine=5), pecheur=Perso((230, 190, 60), (62, 72, 96), 4, (206, 140, 66), 'court', ('bonnet',) + I, 1.03, (92, 66, 46), 6), ancien=Perso((116, 92, 150), (82, 72, 86), 0, (238, 236, 230), 'court', ('barbe', 'canne', 'gilet') + I, .97, graine=7), fermiere=Perso((222, 76, 70), (70, 104, 158), 2, (58, 38, 30), 'long', ('paille', 'court', 'salopette') + I, 1., (120, 74, 46), 8),
        dame=Perso((70, 168, 148), (58, 84, 96), 3, (34, 26, 30), 'chignon', I, 1., graine=9), roux=Perso((84, 150, 74), (112, 86, 66), 4, (216, 98, 38), 'court', ('gilet',) + I, 1.02, graine=10), blonde=Perso((226, 120, 160), (92, 92, 140), 0, (244, 206, 112), 'long', I, .98, (240, 236, 232), 11), bleu=Perso((62, 138, 210), (56, 60, 80), 2, (34, 28, 30), 'epis', ('court', 'tshirt') + I, 1., (222, 70, 60), 12), rose=Perso((160, 112, 206), (84, 88, 116), 1, (92, 54, 42), 'chignon', ('court',) + I, .95, graine=13), grand=Perso((198, 82, 54), (66, 68, 84), 3, (30, 24, 26), 'court', I, 1.1, graine=14))
