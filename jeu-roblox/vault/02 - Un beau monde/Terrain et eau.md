---
title: Terrain et eau
tags: [beauté, terrain]
---

# Terrain et eau

> [!abstract] À retenir
> Pour un monde sans cubes, le sol se sculpte avec le **terrain lisse** de Roblox (*smooth terrain*), pas avec des blocs. Il est arrondi de naissance et fournit gratuitement l'herbe animée et l'eau.

![[01-vue-aerienne.jpg]]

## Le terrain, en clair

Le terrain est une grille de cases de **4 × 4 × 4 studs** (*voxels*). 🟢 [Terrain](https://create.roblox.com/docs/parts/terrain) Chaque case a une matière et un **remplissage** : pleine, à moitié, presque vide. Roblox tend ensuite une peau lisse par-dessus.

> [!tip] Ce que cela implique
> - Une pente douce est facile. Une marche de 1 stud est presque impossible : elle sera arrondie.
> - Les détails fins (rebords, pierres, murets) se font en **meshes posés sur le terrain**.
> - Enfonce un peu la base des objets dans le sol : le raccord disparaît. 🧭

## Un relief qui paraît naturel 🧭

1. **Des grandes masses d'abord** : un point haut (le phare), une place plane, une côte.
2. **Des transitions en S** : le sol se courbe avant de monter, il ne se casse pas.
3. **Un peu d'irrégularité** partout, sauf sur les chemins et les places.
4. **La matière suit la pente** : herbe à plat, roche dans la falaise, sable au bord de l'eau.

## Habiller le terrain avec ses propres textures

Un `MaterialVariant` est une matière personnalisée. Déclaré comme *override*, il remplace une matière d'origine **partout**, terrain compris. 🟢 [Materials](https://create.roblox.com/docs/parts/materials#material-overrides)

| Réglage | Ce que ça change | Ma map |
|---|---|---|
| `StudsPerTile` | La taille d'un carreau de texture | 14 à 24 studs |
| `MaterialPattern` | `Regular` ou `Organic`, qui casse la répétition visible | `Organic` pour la nature, `Regular` pour les pavés |

Un guide indépendant conseille 16 à 32 studs par carreau pour un terrain. 🟡 [Mint](https://docs.mint.gg/guides/roblox-studio-terrain-editor-water-atmosphere-and-skybox-lighting-guide)

> [!info] Pour aller plus loin : le terrain étendu
> Roblox permet maintenant **62 matières peintes** par map, avec plusieurs teintes d'herbe au même endroit. Il faut activer **Expanded Terrain** dans `Workspace`, puis rouvrir le fichier. 🟢 [Custom terrain materials](https://create.roblox.com/docs/parts/custom-terrain-materials) Ma map n'en a pas besoin pour l'instant.

## L'herbe et le vent

- `Terrain.Decoration` fait pousser de l'herbe animée sur la matière *Grass* ; `GrassLength` règle sa hauteur, de 0,1 à 1. 🟢 [Terrain](https://create.roblox.com/docs/parts/terrain#grass-animation)
- `Workspace.GlobalWind` pousse **l'herbe, les nuages et les particules** dans le même sens. 🟢 [Global wind](https://create.roblox.com/docs/environment/global-wind)

> [!tip] Ne laisse pas ton terrain tout nu
> Même bien peint, un relief lisse ressemble à une nappe. Ce sont les brins et les rochers **posés dessus** qui le rendent vivant : [[Herbe et roches en volume]].

## L'eau

![[15-rive.jpg]]

| Propriété du terrain 🟢 [doc](https://create.roblox.com/docs/parts/terrain#water-appearance) | Ma valeur | Effet recherché |
|---|---|---|
| `WaterColor` | 38, 150, 178 | Turquoise profond |
| `WaterTransparency` | 0,55 | On devine le sable |
| `WaterReflectance` | 0,35 | Le ciel s'y reflète un peu |
| `WaterWaveSize` | 0,16 | Mer calme |

L'eau du terrain reste **plate** : elle ne peut pas tomber. La cascade est donc un mesh plein, avec un voile animé devant. La recette complète, et son coût, sont dans [[Eau et cascades]].

➡️ Ensuite : [[Eau et cascades]] · [[Lumière et ambiance]]
