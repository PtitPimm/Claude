"""Deuxième partie du court : « One house never jumps ». Plans, caméras et jeu, au même format que histoire.py (qui les ajoute à la suite des siens).
Le lendemain, tout le monde saute, mais la tortue compte encore un absent : une maison. C'est son bébé."""
import math, numpy as np
pi = math.pi
def B(p): return (p[0], -p[2], p[1])
def vers(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])                 # cap pour regarder q (repère de la map)
def bat(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def doux(t, a, b): u = bat(t, a, b); return u * u * (3 - 2 * u)
def rebond(t, a, d=.3): u = max(0, t - a) / d; return 0 if u <= 0 else 1 - math.exp(-5 * u) * math.cos(7 * u)
Q, R, W3 = (-42, -168), (-21, -2), (-13, -36)                               # la maison : en haut de la falaise ; sur la place à midi ; derrière la fontaine
GUET = [((6, 15.2, 54), (-12.2, 29, -44), 44)]; DEGAGER = [('Rocher_B', -38, -159), ('Arbre_Haut', -53, -155), ('Champignon', -58, -158), ('Arbre_Large', -28, -147), ('Buisson_Haut', -25, -140), ('Arbre_Haut', -24, -132), ('Coquelicots', -29, -154)]      # cachés dans les plans de nuit, pour la vidéo seulement
ESSAI = [((-46.5, 49.0, -128.5), (-44.2, 50.6, -160), 26)]; MIDI = [((6.9, 15.6, 42.5), (-9.3, 20.6, 0), 24), ((6.2, 15.3, 40.8), (-9.3, 20.6, 0), 24)]
# nom, durée, images clés du décor, répliques (numéro, départ), caméra, réglages (comme : même décor qu'un autre plan ; maison : posée dans le décor)
_P = [
    ('encore', 2.45, 4, [(17, .10)], None, dict(comme='place')),
    ('compte', 2.05, 1, [(18, .22)], None, dict(comme='oeil')),
    ('qui', 1.35, 2, [(19, .10)], None, dict(comme='sauf')),
    ('boul2', 2.25, 1, [(20, .08)], None, dict(comme='boulanger')),
    ('pech2', 2.70, 1, [(21, .08)], None, dict(comme='pecheur')),
    ('poule2', 2.00, 1, [(22, .10)], None, dict(comme='poule')),
    ('vieux2', 3.30, 2, [(23, .10), (24, 2.30)], None, dict(comme='ancien')),
    ('lundi', 3.10, 1, [(25, .10), (26, 1.55)], GUET, dict(maison=(-43, -150, .15))),
    ('mardi', 1.40, 1, [(27, .10)], GUET, dict(maison=(-27, -70, .25))),
    ('mercredi', 2.10, 1, [(28, .10)], GUET, dict(maison=(*W3, .15))),
    ('droit', 2.50, 2, [(29, .15), (30, 1.72)], None, dict(comme='sauf')),
    ('traces', 3.50, 2, [(31, .15), (32, 1.75)], [((8.4, 14.4, 37.5), (-3.2, 12.6, 10), 26), ((6.8, 14.0, 34.6), (-5.0, 13.4, 6), 26)], dict(nuit=1)),
    ('porte', 3.10, 1, [(33, .10), (34, 1.55)], [((-37.6, 46.4, -146), (-42, 46, -161), 30), ((-38.4, 46.2, -148.4), (-42, 46, -161), 30)], dict(nuit=1, y=41, maison=(*Q, 0.), lueur=900)),
    ('respire', 3.60, 1, [(35, .20), (36, 1.95)], [((-62, 45.0, -146), (-43, 50.5, -165), 25), ((-60, 44.8, -147), (-43, 50.5, -165), 25)], dict(nuit=1, y=41)),
    ('cligne', 1.70, 1, [(37, .20)], [((-42, 49.5, -137), (-42, 55, -162), 38), ((-42, 50, -140), (-42, 55, -162), 38)], dict(nuit=1, y=41)),
    ('debout', 3.40, 1, [(38, .30)], [((-55, 43.4, -137.5), (-42, 52.5, -164), 21), ((-54, 43.2, -139), (-42, 54.5, -164), 21)], dict(nuit=1, y=41)),
    ('bebe', 3.20, 1, [(39, .30), (40, 1.75)], [((-36, 47, -139), (-42.6, 49, -157), 27), ((-37, 47, -141.5), (-42.4, 48.8, -157), 27)], dict(nuit=1, y=41)),
    ('coquille', 2.60, 1, [(41, .20)], [((-66, 48, -143), (-43, 53, -167), 24), ((-64, 47.5, -141), (-43, 53, -167), 24)], dict(nuit=1, y=41)),
    ('peur', 3.80, 1, [(42, .10), (43, 2.15)], [((-47.5, 46.6, -138.5), (-40.6, 47.2, -157), 27), ((-46.6, 46.2, -140.5), (-40.8, 46.8, -157), 27)], dict(nuit=1, y=41)),
    ('montre', 1.50, 1, [(44, .12)], ESSAI, dict(nuit=1, y=41)),
    ('essai1', 1.30, 1, [(45, .05)], None, dict(comme='montre', nuit=1, y=41)),
    ('essai2', 2.10, 1, [(46, .05)], None, dict(comme='montre', nuit=1, y=41)),
    ('essai91', 2.20, 1, [(47, .10)], None, dict(comme='montre', nuit=1, y=41)),
    ('aube', 1.70, 1, [(48, .20)], ESSAI, dict(aube=1, y=41)),
    ('foule2', 2.20, 1, [(49, .10)], MIDI, {}),
    ('trois', .80, 2, [(50, .12)], None, dict(comme='sauf')),
    ('deux', .80, 1, [(51, .12)], [((-11.4, 18.4, 20.6), (-16.8, 17.6, 7), 26)], {}),
    ('un', 1.10, 1, [(52, .30)], None, dict(comme='oeil')),
    ('saut', 3.30, 1, [(53, 1.72)], None, dict(comme='foule2')),
    ('vol', 1.90, 2, [], None, dict(comme='midi')),
    ('sourire', 2.40, 3, [(54, .30)], None, dict(comme='tete')),
    ('zero', 3.70, 1, [(55, .20), (56, 1.60)], None, dict(comme='oeil')),
    ('final', 3.70, 1, [(57, .10), (58, 2.70)], None, dict(comme='foule2')),
    ('fin', 4.40, 1, [(59, .45), (60, 2.15)], [((-9.5, 47.6, -174), (6, 56, 0), 24), ((-8.6, 47.4, -172.5), (6, 57, 0), 24)], dict(nuit=1, y=41)),
]
META = {n: m for n, *_, m in _P}
FOULE2 = [('boulanger', -6.0, 25.4), ('fermiere', -1.6, 23.6), ('ancien', 3.4, 24.2), ('blonde', -9.6, 22.4), ('pecheur', -4.8, 20.6), ('dame', .8, 19.6), ('roux', -12.2, 18.4), ('bleu', -7.6, 17.4), ('grand', -2.2, 16.0), ('rose', -10.6, 14.2)]
PAS_ = [(4.6 - 2.05 * i + 1.75 * (-1) ** i, 28.6 - 3.7 * i + 1.0 * (-1) ** i) for i in range(8)]
def plans(P1):
    """Les plans « comme » reprennent la caméra et le nombre d'images clés de leur modèle."""
    C = {n: (k, c) for n, _, k, _, c in P1} | {n: (k, c) for n, _, k, _, c, m in _P if c}; return [(n, d, C[m['comme']][0] if 'comme' in m else k, v, C[m['comme']][1] if 'comme' in m else c) for n, d, k, v, c, m in _P]

def sur(s, x, z, rx, rz, haut=0.): p = s.pt(rx, rz); return (x, -z, p[2] + haut)                # un point mobile, à la hauteur du sol d'un point fixe
def luire(H, e):
    for c, rug in (((250, 244, 222), .15), ((244, 170, 40), .2)): b = H.mat(c, rug).node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*H.lin(c), 1); b.inputs['Emission Strength'].default_value = e
