"""LE PLAN DE L'ÎLE. Toutes les décisions sont ici ; changer un chiffre puis relancer `python tout.py`.
Unités : studs (1 stud = 28 cm). Nord = -Z, Est = +X, Y = hauteur, mer = 0."""
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

GRAINE = 11
PAS = 2                    # finesse du calcul ; les voxels Roblox font 4 studs
MONDE = 1536               # demi-côté de la mer
N = 2 * MONDE // PAS
AX = (np.arange(N) + .5) * PAS - MONDE
X, Z = np.meshgrid(AX, AX)                       # tableaux [ligne = z, colonne = x]

COTE = [(-60, -238), (0, -248), (60, -240), (122, -226), (178, -192), (200, -142), (192, -96), (184, -60), (176, 0), (176, 70), (186, 110),
        (172, 152), (126, 180), (62, 194), (0, 200), (-60, 194), (-100, 184), (-108, 150), (-128, 134), (-164, 128), (-206, 100),
        (-230, 56), (-242, 0), (-230, -56), (-212, -104), (-204, -152), (-178, -196), (-122, -226)]

# Chemins : (x, z, hauteur). Des courbes douces ; le terrain vient épouser la hauteur voulue, donc aucun escalier.
CHEMINS = {
    'Arrivee':    (14, [(0, 176, 22), (0, 152, 21.5), (5, 128, 17.5), (-5, 102, 13), (3, 74, 10.5), (0, 40, 10)]),
    'Allee':      (11, [(-38, 0, 10), (-70, 4, 10), (-104, -4, 10.3), (-140, 4, 10.6), (-172, -2, 11), (-190, 0, 12)]),
    'Port':       (12, [(38, 0, 10), (66, 5, 9.5), (92, 0, 7.5), (114, 3, 5.2), (146, 5, 4.5)]),
    'Foret':      (9, [(-28, -28, 10), (-56, -46, 10.5), (-74, -76, 12), (-98, -96, 14.5), (-126, -106, 17), (-148, -130, 20), (-146, -160, 25), (-122, -184, 31), (-90, -190, 37), (-60, -186, 41), (-26, -182, 41.5)]),
    'Ruines':     (9, [(28, -28, 10), (52, -46, 10.5), (63, -62, 11), (66, -96, 11), (84, -112, 14), (112, -116, 16), (138, -126, 17.5), (146, -152, 22), (128, -180, 29), (98, -194, 36), (68, -190, 41), (26, -184, 41.5)]),
    'BoucleOuest': (8, [(-62, 4, 10), (-68, -26, 10), (-68, -62, 11)]),
    'BoucleEst':  (8, [(134, -30, 5), (138, -48, 8), (138, -62, 11), (138, -96, 11.5), (130, -114, 16.5)]),
    'Crique':     (5, [(-4, 104, 13), (-40, 96, 10.5), (-84, 92, 10), (-112, 102, 8), (-126, 120, 4.5), (-138, 138, 2.4)]),
    'Colline':    (5, [(4, 106, 13), (46, 92, 10.5), (88, 98, 12), (112, 116, 16), (134, 128, 17), (156, 130, 16.5)]),
    'Plage':      (6, [(148, 30, 4.5), (152, 62, 5), (136, 86, 9), (100, 100, 13)]),
}
PLACE = (0, 0, 42, 10)                            # x, z, rayon, hauteur
PARVIS = (0, -186, 26, 41.5)                      # devant le phare
PARCELLES = [(-94, 37, 10.2), (-138, 37, 10.6), (-182, 37, 11), (-94, -37, 10.2), (-138, -37, 10.6), (-182, -37, 11)]
RAYON_PARCELLE = 18
BATIMENTS = [('Maison_B', -54, 29, 10, 11), ('Maison_A', 58, 34, 10, 12), ('Maison_A', 64, -20, 10, 12), ('Maison_B', 112, 37, 5.6, 11), ('Maison_A', 162, -32, 5, 12), ('Moulin', -212, 0, 15, 12)]   # objet, x, z, hauteur du sol, rayon aplani
RIVIERE = [(20, -90, 0), (40, -84, 0), (64, -79, 0), (100, -75, 0), (138, -79, 0), (170, -72, 0), (204, -68, 0)]
NIVEAU_RIVIERE, NIVEAU_SOURCE = 8, 40
APPARITION = (0, 162, 22)
REPERES = dict(Phare=(0, -190), Moulin=(-212, 0), Voilier=(218, 6), ArbreGeant=(-170, -120), Arche=(142, -139))
ILOTS = dict(Volcan=(470, -420, 92, 96), Neige=(-430, -470, 96, 84), Sakura=(-560, 60, 84, 40), Desert=(500, 190, 80, 34))
ROCHERS_MER = [(236, -170, 12, 30), (252, -146, 8, 17), (-246, -170, 13, 34), (-262, -140, 7, 15), (84, -282, 11, 26), (-92, -276, 9, 20), (214, 172, 9, 14), (-186, 176, 8, 13)]

