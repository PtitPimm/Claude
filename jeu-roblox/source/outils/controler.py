#!/usr/bin/env python3
"""Contrôles automatiques de la map (à partir du JSON écrit par exporter.luau).
usage : python3 controler.py map.json
Mesure ce qui est mesurable hors Studio ; ne remplace pas un vrai test en jeu."""
import json, sys, math, collections
import numpy as np

P = [p for p in json.load(open(sys.argv[1]))]
VIS = [p for p in P if p['t'] < 1 and '/Limites/' not in p['c'] and '/Zones/' not in p['c']]
ok = True
def dire(titre, bon, detail=''):
    global ok
    ok &= bool(bon)
    print(('✅' if bon else '❌'), titre, detail)

for p in P:
    f = np.array(p['f']); p['o'] = f[:3]; p['R'] = f[3:].reshape(3, 3); s = np.array(p['s'])
    e = np.abs(p['R']) @ (s / 2); p['lo'], p['hi'] = p['o'] - e, p['o'] + e
    p['droit'] = np.all((np.abs(p['R']) < 1e-4) | (np.abs(p['R']) > 1 - 1e-4))

# 1. Budget -----------------------------------------------------------------
tri = 12 * len(VIS)
print(f"Pièces visibles : {len(VIS)}   Triangles (12 par bloc) : {tri}")
print("  avec ombre :", sum(p['omb'] for p in VIS), " avec collision :", sum(p['sol'] for p in VIS),
      " transparentes :", sum(p['t'] > 0 for p in VIS), " lumières :", sum('lampe' in p for p in VIS))
for k, v in collections.Counter('/'.join(p['c'].split('/')[1:2]) for p in VIS).most_common(): print(f"    {v:5d} {k}")
dire("Triangles sous 500 000 (repère communautaire mobile)", tri < 500_000, str(tri))
dire("Tout est ancré", all(p['anc'] for p in P))
dire("CanTouch coupé partout sauf le point d'apparition", {p['n'] for p in P if p['tou']} <= {'SpawnLocation'})
dire("Un seul type de matière + néon", {p['mat'] for p in P} <= {'Plastic', 'Neon'})
neon = [p for p in VIS if p['neon']]
print("  pièces néon :", len(neon))

# 2. SLIM : étendue de chaque modèle racine ---------------------------------
par = collections.defaultdict(list)
for p in VIS:
    if p.get('slim'):
        c = p['c'].split('/'); i = c.index(p['slim']); par['/'.join(c[:i + 1])].append(p)
gros = []
for k, l in par.items():
    d = np.max([p['hi'] for p in l], 0) - np.min([p['lo'] for p in l], 0)
    if max(d) > 64: gros.append((k.split('/', 1)[1], d.round(1).tolist()))
dire(f"{len(par)} modèles SLIM, tous ≤ 64 studs", not gros, str(gros[:6]))

# 3. Faces coplanaires visibles (scintillement) ------------------------------
A = [p for p in VIS if p['droit'] and '/Mer/Mer' not in p['c']]
LO = np.array([p['lo'] for p in A]); HI = np.array([p['hi'] for p in A])
TOUT = [p for p in VIS if p['t'] == 0]
TLO = np.array([p['lo'] for p in TOUT]); THI = np.array([p['hi'] for p in TOUT])
def cache(pt):
    for j in np.nonzero(np.all((TLO < pt) & (THI > pt), 1))[0]:
        q = TOUT[j]; l = q['R'].T @ (pt - q['o'])
        if np.all(np.abs(l) < np.array(q['s']) / 2 - 1e-3): return True
    return False
