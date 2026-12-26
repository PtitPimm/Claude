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
    me = bpy.data.meshes.new(nom); me.from_pydata(np.asarray(V).tolist(), [], [list(map(int, f)) for f in F]); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.append(m)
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

PEAUX = [(255, 214, 180), (236, 178, 132), (198, 134, 92), (142, 90, 62), (255, 224, 196)]; NOIR = (34, 28, 34)
class Perso:
    """Environ 5,3 studs de haut."""
    def __init__(s, haut, bas, peau=0, cheveux=(92, 58, 38), coiffe='court', extra=(), taille=1., chaussures=(74, 56, 50)):
        P = mat(PEAUX[peau]); H, J, N, C = mat(haut), mat(bas), mat(NOIR, .35), mat(cheveux, .8); s.k = taille; s.racine = os_('perso'); s.corps = os_('corps', s.racine, (0, 0, 1.62)); s.visages = {}
        larg = lambda V: np.c_[V[:, 0] * (1 - .13 * V[:, 2] / 1.05), V[:, 1] * (1 - .05 * V[:, 2]), V[:, 2]]
        maille('torse', *bloc((1.02, .62, 1.08), .42, .55, forme=larg), H, s.corps, (0, 0, .95)); maille('taille', *bloc((.98, .6, .34), .5, .55), J, s.corps, (0, 0, .06)); s.jambes, s.bras, s.coudes, s.genoux = [], [], [], []
        for g in (-1, 1):
            j = os_('hanche', s.corps, (g * .5, 0, .05)); maille('cuisse', *bloc((.42, .44, .55), .5, .7), J, j, (0, 0, -.42)); q = os_('genou', j, (0, 0, -.82)); maille('mollet', *bloc((.4, .42, .46), .5, .7), J, q, (0, 0, -.28)); maille('pied', *bloc((.45, .62, .27), .5, .7), mat(chaussures), q, (0, -.16, -.6)); s.jambes.append(j); s.genoux.append(q)
            b = os_('epaule', s.corps, (g * 1.14, 0, 1.68)); b.rotation_mode = 'YXZ'; maille('manche', *bloc((.36, .38, .6), .55, .75), H, b, (g * .08, 0, -.4)); c = os_('coude', b, (g * .1, 0, -.86)); maille('avant', *bloc((.31, .33, .5), .55, .75), P if 'court' in extra else H, c, (0, 0, -.3)); maille('main', *bloc((.35, .35, .36), .8, .85), P, c, (0, -.02, -.84)); s.bras.append(b); s.coudes.append(c)
        s.tete = t = os_('tete', s.corps, (0, 0, 2.02)); maille('crane', *bloc((1.16, 1.02, 1.06), .62, .72, 36, 24), P, t, (0, 0, 1.02)); y = -1.0
        s.yeux = [maille('oeil', *bloc((.15, .06, .235), 1, 1, 16, 10), N, t, (g * .42, y, 1.1)) for g in (-1, 1)]; [maille('reflet', *bloc((.045, .03, .06), 1, 1, 10, 6), mat((255, 255, 255), .3, .6), o, (.05, -.055, .09)) for o in s.yeux]
        s.sourcils = [maille('sourcil', *tuyau([(-.2, 0, -.02), (0, -.03, .05), (.2, 0, -.02)], .05), C, t, (g * .43, y - .02, 1.52)) for g in (-1, 1)]
        arc = lambda w, h: [(x * w, -.02, h * (x * x - 1)) for x in np.linspace(-1, 1, 9)]
        s.visages = dict(sourire=maille('b1', *tuyau(arc(.3, .17), .05), N, t, (0, y, .78)), plat=maille('b2', *tuyau(arc(.24, 0.), .048), N, t, (0, y, .66)), triste=maille('b3', *tuyau(arc(.24, -.13), .048), N, t, (0, y, .58)), oh=maille('b4', *bloc((.17, .06, .22), 1, 1, 16, 10), mat((110, 38, 44), .5), t, (0, y, .62)))
        joue = mat((255, 150, 130) if peau in (0, 1, 4) else (190, 96, 78), .8); [maille('joue', *bloc((.16, .04, .1), 1, 1, 12, 8), joue, t, (g * .74, y + .1, .78)) for g in (-1, 1)]
        calotte = lambda k=1.06, z0=.35, av=.2: bloc((1.16 * k, 1.02 * k, 1.06 * k), .62, .72, 36, 24, lambda V: np.c_[V[:, :2] * 1., np.maximum(V[:, 2], z0 - .9 * np.clip((V[:, 1] + av) / 1.1, 0, 1))])
        if coiffe in ('court', 'long', 'chignon', 'epis'): maille('cheveux', *calotte(), C, t, (0, .04, 1.05))
        if coiffe == 'epis': [maille('epi', *bloc((.34, .3, .5), 1, .9, 14, 10, lambda V: np.c_[V[:, :2] * (1 - .75 * np.clip(V[:, 2:3] / .5, 0, 1)), V[:, 2]]), C, t, p, r) for p, r in (((-.5, -.55, 2.), (.7, -.5, 0)), ((0, -.6, 2.15), (.6, 0, 0)), ((.5, -.5, 2.), (.6, .5, 0)), ((-.2, .1, 2.25), (0, -.3, 0)), ((.35, .3, 2.2), (-.3, .3, 0)))]
        if coiffe == 'long': maille('nattes', *bloc((1.2, .5, 1.05), .5, .6), C, t, (0, .72, .72))
        if coiffe == 'chignon': maille('chignon', *bloc((.52, .52, .48), 1, 1), C, t, (0, .3, 2.35))
        if 'paille' in extra: maille('chapeau', *tourne([(0, .62), (.55, .6), (.86, .46), (.98, 0), (1.9, -.14), (1.94, -.2), (1.0, -.1), (.6, -.1)]), mat((240, 200, 104), .85), t, (0, 0, 1.85), (-.06, 0, 0)); maille('ruban', *tourne([(1.0, .02), (1.04, .1), (.98, .26), (.93, .27)]), mat((214, 70, 60)), t, (0, 0, 1.85), (-.06, 0, 0))
        if 'toque' in extra: maille('toque', *tourne([(.98, 0), (1.0, .5), (1.24, .85), (1.2, 1.3), (.8, 1.5), (0, 1.55)]), mat((250, 248, 242), .85), t, (0, .05, 1.62), (.08, 0, 0))
        if 'bonnet' in extra: maille('bonnet', *calotte(1.1, .3, -.4), mat((52, 96, 150), .9), t, (0, .02, 1.12)); maille('revers', *tourne([(1.22, -.18), (1.32, 0), (1.22, .18), (1.1, .1)]), mat((66, 116, 176), .9), t, (0, .02, 1.5), (0, 0, 0)).scale = (1, .9, 1)
        if 'barbe' in extra: maille('barbe', *bloc((.92, .5, .8), .8, .8, 24, 16, lambda V: np.c_[V[:, 0] * (1 + .5 * np.clip(V[:, 2] / .8, -1, .3)), V[:, 1], V[:, 2]]), mat((236, 234, 228), .9), t, (0, -.62, .22)); s.visages['sourire'].location.y -= .02
        if 'tablier' in extra: maille('tablier', *bloc((.78, .2, .95), .35, .5), mat((250, 246, 236), .85), s.corps, (0, -.5, .75))
        if 'sac' in extra: maille('sac', *bloc((.78, .42, .85), .5, .6), mat((66, 140, 96), .8), s.corps, (0, .86, 1.0)); [maille('bretelle', *tuyau([(g * .56, .4, 1.96), (g * .58, -.1, 2.06), (g * .6, -.56, 1.7), (g * .6, -.66, 1.0), (g * .62, -.4, .4)], .1), mat((52, 112, 78), .8), s.corps) for g in (-1, 1)]
        if 'capuche' in extra: maille('capuche', *bloc((.95, .6, .5), .7, .8), H, s.corps, (0, .55, 1.98)); maille('poche', *bloc((.62, .16, .34), .4, .5), H, s.corps, (0, -.55, .55)); [maille('cordon', *tuyau([(g * .2, -.6, 1.86), (g * .22, -.68, 1.6), (g * .2, -.68, 1.34)], .045), mat((255, 250, 240)), s.corps) for g in (-1, 1)]
        if 'baguette' in extra: maille('pain', *bloc((.2, .2, 1.3), .7, 1, 14, 14), mat((222, 150, 72), .8), s.coudes[1], (0, -.2, -1.0), (1.35, 0, 0))
        if 'canne' in extra: maille('canne', *tuyau([(0, 0, -1.3), (0, 0, 4.6)], [.09, .04]), mat((150, 96, 54)), s.coudes[1], (0, -.1, -.85), (1.15, 0, 0))
        s.objets = [o for o in _enfants(s.racine)]; s.poser((0, 0, 0))
    def visage(s, bouche='sourire', yeux=1., sourcils=0., regard=0.):
        for k, o in s.visages.items(): o.hide_render = k != bouche
        for i, o in enumerate(s.yeux): o.scale.z = max(yeux, .08); o.location.x = (-1, 1)[i] * .42 + regard * .12
        for i, o in enumerate(s.sourcils): o.rotation_euler.y = (-1, 1)[i] * sourcils * .45; o.location.z = 1.52 - .1 * max(0, sourcils) + .12 * max(0, -sourcils)
    def poser(s, pos, cap=0., bras=((0, 0), (0, 0)), coudes=(.12, .12), jambes=(0, 0), genoux=(0, 0), penche=0., tete=(0, 0, 0), ecrase=1., haut=0., ouvre=(.08, .08), rol=0.):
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
    def __init__(s, E=52.):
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
        for g, (h, b) in zip((-1, 1), s.paup): h.rotation_euler = (-.75 + 1.02 * clin, 0, 0); b.rotation_euler = (.62 - .4 * clin, 0, 0)
        for i, o in enumerate(s.ecume): k = 1 + .03 * math.sin(temps * 2.2 + i); o.location = (centre[0], centre[1] + 28, .5 + .1 * i); o.scale = (E * .95 * k * (.55 + .45 * min(1, monte * 1.6)),) * 3; o.hide_render = o.hide_render or monte <= .12
        for g, o in zip((-1, 1), s.nage): o.location = (ile[0] + g * (rayon[0] + 62), ile[1] - rayon[1] * .52, -9 + 17 * monte + 3 * math.sin(temps * 1.3 + g)); o.rotation_euler = (.1, -g * (.02 + .1 * math.sin(temps * 1.3)), g * -.45)
        s.carapace.location = (*ile, -16 + 14 * monte); s.carapace.scale = (rayon[0], rayon[1], 1)
    def montrer(s, oui, reste=True):
        for o in s.objets: o.hide_render = not oui
        if not reste: s.carapace.hide_render = True; [setattr(o, 'hide_render', True) for o in s.nage]

