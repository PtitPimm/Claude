---
title: Lumière et ambiance
tags: [beauté, lumière]
---

# Lumière et ambiance

> [!abstract] À retenir
> C'est le réglage le plus **rentable** : dix minutes de lumière changent plus une map que dix heures d'objets. 🧭
> Recette : **soleil bas et doré, ombres colorées, voile d'air léger, contraste à peine poussé.**

![[03-arrivee-joueur.jpg]]

## Les réglages, un par un

Le tutoriel officiel d'extérieur sert de base 🟢 [Enhance outdoor environments](https://create.roblox.com/docs/tutorials/use-case-tutorials/lighting/enhance-outdoor-environments). J'ai adapté les valeurs pour un après-midi clair plutôt qu'une soirée.

| Où | Propriété | Tutoriel Roblox | Ma map | À quoi ça sert |
|---|---|---|---|---|
| Lighting | `LightingStyle` | Realistic | Realistic | Ombres précises, lumières locales |
| Lighting | `EnvironmentDiffuseScale` et `SpecularScale` | 1 | 1 | Les textures réagissent au ciel |
| Lighting | `ClockTime` | 17 | réglée par l'Assembleur | Soleil bas : relief et ombres longues |
| Lighting | `OutdoorAmbient` | 156, 136, 176 | 142, 140, 176 | **Ombres lavande**, jamais grises |
| Atmosphere | `Density` | 0,272 | 0,3 | Épaisseur de l'air |
| Atmosphere | `Haze` | 1 | 1,4 | Voile à l'horizon |
| Atmosphere | `Color` | 85, 78, 54 | 206, 226, 240 | Bleu pâle plutôt que brun du soir |
| ColorCorrection | `Saturation`, `Contrast` | – | 0,14 et 0,08 | Couleurs un peu plus franches |
| Bloom | `Intensity` | – | 0,35 | Halo doux autour des lanternes |
| Terrain | `Clouds.Cover` | – | 0,52 | Nuages animés 🟢 [Clouds](https://create.roblox.com/docs/environment/clouds) |

> [!question] Quelle densité d'atmosphère choisir ?
> Les conseils se contredisent : certains guides indiquent 0,15 à 0,25, d'autres 0,5 et plus. 🟡 La doc officielle montre 0,272. **Règle-la à l'œil**, depuis le point d'arrivée, jusqu'à ce que le repère principal reste net et que le lointain bleuisse. 🧭

> [!tip] Garder le premier plan net
> `Atmosphere.StartDistance` repousse le début du voile. À 250, tout est clair sur 250 studs, puis la brume s'installe. 🟢 [Atmosphere](https://create.roblox.com/docs/environment/atmosphere#startdistance)

## Trois ambiances à essayer 🧭

| Ambiance | `ClockTime` | `OutdoorAmbient` | `Atmosphere` | Effet |
|---|---|---|---|---|
| **Matin frais** | 7 | 150, 160, 180 | Density 0,38 · Haze 2 | Brume, calme |
| **Après-midi doré** | 15 à 16 | 142, 140, 176 | Density 0,3 · Haze 1,4 | Gai, lisible |
| **Crépuscule** | 18 | 120, 100, 150 | Density 0,35 · Haze 2,5 | Lanternes en vedette |

Ce sont mes points de départ, non testés dans Studio. Bouge **un seul curseur à la fois**.

## Écrire la lumière comme une histoire

Beaucoup de studios dessinent une petite bande de couleurs, une par lieu, avant de décorer : un *color script*. 🟡 [GameDev.net](https://gamedev.net/blogs/entry/2298744-colour-scripts-and-lighting-keys-agreeing-the-mood-of-every-level-before-environment-art-starts)

| Arrivée | Place | Forêt | Ruines | Phare |
|---|---|---|---|---|
| Doré, ouvert | Chaleureux, vivant | Vert sombre, lucioles | Pâle, violet | Clair, venté |

> [!warning] Peu de lumières ponctuelles
> Chaque lanterne éclaire en vrai, et cela coûte. Les miennes ne projettent **pas d'ombre** et portent peu. Voir [[Optimisation et streaming]].

➡️ Voir le résultat : [[Visite guidée des Îles du Phare]]
