"""Montage du trailer : `python trailer_montage.py DOSSIER_IMAGES musique.wav Police-Bold.ttf Police-Semi.ttf sortie.mp4 [plan ...]`.
La vidéo a 60 images par seconde. Blender n'en calcule que 8 par seconde, avec leur profondeur (plus pour l'herbe et la cascade). Les autres sont déduites : on sait où est chaque point dans l'espace, donc où il
apparaît quand la caméra a bougé. La même opération mélange les images voisines, ce qui efface le grain."""
import sys, json, subprocess as sp, numpy as np, cv2, OpenEXR
from numba import njit, prange
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

IPS, CLE, SORTIE = 60, 24, (1920, 1080); FIN = 150             # images/s de la vidéo ; images/s des plans Blender ; images tenues après le dernier plan
TITRES = {'mer': "Cap sur l'île", 'place': 'Une place pour se retrouver', 'moulin': 'Six parcelles, un moulin', 'port': 'Un port au bord du monde', 'pre': 'Des prés en fleurs', 'foret': 'Une forêt profonde', 'ruines': 'Des ruines oubliées', 'cascade': 'Et tout là-haut, le phare'}
AILES = np.array([-199.8, 0., 41.])                                   # axe du moulin, repère Blender (x, -z, y)

def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - .055).astype(np.float32)
def courbe(L, t):
    """Valeur entre deux images, par une courbe douce (Catmull-Rom) : la caméra ne saccade pas à 60 images/s."""
    n = len(L) - 1; i = min(int(t), n - 1); u = t - i; p1, p2 = np.array(L[i], float), np.array(L[i + 1], float); p0 = np.array(L[i - 1], float) if i else 2 * p1 - p2; p3 = np.array(L[i + 2], float) if i + 2 <= n else 2 * p2 - p1
    return .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
def camera(p, i, W, H):
    b = lambda v: np.array([v[0], -v[2], v[1]]); o = b(courbe(p['oeil'], i)); f = b(courbe(p['cible'], i)) - o; f /= np.linalg.norm(f); d = np.cross(f, [0, 0, 1]); d /= np.linalg.norm(d); h = np.cross(d, f); return np.r_[o, d, h, f, float(courbe(p['focale'], i)) / 36 * max(W, H), W / 2, H / 2]
def tourner(x, y, z, a): return x, y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a)

@njit(cache=True, fastmath=True)
def _point(C, u, v, D, a):
    """Pixel et profondeur -> point du monde ; les ailes du moulin sont tournées de l'angle a."""
    x = (u - C[13]) / C[12] * D; y = -(v - C[14]) / C[12] * D; P0 = C[0] + C[3] * x + C[6] * y + C[9] * D; P1 = C[1] + C[4] * x + C[7] * y + C[10] * D; P2 = C[2] + C[5] * x + C[8] * y + C[11] * D
    if a != 0. and abs(P0 + 199.8) < 2.4 and P1 * P1 + (P2 - 41.) ** 2 < 420.: s, c = np.sin(a), np.cos(a); q = P2 - 41.; P1, P2 = P1 * c - q * s, P1 * s + q * c + 41.
    return P0, P1, P2
@njit(cache=True, fastmath=True)
def _pixel(C, P0, P1, P2): x, y, z = P0 - C[0], P1 - C[1], P2 - C[2]; Z = x * C[9] + y * C[10] + z * C[11]; k = C[12] / max(Z, 1e-3); return C[13] + (x * C[3] + y * C[4] + z * C[5]) * k, C[14] - (x * C[6] + y * C[7] + z * C[8]) * k, Z
@njit(cache=True, fastmath=True)
def projeter(D, CK, CT, a, out):
    """Profondeur de l'image clé, vue depuis la caméra voulue."""
    H, W = D.shape
    for i in range(H):
        for j in range(W):
            u, v, Z = _pixel(CT, *_point(CK, j + .5, i + .5, D[i, j], a))
            if Z < .5: continue
            u -= .5; v -= .5; j0, i0 = int(np.floor(u)), int(np.floor(v)); fu, fv = u - j0, v - i0
            for di in (0, 1):
                for dj in (0, 1):
                    if (fv if di else 1 - fv) * (fu if dj else 1 - fu) < .12: continue
                    p, q = i0 + di, j0 + dj
                    if 0 <= p < H and 0 <= q < W and Z < out[p, q]: out[p, q] = Z
