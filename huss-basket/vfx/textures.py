"""Dessine les 8 textures des effets de Huss Basket (blanc sur transparent : le jeu les teinte).
Demande numpy et le fichier vfxtex.py du skill roblox-vfx.
Usage : python3 textures.py /chemin/vers/roblox-vfx/scripts     (ou variable d'environnement VFXTEX)
Sans chemin, le script cherche le skill dans ~/.claude."""
import glob
import math
import os
import sys

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))


def trouver_vfxtex():
    choix = [sys.argv[1] if len(sys.argv) > 1 else "", os.environ.get("VFXTEX", "")]
    choix += glob.glob(os.path.expanduser("~/.claude/**/roblox-vfx/scripts"), recursive=True)
    for dossier in choix:
        if dossier and os.path.isfile(os.path.join(dossier, "vfxtex.py")):
            return dossier
    sys.exit("vfxtex.py introuvable : donne le dossier « scripts » du skill roblox-vfx en argument.")


sys.path.insert(0, trouver_vfxtex())
import vfxtex as vt  # noqa: E402

vt.OUTPUT_DIR = os.path.join(ICI, "textures")
BRUIT = vt.tex_noise(256, scale=6, seed=1)
BRUIT_FIN = vt.tex_noise(256, scale=14, octaves=3, seed=8)


# 1. FUMÉE (4 x 4) : une bouffée de poussière dessinée, un côté clair et un côté ombre, qui se troue puis se déchire
def fumee(t, taille):
    x, y = vt.tex_coords(taille)
    wx, wy = vt.tex_warp(x, y, amount=0.1, scale=4, seed=5, t=t * 0.25)
    rayon = 0.4 + 0.24 * vt.tex_ease(t * 3)
    corps = vt.tex_blob(wx, wy, radius=rayon, lumps=10, roughness=0.8, seed=14)
    clair = vt.tex_blob(wx + 0.13, wy - 0.15, radius=rayon, lumps=10, roughness=0.8, seed=14)
    trous = vt.tex_sample(BRUIT, x * 0.42 + 0.3, y * 0.42 + t * 0.2) - t * 1.05 + 0.18
    alpha = vt.tex_edge(corps - 0.16 * max(t - 0.45, 0), soft=0.008) * vt.tex_edge(trous + corps * 0.75, soft=0.012)
    ton = 0.62 + 0.2 * vt.tex_edge(clair, -0.02, soft=0.02) + 0.18 * vt.tex_edge(clair, 0.17, soft=0.02)
    return alpha, ton


# 2. ÉCLAT (4 x 4) : une étoile de choc au centre plein, pointes inégales, qui casse en morceaux
H = np.random.default_rng(23)
POINTES = []
angle = 0.2
while angle < 2 * math.pi + 0.05:
    POINTES.append((angle, H.choice([0.42, 0.6, 0.9]) * H.uniform(0.9, 1.05), H.uniform(0.16, 0.34), H.uniform(-0.1, 0.1), H.uniform(0.75, 1.35)))
    angle += H.uniform(0.34, 0.74)


def eclat(t, taille):
    x, y = vt.tex_coords(taille)
    pousse = 0.55 + 0.45 * vt.tex_ease(t * 3.2)
    champ = 0.3 * pousse * (1 - max(t - 0.2, 0) * 3.6) - np.hypot(x - 0.02, y + 0.01)
    vide = max(t - 0.3, 0) * 1.35  # les pointes se détachent du centre, chacune à son rythme
    for a, longueur, large, courbe, hate in POINTES:
        c, s = math.cos(a), math.sin(a)
        bout = longueur * pousse
        milieu = (c * bout * 0.5 - s * courbe, s * bout * 0.5 + c * courbe)
        chemin = vt.tex_curve([(0, 0), milieu, (c * bout, s * bout)], 18)
        l = large * (1 - t) ** 0.7
        champ = np.maximum(champ, vt.tex_stroke(x, y, chemin, [l * 0.6, l * 1.1, l * 0.5, 0.0] if vide else [l * 1.5, l, l * 0.45, 0.0], start=min(vide * hate, 0.97)))
    alpha = vt.tex_edge(champ, soft=0.007)
    coeur = vt.tex_edge(champ, 0.055 + 0.1 * t, soft=0.02)
    return alpha, 0.72 + 0.28 * coeur


# 3. ANNEAU : une onde d'air faite de coups de pinceau, jamais fermée ni régulière
def anneau(taille):
    x, y = vt.tex_coords(taille)
    wx, wy = vt.tex_warp(x, y, amount=0.035, scale=3, seed=31)
    h = np.random.default_rng(7)
    champ = np.full_like(x, -1.0)
    for debut, tour, r, large in (
        (0.1, 2.5, 0.84, 0.15), (2.35, 2.15, 0.83, 0.12), (4.3, 2.1, 0.85, 0.14),
        (1.3, 1.5, 0.68, 0.05), (3.5, 1.2, 0.7, 0.04), (5.3, 1.0, 0.66, 0.045),
    ):
        a = np.linspace(debut, debut + tour, 40)
        rr = r + 0.05 * np.sin(np.linspace(0, math.pi, 40) + h.uniform(-0.5, 0.5)) - 0.03
        chemin = np.stack([np.cos(a) * rr, np.sin(a) * rr], 1)
        champ = np.maximum(champ, vt.tex_stroke(wx, wy, chemin, lambda u, l=large: l * np.sin(np.clip(u, 0, 1) ** 0.6 * math.pi) ** 0.8))
    r, _ = vt.tex_polar(x, y)
    voile = 0.2 * np.exp(-((r - 0.76) / 0.1) ** 2)  # un léger souffle entre les coups
    return np.maximum(vt.tex_edge(champ, soft=0.008), voile) * vt.tex_edge(0.97 - r, soft=0.02)


