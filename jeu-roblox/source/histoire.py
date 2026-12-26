"""Court vertical « In this town, everybody jumps at noon » : les plans, les caméras et le jeu des personnages.
`python histoire.py repere DOSSIER [plan@t ...]` : images de contrôle, décor et personnages ensemble.
`python histoire.py fonds DOSSIER [plan ...]`    : le décor seul, quelques images par plan, avec la profondeur.
`python histoire.py persos DOSSIER i/n [plan ...]` : les personnages seuls, 60 images par seconde, avec leur ombre et leur profondeur.
histoire_montage.py assemble le tout."""
import sys, os, json, math, time, numpy as np
from pathlib import Path
ICI = Path(__file__).resolve().parent; IPS = 60; pi = math.pi
# nom, durée (s), images clés du décor, [(réplique, départ)], clés de caméra (œil, cible, focale). Repère de la map : x est, y haut, z sud.
PLANS = [
    ('place', 2.05, 4, [(0, .06)], [((6.2, 14.4, 42.4), (-1.9, 16.6, 0), 28), ((5.0, 14.4, 40.0), (-1.7, 16.8, 0), 28)]),
    ('sauf', 1.55, 2, [(1, .12)], [((2.6, 14.4, 30.6), (.1, 14.3, 21), 27), ((1.7, 14.3, 28.9), (.1, 14.2, 21), 27)]),
    ('boulanger', .98, 1, [(2, .04)], [((15.5, 12.2, -1.5), (26.6, 15.6, -9.6), 26), ((16.2, 12.3, -2.2), (26.6, 15.6, -9.6), 26)]),
    ('pecheur', .98, 1, [(3, .04)], [((176.5, 9.0, 12.5), (189, 12.3, 4), 25), ((177.2, 9.1, 11.9), (189, 12.4, 4), 25)]),
    ('poule', 1.30, 1, [(4, .06)], [((-90.6, 11.6, -29.6), (-94, 14.2, -38), 25), ((-91.1, 11.7, -30.6), (-94, 14.2, -38), 25)]),
    ('question', 1.30, 1, [(5, .10)], [((6.2, 14.0, 34.2), (10.2, 13.9, 24), 27), ((6.7, 14.1, 33.4), (10.3, 14.0, 24), 27)]),
    ('ancien', 1.55, 2, [(6, .10)], [((7.6, 13.7, 30.4), (12, 14.5, 24), 28), ((9.2, 14.1, 28.0), (12, 14.6, 24), 28)]),
    ('midi', 1.75, 2, [(7, .10)], [((3.5, 33, 42), (0, 11.5, 23), 27), ((2.4, 30, 39), (0, 11.5, 23), 27)]),
    ('regards', 1.60, 2, [(8, .30)], [((2.2, 13.4, 36.2), (.3, 15.8, 16), 28), ((1.6, 13.5, 33.2), (.3, 15.4, 16), 28)]),
    ('tremble', 1.50, 2, [(9, .12)], [((-3.2, 13.0, 30.6), (0, 14.4, 21), 26), ((-2.4, 13.2, 29.4), (0, 14.4, 21), 26)]),
    ('plage', 1.25, 1, [(10, .15)], [((-112, 17, 110), (-135, 3, 150), 26), ((-112.6, 17.4, 111), (-135, 3, 150), 26)]),
    ('course', 1.40, 12, [(11, .08)], [((-72.5, 47.2, -177.6), (-50, 51, -183), 24), ((-60, 46.6, -177.2), (-34, 53.0, -184), 24), ((-47.5, 46.0, -176.8), (-18, 57, -185), 24)]),
    ('choc', 1.10, 1, [(12, .20)], [((1.6, 45.0, -159.2), (0, 45.6, -168), 32), ((1.0, 45.2, -160.8), (0, 45.5, -168), 32)]),
    ('tete', 1.70, 3, [], [((-10.5, 47.6, -171.5), (6, 57, 0), 24), ((-9.8, 47.2, -170.2), (6, 60, 0), 24)]),
    ('ile', 2.40, 5, [(13, .30)], [((-62, 240, 600), (0, 44, 80), 30), ((-84, 305, 735), (0, 40, 74), 30), ((-94, 334, 795), (0, 40, 72), 30)]),
    ('oeil', 1.75, 1, [(14, .60)], [((-10.6, 47.0, -170.4), (15, 57.5, -143), 26), ((-10.0, 46.7, -169.6), (15, 57.5, -143), 27)]),
    ('saute', 2.10, 3, [(15, .05), (16, 1.22)], [((-2.4, 44.6, -156.6), (0, 47.0, -168), 25), ((-1.6, 44.7, -157.6), (0, 46.9, -168), 25)]),
    ('boucle', .85, 1, [(17, .10)], [((.3, 45.9, -162.0), (0, 46.4, -168), 26), ((.2, 45.9, -162.5), (0, 46.4, -168), 26)]),
]
def fiches():
    """Pour chaque plan : images à 60/s et caméra image par image, au format lu par trailer_montage.Plan."""
    L = []; debut = 0
    for nom, d, k, voix, cles in PLANS:
        pas = round(d * IPS / k); n = pas * k; s = np.linspace(0, 1, n + 1); s = s if nom in ('course', 'ile') else 1 - (1 - s) ** 1.35; t = np.linspace(0, 1, len(cles)); q = lambda i: np.stack([np.interp(s, t, [np.atleast_1d(c[i])[j] for c in cles]) for j in range(len(np.atleast_1d(cles[0][i])))], 1)
        if len(cles) > 2: from scipy.interpolate import CubicSpline; q = lambda i: CubicSpline(t, np.array([np.atleast_1d(np.asarray(c[i], float)) for c in cles]), bc_type='natural')(s)
        O, C, F = q(0), q(1), q(2)[:, 0]; L.append(dict(nom=nom, n=n, pas=pas, oeil=O.tolist(), cible=C.tolist(), focale=F.tolist(), voix=voix, debut=debut)); debut += n
    return L

