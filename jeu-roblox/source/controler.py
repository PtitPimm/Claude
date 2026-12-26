"""Contrôles de la map, sans Studio : pentes, accès, vue sur le phare, objets flottants ou gênants, budgets. Sortie : une ligne par contrôle."""
import json, sys, numpy as np
from collections import Counter, deque
from pathlib import Path
from PIL import Image
from plan import *
import glb
B = Path(__file__).resolve().parent / 'build'; D = np.load(B / 'terrain.npz'); h, eau, m = D['h2'], D['eau2'], D['m2']; hv, ev = D['h'], D['eau']; K = json.load(open(B / 'kit.json')); L = json.load(open(B / 'placements.json')); bilan = []
def dire(ok, titre, detail): bilan.append(ok); print(('✅' if ok else '❌'), titre, '—', detail)
I = lambda v: np.clip(((np.asarray(v) + MONDE) / PAS).astype(int), 0, N - 1); sol = lambda x, z: h[I(z), I(x)]
tri = {n: sum(p['tri'] for p in v['pieces'].values()) for n, v in K.items()}; nb = Counter(p['o'] for p in L)

# 1. chemins : pente réelle du terrain, hors ponts
pire = ('', 0)
for nom, (l, p) in CHEMINS.items():
    c = courbe(p, pas=4); y = sol(c[:, 0], c[:, 1]); d = np.hypot(*np.diff(c[:, :2], axis=0).T); pont = (np.abs(c[:, 1] + 79) < 19) & (c[:, 0] > 50); a = np.degrees(np.arctan(np.abs(np.diff(y)) / np.maximum(d, 1))); a[pont[1:] | pont[:-1]] = 0
    if a.max() > pire[1]: pire = (nom, float(a.max()))
dire(pire[1] < 35, 'Pente des chemins', f'maximum {pire[1]:.0f}° (« {pire[0]} »), pour un plafond fixé à 35°')
# 2. raccord des ponts
e = []
for p in L:
    if p['o'] == 'Pont_Pierre':
        t = np.radians(p['r']); f = np.array([-np.sin(t), -np.cos(t)]) * 17.6; e += [abs(p['p'][1] - float(sol(p['p'][0] + s * f[0], p['p'][2] + s * f[1]))) for s in (1, -1)]
dire(max(e) < 1.6, 'Raccord des ponts au sol', f'écart maximal {max(e):.1f} stud (un personnage franchit un saut de 7,2)')
# 3. accès : parcours en largeur depuis l'arrivée, à pied (marche ≤ 2 studs par pas de 2 studs), l'eau est permise à la nage
b = slice(I(-262), I(262)); H = h[b, b]; E = eau[b, b]; n = H.shape[0]; S = np.maximum(H, np.where(E > H, E - 2, -99)); vu = np.zeros((n, n), bool); o = 262 // PAS; q = deque([(APPARITION[1] // PAS + o, APPARITION[0] // PAS + o)]); vu[q[0]] = True
P = [(p['p'], np.radians(p['r'])) for p in L if p['o'] == 'Pont_Pierre']; S2 = S.copy()
while q:
    i, j = q.popleft()
    for a, c in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
        if 0 <= a < n and 0 <= c < n and not vu[a, c] and abs(S2[a, c] - S2[i, j]) <= 2.4 and H[a, c] > -6: vu[a, c] = True; q.append((a, c))