def lissage(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def bruit(echelle, graine, n=N):
    """Bruit doux : `echelle` = taille des bosses en studs. Valeurs ~ -1..1."""
    r = np.random.default_rng(GRAINE * 1000 + graine); m = int(np.ceil(2 * MONDE / echelle)) + 4
    a = r.standard_normal((m, m)); c = (AX + MONDE) / echelle + 1.5
    return nd.map_coordinates(a, np.meshgrid(c, c, indexing='ij'), order=3).astype(np.float32) * .9

def courbe(pts, ferme=False, pas=1.5):
    """Catmull-Rom : passe par tous les points, sans angle."""
    p = np.array(pts, float); p = np.vstack([p[-1:], p, p[:2]]) if ferme else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); s = []
    for a, b, c, d in zip(p[:-3], p[1:-2], p[2:-1], p[3:]):
        t = np.linspace(0, 1, max(3, int(np.linalg.norm(c[:2] - b[:2]) / pas)), endpoint=False)[:, None]
        s.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.vstack(s + ([] if ferme else [p[-2:-1]]))

def dist_courbe(c, maxi):
    """Distance de chaque case à la courbe, et hauteur du point le plus proche."""
    i = np.flatnonzero(((X > c[:, 0].min() - maxi) & (X < c[:, 0].max() + maxi) & (Z > c[:, 1].min() - maxi) & (Z < c[:, 1].max() + maxi)).ravel())
    d, k = cKDTree(c[:, :2]).query(np.c_[X.ravel()[i], Z.ravel()[i]], distance_upper_bound=maxi, workers=-1)
    D = np.full(N * N, np.inf, np.float32); H = np.zeros(N * N, np.float32); ok = np.isfinite(d); D[i[ok]] = d[ok]; H[i[ok]] = c[k[ok], 2]
    return D.reshape(N, N), H.reshape(N, N)

def ellipse(cx, cz, rx, rz, flou, warp=None):
    """1 au centre, 0 dehors ; `flou` = largeur du talus en studs ; bord ondulé par `warp`."""
    dx, dz = X - cx, Z - cz; q = np.hypot(dx / rx, dz / rz); d = (1 - q) * min(rx, rz) + (0 if warp is None else warp); return lissage(0, flou, d)

def smax(a, b, k=3.):
    h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)