conf = []
for i in range(len(A)):
    ov = np.minimum(HI[i], HI[i + 1:]) - np.maximum(LO[i], LO[i + 1:])
    for ax in range(3):
        a2 = [a for a in range(3) if a != ax]
        touche = np.all(ov[:, a2] > 0.05, 1) & (ov[:, ax] > -1e-3)
        for cote, M in ((-1, LO), (1, HI)):
            for j in np.nonzero(touche & (np.abs(M[i + 1:, ax] - M[i, ax]) < 5e-5))[0]:
                j2 = i + 1 + j
                a, b = np.maximum(LO[i], LO[j2]), np.minimum(HI[i], HI[j2])
                vu = False
                for fx in (.2, .5, .8):
                    for fy in (.2, .5, .8):
                        pt = np.zeros(3); pt[a2[0]] = a[a2[0]] + (b - a)[a2[0]] * fx; pt[a2[1]] = a[a2[1]] + (b - a)[a2[1]] * fy
                        pt[ax] = M[i, ax] + cote * 0.02
                        if not cache(pt): vu = True; break
                    if vu: break
                if vu and not (ax == 1 and cote == -1): conf.append((A[i], A[j2], 'xyz'[ax], cote))
c = collections.Counter(tuple(sorted(('/'.join(x['c'].split('/')[-2:]), '/'.join(y['c'].split('/')[-2:])))) + (ax,) for x, y, ax, _ in conf)
dire("Aucune paire de faces coplanaires visibles", not conf, str(len(conf)))
for k, v in c.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 14): print("     ", v, k)

# 4. Marche : recherche de chemin depuis le point d'apparition ---------------
N = 560; H = N // 2   # colonnes de 1 stud
cols = collections.defaultdict(list)
for p in P:
    if not p['sol'] or p['n'] == 'Mer' or '/Limites/' in p['c']: continue
    x0, x1 = math.floor(p['lo'][0]), math.ceil(p['hi'][0]); z0, z1 = math.floor(p['lo'][2]), math.ceil(p['hi'][2])
    gx, gz = np.meshgrid(np.arange(x0, x1) + .5, np.arange(z0, z1) + .5, indexing='ij')
    if p['droit'] or abs(p['R'][1, 1]) > .999:
        dx, dz = gx - p['o'][0], gz - p['o'][2]; R = p['R']; s = np.array(p['s']) / 2
        if abs(p['R'][1, 1]) > .999: l0, l2, sa, sb = R[0, 0] * dx + R[2, 0] * dz, R[0, 2] * dx + R[2, 2] * dz, s[0], s[2]; m = (np.abs(l0) <= sa) & (np.abs(l2) <= sb)
        else: m = np.ones_like(gx, bool)
    else: m = np.ones_like(gx, bool)
    for a, b in zip(gx[m], gz[m]): cols[(math.floor(a), math.floor(b))].append((p['lo'][1], p['hi'][1]))
sol = {}
for k, l in cols.items():
    l.sort(); t = []
    for lo, hi in l:
        if t and lo <= t[-1][1] + .3: t[-1][1] = max(t[-1][1], hi)
        else: t.append([lo, hi])
    sol[k] = [t[i][1] for i in range(len(t)) if i == len(t) - 1 or t[i + 1][0] - t[i][1] >= 5.2]
def explorer(saut):
    d = min(sol[(0, 160)], key=lambda y: abs(y - 17)); vus = {(0, 160, d): 0}; f = collections.deque(vus)
    while f:
        n = f.popleft(); x, z, y = n
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for h in sol.get((x + dx, z + dz), ()):
                if h - y <= saut and y - h < 60:
                    m = (x + dx, z + dz, h)
                    if m not in vus: vus[m] = vus[n] + 1; f.append(m)
    return vus
BUTS = {'Fontaine (place)': (0, -22), 'Parcelle 3': (-182, 30), 'Moulin': (-198, 4), 'Port': (150, 0), 'Bout de la jetée sud': (228, 52), 'Pont du voilier': (214, 14),
        'Forêt, campement': (-112, -132), 'Pin géant': (-154, -108), 'Ruines, Grande Arche': (146, -126), 'Ruines hautes': (120, -184), 'Phare, porte': (0, -170),
        'Crique, coffre': (-144, 146), 'Pont interrompu': (166, 128)}
