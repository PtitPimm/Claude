---
title: La première minute
tags: [map, joueurs]
---

# La première minute

> [!abstract] À retenir
> Le joueur juge ton jeu en quelques secondes. La map doit montrer **un but**, **un chemin** et **une première activité** tout de suite.

## Pourquoi c'est vital sur Roblox

Pour recommander un jeu, Roblox classe quatre signaux comme « les plus importants » 🟢 [Discovery](https://create.roblox.com/docs/discovery) :

| Signal | Ce que ça mesure | Ce que la map peut faire |
|---|---|---|
| **Play-through rate** | Combien cliquent après avoir vu le jeu | Offrir une belle vue pour la miniature |
| **First play bounce rate** ⚠️ | Combien partent très tôt (mesuré entre **61 et 180 s**) | Mener vite à quelque chose d'amusant |
| **Play days per user** | Combien de jours différents on revient | Montrer des zones pas encore ouvertes |
| **Playtime per user** | Temps de jeu (60 min max comptées par jour) | Donner des raisons d'explorer |

La colonne de droite est mon interprétation 🧭 ; Roblox ne parle pas directement de la map.

Un développeur dit avoir vu environ la moitié de ses nouveaux joueurs partir en 30 à 60 secondes 🟠 [DevForum](https://devforum.roblox.com/t/looking-for-feedback-50-of-players-leave-within-the-first-minute/4852812). Un seul témoignage, pas une statistique.

## La recette

1. **0 s : apparaître face au but.** Le personnage regarde le repère, rien ne bloque la vue.
2. **0 à 10 s : comprendre où aller.** Un seul chemin large. Roblox conseille des éléments *dans le monde* (flèches, traînées lumineuses, panneaux) plutôt que du texte. 🟢 [Onboarding techniques](https://create.roblox.com/docs/production/game-design/onboarding-techniques)
3. **10 à 20 s : arriver au centre.** Boutiques et activité principale sont là.
4. **Avant 60 s : avoir fait une action qui récompense.** « Amener vite au plaisir. » 🟢 [Onboarding](https://create.roblox.com/docs/production/game-design/onboarding)

## Mesuré sur ma map

À 16 studs par seconde, sans sauter ni nager, depuis le point d'apparition :

| Destination | Temps au plus court |
|---|---|
| Fontaine (place) | ≈ 9 s |
| Première parcelle | ≈ 11 s |
| Port | ≈ 14 s |
| Moulin | ≈ 16 s |
| Forêt, ruines | ≈ 20 à 21 s |
| Porte du phare | ≈ 25 s |

C'est un **minimum** : le calcul coupe à travers l'herbe. Un vrai joueur suit les chemins, regarde, s'arrête. Voir [[Contrôles effectués]].

![[03-arrivee-joueur.jpg]]
*Ce que voit le joueur en arrivant : le but, encadré.*
