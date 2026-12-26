"""Images du trailer : la vraie map, filmée par une caméra qui bouge.
`python trailer.py repere DOSSIER` : trois petites images par plan, pour régler les caméras.
`python trailer.py images DOSSIER [plan ...]` : une image sur PAS, avec la profondeur ; trailer_montage.py calcule les autres."""
import sys, os, json, time, bpy, numpy as np
from pathlib import Path
from scipy.interpolate import CubicSpline
import apercu, monde
from apercu import B, lin

ICI = Path(__file__).resolve().parent; IPS, PAS = 24, 3; SERRE = {'cascade': 1, 'pre': 2}                 # 24 images/s ; une image calculée sur trois, le montage déduit les autres. L'eau qui tombe, elle, ne se déduit pas : tout est calculé
# nom, durée (images), clés (œil, cible, focale) réparties régulièrement. Repère de la map : x vers l'est, y vers le haut, z vers le sud.
PLANS = [
    ('mer', 96, [((-120, 9, 400), (0, 46, -60), 32), ((-84, 13, 345), (0, 46, -60), 32), ((-50, 22, 290), (0, 46, -60), 32)]),
    ('arrivee', 72, [((0, 32, 190), (0, 40, -190), 26), ((0, 30, 160), (0, 38, -190), 26), ((0, 26.5, 126), (0, 34, -190), 26)]),
    ('place', 72, [((-25, 20, 27), (5, 13, -11), 24), ((-14, 19.5, 35), (4, 13, -12), 24), ((3, 18.5, 38), (2, 13, -14), 24)]),
    ('moulin', 72, [((-164, 28, 44), (-207, 31, -1), 20), ((-175, 25.5, 51), (-208, 32, -1), 20), ((-185, 22, 56), (-209, 33.5, -1), 20)]),
    ('port', 72, [((137, 24, 47), (203, 10, 2), 24), ((151, 18.5, 43), (206, 12, 3), 24), ((165, 12.5, 38), (209, 14, 4), 24)]),
    ('pre', 72, [((-28.5, 24, 141.5), (-12, 13, 90), 24), ((-26, 18.8, 131), (-8, 16.5, 50), 24), ((-21.5, 15.5, 120), (-3, 24, -40), 24)]),
    ('foret', 48, [((-145, 41.5, -77), (-171, 37, -121), 23), ((-148, 39, -82), (-172, 36.5, -121), 23), ((-151, 36.5, -87), (-172, 37, -121), 23)]),
    ('ruines', 48, [((112, 25, -92), (146, 27, -142), 24), ((118, 24, -99), (146, 27, -142), 24), ((124, 23.5, -106), (146, 27, -142), 24)]),
    ('cascade', 72, [((-11, 11.5, -79), (3, 19, -113), 23), ((8, 22, -64), (1, 38, -138), 23.5), ((20, 48, -46), (0, 70, -190), 24)]),
    ('envol', 144, [((46, 96, -96), (0, 78, -190), 26), ((64, 116, 30), (0, 52, -130), 28), ((-40, 150, 230), (0, 36, -70), 31), ((-150, 168, 400), (0, 44, -60), 34)]),
]

def chemin(cles, n, freine=False):
    t = np.linspace(0, 1, len(cles)); s = np.linspace(0, 1, n); s = 1 - (1 - s)**1.7 if freine else s; f = lambda k: CubicSpline(t, np.array([np.atleast_1d(np.asarray(c[k], float)) for c in cles]), bc_type='natural')(s); return f(0), f(1), f(2)[:, 0]

