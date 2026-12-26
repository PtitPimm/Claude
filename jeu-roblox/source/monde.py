"""Vues de l'île entière : terrain relu depuis les voxels, kit relu depuis le .glb, objets relus depuis la liste de placements."""
import sys, json, bpy, numpy as np
from skimage.measure import marching_cubes
from scipy import ndimage as nd
from apercu import *
import kit, effets, prairie
from pathlib import Path

SOLS = {2: ('Herbe', None, 18), 19: ('SolForet', None, 18), 6: ('Sable', None, 20), 8: ('Roche', None, 24), 14: ('Sentier', None, 14), 17: ('Paves', None, 16), 13: ('Roche', (112, 104, 120), 24), 15: ('Roche', (255, 120, 50), 20), 10: ('Sable', (248, 252, 255), 24), 11: ('Roche', (255, 190, 130), 26)}
TEINTE_SOL = {}
def sol_voxels(d, b, nom='Sol'):
    """Surface du terrain, reconstruite depuis les voxels de 4 studs comme le fait Roblox (ici : marching cubes)."""
    x0, x1, z0, z1 = [int((v + 1536) // 4) for v in b]; M, O = d['M'][:, z0:z1, x0:x1], d['O'][:, z0:z1, x0:x1].astype(np.float32) / 255; S = np.where(M > 1, O, 0); S = np.pad(S, ((0, 1), (0, 0), (0, 0)))
    V, F, _, _ = marching_cubes(S, .5); m = M.copy(); ids = [k for k in SOLS if (M == k).any()]; W = []
    for k in ids: a = nd.uniform_filter(((M == k) & (O > .02)).astype(np.float32), 3); W.append(nd.map_coordinates(np.pad(a, ((0, 1), (0, 0), (0, 0))), V.T, order=1))
    W = np.array(W).T + 1e-6; W = W**2.2; W /= W.sum(1, keepdims=True); P = np.c_[(V[:, 2] + x0 + .5) * 4 - 1536, (V[:, 0] - 8 + .5) * 4, (V[:, 1] + z0 + .5) * 4 - 1536]
    Q = np.c_[P[:, 0], -P[:, 2], P[:, 1]]; me = bpy.data.meshes.new(nom); me.vertices.add(len(Q)); me.vertices.foreach_set('co', Q.ravel()); a = Q[F]; up = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])[:, 2].sum(); F = F if up > 0 else F[:, ::-1]
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    mt = bpy.data.materials.new(nom); mt.use_nodes = True; nt = mt.node_tree; N = nt.nodes; Lk = nt.links.new; bs = N['Principled BSDF']; bs.inputs['Roughness'].default_value = .92; bs.inputs['Specular IOR Level'].default_value = .2; tc = N.new('ShaderNodeNewGeometry'); acc = nac = None
    for i, k in enumerate(ids):
        me.attributes.new(f'w{k}', 'FLOAT', 'POINT').data.foreach_set('value', W[:, i].astype(np.float32)); t, c, tuile = SOLS[k]; c = c or TEINTE_SOL.get(t, (255, 255, 255)); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tuile,) * 3; Lk(tc.outputs['Position'], mp.inputs[0]); at = N.new('ShaderNodeAttribute'); at.attribute_name = f'w{k}'
        def im(s, cs):
            n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(glb.TEX / f'{t}_{s}.png'), check_existing=True); n.image.colorspace_settings.name = cs; n.projection = 'BOX'; n.projection_blend = .35; Lk(mp.outputs[0], n.inputs[0]); return n
        def pondere(sortie, prec, coul=None):
            v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; s = sortie
            if coul: q = N.new('ShaderNodeVectorMath'); q.operation = 'MULTIPLY'; Lk(s, q.inputs[0]); q.inputs[1].default_value = lin(coul); s = q.outputs[0]
            Lk(s, v.inputs[0]); Lk(at.outputs['Fac'], v.inputs['Scale'])
            if prec is None: return v.outputs[0]
            q = N.new('ShaderNodeVectorMath'); Lk(prec, q.inputs[0]); Lk(v.outputs[0], q.inputs[1]); return q.outputs[0]
        ic = im('couleur', 'sRGB'); acc = pondere(ic.outputs[0], acc, c)
        if k in (8, 17, 14, 13): nac = pondere(ic.outputs[0], nac)
    Lk(acc, bs.inputs['Base Color'])
    if nac: bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .35; bu.inputs['Distance'].default_value = .6; Lk(nac, bu.inputs['Height']); Lk(bu.outputs[0], bs.inputs['Normal'])
    me.materials.append(mt); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)

