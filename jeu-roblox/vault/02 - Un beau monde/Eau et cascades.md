---
title: Eau et cascades
tags: [beauté, eau, performance]
date: 2026-12-26
---

# Eau et cascades

> [!abstract] À retenir
> Une belle cascade n'est pas un gros nuage de particules. C'est **un volume plein, porté par la roche**, avec un peu de mouvement devant et un peu de mousse au pied. C'est aussi la version la plus **légère** à afficher.

![[12-cascade.jpg]]

## Ce qui fait une belle eau

| Principe | D'où ça vient | Dans ma map |
|---|---|---|
| **Cinq éléments** : la chute, les éclaboussures, l'eau blanche, l'écume, la brume | 🟢 [Tutoriel Roblox](https://create.roblox.com/docs/tutorials/use-case-tutorials/vfx/create-waterfalls) | Les cinq y sont, en version simple |
| **Plusieurs vitesses.** Si toute l'eau descend au même rythme, elle paraît fausse | 🟢 [Même page](https://create.roblox.com/docs/tutorials/use-case-tutorials/vfx/create-waterfalls#configure-cascades) | Trois filets, trois vitesses |
| **L'eau accélère** en tombant : le dessin s'étire vers le bas | 🟡 [J. Broderick](http://www.jaybroderick.blog/2019/11/stylized-waterfall-fx-with-flow.html) | Texture étirée comme une vraie chute |
| **Soigner les bouts** : l'illusion casse là où l'on voit les bords, surtout en haut | 🟡 [Real Time VFX](https://realtimevfx.com/t/this-waterfall/41) | Côtés fermés, lèvre sous l'eau, rochers autour |
| **Un corps en mesh**, les particules seulement pour varier | 🟡 [Real Time VFX](https://realtimevfx.com/t/this-waterfall/41) | 504 triangles pour la grande chute |
| **Des formes nettes** : plein ou vide, peu de semi-transparent | 🟡 [Cascade inspirée de *RiME*](https://mathroodhuizen.artstation.com/blog/PNdO/stylized-vfx-in-unity-a-rime-inspired-waterfall-full-breakdown-part-4) | Mèches dessinées, bleu en aplats |
| **Un liseré d'écume** au contact de la terre et des rochers | 🟡 [Toon Water](https://roystan.net/articles/toon-water/) | Rubans d'écume sur toutes les côtes |

![[13-embouchure.jpg]]
*La petite chute, à l'embouchure : la même recette, en plus large et plus lente.*

## Pourquoi la transparence coûte cher

Quand deux surfaces transparentes se superposent, la carte graphique dessine **deux fois** les mêmes pixels. C'est l'*overdraw*.

- Roblox parle d'un effet **important** sur les performances. 🟢 [Optimize your experience](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/optimize-your-experience#delete-layered-transparencies)
- Il conseille d'éviter toute transparence autre que 0 ou 1. 🟢 [Design](https://create.roblox.com/docs/performance-optimization/design)
- Les téléphones y sont les plus sensibles. 🟡 [Arm](https://support.arm.com/documentation/102676/0100/Transparency-considerations)
- **La taille compte autant que le nombre** : de grandes particules coûtent plus que beaucoup de petites. 🟡 [Snap](https://developers.snap.com/lens-studio/features/graphics/particles/vfx-editor/vfx-graph-optimization) · [Budget de brume](https://dev.to/hiroshi_takamura_c851fe71/budget-waterfall-mist-with-particle-lifetime-before-adding-density-43n)

> [!example] L'image à retenir
> Une vitre posée sur une autre vitre, sur une autre… Le téléphone doit peindre chaque vitre. Un mur, lui, ne se peint qu'une fois.

## Ma recette, et ce qu'elle économise

1. **La chute** : un mesh **opaque** et fermé. Aucun pixel dessiné deux fois.
2. **Le voile** : trois `Beam` étroits, côte à côte. Une seule couche transparente, et le seul élément qui défile.
3. **Le pied** : une mousse opaque, sans transparence.
4. **Les particules** : trois émetteurs seulement (ronds dans l'eau, éclats, brume).
5. **Les rives** : 13 rubans d'écume opaques, qui montent et descendent doucement.

![[16-images-eau.jpg]]
*Les quatre images peintes de l'eau, calculées par `source/textures.py`.*

| Pour une grande chute | Recette du tutoriel Roblox | Ma map |
|---|---|---|
| Particules émises par seconde | ≈ 110 | **≈ 14** |
| Particules vivantes en même temps | ≈ 71 | **≈ 16** |
| Surface transparente à dessiner | ≈ 8 900 studs² | **≈ 1 100 studs²** |

🧭 Calcul fait avec les valeurs publiées dans le tutoriel, pour les particules seules (sans les `Beam`). Il compare des réglages, **pas des images par seconde mesurées**.

> [!tip] Les réglages qui aident les téléphones
> - Voile coupé au-delà de **420 studs**, particules au-delà de **170 à 240 studs**.
> - 40 % de particules en moins sur mobile, réglé **une seule fois** : modifier un émetteur en continu peut coûter très cher. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)
> - Un émetteur est plafonné à 400 particules par seconde, **100 sur mobile**. 🟢 [Particle emitters](https://create.roblox.com/docs/effects/particle-emitters#rate)
> - Tout se passe chez le joueur : rien ne circule sur le réseau.

## Une limite de Roblox à connaître

La texture d'un mesh **ne peut pas défiler** : `SurfaceAppearance` n'a pas de réglage de décalage. 🟢 [Surface appearance](https://create.roblox.com/docs/art/modeling/surface-appearance) Un `Beam`, lui, sait faire défiler la sienne avec `TextureSpeed`. 🟢 [Beams](https://create.roblox.com/docs/effects/beams) D'où ce partage : le mesh donne le **volume**, le `Beam` donne le **mouvement**.

## Le défaut que cette recherche a révélé

Ma première cascade flottait : la falaise s'arrêtait **avant** la lèvre, et l'eau tombait devant le vide. Invisible depuis la place, évident depuis le phare. La roche porte maintenant la chute sur toute sa hauteur, et un contrôle automatique le vérifie : voir [[Contrôles effectués]].

> [!tip] La leçon
> Tourne **autour** de ta cascade : d'en haut, de côté, et depuis l'endroit où le joueur arrive.

## À vérifier dans Studio

- [ ] Les mèches des filets suivent bien la chute. Le **sens** du défilement est documenté (une vitesse positive va du haut vers le bas ici). 🟢 [Beam](https://create.roblox.com/docs/reference/engine/classes/Beam#TextureSpeed) L'**orientation** de l'image ne l'est que par des créateurs, qui se contredisent sur le côté du haut : j'ai donc dessiné des mèches **symétriques**, justes dans les deux cas. 🟠 [DevForum](https://devforum.roblox.com/t/beam-texture-rendering-sideways/2087906) · [Particle FX](https://particlefx.studio/roblox/beam-textures)
- [ ] Le liseré d'écume reste visible. L'eau de Roblox ondule aussi près des côtes 🟠 [DevForum](https://devforum.roblox.com/t/improved-water-with-the-shorelines-beta/2159630) : si elle le recouvre, monte les objets `Rive_…` de 0,1 stud.
- [ ] La fluidité au pied de la chute, **sur un téléphone**.

➡️ [[Terrain et eau]] · [[Optimisation et streaming]] · [[Budgets techniques]]