def eau_vivante(fx):
    """La mer ondule, les filets coulent, l'écume respire, les ailes tournent : ce que la map anime aussi dans le jeu, aux mêmes vitesses."""
    nt = bpy.data.materials['Eau_nappe'].node_tree; no = next(n for n in nt.nodes if n.type == 'TEX_NOISE'); no.noise_dimensions = '4D'
    from mathutils import Matrix, Vector
    P = json.load(open(ICI / 'build/placements.json')); L = [p for p in P if p.get('tourne')]; ailes = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o.name.startswith('Moulin_Ailes')]
    rives = [(o, o.location.z, next(p['vague'] for p in P if o.name.startswith(p['o'] + '_Peinture'))) for o in bpy.data.objects if o.name.startswith('Rive_')]
    c = B(L[0]['p']); t = np.radians(L[0]['r']); axe = Matrix.Rotation(t, 4, 'Z') @ Vector((0, 1, 0))
    def regler(s, oeil):
        no.inputs['W'].default_value = s * .55; fx.regler(s, oeil)
        for o, z, phase in rives: o.location.z = z + .16 * np.sin(s * 2 * np.pi / 5.5 + phase)
        for o, M in ailes: o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(np.radians(14) * s, 4, axe) @ Matrix.Translation(-c) @ M
    return regler

def reglages(taille, ech, profondeur):
    sc = bpy.context.scene; r = sc.render; cy = sc.cycles; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = taille; r.resolution_percentage = 100; cy.device = 'CPU'; cy.samples = ech; cy.use_adaptive_sampling = False; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.max_bounces = 3; cy.diffuse_bounces = int(os.environ.get('REBONDS', 2)); cy.glossy_bounces = 2; cy.transmission_bounces = 2; cy.transparent_max_bounces = 8; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_animated_seed = False; r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'
    bpy.context.view_layer.use_pass_z = profondeur; im = r.image_settings
    if profondeur: im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'
    else: im.file_format = 'JPEG'; im.quality = 90
    c = bpy.data.cameras.new('C'); c.clip_end = 6000; o = bpy.data.objects.new('C', c); sc.collection.objects.link(o); sc.camera = o; return o

def filmer(cam, oeil, cible, focale, fichier):
    cam.location = B(oeil); cam.rotation_euler = (B(cible) - B(oeil)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = float(focale); bpy.context.scene.render.filepath = str(fichier); bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    mode, sortie, *noms = sys.argv[1:]; sortie = Path(sortie); sortie.mkdir(parents=True, exist_ok=True); t0 = time.time(); fx = monde.monter(True, str(ICI / 'build/terrain.npz'), str(ICI.parent / 'map/KitIlesDuPhare.glb'), str(ICI / 'build/placements.json')); apercu.ciel((36, 214), 3.6, (74, 152, 226), (212, 234, 246), (255, 232, 196), .95); monde.brume(); regler = eau_vivante(fx)
    print('scène prête', round(time.time() - t0, 1), 's', flush=True); large = tuple(map(int, os.environ.get('TAILLE', '1280x720').split('x'))); ech = int(os.environ.get('ECH', 8)); cam = reglages((480, 270) if mode == 'repere' else large, 3 if mode == 'repere' else ech, mode == 'images'); debut = 0
    json.dump([dict(zip(('nom', 'n', 'oeil', 'cible', 'focale'), (nom, n, *(v.tolist() for v in chemin(c, n + 1, nom == 'envol'))))) | dict(pas=SERRE.get(nom, PAS)) for nom, n, c in PLANS], open(sortie / 'plans.json', 'w'))
    for passe in (2, 1) if mode == 'images' else (1,):                      # d'abord une image sur deux partout : un premier montage est possible à mi-chemin
        debut = 0
        for nom, n, cles in PLANS:
            O, C, F = chemin(cles, n + 1, nom == 'envol')
            if not noms or nom in noms:
                for i in ((0, n // 2, n) if mode == 'repere' else range(0, n + 1, passe * SERRE.get(nom, PAS))[::-1 if os.environ.get('REBOURS') else 1]):
                    f = sortie / (f'{nom}_{i:03d}' + ('.jpg' if mode == 'repere' else '.exr'))
                    if mode == 'images' and f.exists(): continue
                    t = time.time(); regler((debut + i) / IPS, O[i]); bpy.context.scene.cycles.seed = i + 1; part = f.with_name('_' + f.name); filmer(cam, O[i], C[i], F[i], part); os.replace(part, f); print(nom, i, round(time.time() - t, 1), 's', flush=True)
            debut += n
        if mode == 'images': (sortie / f'passe{passe}_{"-".join(noms)}').touch()
