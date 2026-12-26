---
title: Parts, MeshParts et unions
tags: [3d, technique]
---

# Parts, MeshParts et unions

> [!abstract] À retenir
> **Part** pour bâtir, **MeshPart** pour les formes uniques ou répétées très souvent, **union** seulement quand la forme l'exige.

| Type | C'est quoi | Avantage | Limite |
|---|---|---|---|
| **Part** | Bloc intégré (cube, coin, cylindre) | Rapide, léger, modifiable | Formes simples |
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
    A{La forme tient en blocs ?} -->|Oui| B[Part]
    A -->|Non| C{Juste un trou ou une arche ?}
    C -->|Oui| D[Union]
    C -->|Non| E[MeshPart]
    B --> F{Répété des centaines de fois ?}
    F -->|Oui| G[Envisager un mesh<br>ou SLIM]
    F -->|Non| H[Garder les blocs]
```

> [!example] Combien de triangles dans ma map ?
> | Objet | Blocs | Triangles |
> |---|---|---|
> | Arbre rond | 19 | 228 |
> | Sapin | 8 | 96 |
> | Étal de boutique | 39 | 468 |
> | Phare complet | ≈ 75 | ≈ 900 |
>
> Pour comparer, un pack commercial d'arbres low-poly annonce 324 à 894 triangles par arbre. 🟡 [BuiltByBit](https://builtbybit.com/resources/low-poly-tree-pack-15-models.140458/)

Voir aussi : [[Budgets techniques]]
