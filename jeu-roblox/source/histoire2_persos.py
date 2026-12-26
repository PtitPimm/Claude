"""« One house never jumps » : la maison qui ne saute jamais. Une bébé tortue de la famille de la tortue géante, coiffée d'une vraie maison de la map (Maison_B).
Repère Blender ; à cap 0 elle regarde vers -y, comme les autres personnages. `poser(leve=0)` : une maison banale ; `leve=1` : debout sur ses pattes."""
import bpy, math, numpy as np, apercu
from pathlib import Path
from histoire_persos import mat, maille, os_, bloc, tuyau, tourne, peau_tortue, _sdf, ell, union, _enfants, douce
KIT = str(Path(__file__).resolve().parent.parent / 'map/KitIlesDuPhare.glb'); EM = .86                       # échelle de la maison

def _maison():
    L = [(m, me) for (n, m, t), me in apercu._me.items() if n == 'Maison_B']                               # déjà chargée avec le décor ?
    if not L:
        avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=KIT, import_pack_images=False)
        for o in set(bpy.data.objects) - avant:
            if o.type == 'MESH' and o.name.startswith('Maison_B__'): L.append((o.name.split('__')[1].split('.')[0], o.data))
            bpy.data.objects.remove(o)
    return apercu.poser({'Maison_B': L}, 'Maison_B', (0, 0, 0))