def nappe_eau(d, b, y, pas, cond=None, nom='Mer'):
    """Eau : claire et transparente sur les hauts-fonds, bleu profond au large."""
    x = np.arange(b[0], b[1] + 1, pas, dtype=float); z = np.arange(b[2], b[3] + 1, pas, dtype=float); X, Z = np.meshgrid(x, z); f = lambda a: a[np.clip(((Z + 1536) / 4).astype(int), 0, 767), np.clip(((X + 1536) / 4).astype(int), 0, 767)]
    prof = nd.map_coordinates(d['h'], [np.clip((Z + 1536) / 4 - .5, 0, 767), np.clip((X + 1536) / 4 - .5, 0, 767)], order=1); prof = np.clip((y - prof) / 22, 0, 1); n = len(x); I = (np.arange(len(z) - 1)[:, None] * n + np.arange(n - 1)); F = np.stack([I, I + n, I + n + 1, I + 1], -1).reshape(-1, 4)
    if cond is not None: g = cond(f, X, Z); g = g[:-1, :-1] | g[1:, 1:] | g[:-1, 1:] | g[1:, :-1]; F = F[g.ravel()]
    me = bpy.data.meshes.new(nom); me.from_pydata(np.c_[X.ravel(), -Z.ravel(), np.full(X.size, y - .12)].tolist(), [], F.tolist()); me.attributes.new('prof', 'FLOAT', 'POINT').data.foreach_set('value', prof.ravel().astype(np.float32))
    if 'Eau_nappe' not in bpy.data.materials:
        mt = bpy.data.materials.new('Eau_nappe'); mt.use_nodes = True; nt = mt.node_tree; N = nt.nodes; Lk = nt.links.new; bs = N['Principled BSDF']; bs.inputs['Roughness'].default_value = .12; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'prof'
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*lin((150, 236, 226)), 1); r.color_ramp.elements[1].color = (*lin((22, 122, 178)), 1); e = r.color_ramp.elements.new(.3); e.color = (*lin((62, 196, 206)), 1); Lk(a.outputs['Fac'], r.inputs[0]); Lk(r.outputs[0], bs.inputs['Base Color'])
        q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value = 0; q.inputs[2].default_value = .5; q.inputs[3].default_value = .42; q.inputs[4].default_value = .96; Lk(a.outputs['Fac'], q.inputs[0]); Lk(q.outputs[0], bs.inputs['Alpha']); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .09; no.inputs['Detail'].default_value = 3; g = N.new('ShaderNodeNewGeometry'); Lk(g.outputs['Position'], no.inputs[0]); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .28; bu.inputs['Distance'].default_value = 1.6; Lk(no.outputs[0], bu.inputs['Height']); Lk(bu.outputs[0], bs.inputs['Normal'])
    me.materials.append(bpy.data.materials['Eau_nappe']); bpy.context.scene.collection.objects.link(bpy.data.objects.new(nom, me))

def brume(k=1 / 4200, couleur=(196, 226, 246), debut=60):
    """Perspective aérienne, équivalent de l'objet Atmosphere : le lointain se fond dans le ciel."""
    for mt in bpy.data.materials:
        if not mt.use_nodes: continue
        nt = mt.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if out is None or not out.inputs[0].links: continue
        s = out.inputs[0].links[0].from_socket; N = nt.nodes; cam = N.new('ShaderNodeCameraData'); q = N.new('ShaderNodeMath'); q.operation = 'SUBTRACT'; q.inputs[1].default_value = debut; nt.links.new(cam.outputs['View Distance'], q.inputs[0]); m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = -k; nt.links.new(q.outputs[0], m.inputs[0]); e = N.new('ShaderNodeMath'); e.operation = 'EXPONENT'; nt.links.new(m.outputs[0], e.inputs[0]); u = N.new('ShaderNodeMath'); u.operation = 'SUBTRACT'; u.use_clamp = True; u.inputs[0].default_value = 1; nt.links.new(e.outputs[0], u.inputs[1])
        lp = N.new('ShaderNodeLightPath'); v = N.new('ShaderNodeMath'); v.operation = 'MULTIPLY'; nt.links.new(u.outputs[0], v.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], v.inputs[1]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*lin(couleur), 1); mx = N.new('ShaderNodeMixShader'); nt.links.new(v.outputs[0], mx.inputs[0]); nt.links.new(s, mx.inputs[1])
        if mt.name.startswith(('Feuillage', 'Palmes', 'Eau')) and mt.name != 'Eau_nappe':      # la brume ne remplit pas les trous des feuilles
            al = next(n for n in N if n.type == 'BSDF_PRINCIPLED').inputs['Alpha']; tr = N.new('ShaderNodeBsdfTransparent'); m2 = N.new('ShaderNodeMixShader'); nt.links.new(al.links[0].from_socket, m2.inputs[0]); nt.links.new(tr.outputs[0], m2.inputs[1]); nt.links.new(em.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], mx.inputs[2])
        else: nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])

