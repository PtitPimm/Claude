---
title: Méthode pas à pas
tags: [méthode]
---

# Méthode pas à pas

> [!abstract] La règle d'or
> **Ne décore jamais un plan que tu n'as pas testé en marchant dedans.** Déplacer un cube prend une seconde ; déplacer un village décoré, une soirée.

```mermaid
graph LR
    A[1. Idée] --> B[2. Plan 2D] --> C[3. Blockout] --> D{4. Test}
    D -->|À revoir| C
    D -->|C'est bon| E[5. Décor] --> F[6. Optimisation] --> G{7. Test mobile}
    G -->|Ça rame| F
    G -->|Fluide| H[8. Publication]
```

## 1. L'idée : une phrase et dix images

- [ ] Écrire : « Le joueur est ___, il veut ___, il se trouve ___. »
- [ ] Rassembler une dizaine d'images de référence et **choisir un style unique**. 🟢 [Develop polished assets](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets)

## 2. Le plan 2D

- [ ] Dessiner de haut : arrivée, centre, quartiers, chemins, repères.
- [ ] Partir de l'histoire et descendre du général au détail : monde → quartier → activité. 🟢 [Rogers](https://www.youtube.com/watch?v=P4uPwhSqW8Q) L'équipe de *Duvall Drive* a aussi commencé par un plan 2D. 🟢 [Construct the house](https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/construct-the-house)

## 3. Le blockout

- [ ] Que des volumes simples, une couleur par quartier. Ici, les cubes sont **permis** : c'est un brouillon, personne ne le verra.
- [ ] Une silhouette de 5 studs à chaque endroit important.
- [ ] Aucune décoration. Pas un arbre.

> [!quote] Pourquoi pas juste un dessin ?
> « Un blockout se joue, un croquis non. » Idée centrale du Level Design Book. 🟡 [Blockout](https://book.leveldesignbook.com/process/blockout)

![[b1-blockout-aerien.jpg]]
*Le brouillon de ma map : aucun détail, mais tout est déjà décidé. Les courbes sont venues après.*

## 4. Le test

- [ ] Marcher partout, chronomètre en main.
- [ ] Faire jouer quelqu'un **sans rien lui expliquer**. Voir [[Questions de playtest]].

## 5. Le décor, du grand au petit

- [ ] **Sculpter le terrain** sur le brouillon, puis supprimer les cubes. Voir [[Terrain et eau]].
- [ ] **Régler la lumière tout de suite**, avant de décorer. Voir [[Lumière et ambiance]].
- [ ] Les repères d'abord, ils structurent tout.
- [ ] Ensuite les bâtiments, la nature, puis les petits objets.
- [ ] Construire un objet une fois, le transformer en *package*, le répéter. 🟢 [Packages](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/assemble-an-asset-library)

## 6 à 8. Optimiser, tester, publier

- [ ] Appliquer [[Optimisation et streaming]].
- [ ] Tester 10 à 15 minutes sur un vrai téléphone.
- [ ] Dérouler la [[Checklist avant publication]].
