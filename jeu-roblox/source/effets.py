"""Le voile de la cascade et les particules d'eau, dessinés dans Blender avec les nombres mêmes que lit Roblox (build/lieux.json)."""
import json, bpy, numpy as np
from pathlib import Path
import glb, kit
from apercu import lin

ICI = Path(__file__).resolve().parent
TRANSP = [[0, 1], [.12, .2], [.85, .15], [1, .6]]                             # même fondu que `voile` dans l'Assembleur
def matiere(nom):
    m = bpy.data.materials.new('Eau_effet_' + nom); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = 0
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(glb.TEX / f'{nom}_couleur.png'), check_existing=True); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'uv'; L(uv.outputs[0], t.inputs[0]); L(t.outputs[0], b.inputs['Base Color']); L(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .22
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'opacite'; q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; L(t.outputs[1], q.inputs[0]); L(a.outputs['Fac'], q.inputs[1]); L(q.outputs[0], b.inputs['Alpha']); return m
class Effets:
    def __init__(s, placements):
        s.l = json.load(open(ICI / 'build/lieux.json')); s.chutes = [p for p in json.load(open(placements)) if p['o'].startswith('Cascade')]; s.o = {}
        for n in ('Eau', 'Ecume', 'Brume'): me = bpy.data.meshes.new('fx' + n); me.materials.append(matiere(n)); o = bpy.data.objects.new('fx' + n, me); o.visible_shadow = False; bpy.context.scene.collection.objects.link(o); s.o[n] = o
    def _ecrire(s, nom, V, UV, A):
        me = s.o[nom].data; mat = me.materials[0]; me.clear_geometry(); V = np.asarray(V, float).reshape(-1, 3); n = len(V) // 4
        if not n: return
        me.from_pydata(np.c_[V[:, 0], -V[:, 2], V[:, 1]].tolist(), [], np.arange(4 * n).reshape(-1, 4).tolist()); me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(UV, np.float32).ravel()); me.attributes.new('opacite', 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(A, np.float32).ravel())
        if not me.materials: me.materials.append(mat)
    def regler(s, t, oeil):
        oeil = np.array(oeil, float); t += 20; V, U, A = [], [], []
        for p in s.chutes:
            e = np.broadcast_to(np.array(p.get('e', 1.), float), 3); a = np.radians(p['r']); monde = lambda q: np.array(p['p']) + np.array([q[0] * e[0] * np.cos(a) + q[2] * e[2] * np.sin(a), q[1] * e[1], -q[0] * e[0] * np.sin(a) + q[2] * e[2] * np.cos(a)])
            for f in kit.voiles()[p['o']]:
              l0, l1, vitesse = f['l0'], f['l1'], f['v']; v3 = lambda k: np.array(f[k], float); B4 = [monde(q) for q in (v3('a'), v3('a') + v3('ta') * f['ca'], v3('b') - v3('tb') * f['cb'], v3('b'))]
              u = np.linspace(0, 1, 11)[:, None]; C = B4[0] * (1 - u)**3 + 3 * B4[1] * u * (1 - u)**2 + 3 * B4[2] * u**2 * (1 - u) + B4[3] * u**3; T = np.gradient(C, axis=0); vue = oeil - C; vue /= np.linalg.norm(vue, axis=1, keepdims=True); C = C + .4 * vue; X = np.cross(T, vue); X /= np.linalg.norm(X, axis=1, keepdims=True)
              L = (l0 + (l1 - l0) * u) * e[0] / 2; g, d = C - X * L, C + X * L; lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] / f['tuile']; v = f['a'][0] * .37 - (lg - t * vitesse); o = 1 - np.interp(u[:, 0], *np.array(TRANSP).T)
              for i in range(10): V += [g[i], g[i + 1], d[i + 1], d[i]]; U += [(0, v[i]), (0, v[i + 1]), (1, v[i + 1]), (1, v[i])]; A += [o[i], o[i + 1], o[i + 1], o[i]]
        s._ecrire('Eau', V, np.array(U) - [0, np.floor(np.min(np.array(U)[:, 1]))], A); par = dict(Ecume=([], [], []), Brume=([], [], [])); s.vivantes = 0
        for k, em in enumerate(s.l['vie']):
            q = s.l['effets'].get(em['style'])
            if not q or np.linalg.norm(np.array(em['p']) - oeil) > q['portee']: continue
            c, sn = np.cos(np.radians(em.get('r', 0))), np.sin(np.radians(em.get('r', 0)))
            for i in range(int((t - q['duree'][1]) * q['debit']), int(t * q['debit']) + 1):
                r = np.random.default_rng((k, i)); vie = r.uniform(*q['duree']); age = t - i / q['debit']
                if not 0 <= age < vie: continue
                x = age / vie; b = (r.random(3) - .5) * em['t']; p = np.array(em['p']) + [b[0] * c + b[2] * sn, b[1], -b[0] * sn + b[2] * c]; a1, a2 = np.radians(r.uniform(-q['ecart'], q['ecart'], 2)); vit = r.uniform(*q['vitesse']) * em['ech'] * np.array([np.sin(a1), np.cos(a1) * np.cos(a2), np.sin(a2)])
                f = q['frein'] * np.log(2); p = p + vit * (age if f == 0 else (1 - np.exp(-f * age)) / f) + .5 * np.array(q['acc']) * age**2; taille = np.interp(x, *np.array(q['taille']).T) * em['ech'] / 2; o = 1 - np.interp(x, *np.array(q['transp']).T); an = r.uniform(0, 6.28) + np.radians(r.uniform(-1, 1) * q['tourne']) * age
                if q['plat']: E1, E2 = np.array([1., 0, 0]), np.array([0, 0, -1.])
                else: z = oeil - p; z /= np.linalg.norm(z); E1 = np.cross([0, 1, 0], z); E1 /= np.linalg.norm(E1); E2 = np.cross(z, E1)
                F1, F2 = E1 * np.cos(an) + E2 * np.sin(an), E2 * np.cos(an) - E1 * np.sin(an); G = par[q['image']]; G[0].extend([p - taille * (F1 + F2), p + taille * (F1 - F2), p + taille * (F1 + F2), p - taille * (F1 - F2)]); G[1].extend([(0, 0), (1, 0), (1, 1), (0, 1)]); G[2].extend([o] * 4); s.vivantes += 1
        for n, G in par.items(): s._ecrire(n, *G)
