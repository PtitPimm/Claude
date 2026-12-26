---
title: Budgets techniques
tags: [3d, performance]
---

# Budgets techniques

> [!abstract] À retenir
> Roblox **ne publie pas de budget universel**. Choisis un téléphone modeste comme référence et teste dessus. Les chiffres ci-dessous sont des points de départ.

## Pour qui construis-tu ?

🟢 [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)

- Environ **65 %** des joueurs d'un jeu typique sont sur **Android**.
- Parmi eux, environ **60 % ont 2 à 4 Go** de mémoire, 35 % ont 4 à 8 Go, 5 % davantage.
- Plus de la moitié des joueurs ont un appareil noté entre 10 000 et 20 000 sur Passmark.

## Les chiffres à connaître

| Mesure | Repère | Nature |
|---|---|---|
| Appels de dessin (*draw calls*) | < 1 000 | 🟢 **exemple** de la doc, pas une limite ([Design](https://create.roblox.com/docs/performance-optimization/design)) |
| Triangles à l'écran | < 1 000 000 | 🟢 même exemple |
| Pour téléphone bas de gamme | ≈ 500 appels et 500 000 triangles | 🟡 attribué à la conférence RDC 2024 par des comptes rendus ; je n'ai pas pu lire la source directe ([Note](https://note.com/moze_inc/n/nae78ec59ae77?hl=en)) |
| Triangles par mesh | 20 000 max | 🟢 [Specifications](https://create.roblox.com/docs/art/modeling/specifications) |
| Temps par image | 16,67 ms pour 60 images/s | 🟢 [Design](https://create.roblox.com/docs/performance-optimization/design) |
| Étendue d'un modèle | < ≈ 64 studs | 🟢 [Streaming](https://create.roblox.com/docs/workspace/streaming/techniques) |

> [!question] C'est quoi, un appel de dessin ?
> Un ordre envoyé à la carte graphique : « dessine ceci ». Dix arbres **identiques** peuvent partir en un seul ordre. Dix arbres **différents** en demandent dix. D'où la règle d'or : **répéter plutôt que varier**.
> Les appels de dessin pèsent plus que les triangles. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)

## Où en est ma map

| Mesure | Valeur | Marge |
|---|---|---|
| Triangles dans le champ de vision | ≈ 382 000 au pire | Sous le repère mobile de 500 000 |
| Triangles, monde entier | 677 949 | Jamais affichés tous ensemble |
| Plus gros mesh | 9 300 triangles | 2 fois sous la limite |
| Objets posés | 1 027, soit 1 652 MeshParts | Issus de 150 meshes seulement |
| Textures | 55 images, ≤ 1024 px | – |
| Appels de dessin | **non mesuré** | À lire dans Studio : `Maj + F2` |

Le premier chiffre est une **estimation** sur six points de vue, en supposant que Roblox réduit les objets lointains de moitié puis au quart. 🧭

> [!info] Le prix du « smooth »
> Ma première version en blocs tenait en 78 948 triangles. Le monde lisse en demande environ neuf fois plus. La marge est donc **plus mince** : c'est le premier endroit où regarder si ça rame.

> [!warning] Ces chiffres ne garantissent pas la fluidité
> Seul un test sur un vrai téléphone le dira. Roblox recommande 10 à 15 minutes, pour voir l'effet de la chauffe. 🟢 [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)
