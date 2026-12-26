---
title: Des formes douces, pas des cubes
tags: [beauté, formes, 3d]
---

# Des formes douces, pas des cubes

> [!abstract] À retenir
> Un objet paraît « smooth » grâce à **trois choses** : une silhouette courbe, des arêtes arrondies qui accrochent la lumière, et des normales lissées. **Pas** grâce à un nombre énorme de triangles.

![[avant-apres.jpg]]
*Le même lieu. À gauche, ma première version en blocs ; à droite, la version actuelle.*

## Les trois outils du « smooth »

### 1. La silhouette
C'est le contour de l'objet, vu en ombre chinoise. Des formes rondes et des tailles exagérées donnent des silhouettes plus intéressantes. 🟡 [80 Level, modules stylisés](https://80.lv/articles/creating-modules-for-stylised-environments)

| Au lieu de… | Fais… |
|---|---|
| Un tronc en cylindre | Un tronc **évasé au pied**, un peu courbé, avec des racines |
| Un toit en deux plans | Un toit au **faîte creusé** et aux bords relevés |
| Un mur parfaitement droit | Un mur **plus large en bas** qu'en haut |
| Un rocher en pavé | Un **galet** à grandes facettes, le bas aplati |
| Un escalier | Une **pente douce** qui serpente |

### 2. L'arête arrondie (*bevel*)
Dans la réalité, aucune arête n'est tranchante. Un petit arrondi attrape un trait de lumière et l'objet cesse de ressembler à une boîte. Dans ma map, **chaque** planche, pierre et caisse a ses bords arrondis. 🧭

### 3. Les normales lissées
Une *normale* est une flèche qui dit à la lumière « la surface regarde par là ». Quand deux faces voisines partagent la même flèche, leur jonction **disparaît**.

> [!example] Le même rocher, deux rendus
> Avec des normales par face, on voit chaque triangle : c'est le style *low-poly*.
> Avec des normales lissées, le **même nombre de triangles** paraît rond.
> Dans Blender : clic droit sur l'objet, puis **Shade Smooth** ou **Shade Auto Smooth**. 🧭

## Grand, moyen, petit : un exemple

![[kit-batiments.jpg]]

| Taille | Rôle | Sur le phare |
|---|---|---|
| **Grande** | On la reconnaît à 400 studs | La tour qui s'affine |
| **Moyenne** | On la voit en approchant | Le balcon, le toit, la porte |
| **Petite** | On la découvre de près | Les fenêtres, les ferrures, les pierres du socle |

Si une taille manque, l'objet paraît vide (pas de petit) ou brouillon (pas de grand). Le principe vient de la composition classique : formes primaires, secondaires, tertiaires. 🟡 [Neil Blevins](http://www.neilblevins.com/art_lessons/composition_primary_secondary_and_tertiary_shapes/composition_primary_secondary_and_tertiary_shapes.htm)

## Combien ça coûte ?

| Objet de ma map | Triangles |
|---|---|
| Arbre | 994 à 1 406 |
| Sapin | 1 348 |
| Rocher | 320 à 1 600 |
| Maison | 4 504 à 7 146 |
| Phare | 7 544 |

La limite est de 20 000 triangles **par mesh**. 🟢 [Specifications](https://create.roblox.com/docs/art/modeling/specifications) On peut donc faire rond et rester raisonnable. Voir [[Budgets techniques]].

> [!warning] Garde des collisions simples
> Un joueur n'a pas besoin de buter contre chaque pierre. Les formes rondes utilisent des collisions simplifiées (`Hull` ou `Box`), et le feuillage n'en a aucune. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)

➡️ Ensuite : [[Peindre de belles textures]]
