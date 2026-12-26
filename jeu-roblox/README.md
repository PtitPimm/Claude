# Îles du Phare

Fondations d'un jeu Roblox : une île lisse et peinte, une prairie en vrais brins, et un vault Obsidian qui explique comment et pourquoi.

![Vue aérienne](vault/images/01-vue-aerienne.jpg)

| Dossier | Contenu |
|---|---|
| `map/` | `IlesDuPhare.rbxl` (l'île) et `KitIlesDuPhare.glb` (les 100 modèles et leurs textures) |
| `vault/` | Le vault Obsidian : *Open folder as vault*, puis ouvrir `Accueil` |
| `trailer/` | Le trailer (MP4) et la police de ses titres |
| `textures/` | Les 16 matières peintes et les 3 images d'effets d'eau, en PNG |
| `source/` | Le générateur. Facultatif : inutile pour jouer ou modifier à la main |

## Ouvrir la map

1. Dans Roblox Studio, ouvrir `map/IlesDuPhare.rbxl`, puis **File > Save to Roblox**.
2. **File > Import** : choisir `map/KitIlesDuPhare.glb`, garder les réglages par défaut, importer.
3. Dans la barre de commande (`Ctrl + 9`) :

```lua
require(game.ServerStorage.Assembleur)()
```

La ligne affiche **1946 pièces posées**. L'herbe en volume pousse ensuite toute seule, en jeu seulement.

Le détail et les solutions aux problèmes sont dans la note « Ouvrir et modifier la map » du vault.

**Non testé dans Studio** : le fichier et l'assemblage ont été vérifiés hors de Roblox, avec des imports simulés.

## Régénérer (facultatif)

Il faut Python 3 (`numpy`, `scipy`, `pillow`, `matplotlib`, `scikit-image`, `fast-simplification`) et [lune](https://github.com/lune-org/lune) (testé avec la version 0.11.2).

```sh
cd source
python textures.py                 # seulement si une texture change
LUNE=/chemin/vers/lune python tout.py   # relief, kit, placements, .rbxl, essais de l'Assembleur et de la prairie
python controler.py                # pentes, accès, vue sur le phare, budgets
python trajets.py                  # temps de marche depuis l'arrivée
```

**Attention : `tout.py` remplace les fichiers de `map/`.**

| Fichier | Rôle |
|---|---|
| `plan.py` | Côte, chemins, parcelles, bâtiments, hauteurs : **le fichier à modifier** |
| `placements.py` | Position de chaque objet, à la main ou semée |
| `formes.py`, `kit.py` | Formes lisses, puis les objets |
| `roches.py` | Rochers et parois : plans, strates, fissures, mousse, puis simplification |
| `plantes.py` | Herbe, fleurs, fougères, roseaux : des triangles pleins, une palette de 256 px |
| `prairie.py`, `essai_prairie.luau` | Double de la prairie pour les aperçus et les contrôles ; essai du script du jeu |
| `textures.py` | Couleur, relief et rugosité de chaque matière |
| `terrain.py`, `grille_lisse.py` | Relief en voxels, au format du terrain Roblox |
| `roblox/` | `Assembleur.luau` (pose le kit), `Nature.client.luau` (l'herbe autour du joueur) et `Ambiance.client.luau` (ailes du moulin, écume, effets coupés de loin) |
| `rives.py`, `effets.py` | Écume le long des côtes ; voile et particules pour les aperçus |

## Aperçus (facultatif)

Les images du vault viennent de Blender (module `bpy`), avec les vrais objets et le vrai relief. La lumière de Roblox sera différente.

```sh
python monde.py build/terrain.npz ../map/KitIlesDuPhare.glb build/placements.json <dossier> 20 1600 arrivee place
python apercu.py ../map/KitIlesDuPhare.glb build/kit.json <dossier> nature
```

## Le vault en page web (facultatif)

`vault_web.py` transforme les notes en une page interactive : visite de l'île, recherche, comparaison avant/après et simulateur de prairie. Il faut en plus `markdown-it-py`.

```sh
python vault_web.py <dossier> avant.jpg apres.jpg ../trailer/Trailer-Iles-du-Phare.mp4
```

## Trailer (facultatif)

Compter environ une heure de calcul sur 4 cœurs. En plus : `opencv-python-headless`, `numba`, `OpenEXR` et `ffmpeg`.

```sh
ECH=5 python trailer.py images <dossier>             # images clés, avec leur profondeur
python trailer_musique.py musique.wav 34.5
python trailer_montage.py <dossier> musique.wav ../trailer/police/Fredoka-Bold.ttf ../trailer/police/Fredoka-Semi.ttf ../trailer/Trailer-Iles-du-Phare.mp4
```

Police des titres : [Fredoka](https://github.com/hafontia/Fredoka-One), licence SIL OFL 1.1.