@njit(cache=True, fastmath=True, parallel=True)
def chercher(DT, CT, CK, DK, a, mu, mv, ok, coin):
    """Pour chaque pixel voulu : où le lire dans l'image clé, et y voit-on bien le même objet ?"""
    H, W = DT.shape
    for i in prange(H):
        for j in range(W):
            u, v, Z = _pixel(CK, *_point(CT, j + .5, i + .5, DT[i, j], a)); u -= .5; v -= .5; mu[i, j] = u; mv[i, j] = v; ok[i, j] = 0.; coin[i, j] = min(1., max(.02, min(u, v, W - 1 - u, H - 1 - v) / 90.))      # coin : fondu au bord de l'image clé, sinon une couture se voit dans l'eau
            if -.5 <= u <= W - .5 and -.5 <= v <= H - .5:
                p, q = min(max(int(v + .5), 0), H - 1), min(max(int(u + .5), 0), W - 1); m = 1e9
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        x, y = min(max(p + di, 0), H - 1), min(max(q + dj, 0), W - 1); m = min(m, abs(DK[x, y] - Z) / Z)
                ok[i, j] = 0. if DK[p, q] < Z * .97 else min(1., max(0., (.03 - m) / .02))      # masqué par un premier plan : on n'y lit rien

@njit(cache=True, fastmath=True, parallel=True)
def reboucher(I, P, D, seuil=.3, R=8):
    """Pixels que l'on n'a vus nettement dans aucune image clé (fond découvert, bord d'une feuille) : repris des voisins sûrs, à la même distance."""
    H, W = D.shape; J = I.copy()
    for i in prange(H):
        for j in range(W):
            if P[i, j] >= seuil: continue
            a = b = c = s = 0.; loin = 0.; d = D[i, j]
            for r in range(1, R + 1):
                for x in range(max(0, i - r), min(H, i + r + 1)):
                    for y in range(max(0, j - r), min(W, j + r + 1)):
                        if max(abs(x - i), abs(y - j)) != r or P[x, y] < seuil or abs(D[x, y] - d) > .06 * d: continue
                        w = 1. / ((x - i) ** 2 + (y - j) ** 2); a += w * I[x, y, 0]; b += w * I[x, y, 1]; c += w * I[x, y, 2]; s += w
                if s > .8: break
            if s > 0: J[i, j, 0], J[i, j, 1], J[i, j, 2] = a / s, b / s, c / s
    return J

def nettete(I): return float(cv2.Laplacian(I.mean(2), cv2.CV_32F).std())
@njit(cache=True, parallel=True)
def octets(I, B, g):
    """0-1 -> 0-255 avec un grain invisible, qui évite les bandes dans le ciel."""
    H, W, _ = I.shape; R = np.empty((H, W, 3), np.uint8)
    for i in prange(H):
        for j in range(W):
            for c in range(3): R[i, j, c] = min(255., max(0., I[i, j, c] * 255. + B[(i + g * 37) & 255, (j + g * 91) & 255, c]))
    return R
GRAIN = np.random.default_rng(1).random((256, 256, 3), np.float32)

