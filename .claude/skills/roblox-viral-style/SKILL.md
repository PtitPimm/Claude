---
name: roblox-viral-style
description: Crée des mobs, œufs et maps Roblox dans le style « studs / tenons » des jeux viraux de 2025-2026 (Steal An Egg, Snipe For Animals, Steal a Brainrot, Grow a Garden) avec des créatures originales. Fournit la recherche de style, les palettes mesurées, une boîte à outils Blender/Python qui sort des .glb et des places .rbxl, les textures de tenons et les scripts Luau. À utiliser dès que l'utilisateur demande un mob, un animal, un pet, un gardien, un œuf, une map, un couloir de biomes, un stand de tir, un simulateur ou un tycoon Roblox « comme les jeux viraux », « style studs », « style Steal An Egg », « style Snipe For Animals », « tir à distance sur un animal », ou un viral Roblox game style / studded map / studded pet. Ne pas utiliser pour un jeu que l'utilisateur veut lisse et sans tenons.
---

# Style des jeux Roblox viraux à tenons

Le but : produire des mobs et des maps qu'on croirait sortis d'un de ces jeux, **sans rien copier**. On reprend les règles de style (formes, couleurs, tenons, composition), jamais les modèles, noms, logos ou images d'un jeu existant.

## 1. Choisir la famille avant de construire

Ces jeux partagent les tenons, mais il existe deux styles bien différents. Les mélanger donne tout de suite un air faux.

| | A. « Couloir » (type Steal An Egg) | B. « Allée / voxel » (type Snipe For Animals) |
|---|---|---|
| Boucle de jeu | s'entraîner, courir dans un couloir, voler un œuf, fuir le gardien | s'entraîner, viser loin dans une allée, toucher un animal, gagner son œuf |
| Mobs | petits familiers en blocs **chanfreinés**, grands gardiens **lisses** | tout en **cubes de 1 stud**, contour noir |
| Tenons | posés sur toutes les faces, même les formes rondes | 1 tenon par cube ; tenons de 2 studs sur le décor |
| Sol | damier **très doux** (≈ 0,95) | damier **fort** (≈ 0,80), cases de 8 studs |
| Murs | droits, hauts (≈ 44 studs), fine corniche | falaises de terre, herbe qui pend en créneaux, grottes en escalier |
| Couleurs | vives mais naturelles | saturées au maximum |
| Lire | `references/style-couloir.md` | `references/style-allee-voxel.md` |

En cas de doute : un mob qu'on voit **de près** ou qui poursuit → A ; un mob qu'on voit **de loin** ou qu'on collectionne par dizaines → B.

## 2. Les huit règles qui font le style

1. **Le tenon est carré, à bords biseautés**, jamais rond. Il couvre tout le jouable : sol, murs, arbres, mobs.
2. **Couleur unie par pièce.** Le détail vient des volumes et des tenons, pas d'une texture peinte.
3. **Deux ou trois teintes par mob**, dont une claire (ventre, museau) et une foncée (pattes, rayures).
4. **L'œil est un rectangle noir avec un reflet blanc en haut.** C'est lui qui donne la vie ; toujours visible de face et de trois quarts.
5. **Silhouette exagérée** : grosse tête, pattes courtes, une seule grande idée (défenses, queue en panache, crinière de feu).
6. **Gardien 3 à 8 fois plus grand que le joueur** (5 studs). Endormi avec « Zz », il raconte la règle du jeu sans texte.
7. **La map est une ligne droite** : on voit le biome suivant, donc on a envie d'y aller. Un biome = un sol, un mur, une corniche, un gardien.
8. **Texte rond, épais, contour noir**, posé dans le monde : revenu, vitesse conseillée, « RUN ! ».

## 3. Construire

Les scripts sont dans `scripts/` et marchent ensemble :

- `studkit.py` : la boîte à outils (blocs chanfreinés, corps lissés, rayures, cornes, flammes, voxels, contour, rendu, export).
- `mobs_couloir.py`, `mobs_voxel.py` : 8 créatures par famille, à lire comme exemples puis à compléter.
- `boxscene.py`, `maps.py` : une map = une liste de pavés, qui donne à la fois l'aperçu et le fichier Roblox.
- `build.py` : les commandes. `controle.py` : cherche les faces superposées. `finaliser.luau` : contrôle et conversion en `.rbxl`.

