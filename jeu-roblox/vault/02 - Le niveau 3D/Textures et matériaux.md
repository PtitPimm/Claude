---
title: Textures et matériaux
tags: [3d, textures]
---

# Textures et matériaux

> [!abstract] À retenir
> Utilise d'abord les **matériaux intégrés** : ils coûtent bien moins de mémoire. Une image personnalisée doit être **petite**.

## Quelle taille d'image ?

🟢 [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)

| Objet | Résolution conseillée |
|---|---|
| ≈ 5 × 5 studs | 256 × 256 |
| ≈ 10 × 10 studs | 512 × 512 |
| ≈ 20 × 20 studs | 1024 × 1024 |

- Une image de 1024 pèse **quatre fois** une image de 512. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)
- La même page annonce un support jusqu'à 4096 **et**, plus bas, un maximum de 1024 pour certaines textures. C'est incohérent dans la doc elle-même : reste à 1024 ou moins.

## Trois techniques à connaître

1. **Texture répétable** : une image qui se carrelle sans raccord visible, sans détail trop reconnaissable.
2. ***Trim sheet*** : une seule image contenant plusieurs bandes (bois, métal, moulure), partagée par des dizaines d'objets.
3. **Teinte** : le même objet, recoloré dans Studio. Zéro image en plus.

🟢 [Develop polished assets](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets) · [Materialize the world](https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/materialize-the-world)

## Le cas des « studs »

Ma map utilise `Plastic` et les motifs de surface intégrés (`SurfaceType`). Avantage : rien à importer. Limite à connaître : Roblox a **déprécié** les SurfaceType pour l'assemblage ; seul leur **effet visuel** demeure. 🟢 [SurfaceType](https://create.roblox.com/docs/reference/engine/enums/SurfaceType)

> [!tip] Un rendu plus net
> Crée quatre `MaterialVariant` nommés `Universal`, `StudsNoGrid`, `Weld` et `Studs` dans **MaterialService**, puis passe `UtiliserVariantes` à `true` dans `config.luau`. Voir [[Ouvrir et modifier la map]].

> [!warning] La transparence coûte cher
> Plusieurs couches transparentes l'une devant l'autre sont redessinées à chaque fois (*overdraw*). 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve) Ma map n'a que 9 pièces transparentes, et **une seule dalle par plan d'eau**.