marche, saute = explorer(2.05), explorer(6.3)  # 6,3 : marge sous le saut de 7,2
print("Trajets à pied sans sauter, à 16 studs/s :")
rate = []
for nom, (x, z) in BUTS.items():
    t = [v for (a, b, y), v in marche.items() if abs(a - x) <= 2 and abs(b - z) <= 2]
    if t: print(f"    {nom:24s} {min(t):4d} studs (grille)  ≈ {min(t) / 16:4.0f} s")
    else:
        rate.append(nom); t = [v for (a, b, y), v in saute.items() if abs(a - x) <= 2 and abs(b - z) <= 2]; print(f"    {nom:24s} inaccessible à pied ; en sautant : {'oui' if t else 'NON'}")
dire("Tous les lieux accessibles à pied, sans saut obligatoire", not rate, str(rate))
# pièges : endroits où l'on descend et d'où l'on ne remonte pas en sautant
def remonte():
    inv = collections.defaultdict(list)
    for (x, z, y) in saute:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for h in sol.get((x + dx, z + dz), ()):
                if h - y <= 6.3 and y - h < 60: inv[(x + dx, z + dz, h)].append((x, z, y))
    d = next(iter(saute)); ok_ = {d}; f = [d]
    while f:
        for m in inv[f.pop()]:
            if m not in ok_: ok_.add(m); f.append(m)
    return [n for n in saute if n not in ok_]
pieges = [n for n in remonte()]
dire("Aucun trou sans issue (en sautant)", len(pieges) < 1, f"{len(pieges)} cases {pieges[:5]}")

# 5. Vue : le phare depuis l'arrivée -----------------------------------------
OP = [p for p in VIS if p['t'] < .5]
OO = np.array([p['o'] for p in OP]); OR = np.array([p['R'] for p in OP]); OS = np.array([p['s'] for p in OP]) / 2
def libre(a, b, sauf):
    d = b - a
    oa = np.einsum('nji,nj->ni', OR, a - OO); od = np.einsum('nji,j->ni', OR, d); od = np.where(np.abs(od) < 1e-9, 1e-9, od)
    t1, t2 = (-OS - oa) / od, (OS - oa) / od
    tn, tf = np.minimum(t1, t2).max(1), np.maximum(t1, t2).min(1)
    for i in np.nonzero((tn < tf) & (tf > 0) & (tn < .999))[0]:
        if sauf not in OP[i]['c']: return OP[i]['c']
    return None
def vue(nom, oeil, cible, hauteurs, sauf, demi):
    n = v = 0; bl = collections.Counter()
    for y in hauteurs:
        for dx in (-demi, 0, demi):
            r = libre(np.array(oeil, float), np.array([cible[0] + dx, y, cible[1]], float), sauf); n += 1
            if r: bl['/'.join(r.split('/')[-2:])] += 1
            else: v += 1
    return v / n, bl.most_common(3)
print("Visibilité des repères (part des points visibles) :")
res = {}
for nom, oeil in {'caméra, point d\'apparition': (0, 25.5, 173), 'yeux du joueur, apparition': (0, 21.4, 160), 'haut des marches': (0, 20.5, 126), 'place, côté sud': (0, 13, 40), 'entrée de la forêt': (-62, 13, -60), 'pont des ruines': (62, 14, -70)}.items():
    f, bl = vue(nom, oeil, (0, -184), range(48, 104, 6), '/Phare/', 5); res[nom] = f; print(f"    phare   depuis {nom:30s} {f:4.0%} {bl}")
for nom, oeil, c_, hs, sauf in (('moulin', (-50, 13, 0), (-212, 0), range(16, 40, 4), '/Moulin'), ('voilier', (60, 13, 0), (214, 18), range(16, 44, 4), '/Voilier'),
                               ('pin géant', (-62, 13, -60), (-164, -124), range(36, 64, 4), '/PinGeant'), ('Grande Arche', (92, 17, -108), (160, -132), range(30, 44, 3), '/GrandeArche')):
    f, bl = vue(nom, oeil, c_, hs, sauf, 3); res[nom] = f; print(f"    {nom:12s} depuis l'entrée du quartier {f:4.0%} {bl}")