Installation, une fois par session (Python **3.13** exigé par ce paquet `bpy`) :

```bash
python3.13 -m venv "$TRAVAIL/venv" && "$TRAVAIL/venv/bin/pip" install bpy pillow numpy
# lune, pour convertir et contrôler les places : https://github.com/lune-org/lune/releases
```

Commandes (depuis `scripts/`, avec le Python du venv) :

```bash
python build.py planche familiers /chemin/essai.png 1000 420 6   # essai rapide : largeur, hauteur, qualité
python build.py vue couloir 0 /chemin/vue.png 800 450 5          # vues 0 à 6 (couloir), 0 à 5 (allee)
python build.py glb /chemin/mobs                                 # tous les mobs, œufs, nid
python controle.py couloir                                       # doit afficher 0 face confondue
python build.py place couloir /chemin/xml                        # map en .rbxlx
lune run finaliser.luau /chemin/xml /chemin/maps ../assets/luau  # contrôle + .rbxl léger
```

`POLICE=/chemin/police.ttf` met une police arrondie dans les étiquettes des aperçus. Sans elle, l'aperçu reste juste.

### Méthode pour un nouveau mob
1. Écrire en une ligne : l'animal, sa grande idée, ses 3 couleurs, sa famille.
2. Lire `references/recettes.md`, copier la fonction la plus proche, puis changer les volumes.
3. L'ajouter à `ALL` (et à `OEUFS` en famille A ; l'œuf est automatique en famille B).
4. Rendre une planche rapide et **regarder l'image** : œil visible ? silhouette reconnaissable en miniature ? pièces qui flottent ?
5. Corriger, puis exporter. Rester sous **20 000 triangles** par maillage (limite Roblox).

### Méthode pour une nouvelle map
1. Remplir une ligne de `BIOMES_A` ou `BIOMES_B` (couleurs, gardien, animaux). Prendre les teintes dans `references/palettes.md`.
2. Ajouter 3 à 5 décors propres au biome dans `deco_a` ou la partie correspondante de `allee()`.
3. Regarder la vue du joueur au départ, une vue dans le biome et une vue de haut.
4. Générer la place, puis la passer dans `finaliser.luau`.

## 4. Pièges déjà rencontrés

- **Rectangles noirs dans l'aperçu** (et scintillement dans Roblox) : deux faces au même endroit. Finir chaque map par `return S.decoller()`, qui les écarte tout seul, puis lancer `controle.py`.
- **Mob tourné vers un mur** : les créatures regardent vers +Y dans les scripts, soit l'avant (−Z) dans Roblox. Vérifier `rz`.
- **Image délavée** : trop de soleil. Garder le soleil vers 1,5 et l'ambiance vers 0,8.
- **Tenons étirés** : ne jamais agrandir un maillage sans refaire les UV. Changer la taille dans le script.
- **Texte coupé par un panneau** : un texte flottant traverse le bois dès qu'on le regarde de biais. Sur un panneau, utiliser `S.ecrit`, pas `S.label`.
- **Trop de contours** : Roblox affiche au plus 255 `Highlight` à la fois. En réserver aux mobs.

## 5. Mettre dans Roblox Studio

Voir `references/import-roblox.md` : ouvrir la place, importer les deux textures, coller `InstallerTenons.luau`, importer les `.glb`, coller `PlacerMobs.luau`. Ce passage dans Studio **n'a pas encore été vérifié** : au premier essai réel, demander une capture à l'utilisateur et corriger ce fichier.

## 6. Honnêteté et droits

- Créatures, noms et décors **originaux**. Si l'on demande une copie exacte d'un personnage ou d'un logo d'un jeu, proposer une créature originale dans le même style.
- Les chiffres de `references/jeux-viraux.md` sont datés : les revérifier avant de les citer.
- Dire ce qui a été testé et ce qui ne l'a pas été.