def relief():
    """Renvoie un dictionnaire de cartes : hauteur, eau, chemins, zones."""
    from matplotlib.path import Path
    g1, g2, g3 = bruit(70, 1), bruit(28, 2), bruit(12, 3)
    pts = courbe([(x, z, 0) for x, z in COTE], True)[:, :2]; xo, zo = X + g2 * 4 + g3 * 1.5, Z + bruit(28, 4) * 4 + g3 * 1.5
    b = (np.abs(X) < 300) & (np.abs(Z) < 320); dedans = np.zeros((N, N), bool); dedans[b] = Path(pts).contains_points(np.c_[xo[b], zo[b]])
    d = (nd.distance_transform_edt(dedans) - nd.distance_transform_edt(~dedans)).astype(np.float32) * PAS
    ang = np.arctan2(Z, X)
    # falaises au nord et au nord-ouest/nord-est ; plages ailleurs
    fal = np.clip(lissage(-20, -80, Z) + lissage(-110, -190, X) * lissage(60, 10, Z) * .6 + .55 * lissage(120, 170, X) * lissage(90, 120, Z), 0, 1)
    port = ellipse(150, 8, 50, 70, 16)
    fal *= 1 - port
    plage = np.interp(d, [-200, -90, -34, -8, 0, 12, 30, 52], [-30, -24, -10, -2.5, .6, 2.6, 7, 10])
    rocher = np.interp(d, [-200, -90, -30, -6, 0, 5, 12, 40], [-30, -24, -13, -7, 1, 7.5, 9.5, 10])
    h = plage * (1 - fal) + rocher * fal
    terre = lissage(8, 40, d)
    h = h + terre * (g1 * 1.1 + g2 * .5)
    # reliefs : plateaux aux bords ondulés
    w = g2 * 5 + g3 * 1.5
    def plateau(h, cx, cz, rx, rz, haut, flou, ondule=0): return np.where(d > -30, smax(h, h + (haut + ondule * g2 - h) * ellipse(cx, cz, rx, rz, flou, w), .1), h)
    h = plateau(h, 0, 158, 60, 42, 22, 30)                       # belvédère d'arrivée
    h = plateau(h, -140, -126, 74, 66, 17, 30, 1.6)              # forêt basse
    h = plateau(h, -132, -182, 74, 46, 28, 30, 1.6)              # forêt haute
    h = plateau(h, 138, -128, 64, 50, 16.5, 26, 1)               # ruines basses
    h = plateau(h, 126, -186, 72, 40, 27, 28, 1)                 # ruines hautes
    h = plateau(h, 0, -182, 86, 70, 41, 15, .4)                  # cap du phare : bords francs
    h = plateau(h, 126, 126, 48, 34, 17, 26)                     # colline du pont interrompu
    h = plateau(h, -210, 0, 30, 30, 15, 20)                      # butte du moulin
    q = lissage(0, 26, d + g3 * 2); h = np.where(d > 0, h * (q * fal + (1 - fal)) + np.minimum(h, 9) * (1 - q) * fal, h)
    h = np.where(port > 0, h * (1 - port) + np.minimum(4.5, np.interp(d, [-30, -4, 4, 10], [-10, -3, 3.4, 4.5])) * port, h)
    # aplats : place, parvis, parcelles
    zones = dict(d=d, falaise=fal)
    def aplat(h, cx, cz, r, y, flou): k = lissage(r + flou, r, np.hypot(X - cx, Z - cz)); return h * (1 - k) + y * k
    h = aplat(h, *PLACE[:2], PLACE[2] + 4, PLACE[3], 16); h = aplat(h, *PARVIS[:2], PARVIS[2], PARVIS[3], 12)
    for x, z, y in PARCELLES: h = aplat(h, x, z, RAYON_PARCELLE + 3, y, 9)
    for _, x, z, y, r in BATIMENTS: h = aplat(h, x, z, r, y, 9)
    # chemins : du plus discret au plus large
    dch = np.full((N, N), np.inf, np.float32); bord = np.full((N, N), np.inf, np.float32)
    for nom in reversed(list(CHEMINS)):
        L, p = CHEMINS[nom]; D, H = dist_courbe(courbe(p), 40); k = lissage(L / 2 + 13, L / 2 + 1, D); h = h * (1 - k) + H * k
        bord = np.minimum(bord, D - L / 2)
    zones['chemin'] = bord                                       # < 0 : sur un chemin
    # eau douce : source, lèvre de la cascade, bassin, rivière
    eau = np.where(d < 22, 0., -999.).astype(np.float32)          # niveau de l'eau par case
    src = np.minimum(np.hypot((X - 0) / 15, (Z + 143) / 11) - 1, np.where((Z > -146) & (Z < -100), np.abs(X + g3 * .6) / 5.5 - 1, 9)) * 8
    bas = (np.hypot((X + w * .25) / 36, (Z + 92 + g3) / 22) - 1) * 22; D, _ = dist_courbe(courbe(RIVIERE), 40); riv = D - 7.5 - g3 * .8
    lev = 1 - lissage(-104, -112, Z)                             # le cap tombe à pic derrière le bassin
    k = lissage(8, 0, src) * (Z < -112); h = np.where(k > 0, h * (1 - k) + np.minimum(h, np.interp(src, [-6, -2, 0, 3], [36, 37.5, 39.6, 41])) * k, h)
    eau = np.where((src < 2) & (Z < -116), NIVEAU_SOURCE, eau)
    u = np.abs(X - 2); est = 3 * lissage(4, 7, X - 2); k = lissage(30, 17, u) * lissage(-115.2 + est, -117.6 + est, Z) * lissage(-146, -139, Z)      # la roche porte la lèvre et l'encadre : l'eau ne pend jamais dans le vide
    h = h * (1 - k) + np.maximum(h, np.interp(u, [4.4, 7.2, 15], [37, 41, 41.5])) * k
    k = lissage(174, 178, X) * lissage(189, 186, X)                                                        # petite chute : un seuil de roche tient la rivière de chaque côté
    h = h * (1 - k) + np.maximum(h, np.interp(np.abs(Z + 73), [8.4, 10.5, 15, 19], [-99, 9.5, 9.5, -99])) * k
    eau = np.where((u < 7.4) & (Z > -146) & (Z < -116), NIVEAU_SOURCE, np.where(Z < -116, np.where((u >= 7.4) & (Z > -124), np.where(eau == NIVEAU_SOURCE, -999., eau), eau), eau))                    # et l'eau remplit tout le creux, jusqu'à la roche
    dou = np.minimum(bas, riv); k = lissage(9, 1, dou) * (Z > -114) * lissage(1, 6, d); lit = np.interp(dou, [-20, -6, -1.5, 1, 4], [.5, 2.5, 6, 8.6, 10])
    lit = np.where((X > 150) & (dou < 0), np.maximum(lit, 7 * lissage(14, 8, d)), lit)      # seuil rocheux : la rivière tombe dans la mer
    h = np.where(k > 0, h * (1 - k) + np.where(dou < 1, lit, np.maximum(np.minimum(h, 10.4), lit)) * k, h)
    eau = np.where((dou < 3.5) & (Z > -116) & (d > 6), NIVEAU_RIVIERE, eau)
    zones.update(source=src, douce=dou)
    # petits rochers en mer et îlots lointains
    for x, z, r, y in ROCHERS_MER:
        q = np.hypot(X - x, Z - z) + g3 * r * .22 + g2 * r * .15; h = np.where(q < r * 2.2, np.maximum(h, np.interp(q, [0, r * .55, r * .95, r * 1.25, r * 2.2], [y, y * .82, y * .25, -4, -26])), h)
    zones['ilot'] = np.zeros((N, N), np.int8)
    for i, (nom, (x, z, r, y)) in enumerate(ILOTS.items(), 1):
        q = np.hypot(X - x, Z - z) + g1 * 9 + g2 * 5
        prof = dict(Volcan=([0, 10, 17, 26, 48, 70, r, r + 40], [y - 18, y - 17, y, y - 8, 40, 16, 0, -28]), Neige=([0, 14, 30, 52, 74, r, r + 40], [y, y - 14, 50, 22, 9, 0, -28]),
                    Sakura=([0, 20, 40, 60, r, r + 40], [y, y - 4, 20, 9, 0, -28]), Desert=([0, 16, 24, 40, 62, r, r + 40], [y, y - 1, 14, 9, 5, 0, -28]))[nom]
        hi = np.interp(q, *prof); m = q < r + 40; h = np.where(m, np.maximum(h, hi + (g2 * 2 if nom != 'Desert' else 0) * lissage(r, r - 30, q)), h); zones['ilot'][m & (q < r + 6)] = i
    zones['fleche'] = lissage(4, 0, np.hypot(X - 470, Z + 420) - 11)     # cratère
    h = nd.gaussian_filter(h, .8)
    return h.astype(np.float32), eau, zones