VUES = dict(prairie=((-88, 19.5, 88), (-30, 24, -40), 24), colline=((96, 21, 96), (170, 26, 150), 24), pente=((-44, 17, -78), (-14, 24, -122), 22), pre=((-196, 21, 52), (-150, 18, -10), 24), aerienne=((-250, 215, 420), (-6, 6, -20), 38), arrivee=((0, 33.5, 181), (0, 42, -190), 26), place=((-33, 27, 50), (7, 14, -14), 24), parcelles=((-74, 26, 6), (-160, 10, -2), 24), port=((104, 30, 66), (196, 8, -6), 28), foret=((-126, 23.5, -103), (-172, 35, -121), 19), ruines=((118, 24, -100), (146, 27, -142), 24),
            phare=((22, 50, -138), (-2, 74, -192), 21), crique=((-176, 26, 196), (-96, 10, 84), 30), panorama=((26, 62, -172), (-30, 0, 60), 22), cascade=((26, 24, -66), (2, 24, -116), 20), chute=((-15, 13, -84), (3, 21, -114), 24), rive=((-60, 11, 218), (-150, 0, 176), 28), levre=((-12, 47, -134), (2, 38, -114), 26), embouchure=((222, 12, -50), (186, 3, -76), 28), plan=((0, 760, 1), (0, 0, 0), 45), moulin=((-150, 26, 40), (-212, 28, -4), 26), flanc_est=((30, 40, -92), (6, 30, -114), 34), flanc_ouest=((-26, 38, -92), (-3, 30, -114), 34), flanc_bas=((206, 9, -94), (190, 5, -76), 30), rivage=((250, 40, 120), (120, 20, -60), 30), pont=((96, 19, -52), (60, 11, -84), 26))
def monter(b, terrain, chemin_glb, placements):
    vider(); d = np.load(terrain); d = {k: d[k] for k in ('M', 'O', 'h', 'eau', 'm')}; K = charger(chemin_glb)
    sol_voxels(d, (-300, 300, -320, 300)); [sol_voxels(d, (x - r - 60, x + r + 60, z - r - 60, z + r + 60), n) for n, (x, z, r, _) in dict(Volcan=(470, -420, 92, 0), Neige=(-430, -470, 96, 0), Sakura=(-560, 60, 84, 0), Desert=(500, 190, 80, 0)).items() if b]
    nappe_eau(d, (-1536, 1536, -1536, 1536), 0, 12); nappe_eau(d, (-60, 200, -120, -40), 8, 2, lambda f, X, Z: f(d['eau']) == 8, 'Riviere'); nappe_eau(d, (-30, 40, -170, -116), 40, 2, lambda f, X, Z: (f(d['eau']) == 40) & ((Z < -122) | (X > -6) & (X < 10)), 'Source')
    fx = effets.Effets(placements)
    for p in json.load(open(placements)): poser(K, p['o'], p['p'], p['r'], 1. if 'e' not in p else p['e'], tuple(p['t']) if 't' in p else None)
    pr = prairie.Prairie(d, json.load(open(placements)), json.load(open(Path(terrain).parent / 'kit.json'))); regler = fx.regler
    fx.regler = lambda t, oeil: (regler(t, oeil), pr.regler(K, oeil, temps=t))                          # l'herbe pousse autour de la caméra, comme dans le jeu
    return fx
if __name__ == '__main__':
    _, terrain, chemin_glb, pl, sortie, ech, larg, *noms = sys.argv; fx = monter(True, terrain, chemin_glb, pl); ciel((36, 214 - 0), 3.6, (74, 152, 226), (212, 234, 246), (255, 232, 196), .95); brume(); larg = int(larg)
    for n in noms or VUES: o, c, f = VUES[n]; fx.regler(0, o); rendu(f'{sortie}/{n}.jpg', o, c, f, (larg, larg) if n == 'plan' else (larg, larg * 9 // 16), int(ech))
