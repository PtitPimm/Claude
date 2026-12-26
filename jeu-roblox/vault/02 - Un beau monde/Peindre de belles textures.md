---
title: Peindre de belles textures
tags: [beauté, textures]
---

# Peindre de belles textures

> [!abstract] À retenir
> Une texture stylisée ne copie pas la matière : elle **raconte** la matière. De grandes formes lisibles, des creux sombres et froids, des arêtes claires et chaudes, presque pas de bruit.

![[textures.jpg]]
*Les 16 matières de la map. Toutes sont originales, calculées par `source/textures.py`.*

## Les trois images d'une matière

![[texture-pierre.jpg]]

| Image | Ce qu'elle dit | Exemple sur la pierre |
|---|---|---|
| **Couleur** (*color* ou *albedo*) | De quelle teinte est la surface | Crème, avec des joints plus bruns |
| **Relief** (*normal*) | Où sont les bosses, sans ajouter un seul triangle | Chaque pierre paraît bombée |
| **Rugosité** (*roughness*) | Brillant (noir) ou mat (blanc) | La pierre est mate, l'eau brille |

Il existe aussi le **métal** et l'**émission** (ce qui brille tout seul). Sur Roblox, ces images se rangent dans un objet `SurfaceAppearance`. 🟢 [Surface appearance](https://create.roblox.com/docs/art/modeling/surface-appearance)

## La recette, étape par étape

C'est la méthode suivie par mon script ; elle se fait aussi à la main dans Krita ou Photoshop. 🧭

1. **Dessine le relief en gris.** Blanc = haut, noir = creux. Pour des pierres : des formes arrondies, de tailles inégales.
2. **Pose un dégradé de couleurs dessus.** Creux sombres et un peu violets, sommets clairs et un peu jaunes.
3. **Assombris les creux** (*ambient occlusion*). Calculer cette ombre puis ajouter une lumière venue du haut est une technique classique du stylisé. 🟡 [Blender Artists](https://blenderartists.org/t/tutorial-create-stylized-textures-in-blender/673948) · [Polycount](https://polycount.com/discussion/175127/tutorial-create-stylized-textures-in-blender)
4. **Éclaircis les arêtes.** Un trait clair là où la main frotterait.
5. **Simplifie en touches de pinceau.** Un filtre remplace le grain par des aplats aux bords nets.
6. **Varie d'un élément à l'autre.** Une tuile un peu plus rouge, une planche un peu plus grise.
7. **Vérifie le raccord** : le bord droit doit continuer le bord gauche.

> [!question] Peindre la lumière, est-ce autorisé ?
> La doc Roblox conseille une image de couleur avec **peu ou pas** d'information de lumière, sinon le résultat peut jurer quand le soleil bouge. 🟢 [Surface appearance](https://create.roblox.com/docs/art/modeling/surface-appearance)
> Le style peint fait volontairement l'inverse : il **peint** la façon dont la lumière frappe la surface. 🟡 [80 Level, The Strings of Environment Design](https://80.lv/articles/the-strings-of-environment-design)
> **Mon compromis 🧭 :** creux et arêtes légers, sans ombre dirigée d'un seul côté. Le soleil peut donc tourner sans contradiction.

## Quand la forme fait déjà le travail

J'ai refait toutes les matières naturelles (herbe, roche, sable, terre, sous-bois, feuillage) en suivant une idée : **si la forme porte le détail, la texture doit se calmer**.

| Matière | Avant | Maintenant |
|---|---|---|
| **Roche** | Un réseau de fissures dessinées | Des aplats doux, un peu de mousse, quelques fissures fines ; les grandes sont sculptées |
| **Herbe du sol** | Un vert vif, qui se voyait seul | Un olive discret, qui se fond **sous** les brins |
| **Petites plantes** | Des cartes transparentes | Des triangles pleins et une seule palette de 256 px |

Pourquoi ça marche, et quels jeux le font : [[Beaux jeux, textures légères]].

## Une texture pour cent objets

L'équipe de *Duvall Drive* distingue trois usages 🟢 [Materialize the world](https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/materialize-the-world) :

| Type | Pour quoi | Coût |
|---|---|---|
| **Répétable** (*tiling*) | Murs, sols, toits, troncs | Très faible : une image pour tout |
| **Bandes** (*trim sheet*) | Moulures, cadres, meubles | Faible |
| **Unique** (1:1) | Une statue, un objet vedette | Élevé : à garder pour les héros |

Leur conseil : des images **propres**, sans tache reconnaissable. Un détail trop marqué se voit dès la deuxième répétition.

**Ma map n'utilise que des textures répétables**, et varie par la **teinte** : le même crépi devient crème, rose ou bleu. Changer la teinte ne demande aucune image de plus.

> [!tip] Trois erreurs fréquentes 🧭
> 1. **Trop de contraste** : la texture vole la vedette à la forme.
> 2. **Des échelles différentes** : des briques géantes à côté de petites tuiles.
> 3. **Du blanc et du noir purs** : garde de la couleur, même dans les ombres.

Les tailles d'image et les réglages Roblox sont dans [[Textures et matériaux]].

➡️ Ensuite : [[Arbres et végétation]]