class Objets:
    """Petits accessoires : empreintes, gouttes, lanterne du héros."""
    def sourire(s, r):
        for i, o in enumerate(s.levres): o.hide_render = r < .12 + .14 * (i % 6)
    def __init__(s, H, tete):
        import bpy; s.H = H; s.r = H.os_('accessoires'); terre, eau = H.mat((92, 74, 54), .95), H.mat((232, 246, 252), .25, .25); s.pas = [H.maille('empreinte', *H.bloc((1.75, 1.95, .10), .8, 1, 28, 8), terre, s.r) for _ in PAS_] + [H.maille('ongle', *H.bloc((.42, .5, .10), .8, 1, 14, 6), terre, s.r) for _ in range(3 * len(PAS_))]
        g = np.random.default_rng(7); s.gouttes = [H.maille('goutte', *H.bloc((x, x, x * 1.35), 1, 1, 12, 10), eau, s.r) for x in g.uniform(.24, .72, 22)]; s.v = [(a, g.uniform(2, 7), g.uniform(9, 19)) for a in np.linspace(0, 6.28, 22, endpoint=False)]
        s.fanal = H.os_('fanal', s.r); fer = H.mat((60, 58, 66), .4); H.maille('verre', *H.bloc((.24, .24, .34), 1, .9, 16, 12), H.mat((255, 206, 110), .3, 7.), s.fanal); [H.maille('fer', *H.tourne([(0, z + .1 * h), (.27, z + .1 * h), (.29, z), (0, z)][::-1], 16), fer, s.fanal) for z, h in ((.30, 1), (-.36, 1))]; H.maille('anse', *H.tuyau([(-.2, 0, .38), (-.12, 0, .62), (.12, 0, .62), (.2, 0, .38)], .03), fer, s.fanal)
        l = bpy.data.lights.new('Fanal', 'POINT'); l.color = (1, .66, .30); l.energy = 260; l.shadow_soft_size = .3; s.l = bpy.data.objects.new('Fanal', l); bpy.context.scene.collection.objects.link(s.l); s.l.parent = s.fanal; s.l.location = (0, -.5, .1); s.objets = H._enfants(s.r); V = np.array([v.co for v in tete.data.vertices]); s.levres = []; enc = H.mat((24, 58, 56), .8)      # coins de la bouche de la grande tortue, posés sur sa peau
        for g_ in (-1, 1):
            P = []
            for q in np.linspace(0, 1, 13): x, z = g_ * (.38 + .34 * q), -.27 + .16 * (.38 + .34 * q) ** 2 + .20 * q ** 2.0; d = np.hypot(V[:, 0] - x, V[:, 2] - z); m = (d < .06) & (V[:, 1] < -.5); P.append((x, V[m, 1].min() + .004 if m.any() else P[-1][1] + .05, z))
            for k in range(6): s.levres.append(H.maille('levre', *H.tuyau(np.array(P[2 * k:2 * k + 3]), [.0185 - .0016 * k] * 3, 8), enc, tete))
        s.objets += s.levres
    def montrer(s, *quoi):
        s.sourire(0)
        for o in s.pas: o.hide_render = 'pas' not in quoi
        for o in s.gouttes: o.hide_render = 'gouttes' not in quoi
        for o in s.H._enfants(s.fanal): o.hide_render = 'fanal' not in quoi
    def tracer(s, sol):
        for i, (x, z) in enumerate(PAS_):
            p = B((x, sol(x, z), z)); s.pas[i].location = p; s.pas[i].rotation_euler = (0, 0, -.5)
            for k in range(3): o = s.pas[len(PAS_) + 3 * i + k]; u = .5 + (k - 1) * .52; o.location = (p[0] - 2.35 * math.sin(u), p[1] + 2.35 * math.cos(u), p[2]); o.rotation_euler = (0, 0, u)
    def jaillir(s, p, u):
        for o, (a, r, h) in zip(s.gouttes, s.v): o.hide_render = not 0 < u < 1.1; o.location = (p[0] + math.cos(a) * r * u, p[1] + math.sin(a) * r * u, p[2] + h * u - 15 * u * u)
    def tenir(s, perso, i=1): import bpy; bpy.context.view_layer.update(); m = perso.coudes[i].matrix_world.translation; f = perso.racine.rotation_euler.z; s.fanal.location = (m[0] + .55 * math.sin(f), m[1] - .55 * math.cos(f), m[2] - 1.35)

