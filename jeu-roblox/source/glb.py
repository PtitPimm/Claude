"""Écrit le kit au format .glb (glTF binaire), avec ses textures. Une pièce = un objet + une matière,
nommée « Objet__Matiere » ; Roblox Studio en fait une MeshPart. Aucun logiciel 3D requis."""
import io, json, struct, sys, numpy as np
from pathlib import Path
from PIL import Image
import kit
from formes import *

TEX = Path(__file__).resolve().parent.parent / 'textures'
# Variantes de couleur : même texture, teinte différente (appliquée dans Studio par l'Assembleur)
TEINTES = dict(Tuiles_Rouge=('Tuiles', (226, 104, 84)), Tuiles_Bleu=('Tuiles', (92, 142, 204)), Tuiles_Vert=('Tuiles', (104, 170, 132)), Tuiles_Ocre=('Tuiles', (232, 168, 96)),
               Crepi_Rouge=('Crepi', (232, 96, 82)), Crepi_Creme=('Crepi', (255, 232, 196)), Pierre_Claire=('Roche', (255, 236, 204)), Feuillage=('Feuillage', (158, 222, 96)), Palmes=('Palmes', (160, 220, 96)))
ALPHA = dict(Feuillage='MASK', Palmes='MASK', Eau='BLEND', Ecume='BLEND', Brume='BLEND')
TAILLES = dict(Plantes=(256, 32, 32), Herbe=(512, 512, 128), SolForet=(512, 512, 128), Sable=(512, 512, 128), Sentier=(512, 512, 128), Ecorce=(512, 512, 128), Feuillage=(512, 256, 128), Palmes=(512, 256, 128), Roche=(1024, 1024, 256), Peinture=(512, 256, 256), Chute=(512, 512, 256), Eau=(512, 32, 32), Ecume=(256, 32, 32), Brume=(256, 32, 32))           # couleur, normales, rugosité ; sinon : 1024, 1024, 512
base = lambda mat: TEINTES.get(mat, (mat,))[0]

def pieces(nom):
    """Un objet -> {matière: (positions, normales, uv, lum, triangles)}, sommets identiques fusionnés."""
    out = {}
    for mat, faces in kit.construire(nom).f.items():
        T = []
        for p, uv, n, l in faces:
            d = np.c_[p, n, uv, np.broadcast_to(np.reshape(l, (len(p), -1)), (len(p), 3))]; T.append(d[[0, 1, 2]])
            if len(p) == 4: T.append(d[[0, 2, 3]])
        T = np.array(T); a = np.linalg.norm(np.cross(T[:, 1, :3] - T[:, 0, :3], T[:, 2, :3] - T[:, 0, :3]), axis=1); T = T[a > 1e-5]      # triangles écrasés retirés
        T[..., 3:6] = nrm(T[..., 3:6]); q, i = np.unique(np.round(T.reshape(-1, 11), 4), axis=0, return_inverse=True); out[mat] = (q[:, :3], q[:, 3:6], q[:, 6:8], q[:, 8:], i.reshape(-1, 3))
    return out

def disposition(P):
    """Range les objets en rangées, comme sur une étagère. Les boules témoins servent aussi de repères d'échelle."""
    pos, x, z, prof = {}, 0., 0., 0.
    for n in P:
        A = np.vstack([v[0] for v in P[n].values()]); lo, hi = A.min(0), A.max(0); w = hi[0] - lo[0]
        if x + w > 330: x, z, prof = 0., z + prof + 6, 0.
        pos[n] = np.array([x - lo[0], -lo[1], z - lo[2]]); x += w + 6; prof = max(prof, hi[2] - lo[2])
    return pos

def temoins():
    """Six boules, chacune habillée d'une texture de terrain."""
    D, F = icosphere(3); out = {}
    for n in kit.ECHANTILLONS: V = D * 4.; out['Echantillon_' + n] = {n: (V, D, uv_boite(V, F, 8.)[..., ::1].reshape(-1, 2), None, F)}
    return out

def image(nom, sorte):
    t = TAILLES.get(nom, (1024, 1024, 512)); co = Image.open(TEX / f'{nom}_couleur.png')
    if sorte == 0: im = co
    elif sorte == 1: im = Image.open(TEX / f'{nom}_normal.png').convert('RGB')
    else:
        r = Image.open(TEX / f'{nom}_rugosite.png').convert('L'); f = TEX / f'{nom}_metal.png'; m = Image.open(f).convert('L') if f.exists() else Image.new('L', r.size, 0); im = Image.merge('RGB', (Image.new('L', r.size, 255), r, m))
    if im.width > t[sorte]: im = im.resize((t[sorte],) * 2, Image.LANCZOS)
    b = io.BytesIO(); alpha = im.mode == 'RGBA' and sorte == 0
    if alpha: im.save(b, 'PNG', optimize=True)
    else: im.convert('RGB').save(b, 'JPEG', quality=(93, 94, 88)[sorte], subsampling=0)
    return b.getvalue(), 'image/png' if alpha else 'image/jpeg'