class Bebe:
    def __init__(s):
        s.racine = os_('bebe'); s.corps = os_('corps', s.racine); s.maison = os_('maison', s.corps); s.maison.rotation_euler = (0, 0, math.pi); s.maison.scale = (EM,) * 3
        for o in _maison(): o.parent = s.maison
        bois, verre, noir = mat((128, 84, 52), .8), mat((255, 214, 120), .3, 2.2), mat((46, 44, 60), .25); s.jours, s.nuits, s.volets = [], [], []
        # deux fenêtres rondes dans le toit : vues de face, la maison a déjà un visage
        for g in (-1, 1):
            o = os_('lucarne', s.corps, (g * 3.15, -5.55, 14.7)); o.rotation_euler = (-.10, 0, g * .34); a = np.linspace(0, 2 * np.pi, 33)
            maille('fut', *tourne([(1.62, 3.4), (1.62, .12), (0, .1)], 32), mat((222, 204, 168), .9), o, rot=(math.pi / 2, 0, 0)).scale = (1, 1, -1)
            maille('cadre', *tuyau(np.c_[1.68 * np.cos(a), 0 * a - .15, 1.68 * np.sin(a)], .30, 10), bois, o); maille('chapeau', *tuyau([(1.95 * math.sin(x), -.35, 1.95 * math.cos(x)) for x in np.linspace(-1.25, 1.25, 15)], .24, 8), mat((70, 132, 98), .8), o)
            for L, m in ((s.jours, verre), (s.nuits, noir)): L.append(maille('vitre', *bloc((1.52, .10, 1.52), 1, 1, 32, 12), m, o, (0, -.06, 0)))
            for P in ([(0, -.2, -1.5), (0, -.2, 0), (0, -.2, 1.5)], [(-1.5, -.2, 0), (0, -.2, .001), (1.5, -.2, 0)]): maille('croisillon', *tuyau(P, .11, 6), bois, o)
            V, F = bloc((1.60, .16, 1.60), .7, 1, 32, 12); V = np.asarray(V); V = np.c_[V[:, 0], V[:, 1], np.minimum(V[:, 2], 0)]; v = os_('volet', o, (0, -.30, 1.6)); maille('volet', V, F, mat((92, 152, 112), .75), v); s.volets.append(v)
        # le corps, sous le plancher
        peau = peau_tortue('Bebe', (122, 190, 124), (82, 158, 112), (206, 226, 154), 1.5, .8); ventre = peau_tortue('Ventre', (226, 206, 138), (206, 178, 108), (246, 232, 182), 2.6, .8); terre = mat((116, 84, 58), .95); herbe = mat((112, 158, 66), .95)
        maille('ventre', *bloc((7.9, 8.3, 3.3), .9, 1, 48, 20), ventre, s.corps, (0, 0, -1.2)); a = np.linspace(0, 2 * np.pi, 72, endpoint=False); V, F = tourne([(7.4, .9), (8.3, .75), (8.9, .1), (8.9, -.7), (8.2, -1.2), (7.2, -1.1)], 72); V = np.array(V); k = 1 + .025 * np.cos(np.arctan2(V[:, 1], V[:, 0]) * 11); maille('bord', V * np.c_[k, k * 1.03, np.ones(len(k))], F, peau_tortue('Bord', (150, 112, 70), (120, 88, 58), (214, 182, 118), 2., .7), s.corps)
        rg = np.random.default_rng(3)
        for i in range(26): t = i / 26 * 2 * np.pi + rg.uniform(-.1, .1); maille('touffe', *bloc((rg.uniform(.5, .95), rg.uniform(.5, .9), rg.uniform(.35, .6)), 1, 1, 12, 8), herbe if i % 3 else mat((134, 176, 78), .95), s.corps, (8.35 * math.cos(t), 8.5 * math.sin(t), .72))
        s.pattes = []
        for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            o = os_('patte', s.corps, (x * 5.4, y * 5.2, -1.9)); V, F = bloc((1.9, 2.05, 3.0), .75, .95, 28, 18, lambda V: np.c_[V[:, 0] * (1 + .16 * np.clip(-V[:, 2] / 3, 0, 1)), V[:, 1] * (1 + .16 * np.clip(-V[:, 2] / 3, 0, 1)), V[:, 2] - 2.0]); maille('patte', V, F, peau, o); s.pattes.append(o)
            for k in (-1, 0, 1): maille('ongle', *bloc((.44, .40, .5), 1, 1, 12, 10), mat((250, 240, 206), .5), o, (k * 1.12, -1.95 + .22 * k * k, -4.45))
        s.queue = os_('queue', s.corps, (0, 7.6, -1.4)); maille('queue', *tuyau([(0, .0, 0), (0, 1.2, .1), (0, 2.3, .5), (0, 3.2, 1.2)], [1.15, .9, .55, .12], 14), peau, s.queue)
        # la tête : grosse, ronde, de grands yeux de la même couleur que ceux de la mère
        def tete(P):
            d = ell(P, (0, 0, 0), (1.06, 1.02, .94)); d = union(d, ell(P, (0, -.66, -.30), (.72, .56, .46)), .30); [d := union(d, ell(P, (g * .62, -.42, -.34), (.40, .42, .36)), .22) for g in (-1, 1)]; d = union(d, ell(P, (0, 1.05, -.52), (.60, 1.25, .52)), .42)
            for g in (-1, 1): d = -union(-d, ell(P, (g * .50, -.86, .20), (.40, .34, .42)), .05); d = -union(-d, ell(P, (g * .13, -1.22, -.12), (.035, .06, .035)), .03)
            m = P[..., 2] + .46 - .34 * P[..., 0] ** 2; g = np.maximum(np.abs(m) - .020, P[..., 1] + .45); return np.maximum(d, -np.where(d > -.055, g, 1.))
        V, F = _sdf(tete, ((-1.3, 1.3), (-1.45, 2.4), (-1.2, 1.1)), .032); s.cou = os_('cou', s.corps); E = s.E = 4.3; s.tete = maille('tete', V, F, peau_tortue('BebeTete', (130, 198, 128), (92, 168, 116), (210, 230, 160), .36, .8), s.cou); s.tete.scale = (E,) * 3; s.yeux, s.paup, s.joues = [], [], []
        blanc, iris, pup = mat((255, 252, 240), .12), mat((250, 176, 46), .15), mat((26, 18, 26), .08)
        for g in (-1, 1):
            o = os_('oeil', s.tete, (g * .49, -.66, .20)); o.rotation_euler = (0, 0, g * .34); maille('globe', *bloc((.39, .39, .41), 1, 1, 40, 28), blanc, o); r = os_('regard', o); s.yeux.append(r)
            for ray, col, dy in ((.285, iris, -.008), (.185, pup, -.016)): a = np.linspace(0, 1, 9) * math.asin(ray / .40); V, F = tourne([(.40 * math.sin(x), .40 * math.cos(x) - dy) for x in a[::-1]], 36); maille('iris', V, F, col, r).rotation_euler = (math.pi / 2, 0, 0)
            maille('eclat', *bloc((.075, .03, .085), 1, 1, 14, 10), mat((255, 255, 255), .2, 1.6), r, (-.085, -.405, .13)); maille('eclat', *bloc((.032, .02, .035), 1, 1, 12, 8), mat((255, 255, 255), .2, 1.6), r, (.10, -.41, -.09)); d = []
            for h in (1, -1): V, F = bloc((.425, .425, .445), 1, 1, 40, 28); V = np.asarray(V); d.append(maille('paupiere', np.c_[V[:, 0], V[:, 1], np.maximum(V[:, 2], 0) * h], [f[::h] for f in F], mat((96, 172, 120), .7), o))
            s.paup.append(d); s.joues.append(maille('joue', *bloc((.17, .06, .11), 1, 1, 16, 10), mat((246, 146, 128), .8), s.tete, (g * .74, -.79, -.27), (0, 0, g * .75)))
        l = bpy.data.lights.new('LueurPorte', 'POINT'); l.color = (1, .62, .28); l.energy = 0; l.shadow_soft_size = 1.2; s.lueur = bpy.data.objects.new('LueurPorte', l); bpy.context.scene.collection.objects.link(s.lueur); s.lueur.parent = s.corps; s.lueur.location = (0, -10.5, 6)
        s.mottes = [maille('motte', *bloc((r, r * .9, r * .75), .9, .9, 10, 8), terre if i % 3 else herbe, s.racine) for i, r in enumerate(rg.uniform(.28, .8, 16))]; s.vol = [(t, rg.uniform(5, 11), rg.uniform(7, 15), rg.uniform(-6, 6)) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False) + rg.uniform(-.15, .15, 16)]; s.objets = _enfants(s.racine)
    def poser(s, pos, cap=0., leve=0., souffle=0., tete=(0., 0., 0.), sort=None, clin=0., regard=(0., 0.), volets=0., allume=True, tangue=0., rol=0., haut=0., marche=None, ecrase=1., mottes=None, lueur=0.):
        """leve : 0 maison posée, 1 debout. sort : tête dehors (0 à 1, suit `leve` par défaut). clin : paupières. volets : 0 ouverts, 1 fermés. tangue : bascule vers l'avant. marche : phase de pas."""
        q = 1 + .030 * souffle; s.racine.location = pos; s.racine.rotation_euler = (0, 0, cap); h = 6.55 * leve; s.corps.location = (0, 0, h * ecrase + haut + (0 if marche is None else .25 * abs(math.sin(marche)))); s.corps.rotation_euler = (tangue, rol + (0 if marche is None else .05 * math.sin(marche)), 0); s.corps.scale = (2 - q if False else 1 + .022 * souffle, 1 + .022 * souffle, q * (1 + (ecrase - 1) * .25))
        for i, p in enumerate(s.pattes): f = 0 if marche is None else math.sin(marche + (0 if i in (0, 3) else math.pi)); p.rotation_euler = (.42 * f, 0, 0); p.location.z = -1.9 + 1.7 * (1 - min(1, leve)) + (.7 * max(0, f) if marche is not None else 0) + (1 - ecrase) * 5.5 * min(1, leve); p.scale = (1, 1, 1 if haut <= 0 else 1 + min(.12, .04 * haut))
        o = leve if sort is None else sort; s.cou.location = (0, -1.2 - 9.4 * o, -1.55 + 1.75 * o); s.cou.rotation_euler = (tete[0], tete[1], tete[2])
        for r in s.yeux: r.rotation_euler = (regard[1], 0, regard[0])
        for hb in s.paup: hb[0].rotation_euler = (-.95 + 1.02 * clin, 0, 0); hb[1].rotation_euler = (.85 - .72 * clin, 0, 0)
        for o in s.objets:
            if o.name.startswith('eclat'): o.hide_render = o.hide_render or clin > .5
        for v in s.volets: v.scale = (1, 1, max(.02, volets) * 2.02)
        for o_, vu in [(x, allume) for x in s.jours] + [(x, not allume) for x in s.nuits]: o_.hide_render = o_.hide_render or not vu
        s.queue.rotation_euler = (.15, 0, .35 * math.sin(6 * (marche or 0))); s.lueur.data.energy = lueur
        for o_, (t, vr, vz, w) in zip(s.mottes, s.vol):
            u = -1 if mottes is None else mottes
            if u <= 0: o_.hide_render = True; continue
            z = .2 + vz * u - 20 * u * u; o_.location = (math.cos(t) * (8.6 + vr * u), math.sin(t) * (8.6 + vr * u), z); o_.rotation_euler = (w * u, w * u * .7, 0); o_.hide_render = o_.hide_render or z < -.4
    def montrer(s, oui): [setattr(o, 'hide_render', not oui) for o in s.objets]; s.lueur.hide_render = not oui

if __name__ == '__main__':
    import sys; dos = sys.argv[1]; apercu.vider(); b = Bebe(); apercu.ciel((36, 214), 3.6, (74, 152, 226), (212, 234, 246), (255, 232, 196), .95); apercu.sol(0); import histoire_persos as H; k = H.enfant(); sc = bpy.context.scene; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
    for n, kw, o, c in (('assis', dict(), (4, 7, 44), (0, 11, 0)), ('debout', dict(leve=1, regard=(.25, -.15), tete=(.1, 0, .1)), (13, 6, 40), (0, 13, 0)), ('cote', dict(leve=1, marche=.8), (42, 9, 14), (0, 13, 0)), ('tete', dict(leve=1, regard=(-.2, .0)), (3, 7, 27), (0, 7, 9))): b.montrer(True); b.poser((0, 0, 0), **kw); k.poser((-9.5, -11, 0), .6); apercu.rendu(f'{dos}/b_{n}.jpg', o, c, 40, (560, 640), 6)