cibles = {k: v for k, v in dict(Place=(20, 20), Port=(146, 5), Phare=(0, -160), Ruines=(140, -118), Foret=(-140, -112), Crique=(-138, 138), Colline=(150, 130), Moulin=(-190, 0), Bassin=(-30, -78)).items()}; acc = {k: bool(vu[z // PAS + o, x // PAS + o]) for k, (x, z) in cibles.items()}
par = [bool(vu[int(z) // PAS + o, int(x) // PAS + o]) for x, z, _ in PARCELLES]; dire(all(acc.values()) and all(par), 'Relief franchissable depuis l’arrivée (marche, saut ou nage)', f'{sum(acc.values())}/{len(acc)} lieux et {sum(par)}/6 parcelles')
# 4. ligne de vue vers le phare, en comptant le relief et les objets hauts
oeil = np.array([0, APPARITION[2] + 7, APPARITION[1] + 10.]); vus = 0; masque = Counter(); hauts = [(p, *[np.array(v) for v in ((np.min([np.array(q['c']) - np.array(q['t']) / 2 for q in K[p['o']]['pieces'].values()], 0)), np.max([np.array(q['c']) + np.array(q['t']) / 2 for q in K[p['o']]['pieces'].values()], 0))]) for p in L if p['o'].startswith(('Arbre', 'Sapin', 'Maison', 'Etal', 'Buisson'))]
for y in np.linspace(48, 112, 17):
    c = np.array([0, y, -181.]); t = np.linspace(0, 1, 400)[:, None]; r = oeil + (c - oeil) * t; bloque = bool((sol(r[:, 0], r[:, 2]) > r[:, 1]).any())
    for p, lo, hi in hauts:
        e_ = float(np.max(p.get('e', 1))); R = max(abs(lo[0]), abs(hi[0]), abs(lo[2]), abs(hi[2])) * e_; d = np.hypot(r[:, 0] - p['p'][0], r[:, 2] - p['p'][2]); k = (d < R) & (r[:, 1] < p['p'][1] + hi[1] * e_) & (r[:, 1] > p['p'][1] + 5 * e_)
        if k.any(): bloque = True; masque[p['o']] += 1
    vus += not bloque
dire(vus >= 14, 'Phare visible dès l’arrivée', f'{vus}/17 points de la tour dégagés' + (f' (gênes : {dict(masque)})' if masque else ''))
# 5. rien sur les chemins, rien qui flotte
zc = D['z_chemin']; g = [p['o'] for p in L if p['o'].startswith(('Arbre', 'Sapin', 'Palmier', 'Rocher', 'Buisson', 'Lanterne', 'Champignon', 'Souche')) and zc[I(p['p'][2]), I(p['p'][0])] < .5 and p['o'] != 'Arbre_Geant']; dire(not g, 'Chemins dégagés', f'{len(g)} obstacle(s) planté(s) dans un chemin')
v = lambda x, z: float(hv[int((z + MONDE) // 4), int((x + MONDE) // 4)]); f = [(p['o'], round(p['p'][1] - v(p['p'][0], p['p'][2]), 1)) for p in L if 's' in p]; loin = [t for t in f if t[1] > 2.2]; dire(len(loin) <= 6, 'Objets posés au sol', f'{len(f) - len(loin)}/{len(f)} à moins de 2,2 studs du relief en voxels' + (f' ; à vérifier : {loin[:6]}' if loin else '') + ' (l’Assembleur recale la hauteur dans Studio)')
# 6. budgets
gros = max((q['tri'], f'{n}/{k}') for n, x in K.items() for k, q in x['pieces'].items()); dire(gros[0] <= 20000, 'Triangles par mesh', f'maximum {gros[0]} (« {gros[1]} »), limite Roblox 20 000')
tot = sum(tri[n] * c for n, c in nb.items()); dire(tot < 900000, 'Triangles au total', f'{tot} pour {sum(len(K[n]["pieces"]) * c for n, c in nb.items())} MeshParts issues de {sum(len(x["pieces"]) for x in K.values())} meshes différents')
import prairie, re
pr = prairie.Prairie({k: D[k] for k in ('h', 'eau', 'm')}, L, K); cap = []; vert = []
for x, z, a in ((0, 172, 0), (0, 40, 0), (146, 5, 90), (-126, -106, 90), (0, -160, 180), (64, -40, 0), (-60, 100, -40), (-196, 52, -90)):      # champ de vision de 70°, portée 420 studs
    t = np.radians(a); d = np.array([-np.sin(t), -np.cos(t)]); s = 0; oeil = (x, float(sol(x, z)) + 8, z); vu_ = lambda r, D_: D_ < 25 or r @ d / D_ > np.cos(np.radians(52))
    for p in L:
        r = np.array([p['p'][0] - x, p['p'][2] - z]); D_ = np.hypot(*r)
        if D_ < 1200 and vu_(r, D_): s += tri[p['o']] * (1 if D_ < 250 else .5 if D_ < 500 else .25)
    q = [(np.array([c[1][0] - x, c[1][2] - z]), c[0]) for _, c in pr.autour(oeil)]; g = sum(tri[n] for r, n in q if vu_(r, np.hypot(*r))); vert.append((int(g), len(q))); cap.append(int(s) + int(g))
dire(max(cap) < 500000, 'Triangles dans le champ de vision, herbe comprise', f'jusqu’à {max(cap)} (estimation sur {len(cap)} points de vue, niveaux de détail supposés à 50 % puis 25 %)')
lu = open(Path(__file__).resolve().parent / 'roblox/Nature.client.luau').read(); reg = tuple(int(v) for v in re.search(r'CASE, PRES, LOIN = (\d+), (\d+), (\d+)', lu).groups()); plus = [n for n in tri if n.startswith(('Gazon', 'Foret_')) and tri[n] > 1500]
dire(max(v for v, _ in vert) < 150000 and reg == (prairie.CASE, prairie.PRES, prairie.LOIN) and not plus and all(list(K[n]['pieces']) == ['Plantes'] for n in tri if n.startswith(('Gazon', 'Foret_'))), 'Prairie légère', f'jusqu’à {max(v for v, _ in vert)} triangles d’herbe dans le champ, {max(n for _, n in vert)} carrés, une seule image de {Image.open(glb.TEX / "Plantes_couleur.png").size[0]} px, aucune transparence')
# 6 bis. pentes : la roche nue doit être habillée de vrais rochers
nu = (m == ROCHE) & (D['z_ilot'] == 0) & (h > -1) & (np.abs(X) < 285) & (np.abs(Z) < 300); C_ = np.full(h.shape, -99.)
for p in L:
    if not p['o'].startswith(('Paroi', 'Falaise', 'Affleur', 'Rocher')): continue
    q = K[p['o']]['pieces']['Roche']; e = np.broadcast_to(np.array(p.get('e', 1.), float), 3); a_ = np.array(q['t']) * e / 2; c = np.array(q['c']) * e; t = np.radians(p['r']); w = slice(max(0, int(I(p['p'][2])) - 24), int(I(p['p'][2])) + 25), slice(max(0, int(I(p['p'][0])) - 24), int(I(p['p'][0])) + 25); dx, dz = X[w] - p['p'][0], Z[w] - p['p'][2]
    k = (((dx * np.cos(t) - dz * np.sin(t)) - c[0]) / a_[0])**4 + (((dx * np.sin(t) + dz * np.cos(t)) - c[2]) / a_[2])**4 < .8; C_[w] = np.where(k, np.maximum(C_[w], p['p'][1] + c[1] + a_[1] * .8), C_[w])
part = float((nu & (C_ > h + .3)).sum() / nu.sum()); dire(part > .8, 'Pentes habillées de rochers', f'{part:.0%} de la roche nue disparaît sous {sum(nb[n] for n in nb if n.startswith(("Paroi", "Falaise", "Affleur")))} modèles posés')
# 7. l'eau : portée par la roche, et légère à dessiner
import kit
class Capte:
    def add(s, V, *_, **k): s.V = V
vide = []
for p in L:
    if p['o'] not in kit.CHUTES: continue
    c_ = Capte(); q = kit.CHUTES[p['o']]; kit.chute_eau(c_, q); V = c_.V.reshape(q['rangs'] + 2, -1, 3)[:, [0, -1]]; a = np.radians(p['r'])     # bord arrière gauche et droit de la chute
    for x, y, z in V.reshape(-1, 3): vide.append((round(p['p'][1] + y - float(sol(p['p'][0] + x * np.cos(a) + z * np.sin(a), p['p'][2] - x * np.sin(a) + z * np.cos(a))), 1), p['o'], round(float(y), 1), 'gauche' if x < 0 else 'droite'))
dire(max(vide)[0] < 1, 'Cascades portées par la roche', f'{sum(v_[0] < 0 for v_ in vide)}/{len(vide)} points du bord arrière enfoncés ; le moins enfoncé : {max(vide)}')
lx = json.load(open(B / 'lieux.json')); surf = lambda k: np.mean(np.interp(np.linspace(0, 1, 200), *np.array(k).T)**2); par = {}
for v_ in lx['vie']:
    q = lx['effets'].get(v_['style'])
    if q: c_ = par.setdefault(tuple(np.round(np.array(v_['p'])[[0, 2]])), [0, 0, 0]); viv = q['debit'] * np.mean(q['duree']); c_[0] += q['debit']; c_[1] += viv; c_[2] += viv * surf(q['taille']) * v_['ech']**2
dire(all(c_[0] <= 25 and c_[1] <= 25 for c_ in par.values()), 'Effets d’eau légers', ' ; '.join(f'{c_[0]:.0f} particules/s, {c_[1]:.0f} à l’écran, {c_[2]:.0f} studs² de transparence' for c_ in par.values()))
# une feuille n'a qu'une face visible dans Roblox : il faut que ce soit celle du dessus
b_ = (Path(__file__).resolve().parent.parent / 'map/KitIlesDuPhare.glb').read_bytes(); n_ = int.from_bytes(b_[12:16], 'little'); J_ = json.loads(b_[20:20 + n_]); b_ = b_[28 + n_:]
def lire_(i): a_ = J_['accessors'][i]; v_ = J_['bufferViews'][a_['bufferView']]; return np.frombuffer(b_, {5126: 'f4', 5125: 'u4', 5123: 'u2'}[a_['componentType']], a_['count'] * {'SCALAR': 1, 'VEC3': 3}[a_['type']], v_.get('byteOffset', 0) + a_.get('byteOffset', 0)).reshape(-1, {'SCALAR': 1, 'VEC3': 3}[a_['type']])
haut_ = {}
for m_ in J_['meshes']:
    nom_ = m_['name'].split('__')[0]
    if nom_ in ('Fougere', 'Grandes_Feuilles', 'Trefles', 'Marguerites', 'Coquelicots', 'Fleurs_Roses', 'Fleurs_Jaunes', 'Fleurs_Bleues'): p_ = m_['primitives'][0]; P_ = lire_(p_['attributes']['POSITION'])[lire_(p_['indices']).reshape(-1, 3)]; y_ = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0])[:, 1]; haut_[nom_] = y_[y_ > 0].sum() / np.abs(y_).sum()
pire_ = min(haut_, key=haut_.get); dire(len(haut_) == 8 and haut_[pire_] > .8, 'Plantes visibles du dessus', f'au moins {haut_[pire_]:.0%} de la surface des feuilles et des pétales (« {pire_} »)')
t = {p.stem: Image.open(p).size for p in glb.TEX.glob('*.png')}; dire(max(max(s) for s in t.values()) <= 1024, 'Textures', f'{len(t)} images, {max(max(s) for s in t.values())} px au maximum')
bord = []
for p in glb.TEX.glob('*_couleur.png'):
    a = np.asarray(Image.open(p).convert('RGB'), float)
    if p.stem[:-8] in ('Peinture', 'Plantes', 'Feuillage', 'Palmes', 'Ecume', 'Brume'): continue      # palettes et images découpées : jamais répétées
    j = max(np.abs(a[0] - a[-1]).mean(), np.abs(a[:, 0] - a[:, -1]).mean()); i = max(np.abs(np.diff(a, axis=0)).mean(), np.abs(np.diff(a, axis=1)).mean()); bord.append((j / i, p.stem[:-8]))
dire(max(bord)[0] < 2, 'Textures raccordables', f'saut aux bords ×{max(bord)[0]:.2f} au pire par rapport au grain normal (« {max(bord)[1]} »)')
print('TOUT EST BON' if all(bilan) else 'À CORRIGER'); sys.exit(not all(bilan))
