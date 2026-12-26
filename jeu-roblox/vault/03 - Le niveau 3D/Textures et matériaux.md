---
title: Textures et matériaux
tags: [3d, textures]
---

# Textures et matériaux

> [!abstract] À retenir
> Cette note est le **mémo technique**. Pour apprendre à les peindre, lis [[Peindre de belles textures]].
> Règle simple : **peu d'images, bien partagées, jamais plus grandes que nécessaire.**

## Deux objets Roblox à connaître

| Objet | S'applique à | Usage |
|---|---|---|
| `SurfaceAppearance` | Un `MeshPart` | Objets importés : couleur, relief, rugosité, métal, émission 🟢 [doc](https://create.roblox.com/docs/art/modeling/surface-appearance) |
| `MaterialVariant` | Parts **et terrain** | Sols, falaises, chemins 🟢 [doc](https://create.roblox.com/docs/parts/materials) |

Dans ma map, **les objets et le terrain partagent les mêmes images** : la roche d'un galet est celle de la falaise. C'est ce qui les fait tenir ensemble. 🧭

## Quelle taille d'image ?

🟢 [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)

| Objet | Résolution conseillée |
|---|---|
| ≈ 5 × 5 studs | 256 × 256 |
| ≈ 10 × 10 studs | 512 × 512 |
| ≈ 20 × 20 studs | 1024 × 1024 |

- Une image de 1024 pèse **quatre fois** une image de 512. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)
- La même page annonce un support jusqu'à 4096 **et**, plus bas, un maximum de 1024 pour certaines textures. C'est incohérent dans la doc elle-même : reste à 1024 ou moins.
- **Ma map : 58 images** (16 matières et 3 effets d’eau), 1024 px au maximum. Toutes les petites plantes partagent une palette de **256 px**.

## Le mode de transparence (`AlphaMode`)

| Mode | Effet | Pour quoi |
|---|---|---|
| `Opaque` | Ignore la transparence | Murs, pierres |
| `Overlay` (par défaut) | Laisse voir la couleur de la pièce dessous | Variantes de couleur |
| `Transparency` | **Découpe** l'objet | Feuilles, grillage |
| `TintMask` | Teinte seulement une partie de l'image | Un vêtement, un auvent |

🟢 [Alpha modes](https://create.roblox.com/docs/art/modeling/surface-appearance#alpha-modes)

## Trois pièges à connaître

> [!warning] 1. La transparence coûte cher
> Plusieurs couches transparentes l'une devant l'autre sont redessinées à chaque fois (*overdraw*). 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)

> [!warning] 2. La teinte du terrain ne marche pas partout
> `Terrain:SetMaterialColor` n'agit pas sur une matière personnalisée. La couleur doit être **dans l'image**. 🟢 [Custom terrain materials](https://create.roblox.com/docs/parts/custom-terrain-materials)

> [!warning] 3. On ne change pas ces images en cours de partie
> Roblox les prépare à l'avance : en général, un script de jeu ne peut pas modifier un `SurfaceAppearance`. 🟢 [Surface appearance](https://create.roblox.com/docs/art/modeling/surface-appearance) C'est pourquoi l'assemblage se fait **dans Studio**, une fois pour toutes.