ORANGE = (246, 128, 44)
def enfant(): return Perso(ORANGE, (58, 78, 120), 0, (104, 62, 38), 'epis', ('capuche', 'sac'), .92, (250, 246, 238))
def village():
    return dict(boulanger=Perso((238, 236, 230), (92, 92, 110), 1, (70, 46, 34), 'court', ('toque', 'tablier', 'court'), 1.05), pecheur=Perso((70, 120, 176), (72, 76, 92), 4, (208, 148, 74), 'court', ('bonnet',), 1.04), ancien=Perso((120, 96, 150), (84, 74, 88), 0, (236, 234, 228), 'court', ('barbe', 'canne'), .98), fermiere=Perso((226, 84, 78), (74, 104, 150), 2, (60, 40, 32), 'long', ('paille', 'court')),
        dame=Perso((86, 174, 150), (62, 88, 96), 3, (42, 32, 34), 'chignon'), roux=Perso((96, 160, 82), (110, 84, 66), 4, (222, 108, 46), 'court'), blonde=Perso((240, 180, 62), (128, 92, 150), 0, (246, 212, 120), 'long'), bleu=Perso((72, 150, 210), (60, 64, 84), 2, (40, 32, 34), 'court', ('court',)), rose=Perso((236, 130, 164), (88, 92, 120), 1, (96, 58, 44), 'chignon', (), .95), grand=Perso((196, 84, 60), (70, 70, 84), 3, (36, 30, 32), 'court', (), 1.12))
