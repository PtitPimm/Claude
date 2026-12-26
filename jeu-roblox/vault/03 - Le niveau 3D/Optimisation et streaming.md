---
title: Optimisation et streaming
tags: [3d, performance]
---

# Optimisation et streaming

> [!abstract] À retenir
> Ancre tout ce qui ne bouge pas, coupe ce qui ne sert pas, laisse Roblox ne charger que ce qui est proche.

## Les réglages pièce par pièce

🟢 [Improve performance](https://create.roblox.com/docs/performance-optimization/improve) · [Asset library](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/assemble-an-asset-library)

| Propriété | Réglage | Pourquoi |
|---|---|---|
| `Anchored` | Oui, partout | Pas de calcul physique |
| `CanTouch` | Non, sauf si un script écoute `Touched` | Moins de vérifications |
| `CanCollide` | Non sur fleurs, herbes, détails | Moins de collisions |
| `CanQuery` | Non sur les détails | Moins de recherches |
| `CastShadow` | Non sur les petites pièces | Ombres moins chères |
| `CollisionFidelity` | `Box` ou `Hull` (meshes) | Collisions simplifiées |
| `RenderFidelity` | `Automatic` ou `Performance` (meshes) | Moins de détail au loin |

✅ Tout cela est déjà réglé dans ma map, à un seul endroit : la fonction `Pieces.bloc`.

## Le streaming

Avec `StreamingEnabled`, le téléphone ne charge que ce qui entoure le joueur. C'est la mesure qui réduit le plus la mémoire. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)

Réglages recommandés, et déjà appliqués 🟢 [Streaming techniques](https://create.roblox.com/docs/workspace/streaming/techniques) :

| Propriété | Valeur |
|---|---|
| `StreamingMinRadius` | 64 |
| `StreamingTargetRadius` | 1024 |
| `StreamOutBehavior` | Opportunistic |
| `ModelStreamingBehavior` | Improved |
| `StreamingIntegrityMode` | PauseOutsideLoadedArea |

## SLIM : les versions légères automatiques

SLIM fabrique une version simplifiée de chaque modèle et l'affiche de loin. 🟢 [SLIM](https://create.roblox.com/docs/workspace/streaming/slim)

> [!important] Trois conditions
> 1. Le jeu doit être **enregistré sur Roblox**, pas seulement en fichier local.
> 2. **Team Create** doit être activé.
> 3. Les modèles doivent exister **dans le fichier**, pas être créés par un script pendant la partie.
>
> C'est à cause du point 3 que j'ai « cuit » la map dans un vrai fichier `.rbxl` au lieu de livrer un script qui la génère au lancement.

Les 212 modèles concernés font tous moins de 64 studs.

> [!tip] Ne sur-optimise pas trop tôt
> Un membre de l'équipe Roblox le rappelle sur le forum : mesure d'abord, corrige ensuite. 🟡 [DevForum 3127146](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