HERBE, SABLE, ROCHE, NEIGE, TERRE, LAVE, PAVES, FORET, BASALTE, GRES = 2, 6, 8, 10, 14, 15, 17, 19, 13, 11
def matieres(h, eau, z):
    """Matière de surface de chaque case (index Roblox)."""
    gz, gx = np.gradient(h, PAS); pente = np.hypot(gx, gz); g2, g3 = bruit(24, 7), bruit(9, 8); m = np.full(h.shape, HERBE, np.uint8)
    foret = ellipse(-136, -146, 92, 96, 10, g2 * 8) > .5; m[foret & (z['falaise'] >= 0)] = FORET
    m[(h < 3.4 + g2 * .7) & (z['ilot'] == 0)] = SABLE; m[(eau > h - .3)] = SABLE
    port = ellipse(150, 8, 46, 62, 10, g2 * 3) > .5; m[port] = SABLE
    m[(z['douce'] < 3 + g3) & (h < 11)] = SABLE
    m[(z['chemin'] < g3 * .9) & (h > 1)] = TERRE
    m[np.hypot(X - PLACE[0], Z - PLACE[1]) < PLACE[2] + g3 * 1.2] = PAVES; m[np.hypot(X - PARVIS[0], Z - PARVIS[1]) < PARVIS[2] - 3 + g3] = PAVES
    for x, zz, _ in PARCELLES: m[np.hypot(X - x, Z - zz) < RAYON_PARCELLE - 1.5 + g3 * .5] = TERRE
    ruine = (np.hypot(X - 140, Z + 132) < 24 + g2 * 5); m[ruine & (g3 > -.25)] = PAVES
    m[(pente > 1.05 + g3 * .12)] = ROCHE
    i = z['ilot']; q = i == 1; m[q] = np.where(h[q] < 5, SABLE, BASALTE); m[q & (np.hypot(X - 470, Z + 420) < 14)] = LAVE
    q = i == 2; m[q] = np.where(pente[q] > 1.5, ROCHE, np.where(h[q] < 4, SABLE, NEIGE)); q = i == 3; m[q] = np.where(h[q] < 4, SABLE, np.where(pente[q] > 1.1, ROCHE, HERBE))
    q = i == 4; m[q] = np.where(pente[q] > .9, GRES, SABLE)
    m[(h < 0) & (z['d'] < -30) & (i == 0)] = SABLE
    for x, zz, r, y in ROCHERS_MER: m[(np.hypot(X - x, Z - zz) < r * 1.6) & (h > -3)] = ROCHE; m[(np.hypot(X - x, Z - zz) < r * .7) & (h > y * .74) & (pente < 1.4)] = HERBE
    return m, pente