# ---------------------------------------------------------------- jeu des personnages
def B(p): return (p[0], -p[2], p[1])
def vers(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])                 # cap pour regarder q (repère de la map)
def bat(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def doux(t, a, b): u = bat(t, a, b); return u * u * (3 - 2 * u)
def rebond(t, a, d=.3): u = max(0, t - a) / d; return 0 if u <= 0 else 1 - math.exp(-5 * u) * math.cos(7 * u)
FOULE = [('boulanger', -3.3, 25.5), ('fermiere', 3.4, 25.2), ('ancien', 0, 20.6), ('blonde', -6.7, 20.4), ('pecheur', 6.7, 20.2), ('dame', -3.4, 15.6), ('roux', 3.5, 15.4), ('grand', -9.8, 15.2), ('bleu', 9.8, 15.0), ('rose', 0, 12.4)]
class Troupe:
    def __init__(s, H, sols=None):
        s.H = H; s.g = H.village(); s.g['kid'] = H.enfant(); s.g['poule'] = H.Poule(); s.t = H.Tortue(); s.sols = sols or {}; s.vus = set()
    def sol(s, x, z, defaut=10.): return s.sols.get(f'{x:.1f},{z:.1f}', defaut)
    def pt(s, x, z, y=None): s.vus.add((round(x, 1), round(z, 1))); return B((x, s.sol(x, z) if y is None else y, z))
    def jouer(s, nom, t, T, n_abs=0):
        """Place tout le monde pour l'instant t du plan. Renvoie la secousse de caméra."""
        H, g = s.H, s.g; [a.montrer(False) for a in g.values()]; s.t.montrer(False); k = g['kid']; sec = 0.
        def la(*N):
            for n in N: g[n].montrer(True)
        if nom == 'place':
            la(*[n for n, _, _ in FOULE], 'poule')
            for i, (n, x, z) in enumerate(FOULE): u = ((t + .52 + .012 * math.sin(i * 5)) / 1.04) % 1.0; H.saut(g[n], s.pt(x, z), u, 2.9 + .25 * math.sin(i * 3), cap=.07 * math.sin(i * 2.1) - .02 * x, tete=.1 * math.sin(i)); g[n].visage('rire' if i % 3 else 'sourire')
            u = (t + .46) / 1.04 % 1; g['poule'].poser(s.pt(-.3, 28.4), -.35, 2.2 * max(0, math.sin(u * pi)), 1.3 * abs(math.sin(t * 26)) * (u > .15), -.15)
        elif nom == 'sauf':
            L = [('fermiere', -4.6, 16.5), ('roux', 4.4, 16.8), ('dame', -8.4, 13.4), ('bleu', 8.4, 13.2), ('blonde', .2, 12.6), ('grand', -4.4, 24.6)]; la('kid', *[n for n, *_ in L])
            for i, (n, x, z) in enumerate(L): H.saut(g[n], s.pt(x, z), ((t + .30 + .015 * i) / 1.0) % 1, 2.9, cap=.1 * math.sin(i)); g[n].visage('rire')
            r = -.9 * doux(t, .35, .5) + 1.8 * doux(t, .8, .98) - .9 * doux(t, 1.2, 1.35); H.repos(k, s.pt(0, 21), t, cap=.12, bras=((.62, -.42), (.72, -.42)), coudes=(1.55, 1.5), tete=(0, 0, r * .28)); clin = .12 if .60 < t < .70 else .62; k.visage('plat', clin, .45, r)
        elif nom == 'boulanger': la('boulanger'); p = (26.6, -9.4); H.saut(g['boulanger'], s.pt(*p), (t + .06) / 1.0, 3.2, cap=vers((p[0], 0, p[1]), (16, 0, -2))); g['boulanger'].visage('rire')
        elif nom == 'pecheur': la('pecheur'); p = (188.5, 4.6); H.saut(g['pecheur'], s.pt(*p), (t + .06) / 1.0, 3.3, cap=vers((p[0], 0, p[1]), (177, 0, 12))); g['pecheur'].visage('rire')
        elif nom == 'poule':
            la('poule'); u = bat(t, .18, 1.0); h = 2.5 * 4 * u * (1 - u); a = abs(math.sin(t * 34)) * 1.5 if 0 < u < 1 else .15; q = .85 if .08 < t < .18 or 1. < t < 1.08 else 1.; g['poule'].poser(s.pt(-94, -36.6), vers((-94, 0, -36.6), (-90.8, 0, -29.8)) + .15, h, a, .25 * math.sin(t * 9) * (u in (0, 1)) - .2 * (0 < u < 1), q); g['poule'].racine.scale = [v * 1.35 for v in g['poule'].racine.scale]
        elif nom == 'question':
            la('ancien', 'kid', 'dame'); a, b = (12, 24.), (7.0, 26.8); H.repos(k, s.pt(*b), t, cap=vers((b[0], 0, b[1]), (a[0], 0, a[1])) + .1, bras=((.5 * rebond(t, .15), .25), (1.25 * rebond(t, .1), .2)), coudes=(.7, .9), tete=(-.18, 0, .1)); k.visage('triste', 1., -.8)
            n = rebond(t, .3) * (1 - doux(t, .95, 1.2)); H.repos(g['ancien'], s.pt(*a), t, cap=vers((a[0], 0, a[1]), (6, 0, 31)), bras=((.35 * n, .55 * n), (.95, .08)), coudes=(1.2 * n + .1, .5), haut=.1 * n, tete=(0, 0, .5 * math.sin(t * 11) * n)); g['ancien'].visage('plat', .75, -.4 * n); H.repos(g['dame'], s.pt(16.8, 21), t, cap=-.7, ph=1); g['dame'].visage('plat', .8)
        elif nom == 'ancien':
            la('ancien'); a = (12, 24.); n = doux(t, .1, .9); H.repos(g['ancien'], s.pt(*a), t, cap=vers((a[0], 0, a[1]), (8.6, 0, 29)), bras=((.1, .05), (.95, .08)), coudes=(.1, .5), penche=-.20 * n, tete=(.05 - .02 * n, 0, .06 * math.sin(t * 4))); g['ancien'].visage('plat' if (t * 7) % 1 < .5 or t > 1.25 else 'oh', .75 - .33 * n, .9 * n)
        elif nom == 'midi':
            L = [n for n, *_ in FOULE]; la('kid', *L)
            for i, n in enumerate(L):
                a = 2 * pi * (i + .5) / len(L); x, z = 8.2 * math.sin(a), 23 + 7.4 * math.cos(a); u = bat(t, .62, 1.62); c = vers((x, 0, z), (0, 0, 23)); (H.saut(g[n], s.pt(round(x, 1), round(z, 1)), u, 4.2, cap=c) if 0 < u < 1 else H.repos(g[n], s.pt(round(x, 1), round(z, 1)), t, cap=c, ph=i)); g[n].visage('rire' if u > .2 else 'sourire')
            H.repos(k, s.pt(0, 23), t, cap=.15, bras=((.62, -.42), (.72, -.42)), coudes=(1.55, 1.5), tete=(-.25 * doux(t, .8, 1.1), 0, 0)); k.visage('plat', .7, .4)
        elif nom == 'regards':
            L = [(n, x * .92, z - 3.5) for n, x, z in FOULE]; la(*[n for n, *_ in L])
            for i, (n, x, z) in enumerate(L):
                d = .42 + .012 * (i % 3); v = rebond(t, d, .22); w = rebond(t, d + .1, .3); c = vers((x, 0, z), (0, 0, 35)); H.repos(g[n], s.pt(round(x, 1), round(z, 1)), 0 if t > d else t, cap=pi + .1 * math.sin(i) + (c - pi - .1 * math.sin(i)) * w * (1 if c <= pi else 1), tete=(0, 0, 0 if w >= 1 else .9 * (v - w) * (1 if x < 0 else -1))); g[n].visage('plat', 1.05, .0)
        elif nom == 'tremble':
            la('kid', 'poule', 'fermiere', 'bleu'); m = doux(t, .35, .55); sec = .55 * m; w = math.sin(t * 31) * m; H.repos(k, s.pt(0, 21), t, cap=-.15 + .08 * w, bras=((.3 * m, 1.25 * m + .2 * w), (.3 * m, 1.25 * m - .2 * w)), coudes=(.3, .3), jambes=(.25 * m, -.15 * m), rol=.10 * w, tete=(.0, 0, .5 * math.sin(t * 9) * m)); k.visage('oh' if m > .3 else 'plat', .62 + .5 * m, .4 - 1.4 * m)
            for i, (n, x, z) in enumerate((('fermiere', -6.6, 14.5), ('bleu', 6.4, 14.))): H.repos(g[n], s.pt(x, z), 0, cap=.05 * w + (.3 if x < 0 else -.3), rol=.05 * w); g[n].visage('plat', 1.05)
            g['poule'].poser(s.pt(4.4, 24.6), -.6 + t * 5 * m, 1.1 * abs(math.sin(t * 13)) * m, 1.4 * abs(math.sin(t * 40)) * m)
        elif nom == 'course':
            la('kid'); q = t / T; x, z = -61 + 26 * q, -180.6; X = [-61., -52., -43., -35.]; s.vus |= {(v, -180.6) for v in X}; p = B((x, float(np.interp(x, X, [s.sol(v, -180.6, 41.4) for v in X])), z)); H.course(k, p, t * 17, cap=pi / 2); k.visage('oh', 1.1, -.9)
        elif nom == 'choc':
            la('kid'); m = rebond(t, .28, .25); k.visage('oh' if m > .4 else 'plat', .8 + .55 * m, -.2 - .9 * m); H.repos(k, s.pt(0, -168), t * 2.2, cap=.05, bras=((.15, .1), (.15, .1)), penche=.10 * m, tete=(-.16 * m, 0, 0))
        elif nom == 'tete':
            la('kid'); H.repos(k, s.pt(-6.2, -160), t, cap=0, bras=((.1, .15), (.1, .15)), tete=(-.14 * doux(t, .3, 1.2), 0, 0)); s.t.montrer(True, False); m = .15 + 1.12 * doux(t, -.25, 1.55); s.t.E = 125; s.t.tete.scale = (125,) * 3; s.t.poser(B((10, 0, 330))[:2], m, cap=pi + .0, pique=-.10 + .12 * m, clin=.75, temps=t); sec = .18 * (1 - t / T)
        elif nom == 'ile':
            s.t.montrer(True); s.t.E = 78; s.t.tete.scale = (78,) * 3; s.t.poser(B((0, 0, 318))[:2], 1., cap=-.45 + .15 * t, pique=.02, clin=.35, regard=(-.25, .1), temps=t, ile=B((-8, 0, -14))[:2], rayon=(232, 226))
        elif nom == 'oeil':
            la('kid'); H.repos(k, s.pt(-3.4, -163), 0, cap=.75, tete=(-.22, 0, 0)); s.t.montrer(True, False); [setattr(o, 'hide_render', True) for o in s.t.ecume]; s.t.E = 46; s.t.tete.scale = (46,) * 3; o = 1 - doux(t, .12, .62) + (.95 if .95 < t < 1.07 else 0); s.t.poser(B((30, 0, -112))[:2], 0, cap=0, clin=min(1.05, o * 1.0 - .02)); s.t.cou.location = (*B((32, 0, -98))[:2], 51); s.t.cou.rotation_euler = (0, 0, 2.52); m = doux(t, .62, .85); [setattr(r, 'rotation_euler', ((.35 - .15 * m), 0, .30 * (1 - m) + .12)) for r in s.t.yeux]
        elif nom in ('saute', 'boucle'):
            la('kid'); p = s.pt(0, -168)
            if nom == 'saute':
                if t < .84: H.saut(k, p, bat(t, .02, .82), 3.0, cap=-.1); k.visage('plat', .9, -.5)
                elif t < 1.16: r = -1.1 * doux(t, .86, .94) + 2.2 * doux(t, 1., 1.1); H.repos(k, p, t, cap=-.1, tete=(0, 0, r * .4)); k.visage('plat', .8, -.4, r)
                else: H.saut(k, p, bat(t, 1.18, 1.95), 3.6, cap=-.1); k.visage('sourire' if t > 1.5 else 'plat', .9, -.3)
            else: m = doux(t, .05, .25); H.repos(k, p, t, cap=.03, penche=-.06 * m, tete=(.02, 0, .05), bras=((.05, .05), (1.5 * m, -.1 * m)), coudes=(.1, 1.35 * m)); k.visage('sourire', .75, .35, 0) if t < .62 else H.saut(k, p, .10 + (t - .62) * .55, 3.0, cap=.03)
        return sec
def secousse(t, f): return (f * (math.sin(t * 71) * .5 + math.sin(t * 113 + 1) * .3), f * (math.sin(t * 83 + 2) * .5 + math.sin(t * 131) * .3))

if __name__ == '__main__':
    mode, sortie, *reste = sys.argv[1:]; sortie = Path(sortie); sortie.mkdir(parents=True, exist_ok=True); import bpy, apercu, monde, trailer; t0 = time.time(); L = fiches(); json.dump(L, open(sortie / 'plans.json', 'w')); fs = sortie / 'sols.json'; sols = json.load(open(fs)) if fs.exists() else {}
    SOL = ((36, 214), 3.6, (74, 152, 226), (212, 234, 246), (255, 232, 196), .95); th = int(os.environ.get('FILS', 0)); W, Hh = map(int, os.environ.get('TAILLE', '1080x1920').split('x'))
    if mode in ('repere', 'fonds'): fx = monde.monter(True, str(ICI / 'build/terrain.npz'), str(ICI.parent / 'map/KitIlesDuPhare.glb'), str(ICI / 'build/placements.json')); apercu.ciel(*SOL); monde.brume(); regler = trailer.eau_vivante(fx)
    if mode == 'fonds':
        cam = trailer.reglages((W, Hh), int(os.environ.get('ECH', 8)), True); sc = bpy.context.scene; sc.render.threads_mode = 'FIXED' if th else 'AUTO'; sc.render.threads = th or 4; print('décor prêt', round(time.time() - t0), 's', flush=True); (sortie / 'fonds').mkdir(exist_ok=True)
        for p in L:
            if reste and p['nom'] not in reste: continue
            for i in range(0, p['n'] + 1, p['pas']):
                f = sortie / 'fonds' / f"{p['nom']}_{i:03d}.exr"
                if f.exists(): continue
                t = time.time(); regler((p['debut'] + i) / IPS, p['oeil'][i]); sc.cycles.seed = i + 1; part = f.with_name('_' + f.name); trailer.filmer(cam, p['oeil'][i], p['cible'][i], p['focale'][i], part); os.replace(part, f); print(p['nom'], i, round(time.time() - t, 1), 's', flush=True)
    if mode == 'repere':
        import histoire_persos as H; from mathutils import Vector
        T = Troupe(H, sols); [T.jouer(p['nom'], v, p['n'] / IPS) for p in L for v in (0,)]; [a.montrer(True) for a in T.g.values()]; [a.poser((0, 0, -900)) for a in T.g.values()]; T.t.montrer(True); T.t.poser((0, 0), 1); T.t.cou.location.z = -3000; T.t.carapace.location.z = -3000; [setattr(o.location, 'z', -3000) for o in T.t.nage + T.t.ecume]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for x, z in T.vus:
            haut = {True: 60}.get(z < -120, 24); o = Vector(B((x, haut, z)))
            for _ in range(12):
                ok, p, _, _, ob, _ = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
                if not ok or ob.name.startswith(('Sol', 'Ponton', 'Fontaine')): break
                o = p - Vector((0, 0, .02))
            if ok: sols[f'{x:.1f},{z:.1f}'] = round(p.z, 2)
        json.dump(sols, open(fs, 'w')); T.sols = sols; cam = trailer.reglages((W // 3, Hh // 3), 5, False); sc = bpy.context.scene; sc.render.threads_mode = 'FIXED' if th else 'AUTO'; sc.render.threads = th or 4; print('prêt', round(time.time() - t0), 's', flush=True)
        for q in reste or [p['nom'] for p in L]:
            nom, _, v = q.partition('@'); p = next(p for p in L if p['nom'] == nom); D = p['n'] / IPS; t = float(v) if v else D * .5; i = min(p['n'], round(t * IPS)); regler(t, p['oeil'][i]); T.jouer(nom, t, D); trailer.filmer(cam, p['oeil'][i], p['cible'][i], p['focale'][i], sortie / f'r_{nom}_{t:.2f}.jpg'); print(nom, round(time.time() - t0), 's', flush=True)
    if mode in ('persos', 'poses'):
        """poses : la forme et la position de chaque pièce, à chaque image. persos : l'image des personnages, une fois sur trois (et à chaque changement de visage) ; le montage déduit les autres."""
        import histoire_persos as H; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as vue
        apercu.vider(); sc = bpy.context.scene; apercu.ciel(*SOL); T = Troupe(H, sols); pieces = [o for a in [*T.g.values(), T.t] for o in a.objets if o.type == 'MESH']
        def jouer(p, i): T.jouer(p['nom'], i / IPS, p['n'] / IPS); bpy.context.view_layer.update(); return [k for k, o in enumerate(pieces) if not o.hide_render]
        if mode == 'poses':
            V, F, dv, df = [], [], [0], [0]
            for o in pieces: me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); V.append(v.reshape(-1, 3)); F.append(t.reshape(-1, 3)); dv.append(dv[-1] + len(V[-1])); df.append(df[-1] + len(F[-1]))
            np.savez(sortie / 'pieces.npz', V=np.concatenate(V), F=np.concatenate(F), dv=dv, df=df, tortue=[o in T.t.objets for o in pieces])
            for p in L:
                if reste and p['nom'] not in reste: continue
                vus = [jouer(p, i) for i in range(p['n'] + 1)]; ids = sorted(set().union(*vus)); M = np.zeros((p['n'] + 1, len(ids), 3, 4), np.float32); O = np.zeros((p['n'] + 1, len(ids)), bool); rang = {k: j for j, k in enumerate(ids)}
                for i in range(p['n'] + 1):
                    for k in jouer(p, i): M[i, rang[k]] = np.array(pieces[k].matrix_world)[:3]; O[i, rang[k]] = True
                cles = sorted({0, p['n'] - 1, *range(0, p['n'], 3), *[j for i in range(1, p['n']) if vus[i] != vus[i - 1] for j in (i - 1, i)]}); np.savez(sortie / f"poses_{p['nom']}.npz", M=M, O=O, ids=ids, cles=cles); print(p['nom'], len(ids), 'pièces', len(cles), 'images', flush=True)
            sys.exit()
        q, m = map(int, reste[0].split('/')); noms = reste[1:]; (sortie / 'persos').mkdir(exist_ok=True); sols_y = dict(pecheur=4.8, poule=10.3, course=41., choc=41., tete=41., oeil=41., saute=41., boucle=41., ile=-.1)
        mt = bpy.data.materials.new('Rebond'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.36, .34, .27, 1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; me = bpy.data.meshes.new('plan'); me.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)]); me.materials.append(mt); sol = bpy.data.objects.new('plan', me); sc.collection.objects.link(sol); sol.visible_camera = False      # le sol renvoie sa lumière mais n'est pas dessiné
        l = bpy.data.lights.new('Appoint', 'SUN'); l.energy = 1.4; l.angle = .5; l.color = (.75, .88, 1); l.use_shadow = False; ap = bpy.data.objects.new('Appoint', l); sc.collection.objects.link(ap); cam = trailer.reglages((W, Hh), int(os.environ.get('ECH', 6)), True); bpy.context.view_layer.use_pass_z = False; r = sc.render; r.threads_mode = 'FIXED'; r.threads = th or 2; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; r.image_settings.exr_codec = 'DWAA'; r.use_border = r.use_crop_to_border = True; sc.cycles.denoising_prefilter = 'FAST'; k = 0
        for p in sorted(L, key=lambda p: noms.index(p['nom']) if p['nom'] in noms else 99):
            if noms and p['nom'] not in noms: continue
            for i in np.load(sortie / f"poses_{p['nom']}.npz")['cles'].tolist():
                k += 1; f = sortie / 'persos' / f"{p['nom']}_{i:03d}.exr"
                if k % m != q or f.exists(): continue
                t0 = time.time(); ids = jouer(p, i); cam.location = B(p['oeil'][i]); cam.rotation_euler = (Vector(B(p['cible'][i])) - Vector(B(p['oeil'][i]))).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = p['focale'][i]; ap.rotation_euler = cam.rotation_euler; ap.hide_render = p['nom'] not in ('tete', 'oeil'); sol.location.z = sols_y.get(p['nom'], 10.); bpy.context.view_layer.update(); inv = cam.matrix_world.inverted(); U = np.array([vue(sc, cam, w) for j in ids for v in pieces[j].bound_box for w in (pieces[j].matrix_world @ Vector(v),) if (inv @ w).z < -.3] or np.zeros((0, 3)))
                a, b = (np.clip(U[:, :2].min(0) - .01, 0, 1), np.clip(U[:, :2].max(0) + .01, 0, 1)) if len(U) else (np.zeros(2),) * 2
                if (b - a).min() < .01: continue
                x0, x1, y0, y1 = int(a[0] * W), min(W, int(b[0] * W) + 1), int((1 - b[1]) * Hh), min(Hh, int((1 - a[1]) * Hh) + 1); r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, 1 - y1 / Hh, 1 - y0 / Hh; sc.cycles.seed = i; part = f.with_name('_' + f.name); r.filepath = str(part); bpy.ops.render.render(write_still=True); json.dump([x0, y0, x1, y1], open(f.with_suffix('.json'), 'w')); os.replace(part, f); print(p['nom'], i, round(time.time() - t0, 1), 's', flush=True)
