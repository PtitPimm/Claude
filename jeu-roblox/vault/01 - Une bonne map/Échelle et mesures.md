---
title: Échelle et mesures
tags: [map, mesures]
---

# Échelle et mesures

> [!abstract] À retenir
> Tout se mesure en **personnages**, pas en mètres. Pose toujours une silhouette de 5 studs à côté de ce que tu construis.

## Le personnage

| Donnée | Valeur | Source |
|---|---|---|
| 1 stud | 28 cm | 🟢 [Units](https://create.roblox.com/docs/physics/units) |
| Taille | environ 5 studs | 🟡 guide de créateur *studify* |
| Marche | 16 studs/s | 🟢 [Humanoid.WalkSpeed](https://create.roblox.com/docs/reference/engine/classes/Humanoid#WalkSpeed) |
| Saut | 7,2 studs | 🟢 [Humanoid.JumpHeight](https://create.roblox.com/docs/reference/engine/classes/Humanoid#JumpHeight) |

> [!warning] Une contradiction dans la doc Roblox
> Le tutoriel *greybox* parle d'un saut par défaut de **5 studs**, la référence de l'API donne **7,2**. Je me fie à l'API, et je garde une marge : un mur infranchissable fait **au moins 10 studs**.

## Le gabarit à réutiliser partout

| Élément | Mesure conseillée | Origine | Ma map |
|---|---|---|---|
| Porte ou couloir de passage | ≥ 10 studs de large | 🟢 [greybox](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/greybox-your-environment) | Arche : ≈ 23 |
| Mur infranchissable | ≥ 10 studs de haut | 🟢 idem | Falaise du phare : ≈ 34 |
| Grille de construction | 5 studs, rotations de 90° | 🟢 idem | Aucune : formes libres |
| Pente d'un chemin | ≤ 35° | 🧭 | 24° au maximum |
| Obstacle qu'on peut sauter | ≤ 6 studs | 🧭 marge sous 7,2 | – |
| Chemin principal | 11 à 16 studs | 🧭 | 14 puis 11 |
| Sentier secret | 5 à 6 studs | 🧭 | 5 |
| Clôture décorative | 3 à 4 studs | 🟡 guide *studify* | 3,8 |
| Porte de maison | 7 à 8 × 4 à 5 | 🟡 guide *studify* | ≈ 7 × 4 |

## Quelle taille de map ?

Il n'existe **pas de règle officielle**. Les avis du DevForum, à prendre comme des ordres de grandeur 🟠 :

- lobby : environ 125 à 170 studs de côté ([fil](https://devforum.roblox.com/t/how-many-studs-should-i-make-a-lobby/1458696)) ;
- map de simulateur : 500 × 500, et 1 000 × 1 000 est « probablement trop » si elle n'est pas remplie ([fil](https://devforum.roblox.com/t/whats-a-good-stud-size-for-a-simulator-map/592733)).

> [!tip] Raisonne en secondes 🧭
> 16 studs = 1 seconde de marche. Entre deux choses intéressantes, vise **5 à 10 secondes**, soit 80 à 160 studs.