class Plan:
    def __init__(s, dossier, p, debut): s.d, s.p, s.debut = Path(dossier), p, debut; s.lire = lru_cache(12)(s._lire)
    def _lire(s, i):
        L = OpenEXR.File(str(s.d / f"{s.p['nom']}_{i:03d}.exr")).parts; c = {q.name().split('.')[-1]: next(iter(q.channels.values())).pixels for q in L}; D = np.minimum(np.nan_to_num(c['Depth'], nan=5000, posinf=5000), 5000).astype(np.float64); net = np.where(D > 1.04 * cv2.erode(D, np.ones((5, 5))), .03, 1.).astype(np.float32); return srgb(c['Combined'][..., :3].astype(np.float32)), D, camera(s.p, i, D.shape[1], D.shape[0]), net      # net : faible là où un premier plan déteint sur le fond
    def image(s, t, sauf=None, egal=True):
        n, pas = s.p['n'], s.p['pas']; r = 1.5 * pas; cles = [k for k in range(0, n + 1, pas) if abs(k - t) < r and k != sauf]; a = lambda i, j: -np.radians(14) * (j - i) / CLE     # angle des ailes entre deux images
        D0 = s.lire(cles[0])[1]; H, W = D0.shape; CT = camera(s.p, t, W, H)
        if t in cles: t = int(t); DT = s.lire(t)[1]
        else:
            DT = np.full((H, W), 1e9)
            for k in sorted(cles, key=lambda k: abs(k - t))[:2]: _, D, C, _ = s.lire(k); projeter(D, C, CT, a(k, t), DT)
            trou = DT > 1e8
            if trou.any(): e = np.where(trou, 0, DT).astype(np.float32); g = cv2.dilate(e, np.ones((5, 5))); DT = np.where(trou, np.where(g > 0, g, 5000), DT).astype(np.float64)
        som = np.zeros((H, W, 3), np.float32); pds = np.zeros((H, W), np.float32); mu, mv, ok, coin, vu = (np.zeros((H, W), np.float32) for _ in range(5))
        for k in cles:
            I, D, C, net = s.lire(k); w = max(0, 1 - abs(k - t) / r)
            if k == t: som += I * w; pds += w; vu += w; continue
            chercher(DT, CT, C, D, a(t, k), mu, mv, ok, coin); J = cv2.remap(I, mu, mv, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); q = w * (cv2.blur(ok, (3, 3)) * ok * cv2.remap(net, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) + 1e-4); vu += q; q *= coin; som += J * q[..., None]; pds += q
        som = som / pds[..., None]
        if t not in cles: som = reboucher(som, vu, DT)
        d = DT.astype(np.float32); bord = (cv2.dilate(d, np.ones((3, 3))) > 1.04 * cv2.erode(d, np.ones((3, 3)))).astype(np.float32)[..., None] * .8; som = np.clip(som * (1 - bord) + cv2.GaussianBlur(som, (0, 0), .75) * bord, 0, 1)      # contours adoucis
        if t in cles and egal:      # une image calculée est plus nette que ses voisines : ramenée au même niveau, sinon la vidéo « bat »
            f = cv2.GaussianBlur(som, (0, 0), .8); A, B, V = nettete(som), nettete(f), nettete(s.image(t + CLE / IPS if t < n else t - CLE / IPS, egal=False)); k = np.clip((A - V) / max(A - B, 1e-6), 0, 1); som = som * (1 - k) + f * k
        s.DT = DT; return som

def etalonner(I):
    """Agrandit, puis un peu de contraste, de chaleur et de halo sur les blancs."""
    J = cv2.resize(I, SORTIE, interpolation=cv2.INTER_LANCZOS4); J = np.clip(J + .55 * (J - cv2.GaussianBlur(J, (0, 0), 1.3)), 0, 1); J = J + .10 * (J * J * (3 - 2 * J) - J) * 2; g = J.mean(2, keepdims=True); J = g + (J - g) * 1.07
    h = cv2.resize(np.clip(J - .74, 0, 1), (480, 270), interpolation=cv2.INTER_AREA); h = cv2.resize(cv2.GaussianBlur(h, (0, 0), 9), SORTIE); return np.clip((J + .55 * h) * np.array([1.012, 1., .985], np.float32) * VIGNETTE, 0, 1)
_y, _x = np.mgrid[-1:1:SORTIE[1] * 1j, -1:1:SORTIE[0] * 1j]; VIGNETTE = (1 - .17 * np.clip((_x ** 2 + _y ** 2) / 2, 0, 1) ** 1.6)[..., None].astype(np.float32)

@lru_cache(64)
def lettres(texte, police, taille, espace=0):
    F = ImageFont.truetype(police, taille); x = 0; L = []
    for i, c in enumerate(texte): L.append((c, x)); x += F.getlength(texte[i:i + 2]) - (F.getlength(texte[i + 1]) if i + 1 < len(texte) else 0) + espace
    return F, L, x - espace
