"""Fabrique les textures de tenons (studs) : couleur + relief. Dessins originaux, aucun fichier repris d'un jeu.
Usage : python make_textures.py <dossier_sortie>
Chaque image couvre 4 x 4 tenons et se repete sans couture."""
import sys, os
import numpy as np
from PIL import Image

N, CELLS = 512, 4            # pixels, tenons par cote


def stud_height(half=0.235, bevel=0.055, corner=0.06):
    """Hauteur 0..1 d'un tenon CARRE a bords chanfreines, centre dans sa cellule."""
    p = (np.arange(N) + 0.5) / N * CELLS % 1.0 - 0.5
    x, y = np.meshgrid(p, p)
    qx, qy = np.abs(x) - (half - corner), np.abs(y) - (half - corner)
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - corner
    t = np.clip(0.5 - d / bevel, 0, 1)
    return t * t * (3 - 2 * t), x, y, d


def main(out):
    os.makedirs(out, exist_ok=True)
    h, x, y, d = stud_height()
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * N / CELLS
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * N / CELLS
    # relief (convention OpenGL, celle de Roblox et de glTF)
    k = 0.085
    n = np.dstack([-gx * k, gy * k, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n * 0.5 + 0.5) * 255).round().astype(np.uint8)).save(f"{out}/stud_normal.png")
    # couleur : presque blanche, pour que la couleur de la piece fasse le travail.
    # Le bord bas/droite est assombri et le bord haut/gauche eclairci : le tenon se lit meme sans soleil.
    light = np.clip((-gx * -1 + -gy * -1) * 0.075, -1, 1)
    base = 0.945 + 0.02 * h
    col = base + np.where(light > 0, light * 0.075, light * 0.33)
    shadow = np.clip(1 - np.abs(np.maximum(np.abs(x - .02), np.abs(y - .02)) - 0.285) / 0.04, 0, 1) * ((x > 0) | (y > 0)) * (1 - h)
    col = np.clip(col - 0.05 * shadow, 0, 1)
    Image.fromarray((np.dstack([col] * 3) * 255).round().astype(np.uint8)).save(f"{out}/stud_color.png")
    # damier 2 x 2 cases de 4 tenons, fort (style voxel) et doux (style couloir)
    for name, dark in (("checker_strong", 0.86), ("checker_soft", 0.955)):
        t = np.tile(col, (2, 2)); m = np.ones_like(t); m[:N, N:] = dark; m[N:, :N] = dark
        im = Image.fromarray((np.dstack([t * m] * 3) * 255).round().astype(np.uint8))
        im.save(f"{out}/stud_{name}.png")
    Image.fromarray((np.dstack([np.full_like(h, 0.62)] * 3) * 255).astype(np.uint8)).resize((64, 64)).save(f"{out}/stud_roughness.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "textures"))