# 4. ÉTOILE : reflet à quatre branches (de la lumière : doux et symétrique)
def etoile(taille):
    x, y = vt.tex_coords(taille)
    r = np.hypot(x, y)

    def branche(long, travers):
        fin = np.clip(1 - np.abs(long) / 0.95, 0, 1)
        return np.exp(-(travers / (0.06 * fin + 1e-4)) ** 2) * fin ** 1.3
    return np.clip(np.maximum(branche(y, x), branche(x, y)) + np.exp(-(r / 0.12) ** 2) + 0.28 * np.exp(-(r / 0.32) ** 2) * (r < 0.95), 0, 1)


# 5. TRAIT : une étincelle allongée, pointe en haut
def trait(taille):
    x, y = vt.tex_coords(taille)
    u = np.clip((0.94 - y) / 1.88, 0, 1)  # 0 à la pointe, 1 au bout de la queue
    large = 0.17 * np.clip(u / 0.16, 0, 1) ** 0.7 * (1 - u) ** 0.9
    coeur = vt.tex_edge(large - np.abs(x), soft=0.012)
    halo = 0.35 * np.exp(-(x / (large * 1.7 + 0.01)) ** 2) * np.clip(large * 9, 0, 1)
    return np.maximum(coeur, halo) * (np.abs(y) < 0.94)


# 6. CONFETTI (4 x 4, en boucle) : un bout de papier plié qui tournoie, une face claire et une face sombre
def confetti(t, taille):
    x, y = vt.tex_coords(taille)
    a = t * 2 * math.pi
    ca, sa = math.cos(0.5 + 0.35 * math.sin(a)), math.sin(0.5 + 0.35 * math.sin(a))
    px, py = x * ca + y * sa, -x * sa + y * ca
    plat = math.cos(a)  # la largeur visible quand il tourne sur lui-même
    demi = 0.09 + 0.33 * abs(plat)
    pli = px + 0.12 * np.sin(py * 3.4 + a)
    champ = np.minimum(demi - np.abs(pli), 0.6 - np.abs(py + 0.12 * pli))
    ton = (1.0 if plat > 0 else 0.82) - 0.12 * vt.tex_edge(pli * (1 if math.sin(a) > 0 else -1), 0.05, soft=0.02)
    return vt.tex_edge(champ, soft=0.01), ton


# 7. RUBAN : la bande des traînées (haut = tête, juste derrière la balle), effilochée vers la queue
def ruban(taille):
    x, y = vt.tex_coords(taille)
    u = (1 - y) / 2
    h = np.random.default_rng(3)
    wx = x + (vt.tex_sample(BRUIT, x * 0.2 + 0.1, u * 0.5) - 0.5) * 0.22 * u
    champ = np.zeros_like(x)
    for _ in range(15):  # des mèches de longueurs différentes, plus longues au milieu
        cx = h.uniform(-0.78, 0.78)
        longueur = (1.02 - 0.55 * abs(cx)) * h.uniform(0.6, 1.0)
        large = h.uniform(0.09, 0.2)
        reste = np.clip(1 - u / longueur, 0, 1)
        meche = vt.tex_edge(large * reste ** 0.55 - np.abs(wx - cx * (1 - 0.25 * u)), soft=0.02) * reste ** 0.45
        champ = np.maximum(champ, meche * h.uniform(0.65, 1.0))
    voile = 0.4 * np.exp(-(x / 0.5) ** 2) * (1 - u) ** 1.2
    return np.maximum(champ, voile) * vt.tex_edge(0.97 - np.abs(x), soft=0.03) * np.clip(u / 0.03, 0, 1)


# 8. SOLEIL : de longs rayons inégaux derrière le personnage gagné (de la lumière : droits et doux)
def soleil(taille):
    x, y = vt.tex_coords(taille)
    r, a = vt.tex_polar(x, y)
    h = np.random.default_rng(12)
    total = np.zeros_like(x)
    ou = 0.0
    while ou < 2 * math.pi - 0.12:
        demi = h.uniform(0.05, 0.15)
        longueur = h.uniform(0.62, 0.97)
        ecart = np.abs((a - ou + math.pi) % (2 * math.pi) - math.pi)
        rayon = vt.tex_edge(1 - ecart / demi, 0.25, soft=0.25) * np.clip(1 - r / longueur, 0, 1) ** 0.8
        total = np.maximum(total, rayon * h.uniform(0.6, 1.0))
        ou += demi + h.uniform(0.13, 0.26)
    return np.clip(total + 0.75 * np.exp(-(r / 0.2) ** 2), 0, 1) * vt.tex_edge(0.98 - r, soft=0.02)


if __name__ == "__main__":
    vt.draw_flipbook("huss_fumee", fumee, grid=4, fps=16)
    vt.draw_flipbook("huss_eclat", eclat, grid=4, fps=50)
    vt.draw_flipbook("huss_confetti", confetti, grid=4, loop=True, fps=20)
    vt.draw_texture("huss_anneau", anneau, size=512)
    vt.draw_texture("huss_etoile", etoile, size=256)
    vt.draw_texture("huss_trait", trait, size=256)
    vt.draw_texture("huss_ruban", ruban, size=512)
    vt.draw_texture("huss_soleil", soleil, size=512)
    print("8 textures dans", vt.OUTPUT_DIR)
