"""Aperçus avec Blender (module bpy, moteur Cycles). Relit le vrai fichier .glb : c'est donc aussi un contrôle du kit."""
import bpy, sys, json, math, numpy as np
from mathutils import Matrix, Vector
from pathlib import Path
import glb

lin = lambda c: tuple((v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055)**2.4) for v in c)
B = lambda p: Vector((p[0], -p[2], p[1]))              # repère Roblox -> Blender

def vider(): bpy.ops.wm.read_factory_settings(use_empty=True)
def charger(chemin):
    """Importe le .glb ; renvoie {objet: [(matière, mesh)]} avec les teintes de l'Assembleur."""
    bpy.ops.import_scene.gltf(filepath=chemin, import_pack_images=False); K = {}
    for o in list(bpy.data.objects):
        if o.type == 'MESH': n, m = o.name.split('__'); K.setdefault(n, []).append((m, o.data))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    return K
_mt = {}
def matiere(m, teinte=None):
    """Copie teintée d'une matière importée ; les couleurs de sommet assombrissent le bas des feuillages."""
    if (m, teinte) in _mt: return _mt[m, teinte]
    t = bpy.data.materials[m].copy(); nt = t.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); e = bsdf.inputs['Base Color']; tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and '_couleur' in n.image.name); c = teinte or glb.TEINTES.get(m, (0, (255, 255, 255)))[1]
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; nt.links.new(tex.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = (*lin(c), 1); s = mul.outputs[2]
    if m in ('Feuillage', 'Roche'):
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; k = nt.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = 1; nt.links.new(s, k.inputs[6]); nt.links.new(a.outputs[0], k.inputs[7]); s = k.outputs[2]
    nt.links.new(s, e)
    if m in ('Feuillage', 'Palmes'):                          # découpe
        al = bsdf.inputs['Alpha']; [nt.links.remove(l) for l in list(al.links)]
        q = nt.nodes.new('ShaderNodeMath'); q.operation = 'GREATER_THAN'; q.inputs[1].default_value = .5; nt.links.new(tex.outputs[1], q.inputs[0]); nt.links.new(q.outputs[0], al)
    if m == 'Plantes':                                         # un brin n'est visible que d'un côté, comme dans Roblox
        g = nt.nodes.new('ShaderNodeNewGeometry'); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; nt.links.new(g.outputs['Backfacing'], q.inputs[1]); nt.links.new(q.outputs[0], bsdf.inputs['Alpha'])
    _mt[m, teinte] = t; return t
_me = {}
SANS_OMBRE = ('Gazon', 'Foret_', 'Herbe', 'Foug', 'Fleurs', 'Marg', 'Coqu', 'Lava', 'Tref', 'Grandes_F', 'Lierre', 'Guirlande', 'Nenu', 'Nuage', 'Cascade', 'Roseaux', 'Rive_')      # comme l'Assembleur
def poser(K, nom, pos, yaw=0., ech=1., teinte=None, R=None):
    L = []
    for m, me in K[nom]:
        tt = teinte if m in ('Feuillage', 'Palmes', 'Roche') else None; k = (nom, m, tt)
        if k not in _me: d = me.copy(); d.materials.clear(); d.materials.append(matiere(m, tt)); _me[k] = d
        o = bpy.data.objects.new(f'{nom}_{m}', _me[k]); o.visible_shadow = not nom.startswith(SANS_OMBRE); r = Matrix.Rotation(math.radians(yaw), 4, 'Z') if R is None else R; e = (ech,) * 3 if np.isscalar(ech) else ech; o.matrix_world = Matrix.Translation(B(pos)) @ r @ Matrix.Diagonal((e[0], e[2], e[1], 1)); bpy.context.scene.collection.objects.link(o); L.append(o)
    return L

def ciel(soleil=(42, -38), force=3.2, haut=(92, 168, 232), bas=(214, 234, 246), couleur=(255, 238, 208), dif=1.):
    """Soleil (hauteur, azimut) et dégradé de ciel, proches des réglages de la map."""
    sc = bpy.context.scene; l = bpy.data.lights.new('Soleil', 'SUN'); l.energy = force; l.angle = math.radians(1.2); l.color = lin(couleur); o = bpy.data.objects.new('Soleil', l); a, z = map(math.radians, soleil); d = Vector((math.sin(z) * math.cos(a), math.cos(z) * math.cos(a), math.sin(a))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o)
    w = bpy.data.worlds.new('Ciel'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; g = nt.nodes.new('ShaderNodeTexGradient'); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); r = nt.nodes.new('ShaderNodeValToRGB')
    mp.inputs['Rotation'].default_value = (0, math.radians(90), 0); mp.inputs['Location'].default_value = (.0, 0, 0); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], r.inputs[0]); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[0].color = (*lin(bas), 1); r.color_ramp.elements[1].position = .55; r.color_ramp.elements[1].color = (*lin(haut), 1)
    nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = dif; return d