def jouer(s, nom, t, T):
    H, g, b, o = s.H, s.g, s.b, s.o; k = g['kid']; sec = 0.; M = pi / 2
    def la(*N):
        for n in N: g[n].montrer(True)
    def bebe(x, z, cap=0., y=None, **kw): b.montrer(True); b.poser(s.pt(x, z, y), cap, **kw)
    from histoire import FOULE; o.l.data.energy = 260; luire(H, 0)
    if nom == 'encore':
        la(*[n for n, *_ in FOULE], 'kid', 'poule'); F = [(n, x * 1.12, z) for n, x, z in FOULE if n != 'ancien'] + [('ancien', -3.2, 12.2), ('kid', 0, 26.4)]
        for i, (n, x, z) in enumerate(F): H.saut(g[n], s.pt(round(x, 1), z), ((t + .52 + .012 * math.sin(i * 5)) / 1.04) % 1., 3. + .25 * math.sin(i * 3) + .5 * (n == 'kid'), cap=.07 * math.sin(i * 2.1) - .02 * x, tete=.1 * math.sin(i)); g[n].visage('rire' if i % 3 or n == 'kid' else 'sourire')
        g['poule'].poser(s.pt(4.6, 28.6), .25, 2.2 * max(0, math.sin((t + .46) / 1.04 % 1 * pi)), 1.3 * abs(math.sin(t * 26)), -.15)
    elif nom in ('compte', 'un', 'zero'):
        la('kid'); s.t.montrer(True, False); [setattr(q, 'hide_render', True) for q in s.t.ecume]; s.t.E = 46; s.t.tete.scale = (46,) * 3; rit = 0
        if nom == 'compte': c = .98 * (1 - doux(t, .05, .4)) + (.95 if 1.0 < t < 1.12 else 0); m = doux(t, .4, .7); H.repos(k, s.pt(-3.4, -163), t, cap=.75 + 1.9 * doux(t, 1.25, 1.6), tete=(-.22 * (1 - doux(t, 1.25, 1.6)), 0, 0)); k.visage('plat', 1.1)
        elif nom == 'un': c = .30 - .55 * doux(t, .15, .5); m = 1; H.repos(k, s.pt(-3.4, -163), t, cap=.75, tete=(-.22, 0, 0)); k.montrer(False)
        else: rit = doux(t, 2.05, 2.5); c = -.1 + .08 * rit; m = 1; k.montrer(False)
        s.t.poser(B((30, 0, -112))[:2], 0, cap=0, clin=min(1.05, c)); s.t.cou.location = (*B((32, 0, -98))[:2], 51); s.t.cou.rotation_euler = (0, 0, 2.52); [setattr(r, 'rotation_euler', ((.35 - .15 * m), 0, .30 * (1 - m) + .12)) for r in s.t.yeux]
        if rit: [setattr(p[1], 'rotation_euler', (.62 - .4 * c - .30 * rit, 0, 0)) for p in s.t.paup]                    # l'œil sourit : la paupière du bas remonte
    elif nom in ('qui', 'trois'):
        la('kid')
        if nom == 'qui': r = -1. * doux(t, .15, .3) + 2. * doux(t, .6, .78); H.repos(k, s.pt(0, 21), t, cap=.1, bras=((.15, .1), (2.05, -.50)), coudes=(.2, 1.9), tete=(.04, .08, r * .35)); k.visage('plat', .72 if (t > .1) else 1., .5, r)
        else: H.repos(k, s.pt(0, 21), t, cap=.1 + pi * 0, penche=-.14 * doux(t, 0, .5), bras=((.5, .1), (.5, .1)), coudes=(1.2, 1.2), jambes=(.3 * doux(t, 0, .5),) * 2, genoux=(.55 * doux(t, 0, .5),) * 2, haut=-.12 * doux(t, 0, .5)); k.visage('plat', .8, .7)
    elif nom == 'boul2':
        la('boulanger'); p = (26.6, -9.4); c = vers((p[0], 0, p[1]), (16, 0, -2)); m = doux(t, .92, 1.05)
        if t < .92: H.saut(g['boulanger'], s.pt(*p), (t + .08) / 1.0, 3.0, cap=c); g['boulanger'].visage('rire')
        else: H.repos(g['boulanger'], s.pt(*p), t * .4, cap=c, penche=-.16 * doux(t, 1.25, 2.1), tete=(.10 * doux(t, 1.25, 2.1), 0, .0)); g['boulanger'].visage('sourire' if t < 1.08 else 'plat', 1. - .28 * m, .55 * doux(t, 1.2, 1.7))
    elif nom == 'pech2':
        la('pecheur'); p = (188.5, 4.6); c = vers((p[0], 0, p[1]), (177, 0, 12)); f = g['pecheur']; u = bat(t, 1.12, 2.05)
        if t < .55: H.repos(f, s.pt(*p), t, cap=c); f.visage('sourire', 1.)
        elif t < 1.12: r = 1.6 * doux(t, .58, .7) - 1.6 * doux(t, .84, .96); H.repos(f, s.pt(*p), t, cap=c + (2.9 - c) * doux(t, .90, 1.12), tete=(0, 0, r * .3), jambes=(.5 * doux(t, 1.0, 1.12),) * 2, genoux=(.9 * doux(t, 1.0, 1.12),) * 2, haut=-.3 * doux(t, 1.0, 1.12)); f.visage('oh', 1.1, -.9, r)
        else:                                                                 # plongeon : par-dessus le bord du ponton, vers le large
            x, z = p[0] + 2.6 * u, p[1] - 10. * u; h = 4.8 + 5.2 * 4 * u * (1 - u) - 9.5 * u * u; f.poser(B((x, h, z)), 2.9, bras=((2.9, .1), (2.9, .1)), jambes=(-.1, -.1), genoux=(.1, .1), penche=-2.2 * doux(u, .1, .85)); f.visage('oh', 1.1, -.9); f.montrer(h > -5.)
        if t > 1.98: o.montrer('gouttes'); o.jaillir(B((p[0] + 2.6, 0, p[1] - 9.8)), t - 1.98)
    elif nom == 'poule2':
        la('poule'); a = vers((-94, 0, -36.6), (-90.8, 0, -29.8)) + .15; m = rebond(t, .55, .28); q = .9 if t < .1 else 1.; g['poule'].poser(s.pt(-94, -36.6), a + 1.05 * (1 - m) - .1, 0, .15 + .8 * math.exp(-8 * max(0, t - .55)) * (t > .55), (.35 * math.sin(t * 13) if t < .5 else -.10 + .03 * math.sin(t * 40) * (t > 1.2)), q); g['poule'].racine.scale = [v * 1.35 for v in g['poule'].racine.scale]
    elif nom == 'vieux2':
        la('ancien', 'kid'); a = (12, 24.); n = doux(t, .1, 1.); q = doux(t, 2.12, 2.3); r = -1. * doux(t, 1.55, 1.7) + 1. * doux(t, 2.0, 2.12); H.repos(g['ancien'], s.pt(*a), t, cap=vers((a[0], 0, a[1]), (8.6, 0, 29)), bras=((1.2 * n * (1 - q), -.15), (.95, .08)), coudes=(1.1 * n * (1 - q) + .1, .5), penche=-.17 * n - .10 * q, tete=(.05, 0, .06 * math.sin(t * 4) * (1 - q) + r * .35)); g['ancien'].visage('plat' if (t * 7) % 1 < .5 or 2.08 < t < 2.3 or t > 3.05 else 'oh', .75 - .30 * n + .62 * q, .9 * n * (1 - 1.4 * q), r); k.montrer(False)
    elif nom in ('lundi', 'mardi', 'mercredi'):
        la('kid'); c = {'lundi': -2.9, 'mardi': -2.65, 'mercredi': -2.85}[nom]; n = rebond(t, .05, .25); H.repos(k, s.pt(4.4, 30.), t, cap=c, ph=ord(nom[1]), bras=((.1, .08), (.1 + 1.9 * n * (nom == 'mercredi'), .08)), coudes=(.1, .1 + .6 * n * (nom == 'mercredi')), penche=.10 * n * (nom == 'mercredi')); k.visage('plat')
    elif nom == 'droit':
        la('kid'); vu = doux(t, 1.35, 1.5); r = 1.2 * doux(t, 1.5, 1.62); H.repos(k, s.pt(0, 21), t, cap=.1, bras=((.55 * (1 - vu), .5), (.55 * (1 - vu), .5)), coudes=(1.3 * (1 - vu) + .1,) * 2, haut=.1 * (1 - vu) * abs(math.sin(t * 6)), tete=(0, 0, .15 * math.sin(t * 5) * (1 - vu) + .30 * r)); k.visage('sourire' if t < 1.3 else 'plat', 1., -.3 - .5 * vu, r)
        bebe(*W3, .15, volets=max(0, 1 - 4 * abs(t - .95)) if .7 < t < 1.2 else (1 - doux(t, 1.95, 2.1)) * doux(t, 1.8, 1.9), tangue=.02 * math.sin(t * 3))
    elif nom == 'traces':
        la('kid'); o.montrer('pas', 'fanal'); o.l.data.energy = 420; o.tracer(lambda x, z: s.sol(round(x, 1), round(z, 1), 10.)); q = t / 3.5; x, z = 4.6 - 9.4 * q, 25.6 - 14.5 * q; a = t * 7.5; H.repos(k, B((x, 10., z)), t, cap=pi + .57 - .10 * math.sin(t * 2), jambes=(.42 * math.sin(a), -.42 * math.sin(a)), genoux=(.35 * max(0, -math.cos(a)), .35 * max(0, math.cos(a))), bras=((-.3 * math.sin(a), .1), (1.15, .1)), coudes=(.3, .35), penche=-.12, tete=(.26, 0, .14 * math.sin(t * 2.6))); k.visage('plat', 1.05, -.2); o.tenir(k)
    elif nom == 'porte':
        la('kid'); o.montrer('fanal'); n = sum(math.exp(-((t - v) / .055) ** 2) for v in (2.28, 2.50, 2.72)); m = doux(t, 1.35, 1.7); H.repos(k, s.pt(-42.3, -158.2), t, cap=pi - .05, bras=((1.75 * m + .28 * n, -.1), (.9, .1)), coudes=(.75 - .55 * n * m, .35), penche=-.05 * m); o.tenir(k); b.poser(s.pt(*Q), 0., lueur=900)
    elif nom == 'respire':
        la('kid'); o.montrer('fanal'); v = doux(t, 1.9, 2.55) - 1.25 * doux(t, 2.7, 3.3); r = rebond(t, 2.2, .3); H.repos(k, sur(s, -42.3, -158.4 + 1.8 * doux(t, 2.25, 2.6), -42.3, -157.), t, cap=pi, bras=((1.55 * (1 - .75 * r), 0), (.9 - .4 * r, .15)), coudes=(.1 + .9 * r, .35), penche=.10 * r); k.visage('plat'); o.tenir(k); bebe(*Q, souffle=2.6 * v, lueur=900 + 500 * v, tangue=-.012 * v)
    elif nom == 'cligne': c = max(0, 1 - abs(t - .42) / .13) + max(0, 1 - abs(t - .78) / .13); bebe(*Q, volets=min(1, c), souffle=.8 * math.sin(t * 3), lueur=900)
    elif nom == 'debout':
        la('kid'); e = doux(t, .35, 1.9); v = .06 * math.sin(t * 41) * (.05 < t < 1.9); u = bat(t, .55, 1.05); z = -155.5 + 5.2 * u; ch = doux(t, .75, 1.05); sec = .5 * (.1 < t < 1.7) * (1 - .6 * bat(t, .9, 1.7)); bebe(*Q, leve=e, sort=0., souffle=.6 * math.sin(t * 5), rol=v * .5, tangue=.05 * math.sin(e * pi), mottes=(t - .45) * .8 if t > .45 else None, lueur=900)
        k.poser(sur(s, -46.5, z, -46.5, -152.), pi - .15, bras=((-.9 * ch, .9 * ch), (-.9 * ch, .9 * ch)), coudes=(.2, .2), jambes=(1.45 * ch, 1.45 * ch), genoux=(.35 * ch, .35 * ch), penche=.30 * ch, haut=1.6 * 4 * u * (1 - u) - 1.55 * ch, tete=(-.25 * ch, 0, 0))
    elif nom == 'bebe':
        la('kid'); e = doux(t, .75, 1.55); cl = max(0, 1 - abs(t - 1.95) / .08) + max(0, 1 - abs(t - 2.2) / .08); bebe(*Q, leve=1, sort=-.10 + 1.02 * e, clin=min(1, .15 + (1 - doux(t, 1.2, 1.5)) * .85 + cl), tete=(.06 - .05 * e, .20 * doux(t, 2.4, 2.75), 0), regard=(.28, .18 * 0 - .10), souffle=.5 * math.sin(t * 3), lueur=600); H.repos(k, s.pt(-38.2, -146.6), t, cap=2.75, bras=((.5, .4), (.5, .4)), coudes=(.6, .6), tete=(-.05, 0, 0)); k.visage('oh')
    elif nom == 'coquille': d = .55 * math.sin(t * 2.5) ; bebe(*Q, cap=-.75 + d * .5, leve=1, marche=t * 9, tete=(0, .12 * math.sin(t * 5), -.5 + .5 * d), clin=.1, regard=(-.3, 0), rol=.035 * math.sin(t * 9), lueur=500); la('kid'); o.montrer('fanal'); H.repos(k, s.pt(-52.5, -152.), t, cap=2.3, tete=(-.18, 0, 0), bras=((.1, .1), (.95, .1)), coudes=(.1, .35)); k.visage('sourire'); o.tenir(k); o.l.data.energy = 700
    elif nom == 'peur':
        la('kid'); o.montrer('fanal'); o.l.data.energy = 620; tr = math.sin(t * 58) * (1 - doux(t, 2.9, 3.3)); n = doux(t, 2.3, 3.0); b1 = max(0, 1 - abs(t - 1.2) / .09); bebe(*Q, leve=.42, sort=.74 + .10 * n, tete=(.10 - .10 * n, .02 * tr, .012 * tr), clin=min(1, .05 + b1), regard=(.30, -.05), rol=.005 * tr, lueur=350); x, z = -34.6 - 2.4 * n, -150.6 - 2.2 * n; a = 8 * n; H.repos(k, sur(s, x, z, -36., -152.), t, cap=vers((x, 0, z), (-42, 0, -158)), bras=((1.7 * doux(t, 2.7, 3.1) + .1, -.1), (.95, .15)), coudes=(.25, .35), jambes=(.3 * math.sin(a), -.3 * math.sin(a)), tete=(0, 0, .1)); k.visage('sourire', 1., -.4); o.tenir(k)
    elif nom in ('montre', 'essai1', 'essai2', 'essai91', 'aube'):
        la('kid'); K = (-51.2, -148.8); s.pt(*K); fp = s.pt(-47.4, -148.6); nom != 'aube' and o.montrer('fanal'); o.fanal.location = (fp[0], fp[1], fp[2] + 1.6); o.l.data.energy = 1100; X = (-40, -164); s.pt(*X); rg = (-.32, -.05); cp = -.12
        if nom == 'montre': u = bat(t, .35, 1.35); H.saut(k, s.pt(*K), u, 4.6, cap=.55); k.visage('rire'); h = math.sin(max(0, min(1, (u - .2) / .6)) * pi); bebe(*X, cp, lueur=350, leve=1, clin=.05, regard=(rg[0], -.05 + .32 * h), tete=(-.14 * h, 0, -.22), souffle=.4)
        elif nom == 'essai1': f = doux(t, .15, .45) * (1 - doux(t, .5, .6)); u = bat(t, .52, .80); z = doux(t, .8, .9) * (1 - doux(t, 1.0, 1.2)); H.repos(k, s.pt(*K), t, cap=.9, tete=(-.1, 0, .3), bras=((1.2, .4), (1.2, .4)), coudes=(.9, .9)); k.visage('sourire', 1., -.4); bebe(*X, cp, lueur=350, leve=1, ecrase=1 - .34 * f - .18 * z, haut=.9 * 4 * u * (1 - u), clin=.1 + .5 * f, regard=rg, tete=(.10 * f, 0, -.15), mottes=(t - .8) * .7 if t > .8 else None); sec = .25 * max(0, 1 - abs(t - .86) / .12)
        elif nom == 'essai2':
            f = doux(t, .05, .3) * (1 - doux(t, .38, .46)); u = bat(t, .40, .92); c = doux(t, .62, .95); re = .05 * math.exp(-9 * max(0, t - .95)) * math.sin(38 * max(0, t - .95)); bebe(*X, cp, lueur=350, leve=1 - .45 * c, sort=1., tangue=.17 * c + re, ecrase=1 - .3 * f, haut=2.0 * 4 * u * (1 - u), clin=.1 + .95 * c, regard=rg, tete=(-.10 * c, .22 * c, -.1), mottes=(t - .93) * .85 if t > .93 else None); sec = .8 * math.exp(-7 * max(0, t - .93)) * (t > .93); v = rebond(t, .95, .25); H.repos(k, s.pt(*K), t, cap=.9, tete=(.12 * v, 0, .2), bras=((2.3 * v, -.55 * v), (.2, .1)), coudes=(2.0 * v + .1, .2)); k.visage('oh' if .9 < t < 1.3 else 'plat', .25 if t > 1.15 else 1.1, .3)
        elif nom == 'essai91': v = .5 + .5 * math.sin(t * 4.2); bebe(*X, cp, lueur=350, leve=.34, sort=.95, clin=.66 + .1 * v, tete=(.06, .16, -.1), regard=rg, souffle=2.2 * v, tangue=.03); k.poser(sur(s, K[0], K[1], *K, -1.15), .55, bras=((.1, 1.25), (.1, 1.25)), coudes=(.2, .2), jambes=(1.5, 1.35), genoux=(.15, .3), penche=1.35 * 0 + .35, tete=(-.35, 0, .3 * math.sin(t * 2)), ecrase=1 + .02 * v); k.visage('oh' if v > .5 else 'plat', .35, -.4)
        else: v = doux(t, .55, 1.0); y = doux(t, .55, 1.3); bebe(*X, cp, leve=.34 + .66 * y, sort=.95 + .05 * y, clin=1.02 - .97 * v, tete=(.10 - .22 * y, .16 * (1 - v), -.05), regard=(0, .1 * v), souffle=.8 * math.sin(t * 3)); H.repos(k, s.pt(*K), t, cap=.25, tete=(-.10, 0, 0), bras=((2.6 * doux(t, .3, .9), .5), (2.6 * doux(t, .3, .9), .5))); k.visage('sourire', .55 + .5 * v)
    elif nom in ('foule2', 'saut', 'final'):
        la('kid', 'poule', *[n for n, *_ in FOULE2]); KP = (1.4, 29.6); PP = (5.6, 29.4)
        for i, (n, x, z) in enumerate(FOULE2):
            c = vers((x, 0, z), (R[0], 0, R[1])); p = s.pt(x, z)
            if nom == 'foule2': m = doux(t, .15 + .03 * i, .5 + .03 * i); H.repos(g[n], p, t, cap=c + (.25 * math.sin(i * 2)), penche=.0, bras=((.9 * m, -.15), (.9 * m, -.15)), coudes=(1.9 * m + .1,) * 2, tete=(-.10 * m, 0, 0)); g[n].visage('oh', 1.1)
            elif nom == 'saut':
                u = bat(t, 1.72 + .004 * abs(i - 5), 3.5); w = math.sin(i * 7.3); a = t * (7 + 2 * abs(w)); H.repos(g[n], p, t, cap=c) if u <= 0 else g[n].poser(p, c + 2.6 * w * u, bras=((2.2 + .8 * math.sin(a * 3), .9), (2.2 + .8 * math.cos(a * 3), .9)), coudes=(.4, .4), jambes=(.7 * math.sin(a * 2), -.7 * math.sin(a * 2)), genoux=(.6, .6), penche=.9 * w * math.sin(u * pi), haut=(7 + 3.6 * abs(w)) * 4 * u * (1 - u), rol=.7 * math.cos(i * 3.1) * math.sin(u * pi)); g[n].visage('oh' if i % 2 else 'rire', 1.15, -.8)
            else: H.saut(g[n], p, ((t + .55 + .012 * math.sin(i * 5)) / 1.04) % 1., 3. + .3 * math.sin(i * 3), cap=.35 + .1 * math.sin(i * 2.1), tete=.1 * math.sin(i)); g[n].visage('rire' if i % 3 else 'sourire')
        if nom == 'foule2': H.repos(k, s.pt(*KP), t, cap=vers((KP[0], 0, KP[1]), (R[0], 0, R[1])), bras=((1.3, .3), (1.3, .3)), coudes=(1., 1.)); g['poule'].poser(s.pt(*PP), 2.6, 0, .15, .05 * math.sin(t * 12)); bebe(*R, .45, leve=1, ecrase=1 - .05 * math.sin(t * 2), clin=.02, regard=(.25 * math.sin(t * 2.2), -.05), tete=(.02 * math.sin(t * 30), 0, .1 * math.sin(t * 2)), rol=.004 * math.sin(t * 50))
        elif nom == 'saut':
            f = doux(t, .0, .42) * (1 - doux(t, .46, .58)); u = bat(t, .50, 1.72); w = .5 + .5 * math.sin((u - .5) * pi) if 0 < u < 1 else u; v = .5 + (2 * u - 1) ** 3 * .28 + (2 * u - 1) * .22; h = 15.5 * 4 * v * (1 - v) if 0 < u < 1 else 0; q = doux(t, 1.72, 1.78) * (1 - doux(t, 1.9, 2.25)); bebe(*R, .45, leve=1, ecrase=1 - .42 * f - .5 * q + .06 * (0 < u < 1), haut=h, clin=.65 * f + (0 if u > .15 else .1) + .9 * doux(u, .8, .95) * (1 - doux(t, 2.2, 2.4)), regard=(.1, .1), tete=(-.22 * math.sin(u * pi) + .2 * q, 0, .1), rol=.05 * math.sin(u * pi), marche=u * 9 if .1 < u < .9 else None, mottes=(t - 1.74) * 1.0 if t > 1.74 else (t - .5) * .8 if t > .5 else None); sec = 1.6 * math.exp(-2.6 * max(0, t - 1.74)) * (t > 1.74)
            e = bat(t, 1.72, 3.55); a = t * 8; KU = vers((KP[0], 0, KP[1]), (R[0], 0, R[1])); (H.repos(k, s.pt(*KP), t, cap=KU, bras=((2.2, .6), (2.2, .6))) if e <= 0 else k.poser(s.pt(*KP), KU + 3.6 * e, bras=((2.9, .5), (2.9, .5)), jambes=(.5 * math.sin(a), -.5 * math.sin(a)), genoux=(.5, .5), haut=8.6 * 4 * e * (1 - e), rol=.4 * math.sin(e * pi))); k.visage('rire', 1.1, -.8); g['poule'].poser(s.pt(*PP), 2.6 + 9 * e, 7.4 * 4 * e * (1 - e), 1.5 * abs(math.sin(t * 40)) if e > 0 else .15)
        else:
            u = ((t + .55) / 1.04) % 1.; H.saut(k, s.pt(3.4, 28.4), u, 3.6, cap=.45); k.visage('rire'); g['poule'].poser(s.pt(*PP), .5, 2.3 * max(0, math.sin(u * pi)), 1.3 * abs(math.sin(t * 26)), -.15); f = math.sin(bat(u, 0, .2) * pi) * (u < .2) + math.sin(bat(u, .8, 1) * pi) * (u > .8); v = bat(u, .2, .8); bebe(*R, .45, leve=1, ecrase=1 - .22 * f + .04 * math.sin(v * pi), haut=5.2 * 4 * v * (1 - v), clin=.38, regard=(.15, .05), tete=(-.12 * math.sin(v * pi), .10 * math.sin(t * 3), .1), marche=t * 9 if 0 < v < 1 else None, mottes=(u - .8) * 1.04 if u > .82 else None); [setattr(p[1], 'rotation_euler', (.85 - .72 * .38 - .55, 0, 0)) for p in b.paup]; sec = .22 * (u > .8) * (1 - (u - .8) / .2)
    elif nom == 'deux': bebe(*R, .45, leve=1, clin=.02 + .5 * doux(t, .45, .7), regard=(.10, -.05), tete=(.05 * doux(t, .3, .7), .012 * math.sin(t * 55), 0))
    elif nom == 'vol':
        from histoire import FOULE as F0; L = [n for n, *_ in F0]; la('kid', *L, 'poule'); e = bat(t, -1.0, 2.35)
        for i, n in enumerate(L + ['kid']):
            a = 2 * pi * (i + .5) / len(L); x, z = (8.2 * math.sin(a), 23 + 7.4 * math.cos(a)) if n != 'kid' else (0, 23); w = math.sin(i * 7.3); q = t * (6 + 2 * abs(w)); g[n].poser(s.pt(round(x, 1), round(z, 1)), i * 1.3 + 3.2 * w * t, bras=((2.4 + .6 * math.sin(q * 3), .9), (2.4 + .6 * math.cos(q * 3), .9)), coudes=(.3, .3), jambes=(.8 * math.sin(q * 2), -.8 * math.sin(q * 2)), genoux=(.5, .5), penche=.5 + .5 * math.sin(i * 2.7 + t * 1.5), haut=(6 + 4 * abs(w)) * 4 * e * (1 - e), rol=.6 * math.cos(i * 3.1 + t)); g[n].visage('rire' if i % 3 else 'oh', 1.1, -.8)
        g['poule'].poser(s.pt(3.4, 27.6, 10.), 2 + 7 * t, 8.5 * 4 * e * (1 - e), 1.5 * abs(math.sin(t * 40)))
    elif nom == 'sourire': s.t.montrer(True, False); s.t.E = 125; s.t.tete.scale = (125,) * 3; r = doux(t, .75, 1.35); s.t.poser(B((10, 0, 330))[:2], 1.10 + .03 * math.sin(t * 2), cap=pi, pique=.03 - .05 * r, clin=.10 + .10 * r, temps=t); [setattr(p[1], 'rotation_euler', (.58 - .40 * r, 0, 0)) for p in s.t.paup]; o.sourire(r)
    elif nom == 'fin':
        la('kid'); H.repos(k, s.pt(-5.4, -159.5), t, cap=0 + .25 * doux(t, 2.0, 2.3), tete=(-.12 * doux(t, 3.0, 3.4), 0, 0)); bebe(-14, -139, .12, leve=1, sort=.9, tete=(.10 - .16 * doux(t, 3.0, 3.4), 0, .15), clin=.1); s.t.montrer(True, False); m = -.15 + 1.30 * doux(t, 1.9, 3.6); s.t.E = 125; s.t.tete.scale = (125,) * 3; s.t.poser(B((160, 0, 520))[:2], m, cap=pi + .10, pique=.02, clin=1.02 - .95 * doux(t, 3.45, 3.75), temps=t); luire(H, .9); sec = .55 * math.exp(-3 * max(0, t - 1.9)) * (t > 1.9)
    return sec