def nuances(m, h, eau, z, pente):
    """Adoucit les passages d'une matière à l'autre : un ourlet de terre au pied des roches, de l'humus en plaques dans l'herbe.
    Appliqué au terrain seulement, après le semis : aucun objet ne bouge."""
    m = m.copy(); g2, g3 = bruit(34, 31), bruit(8, 32); pied = nd.binary_dilation(m == ROCHE, iterations=3); q = (m == HERBE) & (z['ilot'] == 0) & (h > 3)
    m[q & pied & (g3 > .15)] = TERRE; m[q & (g2 + .35 * g3 > 1.45) & (z['chemin'] > 7) & (pente < .8)] = FORET; return m

if __name__ == '__main__':
    import time, sys; t = time.time(); h, eau, z = relief(); m, p = matieres(h, eau, z); print('relief', round(time.time() - t, 1), 's')
    from PIL import Image
    a = (np.abs(AX) < 300); s = np.ix_(a, a); COL = {2: (124, 190, 84), 6: (244, 218, 166), 8: (168, 156, 150), 10: (244, 248, 255), 14: (214, 168, 114), 15: (255, 110, 40), 17: (222, 206, 178), 19: (92, 138, 72), 13: (84, 78, 92), 11: (222, 160, 110)}
    c = np.zeros((*h.shape, 3)); 
    for k, v in COL.items(): c[m == k] = v
    gz, gx = np.gradient(h, PAS); c = c * np.clip(.92 - gx * .32 + gz * .1, .4, 1.25)[..., None]; e = eau > h; pr = np.clip((eau - h) / 14, 0, 1)[..., None]
    c = np.where(e[..., None], c * (1 - .45 - .5 * pr) + np.array([44, 168, 206]) * (.45 + .5 * pr), c); Image.fromarray(np.clip(c[s], 0, 255).astype(np.uint8)).resize((1200, 1200), 3).save(sys.argv[1])
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)[::2, ::2]).save(sys.argv[1].replace('.png', '_monde.png'))
