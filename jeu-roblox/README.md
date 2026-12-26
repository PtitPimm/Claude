# Îles du Phare

Fondations d'un jeu Roblox : une île lisse et peinte, et un vault Obsidian qui explique comment et pourquoi.

![Vue aérienne](vault/images/01-vue-aerienne.jpg)

| Dossier | Contenu |
|---|---|
| `map/` | `IlesDuPhare.rbxl` (l'île) et `KitIlesDuPhare.glb` (les 58 objets et leurs textures) |
| `vault/` | Le vault Obsidian : *Open folder as vault*, puis ouvrir `Accueil` |
| `textures/` | Les 15 matières peintes, en PNG |
| `source/` | Le générateur. Facultatif : inutile pour jouer ou modifier à la main |

## Ouvrir la map

1. Dans Roblox Studio, ouvrir `map/IlesDuPhare.rbxl`, puis **File > Save to Roblox**.
2. **File > Import** : choisir `map/KitIlesDuPhare.glb`, garder les réglages par défaut, importer.
3. Dans la barre de commande (`Ctrl + 9`) :

```lua
require(game.ServerStorage.Assembleur)()
```

Le détail et les solutions aux problèmes sont dans la note « Ouvrir et modifier la map » du vault.

**Non testé dans Studio** : le fichier et l'assemblage ont été vérifiés hors de Roblox, avec des imports simulés.

## Régénérer (facultatif)

Il faut Python 3 (`numpy`, `scipy`, `pillow`, `matplotlib`) et [lune](https://github.com/lune-org/lune) (testé avec la version 0.11.2).

```sh
cd source
python textures.py                 # seulement si une texture change
LUNE=/chemin/vers/lune python tout.py   # relief, kit, placements, .rbxl, essais de l'Assembleur
python controler.py                # pentes, accès, vue sur le phare, budgets
python trajets.py                  # temps de marche depuis l'arrivée
```

**Attention : `tout.py` remplace les fichiers de `map/`.**

| Fichier | Rôle |
|---|---|
| `plan.py` | Côte, chemins, parcelles, bâtiments, hauteurs : **le fichier à modifier** |
| `placements.py` | Position de chaque objet, à la main ou semée |
| `formes.py`, `kit.py` | Formes lisses, puis les objets |
| `textures.py` | Couleur, relief et rugosité de chaque matière |
| `terrain.py`, `grille_lisse.py` | Relief en voxels, au format du terrain Roblox |
| `roblox/` | `Assembleur.luau` (pose le kit) et `Ambiance.client.luau` (ailes du moulin) |

## Aperçus (facultatif)

Les images du vault viennent de Blender (module `bpy`), avec les vrais objets et le vrai relief. La lumière de Roblox sera différente.

```sh
python monde.py build/terrain.npz ../map/KitIlesDuPhare.glb build/placements.json <dossier> 20 1600 arrivee place
python apercu.py ../map/KitIlesDuPhare.glb build/kit.json <dossier> nature
```
