---
title: Herbe et roches en volume
tags: [beauté, nature, performance]
date: 2026-12-26
---

# Herbe et roches en volume

> [!abstract] À retenir
> Une colline n'est pas belle parce qu'on a collé une photo d'herbe dessus. Il faut **des brins qui dépassent** et **des rochers qui sortent de la pente**. Le secret pour que ça reste fluide : n'en faire pousser qu'autour du joueur.

![[avant-apres-nature.jpg]]
*La même cascade, vue du même endroit. Seule la façon de faire la nature a changé.*

## L'herbe : de vrais brins

![[17-prairie.jpg]]

Tes deux images de référence montrent la même chose : des brins **longs, serrés, sombres au pied et dorés au bout**. Voici comment l'obtenir.

| Principe | D'où ça vient | Dans ma map |
|---|---|---|
| **Pousser par touffes** : même taille, même penchant, même ton dans une touffe | 🟡 [Ghost of Tsushima, fil résumé](https://threadreaderapp.com/scrolly/1688939411575119872) · [Unity Grass](https://cainrademan.github.io/Unity-Grass/) | 9 à 11 touffes par carré de 8 studs |
| **Au loin, moitié moins de brins, deux fois plus larges** | 🟡 [Notes sur le feuillage](https://publish.obsidian.md/xybre/3.+Reference/Creative/Development/Gamedev/Visuals/Shaders+-+Grass+and+Foliage) | Brins larges d'un seul triangle |
| **Normales vers le haut** : l'herbe prend la lumière du sol | 🟠 [Forum Unreal](https://forums.unrealengine.com/t/grass-lighting/152158) · [Polycount](https://polycount.com/discussion/comment/2725691) | Normales redressées à 80 % |
| **Pied sombre, pointe claire** : une fausse ombre gratuite | 🟠 [Polycount](https://polycount.com/discussion/comment/2725691) | Dégradé dans la palette de 256 px |
| **Des triangles pleins**, pas des cartes transparentes | 🟠 [Avis partagés](https://maximus-diximus.itch.io/kithbound/devlog/1670921/the-grass-was-the-whole-problem) | Aucune transparence, donc aucun *overdraw* |

> [!question] Et l'herbe intégrée de Roblox ?
> Elle existe et elle est gratuite : `Terrain.Decoration`, avec une hauteur réglable de 0,1 à 1. 🟢 [Terrain](https://create.roblox.com/docs/parts/terrain#grass-animation) Je la garde, courte (0,3), **sous** la mienne : elle remplit les trous.

### Le système, en cinq idées

Le script `Nature` tourne **chez le joueur**. Rien ne circule sur le réseau.

1. **Une grille.** Le monde est découpé en cases de 8 studs. Une case reçoit des carrés d'herbe tout prêts, tournés au hasard.
2. **Deux distances.** Brins larges jusqu'à **136 studs**, brins fins ajoutés par-dessus jusqu'à **56 studs**. On ajoute sans rien retirer : l'œil ne voit pas le changement.
3. **Du recyclage.** Un carré devenu trop lointain est redéposé plus près. La technique est connue sur Roblox. 🟠 [BaseGrass](https://devforum.roblox.com/t/basegrass-custom-performant-grass-system-devlog/2412333)
4. **Une milliseconde.** Le script s'arrête après 1 ms de calcul par image, et reprend à la suivante.
5. **Du vent à 40 studs.** Au-delà, personne ne le remarque. Les carrés bougent tous ensemble avec `BulkMoveTo`, que Roblox décrit comme très rapide. 🟢 [WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot#BulkMoveTo)

| Autour du joueur | Valeur |
|---|---|
| Brins affichés | ≈ 100 000 à 180 000, dans toutes les directions |
| Carrés posés | ≈ 630 à 1 120 |
| Triangles d'herbe **dans le champ** | 106 000 au pire |
| Modèles différents | 9, une seule image |
| Sur téléphone | ≈ 2,5 fois moins de carrés, sans vent |
| Si le jeu passe sous 40 images/s | Les distances se réduisent d'elles-mêmes |

🧭 Chiffres calculés par mes contrôles, sur 5 à 8 points de vue. **Pas mesurés dans Roblox.**

> [!tip] Construire sans herbe dans le salon
> Donne l'étiquette (*tag*) **`SansHerbe`** à ta construction : l'herbe ne poussera pas dessous. Les objets du dossier `Objets` sont déjà évités.

## Les roches : sculptées, puis réutilisées

![[19-pente.jpg]]

Une pente en terrain lisse garde l'air d'une nappe posée. J'ai donc **habillé 87 % de la roche nue** avec de vrais modèles.

![[kit-roches.jpg]]
*Neuf modèles suffisent pour toute l'île.*

1. **De grands plans** : on taille un bloc avec quelques coupes franches, comme au ciseau.
2. **Des strates** : des couches horizontales, plus ou moins en retrait.
3. **Des fissures** qui séparent les blocs.
4. **De la mousse et de l'ombre** peintes dans la **couleur des sommets**, sans image de plus. Roblox sait lire ces couleurs sur un mesh. 🟠 [DevForum](https://devforum.roblox.com/t/vertex-colored-meshes-using-blender-and-studio/3023162)
5. **Une forte simplification** : de 280 à 1 150 triangles à la fin.

> [!example] Neuf modèles, 309 rochers, aucun air de famille
> **Tourne, étire, fais se chevaucher.** Roblox recommande cette réutilisation 🟢 [Design](https://create.roblox.com/docs/performance-optimization/design), et des artistes font de même pour leurs falaises. 🟠 [Polycount](https://polycount.com/discussion/115306/making-modular-terrain-rocks-and-teacups) · [Unity, *Survival Kids*](https://unity.com/blog/level-layout-and-terrain-workflows-in-survival-kids)
> Enfonce toujours la base dans le sol : le raccord disparaît.

## Les plantes : presque rien, bien placé

![[kit-plantes.jpg]]

| Plante | Triangles | Combien |
|---|---|---|
| Grandes feuilles | 54 | 41 |
| Trèfles | 108 | 61 |
| Coquelicots | 132 | 65 |
| Fougère | 136 | 125 |
| Lavande | 141 | 67 |
| Marguerites | 179 | 72 |
| Lierre | 236 | 4 |

- **Une couleur par massif.** Un tapis de coquelicots se voit ; dix fleurs mélangées font du bruit. 🧭
- **Pas d'ombre portée** pour ces petites plantes : elles coûtent cher et se voient peu. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)

> [!bug] Le piège que j'ai rencontré
> Une face de mesh n'est visible **que d'un côté**. Mes pétales et mes fougères regardaient vers le sol : vus d'en haut, ils disparaissaient.
> `DoubleSided` affiche les deux côtés, 🟢 [MeshPart](https://create.roblox.com/docs/reference/engine/classes/MeshPart#DoubleSided) mais double le travail. Mieux vaut **retourner les faces**, et le vérifier : c'est maintenant un contrôle automatique.

## À vérifier dans Studio

- [ ] L'herbe apparaît quelques secondes après **Play**. Elle n'existe **pas** en mode édition : c'est normal.
- [ ] La mousse des rochers est visible (couleur des sommets).
- [ ] Le vent couche l'herbe sans saccade.
- [ ] La fluidité au milieu du pré, **sur un téléphone**.

➡️ [[Beaux jeux, textures légères]] · [[Arbres et végétation]] · [[Optimisation et streaming]]
