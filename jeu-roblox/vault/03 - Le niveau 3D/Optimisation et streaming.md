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

✅ Tout cela est réglé automatiquement par l'Assembleur de ma map, à un seul endroit : la fonction `gabarits`. Voir [[Ouvrir et modifier la map]].

## Le streaming

Avec `StreamingEnabled`, le téléphone ne charge que ce qui entoure le joueur. C'est la mesure qui réduit le plus la mémoire. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)

Réglages recommandés, et déjà appliqués 🟢 [Streaming techniques](https://create.roblox.com/docs/workspace/streaming/techniques) :

| Propriété | Valeur |
|---|---|
| `StreamingMinRadius` | 64 (128 dans ma map, pour garder le décor proche) |
| `StreamingTargetRadius` | 1024 |
| `StreamOutBehavior` | Opportunistic |
| `ModelStreamingBehavior` | Improved |

## SLIM : les versions légères automatiques

SLIM fabrique une version simplifiée de chaque modèle et l'affiche de loin. 🟢 [SLIM](https://create.roblox.com/docs/workspace/streaming/slim)

> [!important] Trois conditions
> 1. Le jeu doit être **enregistré sur Roblox**, pas seulement en fichier local.
> 2. **Team Create** doit être activé.
> 3. Les modèles doivent exister **dans le fichier**, pas être créés par un script pendant la partie.
>
> C'est à cause du point 3 que l'Assembleur se lance **dans Studio**, une seule fois, et non au démarrage de la partie : les objets sont ensuite enregistrés avec le fichier.

## Les effets transparents

Eau, brume et fumée redessinent plusieurs fois les mêmes pixels. La méthode : du **plein** pour le volume, une **seule** couche animée devant, et une coupure à distance. L'exemple chiffré est dans [[Eau et cascades]].

## Afficher seulement ce qui se voit

L'herbe suit une autre règle que le reste : elle n'est **pas** enregistrée dans la map. Un script la fait pousser autour du joueur, la recycle, et en met moins si le jeu ralentit. Le détail est dans [[Herbe et roches en volume]].

> [!question] Pourquoi pas tout poser d'avance ?
> Couvrir l'île demanderait des milliers de carrés, donc de la mémoire et du chargement pour des brins que personne ne regarde. 🧭

## Si ça rame, dans cet ordre 🧭

1. **Moins d'herbe** : dans `StarterPlayerScripts > Nature`, baisser `PRES` (56) et `LOIN` (136). C'est le réglage le plus efficace.
2. **Moins de plantes** : supprimer une partie des fougères et des massifs de fleurs.
3. **Moins d'ombres** : couper `CastShadow` sur les buissons.
4. **Moins de brume et d'effets** : retirer `SunRays` et `Bloom`.
5. **Des arbres plus légers** : baisser la densité des cartes dans `source/kit.py`.

> [!tip] Ne sur-optimise pas trop tôt
> Un membre de l'équipe Roblox le rappelle sur le forum : mesure d'abord, corrige ensuite. 🟡 [DevForum 3127146](https://devforum.roblox.com/t/real-world-building-and-scripting-optimization-for-roblox/3127146)
