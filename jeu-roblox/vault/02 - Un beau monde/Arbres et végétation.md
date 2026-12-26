---
title: Arbres et végétation
tags: [beauté, nature]
---

# Arbres et végétation

> [!abstract] À retenir
> Un bel arbre stylisé est un **nuage de touffes de feuilles, éclairé comme une boule**. Tout le secret tient dans cette deuxième moitié de phrase.

![[kit-nature.jpg]]

## Comment est fait un arbre « nuage »

La méthode vient de la communauté Roblox 🟠 [Ultimate Guide to Stylized Trees](https://devforum.roblox.com/t/ultimate-guide-to-stylized-trees-on-roblox/1124673) :

1. **Un tronc** évasé et courbé, avec deux ou trois branches.
2. **Des boules imaginaires** qui dessinent la forme de la couronne.
3. **Des cartes** : de petits panneaux plats, posés sur ces boules, avec une image de feuilles à fond transparent.
4. **Des normales de sphère** : on dit à la lumière que chaque carte fait partie d'une grosse boule. 🟠 [Explication sur le DevForum](https://devforum.roblox.com/t/trying-to-make-stylized-trees-correctly/1359589)

> [!example] Pourquoi l'étape 4 change tout
> Sans elle, chaque carte reçoit la lumière à sa façon : l'arbre scintille de taches claires et noires.
> Avec elle, le haut est clair, le bas est sombre, et l'arbre paraît **doux et plein**.
> Dans Blender : modificateur **Data Transfer** → *Face Corner Data* → *Custom Normals*, depuis une sphère.

## Les réglages Roblox, pour les feuilles en cartes

| Réglage | Valeur | Pourquoi |
|---|---|---|
| `SurfaceAppearance.AlphaMode` | `Transparency` | Découpe les feuilles selon l'image 🟢 [doc](https://create.roblox.com/docs/art/modeling/surface-appearance#alpha-modes) |
| `CanCollide` du feuillage | Non | On traverse les feuilles, pas le tronc 🧭 |
| `CastShadow` des herbes et fleurs | Non | Des ombres minuscules coûtent cher et se voient peu 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve) |
| Bords de l'image | Couleur prolongée sous la transparence | Évite le liseré sombre 🟠 [DevForum](https://devforum.roblox.com/t/stylized-foliage-feedback/2894617) |

> [!warning] Le vrai coût des feuilles, c'est la superposition
> Le personnel de Roblox conseille d'éviter que la caméra traverse beaucoup de touffes à la fois : chaque couche transparente est redessinée (*overdraw*). 🟡 [Texture atlases, Roblox Staff](https://devforum.roblox.com/t/texture-atlases-creating-foliage-texture-and-meshes/3171224)
> C'est **le premier point à surveiller** dans ma forêt sur un téléphone modeste.

## Placer la nature

- **Des bouquets, puis du vide.** Une répartition régulière fait « verger ». 🧭
- **Du grand vers le petit** : arbre, buisson à son pied, fleurs autour. 🧭
- **La couleur du feuillage suit celle du sol.** Un vert d'arbre étranger au vert de l'herbe paraît collé. 🟡 [Reakol, transcription](https://prepublish.ai/youtube-transcript/Gfw_QrmMjPg)
- **Dense, ça ferme ; clairsemé, ça invite.** 🟢 [Duvall Drive](https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/construct-the-house)

| Dans ma map | Nombre |
|---|---|
| Arbres et palmiers | 154, en 7 modèles |
| Buissons | 95 |
| Massifs de fleurs et de trèfles | 409, en 7 modèles |
| Fougères, roseaux, hautes herbes, grandes feuilles, lierre | 248 |
| Rochers et parois | 309, en 9 modèles |
| Herbe | Pousse autour du joueur : voir [[Herbe et roches en volume]] |

> [!info] Deux recettes selon la taille 🧭
> Les **arbres** utilisent des cartes transparentes : il faudrait trop de triangles pour dessiner chaque feuille.
> Les **petites plantes** sont en triangles pleins, sans transparence : à cette taille, c'est à la fois plus net et plus léger.

➡️ Ensuite : [[Herbe et roches en volume]]