def ressort(t): return 0. if t <= 0 else 1 - np.exp(-7 * t) * np.cos(9 * t)
def ecrire(I, texte, police, taille, y, t, sortie=None, espace=0, delai=.022, opacite=1., centre=True, ombre=.5):
    """Titre dont les lettres montent une à une ; t en secondes depuis son apparition."""
    F, L, larg = lettres(texte, police, taille, espace); x0 = (SORTIE[0] - larg) / 2 if centre else 110; M = Image.new('L', SORTIE, 0); vu = 0
    for i, (c, x) in enumerate(L):
        k = ressort(t - i * delai); f = min(1, max(0, (t - i * delai) / .14))
        if f > 0 and c != ' ': m = Image.new('L', (int(taille * 1.5), int(taille * 1.7)), 0); ImageDraw.Draw(m).text((taille * .2, taille * .1), c, font=F, fill=int(255 * f)); M.paste(255, (int(round(x0 + x - taille * .2)), int(round(y + (1 - k) * taille * .55 - taille * .1))), m); vu = 1
    if not vu: return I
    y0, y1 = max(0, int(y - taille)), min(SORTIE[1], int(y + 2.4 * taille)); a = np.asarray(M, np.float32)[y0:y1] / 255 * opacite * (1 if sortie is None else np.clip(sortie / .22, 0, 1)); flou = lambda e: cv2.GaussianBlur(a, (0, 0), e)      # seule la bande du titre est recalculée
    s = np.clip(flou(taille * .13) * ombre * 1.25 + np.roll(flou(3), 4, 0) * ombre, 0, .8)[..., None]; a = a[..., None]; I = I.astype(np.float32, copy=True); I[y0:y1] = (I[y0:y1] * (1 - s) + np.array([.05, .10, .20], np.float32) * s) * (1 - a) + np.array([1., .99, .95], np.float32) * a; return I

def habiller(I, nom, i, n, abs_i, total, P):
    t = i / IPS
    if nom in TITRES: I = ecrire(I, TITRES[nom], P[1], 74, 858, t - (.9 if nom == 'mer' else .25), sortie=(n - i) / IPS - .12)
    if nom == 'envol':
        d = t - 4.
        if d > 0: v = .30 * min(1, d / .5); y = np.linspace(0, 1, SORTIE[1], dtype=np.float32); I = I * (1 - v * np.exp(-((y - .42) / .30) ** 2))[:, None, None]
        I = ecrire(I, 'ÎLES DU PHARE', P[0], 210, 300, d, espace=6, delai=.045, ombre=.6); I = ecrire(I, 'Une map Roblox à explorer', P[1], 66, 560, d - .75, delai=.012); I = ecrire(I, "Images calculées dans Blender à partir de la map. Le rendu dans Roblox peut différer.", P[1], 27, 1016, d - 1.3, delai=.0, opacite=.85)
    r = abs_i / IPS
    if r < .7: I = I + (1 - I) * (1 - r / .7) ** 1.5
    reste = (total - abs_i) / IPS; return I * np.clip(reste / .8, 0, 1) if reste < .8 else I

if __name__ == '__main__':
    dossier, son, *P, sortie = sys.argv[1:6]; choix = sys.argv[6:]; plans = json.load(open(Path(dossier) / 'plans.json')); total = sum(p['n'] for p in plans) * IPS // CLE + FIN; debut = 0
    ff = sp.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % SORTIE, '-r', str(IPS), '-i', '-', *([] if choix else ['-i', son, '-c:a', 'aac', '-b:a', '256k', '-shortest']), '-c:v', 'libx264', '-preset', *(['veryfast', '-crf', '13'] if choix else ['medium', '-crf', '18']), '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', sortie], stdin=sp.PIPE)
    for p in plans:
        if not choix or p['nom'] in choix:
            S = Plan(dossier, p, debut); m = p['n'] * IPS // CLE; n = m + (FIN if p is plans[-1] else 0)
            for i in range(n):
                if i <= m: base = etalonner(S.image(round(i * CLE / IPS, 6)))
                I = habiller(base, p['nom'], i, n, debut + i, total, P); ff.stdin.write(octets(I.astype(np.float32), GRAIN, i).tobytes())
            print(p['nom'], n, 'images', flush=True)
        debut += p['n'] * IPS // CLE
    ff.stdin.close(); sys.exit(ff.wait())