def rendu(fichier, oeil, cible, focale=35., taille=(1600, 900), ech=24, transparent=24, cadre=None):
    sc = bpy.context.scene; c = bpy.data.cameras.new('C'); c.lens = focale; c.clip_end = 6000; o = bpy.data.objects.new('C', c); o.location = B(oeil); o.rotation_euler = (B(cible) - B(oeil)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o
    if cadre is not None: sc.render.resolution_x, sc.render.resolution_y = taille; bpy.context.view_layer.update(); p, _ = o.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [v for q in cadre for v in B(q)]); o.location = p
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = taille; r.resolution_percentage = 100; cy = sc.cycles; cy.device = 'CPU'; cy.samples = ech; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .06; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 2; cy.transparent_max_bounces = transparent; cy.caustics_reflective = cy.caustics_refractive = False
    r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.filepath = str(fichier); bpy.ops.render.render(write_still=True)

def sol(y=0., coul=(150, 196, 108), t=900):
    bpy.ops.mesh.primitive_plane_add(size=t, location=(0, 0, y)); o = bpy.context.object; m = bpy.data.materials.new('Sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin(coul), 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95; o.data.materials.append(m)
PLANCHES = {
    'nature': (['Arbre_Rond', 'Arbre_Large', 'Arbre_Haut', 'Sapin', 'Sapin_Petit', 'Palmier', 'Buisson', 'Buisson_Haut', 'Champignon', 'Nenuphars', 'Souche', 'Cristal'], 100),
    'roches': (['Falaise', 'Paroi_A', 'Paroi_B', 'Paroi_C', 'Affleurement', 'Rocher_A', 'Rocher_B', 'Rocher_C', 'Rocher_Plat'], 92),
    'plantes': (['Gazon_A', 'Gazon_B', 'Gazon_Loin', 'Foret_A', 'Herbe_Haute', 'Fougere', 'Grandes_Feuilles', 'Lavande', 'Marguerites', 'Coquelicots', 'Fleurs_Roses', 'Fleurs_Jaunes', 'Fleurs_Bleues', 'Trefles', 'Roseaux', 'Lierre'], 46),
    'batiments': (['Phare', 'Moulin', 'Arbre_Geant', 'Maison_A', 'Maison_B', 'Voilier', 'Arche_Ruine', 'Portail'], 170),
    'ouvrages': (['Fontaine', 'Pont_Pierre', 'Pont_Casse', 'Ponton', 'Mur_Ruine', 'Colonne', 'Colonne_Cassee', 'Etal_Rouge', 'Etal_Violet'], 95),
    'mobilier': (['Barque', 'Puits', 'Cloture_Ronde', 'Cloture', 'Lanterne', 'Banc', 'Panneau', 'Tonneau', 'Caisse', 'Coffre', 'Guirlande', 'Mat_Fanions', 'Pot_Fleurs', 'Nuage_Ecume'], 105)}
if __name__ == '__main__':
    _, chemin, fiche, sortie, *noms = sys.argv; F = json.loads(Path(fiche).read_text())
    for pl in noms:
        vider(); _mt.clear(); _me.clear(); K = charger(chemin); sol(); ciel(); L, larg = PLANCHES.get(pl, ([pl], 60)); x = z = prof = 0.; mx = 0; boites = []
        if pl not in PLANCHES: L = pl.split('+')
        for n in L:
            A = np.array([[np.array(p['c']) - np.array(p['t']) / 2, np.array(p['c']) + np.array(p['t']) / 2] for p in F[n]['pieces'].values()]); lo, hi = A[:, 0].min(0), A[:, 1].max(0); w = hi[0] - lo[0]
            if x + w > larg and x: x, z, prof = 0., z - prof - 5, 0.
            poser(K, n, (x - lo[0], 0 if n not in ('Guirlande', 'Ponton', 'Lierre') else 5, z - hi[2]), 0); x += w + 3; prof = max(prof, hi[2] - lo[2]); mx = max(mx, x); boites += [np.array([x - w - 3, 0, z - hi[2] + lo[2]]) + np.array([a, b, c]) * (hi - lo) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
        prof_t = -z + prof; c = np.array([mx / 2, 5, -prof_t / 2])
        # la façade regarde -Z : la caméra se place côté -Z
        d = max(mx, prof_t * 1.3) * (1.25 if pl in PLANCHES else 1.5); rendu(f'{sortie}/{pl}.jpg', c + [d * .28, d * (.62 if pl != 'batiments' else .45), -d * .85], c, 40, (1280, 800), 16, cadre=boites)