bords = [(44 * math.cos(math.radians(a)), 13, 44 * math.sin(math.radians(a))) for a in range(0, 360, 15)]
place = {}
for nom, c_, hs, sauf in (('phare', (0, -184), range(48, 104, 6), '/Phare/'), ('moulin', (-212, 0), range(16, 40, 4), '/Moulin'), ('voilier', (214, 18), range(16, 44, 4), '/Voilier'),
                          ('pin géant', (-164, -124), range(36, 64, 4), '/PinGeant'), ('Grande Arche', (160, -132), range(30, 44, 3), '/GrandeArche')):
    place[nom] = max(vue(nom, b, c_, hs, sauf, 3)[0] for b in bords)
print("    depuis le meilleur point du bord de la place :", {k: f"{v:.0%}" for k, v in place.items()})
dire("Le phare est entièrement visible au point d'apparition", res["caméra, point d'apparition"] == 1 and res["yeux du joueur, apparition"] == 1)
dire("Chaque quartier montre son repère dès l'entrée (≥ 50 %)", all(res[k] >= .5 for k in ('moulin', 'voilier', 'pin géant', 'Grande Arche')))

# 6. Objets distincts qui s'interpénètrent -----------------------------------
def objet(p):
    c_ = p['c'].split('/')
    if c_[1] in ('Escaliers', 'Ponts'): return '/'.join(c_[1:3])
    if c_[1] == 'Quartiers': return '/'.join(c_[2:5 if c_[2] == 'Place' and c_[3] == 'Boutiques' else 4])
    if c_[1] == 'Decor': return None
Bq = [p for p in VIS if p['droit'] and objet(p)]
bl, bh, bo = np.array([p['lo'] for p in Bq]), np.array([p['hi'] for p in Bq]), [objet(p) for p in Bq]
choc = collections.Counter()
for i in range(len(Bq)):
    for j in np.nonzero(np.all(np.minimum(bh[i], bh[i + 1:]) - np.maximum(bl[i], bl[i + 1:]) > .15, 1))[0]:
        if bo[i] != bo[i + 1 + j]: choc[tuple(sorted((bo[i] + ':' + Bq[i]['n'], bo[i + 1 + j] + ':' + Bq[i + 1 + j]['n'])))] += 1
dire("Aucun objet distinct n'en traverse un autre", not choc, str(choc.most_common(12)))
# objets enfoncés ou flottants : le bas de chaque lanterne, étal, banc… doit toucher le sol
MASQUE = collections.defaultdict(list)
for p in P:
    if p['c'].split('/')[1] in ('Terrain',) and p['droit'] and p['n'].startswith('Sol'):
        for x in range(math.floor(p['lo'][0]), math.ceil(p['hi'][0])):
            for z in range(math.floor(p['lo'][2]), math.ceil(p['hi'][2])): MASQUE[(x, z)].append(p['hi'][1])
flot = []
for p in VIS:
    if p['n'] in ('Socle', 'Mat', 'Tronc', 'Dalle', 'Tige', 'Pied', 'Base', 'Estrade', 'Poteau') and p['c'].split('/')[1] in ('Decor', 'Quartiers'):
        g = MASQUE.get((math.floor(p['o'][0]), math.floor(p['o'][2])))
        if g and p['n'] in ('Socle', 'Tige', 'Base', 'Estrade', 'Poteau') and abs(p['lo'][1] - g[0]) > .35 and p['lo'][1] - g[0] < 6: flot.append((p['c'], round(float(p['lo'][1] - g[0]), 2)))
dire("Socles et poteaux posés au niveau du sol", not flot, str(flot[:8]))
print('\nRÉSULTAT :', 'tout est bon' if ok else 'des points à corriger')
sys.exit(0 if ok else 1)
