---
title: Parts, MeshParts et unions
tags: [3d, technique]
---

# Parts, MeshParts et unions

> [!abstract] À retenir
> Pour un monde **lisse** : **terrain** pour le sol, **MeshPart** pour tout ce qui se voit, **Part** pour l'invisible (zones, limites, brouillon). L'**union** dépanne.

| Type | C'est quoi | Avantage | Limite |
|---|---|---|---|
| **Terrain** | Sol en voxels lissés | Rond de naissance, eau et herbe incluses | Pas de détail sous 4 studs |
| **Part** | Bloc intégré (cube, coin, cylindre) | Rapide, léger, modifiable | Aspect cubique |
| **MeshPart** | Modèle importé de Blender | Forme libre, niveaux de détail automatiques | Demande un logiciel 3D |
| **Union** | Blocs fusionnés ou soustraits dans Studio | Arches et trous sans Blender | Nombre de triangles peu contrôlable 🟠 |

## Les faits utiles

- Un mesh ne peut pas dépasser **20 000 triangles**. 🟢 [Specifications](https://create.roblox.com/docs/art/modeling/specifications) C'est un plafond, **pas un objectif**.
- Un mesh doit être **fermé** (*watertight*) et construit en **quads** autant que possible. 🟢 idem
- Un cube = **12 triangles** (6 faces × 2).
- Le niveau de détail automatique d'un MeshPart change selon la distance : maximum sous **250 studs**, moyen de **250 à 500**, minimum au-delà. 🟢 [Meshes](https://create.roblox.com/docs/parts/meshes)
- Remplacer un très grand nombre de blocs par un mesh peut aider : un développeur dit être passé d'environ 30 à 60 images par seconde. 🟠 [DevForum 4323047](https://devforum.roblox.com/t/how-to-reduce-lag-and-optimize-map-with-many-parts/4323047)

## Comment choisir

```mermaid
graph TD
    A{Le joueur le voit ?} -->|Non| B[Part invisible]
    A -->|Oui| C{C'est le sol<br>ou l'eau ?}
    C -->|Oui| D[Terrain]
    C -->|Non| E[MeshPart]
    E --> F{Il existe déjà<br>dans le kit ?}
    F -->|Oui| G[Le réutiliser :<br>tourner, agrandir, teinter]
    F -->|Non| H[Le modéliser]
```

![[kit-ouvrages.jpg]]

> [!example] Combien de triangles dans ma map ?
> | Objet | MeshParts | Triangles |
> |---|---|---|
> | Arbre rond | 2 (tronc, feuilles) | 1 360 |
> | Sapin | 2 | 1 348 |
> | Étal de boutique | 2 | 4 440 |
> | Phare complet | 6 | 7 544 |
>
> Un MeshPart par matière : c'est pour cela que le phare en compte six.
> Pour comparer, un pack commercial d'arbres low-poly annonce 324 à 894 triangles par arbre. 🟡 [BuiltByBit](https://builtbybit.com/resources/low-poly-tree-pack-15-models.140458/)

Voir aussi : [[Budgets techniques]]
