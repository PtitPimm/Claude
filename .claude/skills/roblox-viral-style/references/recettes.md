# Recettes

Repère des scripts : X = droite, Y = avant de la créature, Z = haut, en studs, pieds à Z = 0. Dans Roblox : (x, z, −y).

## Outils de `studkit.Builder` (famille A)

| Appel | Pour |
|---|---|
| `b.box(centre, taille, couleur, rot, ch=.3)` | bloc chanfreiné ; `taper=(kx, ky)` élargit ou resserre le dessus |
| `b.loft([(centre, largeur, hauteur), ...], couleur, n=12, p=2.6)` | corps lissé ; `p` = 2 rond, 3 à 4 presque carré |
| `couleur` = `lambda u, a: ...` | ventre clair : `a` est l'angle (270 = dessous), `u` la position de 0 à 1 |
| `b.stripe(L, u, a0, a1, largeur, couleur)` | rayure qui épouse un corps `L` rendu par `loft` |
| `L.at(u, angle, écart)` | point sur la peau, pour poser un œil ou une plaque |
| `b.prism(polygone, épaisseur, couleur, T(x, y, z, rx, ry, rz))` | oreilles, dents, crêtes |
| `b.horn(points, rayon, couleur)` | cornes, griffes, défenses |
| `b.flame(centre, taille)` | feu en deux teintes lumineuses |
| `b.mirror_x(fonction)` | tout ce qui existe à gauche et à droite |
| `mat=STUD / PLAIN / GLOW` | tenons / lisse (yeux, dents) / lumineux |

### Familier minimal

```python
def lapin():
    b = Builder("Lapin"); c, l = "#f3efe8", "#ffb3c7"
    b.box((0, -.6, 2.6), (3.4, 4.4, 3), c, ch=.4)                 # corps
    b.box((0, 1.8, 5), (4, 3.2, 3.2), c, ch=.45)                  # grosse tête
    b.box((0, 3.5, 4.4), (.7, .4, .5), l, ch=.1, mat=PLAIN)       # nez
    for x in (-1, 1): eye(b, x * 1.15, 3.43, 5.4, .9, "#ff8fb3")
    def cote():
        b.box((.95, 1.4, 8.4), (1.2, .8, 4.2), c, (0, 8, 0), .25) # la grande idée : les oreilles
        for y in (.8, -2): b.box((1, y, .6), (1.2, 1.5, 1.2), l, ch=.2)
    b.mirror_x(cote); b.box((0, -3, 3), (1.5, 1.2, 1.5), "#ffffff", ch=.35); return b
```

### Gardien
1. `loft` du corps, de la queue au cou, en une fois ; ventre clair par `lambda`.
2. `loft` de la tête, plus une mâchoire séparée et un intérieur foncé.
3. Rayures sur le corps **et** les cuisses, en alternant longues et courtes.
4. Dents, griffes, sourcil épais (il donne l'air méchant), œil.
5. Prévoir la version endormie dès le début (`trex(dort=True)`).

## Outils de `studkit.Vox` (famille B)

```python
def lapin_voxel():
    v = Vox(); c, l = "#f7f4ee", "#ffa9c2"
    v.box(0, 2, -5, 2, 2, 7, c)                       # corps : x, y, z du premier au dernier cube
    v.box(0, 2, 2, 6, 5, 10, c)                       # tête
    v.box(1, 2, 2, 3, 11, 16, c); v[(1, 4, 11)] = c   # oreilles
    v[(2, 7, 8)] = K; v[(2, 7, 9)] = K; v[(0, 7, 7)] = l   # oeil noir, nez
    v.box(1, 2, 0, 1, 0, 1, l); v.box(1, 2, -5, -4, 0, 1, l)
    v.sym()                                           # copie x >= 0 de l'autre côté (0 = le milieu)
    v[(1, 7, 9)] = v[(-2, 7, 9)] = W; return v        # reflet blanc, contre chaque œil
```

- `v.ball(cx, cy, cz, rx, ry, rz, couleur, p)` pour un gros ventre ou une tête ronde.
- Motif **asymétrique** (tache, reflet) : le poser après `v.sym()`.
- Lumineux : `G("#ff2e4d")` à la place de la couleur.
- `greedy()` regroupe les cubes de même couleur en grands pavés : beaucoup moins de pièces dans Roblox.

## Décors (`boxscene.Scene`)

- `S.on(nom, x, y, z, taille, couleur)` pose un pavé **sur** la hauteur z ; `S.box` le centre.
- `S.checker(...)` sol à damier ; `fence`, `awning`, `panneau` : clôture, échoppe, panneau d'amélioration.
- `S.label(texte, pos, couleur, taille)` : texte flottant qui suit la caméra. `S.ecrit(texte, pos, rz, largeur, hauteur, couleur)` : texte à plat sur un panneau.
- `S.group = "Biome_X"` range les pièces dans un dossier du même nom dans Roblox.
- `S.mob(genre, nom, position, rz, échelle)` ; genre = `glb`, `oeuf`, `nid` ou `voxel`.
- Changer la graine de `Scene(nom, tenon, graine)` change les tirages au hasard, sans perdre la reproductibilité.
