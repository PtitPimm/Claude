# Îles du Phare

Fondations d'un jeu Roblox : une map, et un vault Obsidian qui explique comment et pourquoi.

![Vue aérienne](vault/images/01-vue-aerienne.jpg)

| Dossier | Contenu |
|---|---|
| `map/` | Les fichiers à ouvrir dans Roblox Studio. Commencer par `IlesDuPhare.rbxl`. |
| `vault/` | Le vault Obsidian : *Open folder as vault*, puis ouvrir `Accueil`. |
| `source/` | Le générateur de la map. Facultatif : inutile pour jouer ou modifier à la main. |

## Régénérer la map (facultatif)

Avec [lune](https://github.com/lune-org/lune) installé (testé avec la version 0.11.2) :

```sh
cd source
lune run construire
```

Hauteurs, chemins, escaliers, parcelles et couleurs se règlent dans `source/config.luau`.
**Attention : cette commande remplace les fichiers de `map/`.**

## Contrôler et prévisualiser (facultatif)

```sh
cd source
lune run exporter ../map/IlesDuPhare.rbxl /tmp/map.json
python3 outils/controler.py /tmp/map.json          # demande numpy

cd outils
npm install three playwright
node apercus.js /tmp/map.json ../../vault/images vues.json 2
```

Les images sont des aperçus calculés hors de Roblox : formes et couleurs exactes, lumière et tenons approchés.