def ecrire(chemin):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: P = dict(zip(kit.KIT, ex.map(pieces, kit.KIT)))
    for n, d in temoins().items():
        for m, (V, N, uv, _, F) in d.items(): i = np.arange(F.size).reshape(-1, 3); P[n] = {m: (V[F].reshape(-1, 3), N[F].reshape(-1, 3), uv, np.ones((F.size, 3)), i)}
    ordre = [n for n in P if n.startswith('Echantillon')] + [n for n in P if not n.startswith('Echantillon')]; P = {n: P[n] for n in ordre}; pos = disposition(P)
    g = dict(asset=dict(version='2.0', generator='Iles du Phare'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='KitIlesDuPhare', children=[])], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[], buffers=[])
    B = bytearray(); vues = {}; mats = {}
    def vue(b, cible=None):
        while len(B) % 4: B.append(0)
        g['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **({'target': cible} if cible else {}))); B.extend(b); return len(g['bufferViews']) - 1
    def acc(a, typ, ct, cible, norm=False, bornes=False):
        g['accessors'].append(dict(bufferView=vue(a.tobytes(), cible), componentType=ct, count=len(a) if typ != 'SCALAR' else a.size, type=typ, **({'normalized': True} if norm else {}), **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if bornes else {}))); return len(g['accessors']) - 1
    def tex(nom, s):
        if (nom, s) not in vues: b, mime = image(nom, s); g['images'].append(dict(name=f'{nom}_{("couleur", "normales", "rugosite")[s]}', bufferView=vue(b), mimeType=mime)); g['textures'].append(dict(sampler=0, source=len(g['images']) - 1)); vues[nom, s] = len(g['textures']) - 1
        return vues[nom, s]
    def materiau(m):
        if m not in mats:
            b = base(m); d = dict(name=m, pbrMetallicRoughness=dict(baseColorTexture=dict(index=tex(b, 0)), metallicRoughnessTexture=dict(index=tex(b, 2)), metallicFactor=1 if b == 'Peinture' else 0, roughnessFactor=1), normalTexture=dict(index=tex(b, 1)))
            if b in ALPHA: d.update(alphaMode=ALPHA[b], **({'alphaCutoff': .5} if ALPHA[b] == 'MASK' else {}))
            g['materials'].append(d); mats[m] = len(g['materials']) - 1
        return mats[m]
    fiche = {}
    for n, d in P.items():
        fiche[n] = dict(pos=np.round(pos[n], 3).tolist(), pieces={}, collision=kit.KIT[n]['collision'] if n in kit.KIT else 'Non')
        for m, (V, N, uv, l, F) in d.items():
            at = dict(POSITION=acc(V.astype('<f4'), 'VEC3', 5126, 34962, bornes=True), NORMAL=acc(N.astype('<f4'), 'VEC3', 5126, 34962), TEXCOORD_0=acc((uv * [1, -1] + [0, 1]).astype('<f4'), 'VEC2', 5126, 34962))
            if m in ('Feuillage', 'Roche'): c = np.round(l * 255).astype(np.uint8); at['COLOR_0'] = acc(np.c_[c, np.full(len(c), 255, np.uint8)], 'VEC4', 5121, 34962, True)      # ombre des creux et mousse
            idx = acc(F.reshape(-1).astype('<u2' if len(V) < 65535 else '<u4'), 'SCALAR', 5123 if len(V) < 65535 else 5125, 34963)
            nom = f'{n}__{m}'; g['meshes'].append(dict(name=nom, primitives=[dict(attributes=at, indices=idx, material=materiau(m))])); g['nodes'].append(dict(name=nom, mesh=len(g['meshes']) - 1, translation=np.round(pos[n], 3).tolist())); g['nodes'][0]['children'].append(len(g['nodes']) - 1)
            lo, hi = V.min(0), V.max(0); fiche[n]['pieces'][m] = dict(c=np.round((lo + hi) / 2, 3).tolist(), t=np.round(hi - lo, 3).tolist(), tri=len(F))
    while len(B) % 4: B.append(0)
    g['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    Path(chemin).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + B)
    return fiche

if __name__ == '__main__':
    f = ecrire(sys.argv[1]); Path(sys.argv[2]).write_text(json.dumps(f, ensure_ascii=False)); T = [sum(p['tri'] for p in v['pieces'].values()) for v in f.values()]
    print(f"kit : {len(f)} objets, {sum(len(v['pieces']) for v in f.values())} pièces, {sum(T)} triangles, {Path(sys.argv[1]).stat().st_size / 1e6:.1f} Mo ; plus grosse pièce : {max(p['tri'] for v in f.values() for p in v['pieces'].values())} triangles")
