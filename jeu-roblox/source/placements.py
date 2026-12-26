"""QUI VA OÙ. Les lieux importants sont placés à la main ; la végétation est semée selon des règles
(biome, pente, distance aux chemins, couloir de vue vers le phare laissé libre)."""
import numpy as np, json, sys
from plan import *

VERTS = [(222, 240, 130), (204, 232, 128), (244, 246, 138), (212, 236, 150)]; SOMBRES = [(182, 226, 158), (168, 214, 154), (202, 236, 152)]
CERISIER = [(255, 176, 206), (255, 194, 218), (250, 160, 196)]; AUTOMNE = [(236, 178, 78), (226, 142, 66), (214, 186, 84)]; GIVRE = [(206, 236, 248), (226, 244, 252)]
vers = lambda dx, dz: float(np.degrees(np.arctan2(-dx, -dz)))          # lacet pour que la façade (-Z) regarde (dx, dz)

class Lieu:
    def __init__(s, h, eau, z, m, pente): s.h, s.eau, s.z, s.m, s.pente = h, eau, z, m, pente; s.L = []; s.r = np.random.default_rng(GRAINE); s.occ = []
    def i(s, x, zz): return int(np.clip((zz + MONDE) // PAS, 0, N - 1)), int(np.clip((x + MONDE) // PAS, 0, N - 1))
    def sol(s, x, zz):
        a, b = (np.array([zz, x]) + MONDE) / PAS - .5; i, j = int(a), int(b); u, v = a - i, b - j; h = s.h; return float((h[i, j] * (1 - v) + h[i, j + 1] * v) * (1 - u) + (h[i + 1, j] * (1 - v) + h[i + 1, j + 1] * v) * u)
    def pose(s, nom, x, z, y=None, yaw=0., ech=1., teinte=None, dy=0., pris=0., **k):
        """y=None : posé sur le terrain (l'Assembleur recale la hauteur dans Studio)."""
        d = dict(o=nom, p=[round(float(x), 2), round(float(s.sol(x, z) + dy if y is None else y), 2), round(float(z), 2)], r=round(float(yaw) % 360, 1)); 
        if y is None: d['s'] = round(float(dy), 2)
        if not (np.isscalar(ech) and ech == 1): d['e'] = np.round(np.broadcast_to(ech, 3), 3).tolist() if not np.isscalar(ech) else round(float(ech), 3)
        if teinte is not None: d['t'] = [int(v) for v in teinte]
        d.update(k); s.L.append(d)
        if pris: s.occ.append((x, z, pris))
        return d
    def libre(s, x, z, r): return all((x - a)**2 + (z - b)**2 > (r + c)**2 for a, b, c in s.occ)

def chemin_points(nom, pas, dec=0.):
    c = courbe(CHEMINS[nom][1]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]; t = np.arange(pas * .5 + dec, d[-1], pas); x, z = np.interp(t, d, c[:, 0]), np.interp(t, d, c[:, 1]); g = np.gradient(c[:, :2], axis=0); a, b = np.interp(t, d, g[:, 0]), np.interp(t, d, g[:, 1]); n = np.hypot(a, b); return np.c_[x, z, a / n, b / n]

def lieux(s):
    P = s.pose; rad = np.radians
    # --- repères
    P('Phare', 0, -190, 41.4, 180, pris=20, zone='Phare'); x, z = REPERES['Moulin']; P('Moulin', x, z, 15, -90, pris=21, zone='Moulin'); P('Moulin_Ailes', x + 12.2, z, 41, -90, tourne=1)
    x, z = REPERES['ArbreGeant']; P('Arbre_Geant', x, z, dy=-.6, yaw=vers(1, .35), pris=18, teinte=(214, 242, 134)); x, z = REPERES['Arche']; P('Arche_Ruine', x, z, 17.6, vers(8, -26), pris=16); x, z = REPERES['Voilier']; P('Voilier', x, z, -2.3, 0, pris=26)
    P('Portail', 1.5, 141, dy=-.3, yaw=0, pris=18)
    # --- place centrale
    P('Fontaine', 0, 0, 10, pris=12)
    for a, n in ((112, 'Etal_Rouge'), (66, 'Etal_Bleu'), (-112, 'Etal_Vert'), (-66, 'Etal_Violet')): x, z = np.sin(rad(a)) * 33, np.cos(rad(a)) * 33; P(n, x, z, 10, vers(-x, 26 - z), pris=8)       # tournés vers l'entrée : on voit les auvents en arrivant
    for a in (14, 49, 84, -14, -49, -84): P('Mat_Fanions', np.sin(rad(a)) * 41, np.cos(rad(a)) * 41, 10, pris=2)
    for a, l in ((0, 28), (31.5, 35), (66.5, 35), (-31.5, 35), (-66.5, 35)): r = 41 * np.cos(rad(l / 2)); P('Guirlande', np.sin(rad(a)) * r, np.cos(rad(a)) * r, 23.2, a, ech=(2 * 41 * np.sin(rad(l / 2)) / 24, 1, 1))
    for a in (35, 150, 210, 325): x, z = np.sin(rad(a)) * 24, np.cos(rad(a)) * 20; P('Banc', x, z, 10, vers(-x, -z), pris=4)
    for a in (30, 122, 148, 168, 192, 212, 238, 330): x, z = np.sin(rad(a)) * 37.5, np.cos(rad(a)) * 37.5; P('Pot_Fleurs' if a in (30, 168, 192, 330) else 'Lanterne', x, z, 10, vers(-x, -z) + 90, pris=2)
    P('Puits', -24, -38, 10, 30, pris=5)
    for n, x, z, y, r in BATIMENTS:
        if n == 'Moulin': continue
        cx, cz = (0, 0) if x < 100 else ((112, 0) if x < 140 else (136, -30)); yaw = vers(cx - x, cz - z); P(n, x, z, y, yaw, pris=r + 1)
        t = rad(yaw); f = np.array([-np.sin(t), -np.cos(t)]); g = np.array([f[1], -f[0]]); P('Tonneau', *(np.array([x, z]) + f * 8.5 + g * 7.4), yaw=20, pris=2); P('Pot_Fleurs', *(np.array([x, z]) + f * 10.5 - g * 6), pris=2)
    # --- parcelles rondes, portail tourné vers l'allée
    for k, (x, z, y) in enumerate(PARCELLES):
        g = 180 if z > 0 else 0
        for i in range(7): P('Cloture_Ronde', x, z, y, g + 22.5 + 45 * i)
        d = -1 if z > 0 else 1; P('Lanterne', x + 9.5, z + d * 19.5, yaw=90); P('Caisse', x - 11, z - d * 7, y, 12); P('Caisse', x - 7.4, z - d * 9.6, y, 38, ech=.8); P('Tonneau', x - 12.6, z - d * 2.6, y); s.occ.append((x, z, RAYON_PARCELLE + 3))
    P('Panneau', -46, 9, yaw=80, pris=3); P('Panneau', 47, 9, yaw=-60, pris=3); P('Panneau', -10, 47, yaw=10, pris=3); P('Panneau', 14, 100, yaw=-10, pris=3)
    # --- port
    for x in (168, 184, 200): P('Ponton', x, 5, 4.9, 90)
    P('Barque', 188, 17.5, -.7, 72); P('Barque', 176, -8, -.7, 110); P('Barque', 158, 40, dy=.1, yaw=35, ech=1.05, pris=6)
    for x, z, n, e in ((150, 18, 'Caisse', 1), (153.6, 16, 'Caisse', .85), (151.4, 21.6, 'Tonneau', 1), (148, -9, 'Tonneau', 1), (145.4, -7, 'Tonneau', .9), (154, -14, 'Caisse', 1.1), (198, 7.6, 'Tonneau', .8), (182, 2.4, 'Caisse', .7)): P(n, x, z, None if x < 160 else 4.9, s.r.uniform(0, 90), e, pris=2 if x < 160 else 0)
    P('Etal_Bleu', 128, 21, 5, vers(-.2, -1), pris=8); P('Etal_Rouge', 128, -16, 5, vers(.1, 1), pris=8); P('Mat_Fanions', 160, 13, dy=-.1, pris=2); P('Mat_Fanions', 160, -3, dy=-.1, pris=2); P('Guirlande', 160, 5, s.sol(160, 5) + 13.2, 90, ech=(16 / 24, 1, 1))
    # --- ponts et eau vive
    P('Pont_Pierre', 64.5, -79, 10.8, vers(3, -34)); P('Pont_Pierre', 138, -79, 10.8, 0); P('Pont_Casse', 157, 130.6, 16.2, vers(1, .5)); P('Cascade', 2, -110, 8, 180, eau=1); P('Nuage_Ecume', 2, -107.5, 7.9, 0); P('Cascade_Basse', 189, -73, 0, -90, eau=1); P('Nuage_Ecume', 191, -73, -.1, 90, ech=(1.3, 1, 1))
    for a in np.linspace(0, 360, 13)[:-1]:
        x, z = 0 + np.cos(rad(a)) * 27, -92 + np.sin(rad(a)) * 15
        if a in (30, 120, 180, 330): P('Nenuphars', x, z, 8.02, a * 3)
    # --- parvis du phare, belvédères
    for x in (-19, 19): P('Banc', x, -170, 41.5, 180 + (x > 0) * 24 - (x < 0) * 24 + 180, pris=4); P('Lanterne', x * .74, -167, 41.5, 90, pris=2); P('Pot_Fleurs', x * .5, -170.5, 41.5, pris=2)
    P('Banc', -16, 170, yaw=180 + 160, pris=4); P('Banc', 17, 168, yaw=180 + 200, pris=4); P('Coffre', 152, 118, yaw=120, pris=3); P('Banc', 146, 137, yaw=vers(1, .6) + 180, pris=4)
    # --- ruines : colonnade en arc, murs, cristaux
    for i, a in enumerate((200, 228, 256, 284, 312)): x, z = 142 + np.cos(rad(a)) * 27, -134 + np.sin(rad(a)) * 27; P('Colonne' if i in (0, 2, 3) else 'Colonne_Cassee', x, z, dy=-.3, yaw=a, pris=4) if s.z['chemin'][s.i(x, z)] > 3 else None
    P('Mur_Ruine', 172, -130, dy=-.6, yaw=-80, pris=12); P('Mur_Ruine', 112, -146, dy=-.6, yaw=96, pris=12); P('Cristal', 160, -150, dy=-.3, pris=5); P('Colonne_Cassee', 124, -126, dy=-.3, yaw=60, pris=4); P('Coffre', 163, -122, yaw=70, pris=3)
    # --- forêt et crique
    P('Cristal', -192, -158, dy=-.3, yaw=40, ech=1.2, pris=6); P('Coffre', -186, -150, yaw=-60, pris=3); P('Coffre', -146, 141, yaw=-40, pris=3); P('Barque', -128, 146, dy=.15, yaw=140, pris=6)
    # --- lanternes le long des chemins, d'un côté puis de l'autre
    for nom, pas in (('Arrivee', 30), ('Allee', 36), ('Port', 30), ('Foret', 34), ('Ruines', 34), ('BoucleEst', 40), ('Colline', 44), ('Crique', 44)):
        for k, (x, z, a, b) in enumerate(chemin_points(nom, pas)):
            c = (CHEMINS[nom][0] / 2 + 2.4) * (1 if k % 2 else -1); x, z = x - b * c, z + a * c
            if s.libre(x, z, 2) and np.hypot(x, z) > 45 and s.z['douce'][s.i(x, z)] > 5 and s.z['chemin'][s.i(x, z)] > .6: P('Lanterne', x, z, yaw=vers(a, b) + (0 if c > 0 else 180), dy=-.1, pris=2)

def semis(s):
    r = s.r; G2, G3 = bruit(46, 21), bruit(20, 22); 
    def semer(noms, n, dmin, ok, ech=(.85, 1.2), teintes=None, dy=-.15, marge=5., pris=None, pente=.75, zone=(-250, 250, -255, 205)):
        """Tirage au hasard avec distance minimale (« Poisson ») : ni grille, ni paquets accidentels. La lèvre de la cascade reste dégagée."""
        pts = []; c = 0
        for _ in range(n * 40):
            if c >= n: break
            x, z = r.uniform(zone[0], zone[1]), r.uniform(zone[2], zone[3]); q = s.i(x, z)
            if s.pente[q] > pente or s.z['chemin'][q] < marge or s.eau[q] > s.h[q] or not ok(x, z, q) or (abs(x - 1.5) < 22 and -140 < z < -114.5) or any((x - a)**2 + (z - b)**2 < dmin**2 for a, b in pts) or not s.libre(x, z, pris if pris is not None else 1.): continue
            nom = noms[r.integers(len(noms))]; e = r.uniform(*ech); s.pose(nom, x, z, yaw=r.uniform(0, 360), ech=e, dy=dy, teinte=None if teintes is None else teintes[r.integers(len(teintes))]); pts.append((x, z)); c += 1
            if pris: s.occ.append((x, z, pris))
        return c
    vue = lambda x, z: abs(x) < 24 and -165 < z < 176                 # couloir de vue : du point d'arrivée au phare
    bassin = lambda x, z: abs(x) < 52 and -125 < z < -42                # la cascade reste visible depuis la place
    herbe = lambda x, z, q: s.m[q] == HERBE and s.z['d'][q] > 14; foret = lambda x, z, q: s.m[q] == FORET and s.z['d'][q] > 8; sable = lambda x, z, q: s.m[q] == SABLE and s.h[q] > 2.6 and s.z['d'][q] > 4 and s.z['douce'][q] > 20; ruines = lambda x, z, q=None: x > 78 and z < -92
    C = {}
    C['sapins'] = semer(['Sapin', 'Sapin', 'Sapin_Petit', 'Arbre_Haut'], 78, 11.5, lambda x, z, q: foret(x, z, q) and not vue(x, z), (.8, 1.3), SOMBRES, pris=3.2)
    C['arbres_foret'] = semer(['Arbre_Rond', 'Arbre_Large'], 16, 24, lambda x, z, q: foret(x, z, q) and not vue(x, z), (.95, 1.3), SOMBRES, pris=5)
    C['cerisiers'] = semer(['Arbre_Rond', 'Arbre_Large'], 9, 15, lambda x, z, q: herbe(x, z, q) and not bassin(x, z) and 50 < np.hypot(x, z) < 88 and abs(x) > 26 and x < 75, (.8, 1.), CERISIER, pris=4.5)
    C['automne'] = semer(['Arbre_Rond', 'Arbre_Large', 'Arbre_Haut'], 16, 13, lambda x, z, q: herbe(x, z, q) and ruines(x, z), (.85, 1.15), AUTOMNE, pris=3.4, marge=4)
    C['arbres'] = semer(['Arbre_Rond', 'Arbre_Rond', 'Arbre_Large', 'Arbre_Haut'], 52, 15, lambda x, z, q: herbe(x, z, q) and not ruines(x, z) and not vue(x, z) and not bassin(x, z) and np.hypot(x, z) > 62 and G2[q] > -.35, (.8, 1.2), VERTS, pris=4.6)
    C['palmiers'] = semer(['Palmier'], 24, 13, sable, (.8, 1.2), None, dy=-.4, pris=3, pente=.6)
    C['rochers'] = semer(['Rocher_A', 'Rocher_B', 'Rocher_C', 'Rocher_Plat'], 60, 14, lambda x, z, q: s.h[q] > 1 and not vue(x, z) and np.hypot(x, z) > 50, (.6, 1.25), None, dy=-.35, pris=3, pente=1.6)
    C['buissons'] = semer(['Buisson', 'Buisson_Haut'], 95, 7, lambda x, z, q: (herbe(x, z, q) or foret(x, z, q)) and G3[q] > -.1 and np.hypot(x, z) > 48, (.75, 1.25), VERTS + SOMBRES[:1], marge=2.6, pris=2)
    C['fleurs'] = semer(['Fleurs_Roses', 'Fleurs_Jaunes', 'Fleurs_Bleues'], 120, 4.5, lambda x, z, q: herbe(x, z, q) and G3[q] > .15 and s.z['chemin'][q] < 16 and np.hypot(x, z) > 45, (.9, 1.3), None, marge=1.2, pris=.8)
    C['herbes'] = semer(['Herbe_Haute'], 210, 4, lambda x, z, q: herbe(x, z, q) or foret(x, z, q), (.8, 1.3), VERTS, marge=1., pris=.4)
    C['fougeres'] = semer(['Fougere'], 80, 5, foret, (.9, 1.5), SOMBRES, marge=1.4, pris=.8)
    C['champignons'] = semer(['Champignon'], 16, 14, foret, (.6, 1.5), None, marge=2, pris=2); C['souches'] = semer(['Souche'], 7, 18, foret, (.9, 1.3), None, marge=2, pris=1.6)
    C['roseaux'] = 0
    for _ in range(4000):                                          # au bord de l'eau douce
        if C['roseaux'] >= 26: break
        x, z = r.uniform(-45, 170), r.uniform(-118, -58); q = s.i(x, z)
        if -.5 < s.z['douce'][q] < 2.5 and s.h[q] < 9.2 and s.z['chemin'][q] > 4 and s.libre(x, z, 3): s.pose('Roseaux', x, z, 7.4, r.uniform(0, 360), r.uniform(.8, 1.15), pris=3); C['roseaux'] += 1
    # falaises : de gros rochers cassent la ligne de côte au nord
    k = 0
    for _ in range(3000):
        if k >= 15: break
        x, z = r.uniform(-250, 210), r.uniform(-262, -40); q = s.i(x, z)
        if abs(s.z['d'][q]) < 5 and s.z['falaise'][q] > .5 and s.libre(x, z, 15) and abs(z + 73) > 22: s.pose('Falaise', x, z, r.uniform(-3, -1), r.uniform(0, 360), r.uniform(.7, 1.15), pris=13); k += 1
    C['falaises'] = k
    # îlots lointains : une promesse par biome
    for nom, noms, n, T, dy in (('Neige', ['Sapin', 'Sapin_Petit'], 16, GIVRE, -.2), ('Sakura', ['Arbre_Large', 'Arbre_Rond'], 14, CERISIER, -.2), ('Volcan', ['Rocher_A', 'Rocher_B', 'Cristal'], 9, None, -.4), ('Desert', ['Palmier', 'Rocher_B', 'Colonne_Cassee', 'Colonne'], 11, None, -.4)):
        x, z, R, _ = ILOTS[nom]; C[nom] = semer(noms, n, 13, lambda a, b, q: s.h[q] > 3 and np.hypot(a - x, b - z) < R - 14, (1., 1.5), T, dy, 0, 4, 1.1, (x - R, x + R, z - R, z + R))
    x, z, R, _ = ILOTS['Volcan']; au_volcan = [d for d in s.L if np.hypot(d['p'][0] - x, d['p'][2] - z) < R]
    for d in au_volcan:                                             # le cratère reste nu : un rocher tombé près du sommet descend au pied
        if np.hypot(d['p'][0] - x, d['p'][2] - z) > 30: continue
        for a in np.arange(0, 360, 10) + 200:
            u, v = x + np.cos(np.radians(a)) * 72, z + np.sin(np.radians(a)) * 72
            if s.pente[s.i(u, v)] < 1.1 and all(e is d or np.hypot(e['p'][0] - u, e['p'][2] - v) > 13 for e in au_volcan): d['p'] = [round(float(u), 2), round(float(s.sol(u, v) + d['s']), 2), round(float(v), 2)]; break
    return C

ROCS = dict(Paroi_A=(20, 16.5, 11, 2.7), Paroi_B=(13, 22, 9, 2.7), Paroi_C=(16.5, 9.2, 10, 2.9), Falaise=(28, 26, 15, 5.6), Affleurement=(12.6, 4.6, 8, 1.8), Rocher_A=(7.2, 5.3, 7, .9))      # largeur, hauteur, profondeur, part enterrée
INTERDITS = ((-6.5, 10.5, -140, -98), (177, 199, -86, -61), (147, 167, 119, 143))                   # les deux chutes et le pont cassé : (x0, x1, z0, z1)
def pentes(s):
    """Habille les pentes raides de vraies roches : on tire un point de roche nue, on y pose un modèle à la taille de la pente, face au vide,
    et on recommence jusqu'à ce que tout soit couvert. Six modèles suffisent : tournés, étirés, chevauchés, ils ne se répètent pas à l'œil."""
    r = np.random.default_rng(77); hg = nd.gaussian_filter(s.h, 2.5); gz, gx = np.gradient(hg, PAS); reste = (s.m == ROCHE) & (s.z['ilot'] == 0) & (s.h > -1.5) & (np.abs(X) < 285) & (np.abs(Z) < 300); Q = np.argwhere(reste); n = 0
    gene = [(d['p'][0], d['p'][2], 4. if d['o'].startswith(('Arbre', 'Sapin', 'Palmier')) else 3.) for d in s.L if d['o'].startswith(('Arbre', 'Sapin', 'Palmier', 'Colonne', 'Lanterne', 'Banc', 'Coffre', 'Phare', 'Arche', 'Mur'))]
    for i, j in Q[r.permutation(len(Q))]:
        if not reste[i, j]: continue
        g = np.array([gx[i, j], gz[i, j]]); g = g / max(np.hypot(*g), 1e-6); x, z = X[i, j], Z[i, j]                          # g : vers le haut de la pente
        T = np.arange(-16, 17, 2.); P_ = np.array([s.sol(x + g[0] * t, z + g[1] * t) for t in T]); raide = np.clip(np.diff(P_) / 2 - .7, 0, 3) * (np.abs(T[:-1] + 1) < 13); t0 = float(np.clip((raide * (T[:-1] + 1)).sum() / max(raide.sum(), 1e-6), -8, 8)); x, z = x + g[0] * t0, z + g[1] * t0
        P_ = np.array([s.sol(x + g[0] * t, z + g[1] * t) for t in T]); haut, bas = P_[8:14].max(), max(P_[3:9].min(), -3.5); H = haut - bas; hors = True
        essais = (['Falaise', 'Paroi_B'] if H > 17 else ['Paroi_A', 'Paroi_B'] if H > 10.5 else ['Paroi_C', 'Paroi_A'] if H > 5.5 else ['Affleurement', 'Paroi_C']); r.shuffle(essais); essais += ['Paroi_B', 'Paroi_B', 'Rocher_A'] if H > 9 else ['Affleurement', 'Rocher_A']
        for k, nom in enumerate(essais):
            la, ho, pr, en = ROCS[nom]; ey = float(np.clip((H + 2.6) / ho, .6, 1.8)); eh = float(np.clip(ey, .7, 1.25)) * (r.uniform(.9, 1.08) if k < 3 else .7); a = vers(-g[0], -g[1]) + r.normal(0, 8); t = np.radians(a); u, v = np.array([np.cos(t), -np.sin(t)]), np.array([np.sin(t), np.cos(t)])
            c0 = np.array([x, z]) + g * pr * eh * .06; coins = [c0 + u * la * eh * q * .25 + v * pr * eh * w * .46 for q in (-2, -1, 0, 1, 2) for w in (-1, 0, 1)]
            if any(x0 < c[0] < x1 and z0 < c[1] < z1 for c in coins for x0, x1, z0, z1 in INTERDITS) or min(s.z['chemin'][s.i(*c)] for c in coins) < 1. or any(np.hypot(c0[0] - a_, c0[1] - b_) < c_ + la * eh * .32 for a_, b_, c_ in gene) or not s.libre(*c0, pr * eh * .3): continue
            y = min(haut + r.uniform(.2, 1.6) - (ho - en) * ey, bas + en * ey - .8); w = slice(max(0, i - 24), i + 25), slice(max(0, j - 24), j + 25); dx, dz = X[w] - c0[0], Z[w] - c0[1]
            neuf = (((dx * u[0] + dz * u[1]) / (la * eh * .46))**4 + ((dx * v[0] + dz * v[1]) / (pr * eh * .46))**4 < 1) & (s.h[w] < y + (ho - en) * ey * .9)
            if not (neuf & reste[w]).sum() * PAS**2 > (24 if k < 3 else 10): continue
            s.pose(nom, *c0, y, a, (eh * r.uniform(.96, 1.06), ey, eh * r.uniform(.96, 1.1))); reste[w] &= ~neuf; n += 1; hors = False; break
        if hors: reste[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = False
    return n

def tapis(s):
    """Les petites plantes : massifs d'une même espèce (la nature pousse en taches), affleurements dans les prés, et variété parmi les hautes herbes."""
    r = np.random.default_rng(78); C = dict(massifs=0, affleurements=0); s.L = [d for d in s.L if not (d['o'].startswith('Arbre_') and np.hypot(d['p'][0] + 189, d['p'][2] - 11) < 6)]      # la vue sur le moulin reste libre
    for d in s.L:                                                    # une partie des hautes herbes laisse la place à d'autres espèces
        if d['o'] != 'Herbe_Haute': continue
        q = s.i(d['p'][0], d['p'][2]); d.pop('t', None); noms = ('Herbe_Haute', 'Fougere', 'Grandes_Feuilles', 'Trefles') if s.m[q] == FORET else ('Herbe_Haute', 'Herbe_Haute', 'Marguerites', 'Trefles', 'Grandes_Feuilles', 'Coquelicots', 'Lavande'); d['o'] = noms[r.integers(len(noms))]
    for d in s.L:
        if d['o'] == 'Fougere': d.pop('t', None)
    def ok(x, z, marge=1.6, sols=(HERBE, FORET)): q = s.i(x, z); return s.m[q] in sols and s.z['chemin'][q] > marge and s.pente[q] < .85 and s.eau[q] < s.h[q] and s.libre(x, z, .6)
    for nom, x, z, R, nb in (('Lavande', -196, 26, 13, 16), ('Lavande', -196, -24, 12, 14), ('Coquelicots', -26, 128, 13, 15), ('Coquelicots', 34, 78, 14, 15), ('Marguerites', 20, 118, 13, 15), ('Marguerites', -60, 62, 14, 14), ('Fleurs_Bleues', 88, 62, 13, 13), ('Fleurs_Roses', 40, -56, 11, 11),
                             ('Coquelicots', 118, 112, 12, 12), ('Lavande', 26, 58, 9, 9), ('Fougere', -30, -112, 10, 10), ('Fougere', 34, -112, 10, 10), ('Fougere', -150, -108, 15, 16), ('Grandes_Feuilles', -34, -84, 10, 9), ('Grandes_Feuilles', 44, -98, 9, 8), ('Marguerites', 150, -104, 10, 10), ('Trefles', -40, 40, 12, 12), ('Trefles', 84, -40, 11, 10)):
        P = []
        for _ in range(nb * 30):
            if len(P) >= nb: break
            a, q = r.uniform(0, 6.283), R * np.sqrt(r.random()); u, v = x + np.cos(a) * q, z + np.sin(a) * q * .75
            if ok(u, v) and all((u - b)**2 + (v - c)**2 > 4.4 for b, c in P): P.append((u, v)); s.pose(nom, u, v, yaw=r.uniform(0, 360), ech=r.uniform(.9, 1.35), dy=-.05); C['massifs'] += 1
    for _ in range(3000):                                            # des dos de pierre affleurent dans les prés en pente
        if C['affleurements'] >= 26: break
        x, z = r.uniform(-240, 200), r.uniform(-230, 190); q = s.i(x, z)
        if s.m[q] in (HERBE, FORET) and .12 < s.pente[q] < .9 and s.z['chemin'][q] > 9 and s.eau[q] < s.h[q] and s.libre(x, z, 7) and np.hypot(x, z) > 60 and not (abs(x) < 20 and -150 < z < 150):
            g = np.array([s.sol(x + 3, z) - s.sol(x - 3, z), s.sol(x, z + 3) - s.sol(x, z - 3)]); s.pose('Affleurement' if r.random() < .6 else 'Rocher_Plat', x, z, yaw=vers(-g[0], -g[1]) + r.normal(0, 14), ech=r.uniform(.65, 1.1), dy=-.5, pris=6); C['affleurements'] += 1
    for x, z, y, a, e in ((172, -130, 0, -80, 1.), (112, -146, 0, 96, 1.)):                          # du lierre sur les murs en ruine
        t = np.radians(a)
        for k in (-4.4, 1.2): s.pose('Lierre', x + k * np.cos(t) - np.sin(t) * 1.15, z - k * np.sin(t) - np.cos(t) * 1.15, s.sol(x, z) + 7.2, a, e)
    return C

def eau_vive(s):
    """Posé en dernier, pour ne rien déplacer : l'écume des rives et les rochers qui tiennent la cascade."""
    import rives
    for n, (_, (x, y, z), phase) in rives.toutes().items(): s.pose(n, x, z, y, vague=phase)
    for n, x, z, y, r, e in (('Rocher_A', -6.4, -117.6, 37.6, 20, .8), ('Rocher_B', 10.6, -118.2, 37.4, 130, .62), ('Rocher_C', -5.2, -115.2, 36.6, 70, 1.), ('Rocher_B', -9.2, -109.6, 6.2, 200, .72), ('Rocher_A', 13.2, -109, 6.4, 75, .85), ('Rocher_C', -12.6, -105.4, 6.9, 10, 1.1), ('Rocher_Plat', 16.4, -103.6, 7.1, 40, .8), ('Rocher_A', 185.6, -62.4, 6, 40, .9), ('Rocher_B', 186, -84, 4.4, 110, .75), ('Rocher_C', 190.4, -61.8, -.2, 200, 1.2), ('Rocher_A', 190.6, -84.6, -1, 300, .8)): s.pose(n, x, z, y, r, e)
def tout():
    h, eau, z = relief(); m, p = matieres(h, eau, z); s = Lieu(h, eau, z, m, p); lieux(s); C = semis(s); C['pentes'] = pentes(s); C.update(tapis(s)); eau_vive(s); return s, C
# Les effets d'eau, en nombres simples : le constructeur Roblox et les aperçus Blender lisent les mêmes. Peu de particules, courtes, et coupées de loin.
EFFETS = dict(
    ronds=dict(image='Ecume', taille=[[0, 7], [1, 21]], transp=[[0, 1], [.18, .25], [.6, .5], [1, 1]], duree=[2.2, 2.8], debit=1.2, vitesse=[.01, .02], ecart=0, acc=[0, 0, 0], frein=0, tourne=6, plat=True, portee=220),
    eclats=dict(image='Brume', taille=[[0, .9], [1, 2.6]], transp=[[0, 1], [.15, .1], [.6, .3], [1, 1]], duree=[.45, .75], debit=11, vitesse=[9, 15], ecart=28, acc=[0, -30, 0], frein=0, tourne=40, plat=False, portee=170),
    embruns=dict(image='Brume', taille=[[0, 5], [1, 11]], transp=[[0, 1], [.25, .8], [1, 1]], duree=[2.4, 3.2], debit=2.2, vitesse=[2, 4], ecart=30, acc=[0, .3, 0], frein=.4, tourne=8, plat=False, portee=240))
def lieux_jeu(s):
    """Point d'arrivée, zones étiquetées, parcelles et effets, pour le constructeur Roblox."""
    z = lambda n, x, zz, a, b: dict(nom=n, c=[x, zz], t=[a, b]); x, zz, y = APPARITION; P = s.L; feu = [d for d in P if d['o'].startswith('Maison')]; vie = []
    for d in feu:                                                  # sommet de chaque cheminée
        t = np.radians(d['r']); c = (4.5, 20.8, 2.6) if d['o'] == 'Maison_A' else (4.6, 22.2, 1.5); X, Y, Z_ = c; vie.append(dict(style='fumee', p=[round(float(d['p'][0] + X * np.cos(t) + Z_ * np.sin(t)), 2), round(d['p'][1] + Y, 2), round(float(d['p'][2] - X * np.sin(t) + Z_ * np.cos(t)), 2)], t=[1, .4, 1]))
    for x, y, z_, lac, e in ((2, 8, -108.4, 0, 1.), (190.6, 0, -73, 90, .7)):  # au pied des deux chutes : ronds, éclats, embruns
        for st, dy, t in (('ronds', .32, (9, .1, 2)), ('eclats', .6, (12, .4, 1.6)), ('embruns', 1.4, (11, .6, 3))): vie.append(dict(style=st, p=[x, round(y + dy, 2), z_], t=[round(v * (e if i != 1 else 1), 2) for i, v in enumerate(t)], r=lac, ech=e))
    vie += [dict(style='lucioles', p=[a, round(s.sol(a, b) + 6, 2), b], t=[44, 9, 44]) for a, b in ((-150, -110), (-186, -150), (-110, -100), (-140, -176))]
    return dict(effets=EFFETS, apparition=[x, round(s.sol(x, zz), 2), zz], parcelles=[list(p) for p in PARCELLES], vie=vie, zones=[z('Arrivee', 0, 158, 110, 80), z('Place', 0, 0, 96, 96), z('Parcelles', -146, 0, 150, 116), z('Port', 166, 6, 116, 120), z('Foret', -140, -140, 170, 150), z('Ruines', 136, -140, 110, 90), z('Phare', 0, -186, 100, 84), z('Crique', -128, 126, 80, 60)])
def teintes(): import glb; return {m: list(c) for m, (_, c) in glb.TEINTES.items()}
if __name__ == '__main__':
    from collections import Counter
    s, C = tout(); F = json.load(open(sys.argv[1])); T = {n: sum(p['tri'] for p in v['pieces'].values()) for n, v in F.items()}; k = Counter(d['o'] for d in s.L); tri = {n: T[n] * c for n, c in k.items()}
    ecrit = lambda f, o: open(f, 'w').write(json.dumps(o, ensure_ascii=False, separators=(',', ':'))); ecrit(sys.argv[2] + '/placements.json', s.L); ecrit(sys.argv[2] + '/lieux.json', lieux_jeu(s)); ecrit(sys.argv[2] + '/donnees.json', dict(kit=F, placements=s.L, teintes=teintes(), voiles=__import__('kit').voiles()))
    print('semis', C); print(f"{len(s.L)} objets, {sum(len(F[n]['pieces']) * c for n, c in k.items())} MeshParts, {sum(tri.values())} triangles ; plus lourds :", sorted(tri.items(), key=lambda t: -t[1])[:6])
