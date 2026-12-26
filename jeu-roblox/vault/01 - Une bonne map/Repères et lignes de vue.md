---
title: Repères et lignes de vue
tags: [map, orientation]
---

# Repères et lignes de vue

> [!abstract] À retenir
> Un repère sert à trois choses : **attirer**, **s'orienter**, **revenir sur ses pas**. Un grand pour toute la map, un petit par quartier.

## La leçon de Disneyland

Scott Rogers, concepteur de jeux, a bâti une conférence entière sur ce parallèle 🟢 [vidéo](https://www.youtube.com/watch?v=P4uPwhSqW8Q) :

1. À l'entrée, on voit **un seul** repère : le château, au bout de l'allée.
2. Les bâtiments cachent les autres. Pas de surcharge.
3. En arrivant au centre, **de nouveaux repères se révèlent**. C'est là qu'on choisit.
4. Dans chaque zone, un nouveau repère prend le relais.

```mermaid
graph LR
    A[Arrivée<br>1 repère : le phare] --> B[Place centrale<br>4 nouveaux repères]
    B --> C[Forêt<br>arbre géant]
    B --> D[Ruines<br>grande arche]
    B --> E[Port<br>voilier]
    B --> F[Parcelles<br>moulin]
    C --> G[Phare]
    D --> G
```

## Les outils pour guider sans panneau

La conférence de David Shaver (GDC 2018) en dresse la liste 🟡 [diapositives](http://davidshaver.net/DShaver_Invisible_Intuition_GDC2018.pdf). Les définitions courtes sont les miennes 🧭 quand elles ne sont pas détaillées dans les extraits consultés.

| Outil | Idée | Exemple ici |
|---|---|---|
| **Repère** | Un objet unique, haut, visible de loin | Phare, seul en haut de son plateau |
| **Cadre** | Une ouverture qui entoure ce qu'on doit regarder | Arche fleurie de l'arrivée |
| **Lignes directrices** | Chemins, clôtures et lanternes pointent vers le but | Lanternes le long des chemins |
| **Miettes de pain** | Une suite de petits objets qui mène quelque part | Lanternes et champignons en forêt |
| **Refus visible** | Montrer qu'on ne passe pas, sans mur invisible | Pont de bois qui s'arrête net |
| **Cacher puis révéler** | Perdre le repère de vue, le retrouver sous un autre angle | Phare masqué par la forêt |

> [!tip] Le test du clignement
> Plisse les yeux devant ton écran : la zone la plus claire doit être le chemin. Les gens vont vers la lumière. 🟢 [Rogers](https://www.youtube.com/watch?v=P4uPwhSqW8Q)

> [!example] L'erreur que j'ai faite, et corrigée
> Dans ma première version, le haut du portique **coupait le sommet du phare** juste au point d'apparition. Invisible en vue aérienne, évident à hauteur de joueur. L'arche actuelle est dessinée autour de cette vue, et un contrôle automatique vérifie que la tour est dégagée : 17 points testés, 17 visibles.
> **Leçon : toujours juger une map à hauteur de personnage.**

> [!warning] Ne pas en abuser
> Trop de repères géants, et la map « ressemble à Disneyland » : plus rien ne ressort. 🟡 [Level Design Book, wayfinding](https://book.leveldesignbook.com/process/blockout/wayfinding)

Voir aussi : [[Chemins et circulation]] · [[La première minute]]
