---
title: Chemins et circulation
tags: [map, circulation]
---

# Chemins et circulation

> [!abstract] À retenir
> Prévois **trois sortes de chemins** : l'évident, le secret, le rapide. Et referme-les en boucles.

## Trois chemins, trois plaisirs

D'après Scott Rogers 🟢 [vidéo](https://www.youtube.com/watch?v=P4uPwhSqW8Q) :

| Chemin | Rôle | Ce qu'il fait ressentir | Dans ma map |
|---|---|---|---|
| **Principal** | Large, sol lisse, évident | « Je sais où aller » | 11 à 14 studs, terre claire |
| **Secret** | Étroit, discret | « J'ai été malin » | Sentier de 5 studs vers la crique |
| **Rapide** | Train, téléportation, raccourci | « Je gagne du temps » | À ajouter : voir [[Idées pour la suite]] |

> [!tip] La largeur raconte une histoire
> Un passage étroit et dense évoque l'aventure ; un espace large donne une impression de liberté. 🟢 [Rogers](https://www.youtube.com/watch?v=P4uPwhSqW8Q)
> Roblox utilise la même idée avec les arbres : **denses, ils ferment ; clairsemés, ils invitent**. 🟢 [Duvall Drive](https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/construct-the-house)

## Les règles qui évitent les problèmes

- **Une fourche = deux ou trois choix, pas six.** Roblox parle de *choice overload*, la surcharge de choix. 🟢 [greybox](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/greybox-your-environment)
- **Deux sorties au point d'apparition.** Une seule crée un bouchon. 🟢 [greybox](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/greybox-your-environment)
- **Pas de couloir tout droit.** Courbe la route pour qu'on n'en voie pas la fin. 🟢 [Duvall Drive](https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/construct-the-house) et [Beyond the Dark](https://create.roblox.com/docs/resources/beyond-the-dark/building-architecture)
- **Toujours quelque chose au bout d'une impasse** : un coffre, une vue, un détail drôle. 🟢 [Rogers](https://www.youtube.com/watch?v=P4uPwhSqW8Q)
- **Voir un lieu ne suffit pas à y aller** : il faut aussi un chemin lisible. 🟡 [Level Design Book, flow](https://book.leveldesignbook.com/process/layout/flow)

## La grande boucle de ma map

```mermaid
graph TD
    S[Arrivée] --> P((Place))
    P --> F[Forêt] --> H[Phare]
    P --> R[Ruines] --> H
    P --- L[Parcelles et moulin]
    P --- Q[Port]
    Q --- R
    S -.sentier.- C[Crique cachée]
    S -.sentier.- X[Pont interrompu]
```

On monte au phare par la forêt, on redescend par les ruines : jamais deux fois le même trajet.

> [!note] Pourquoi l'arrivée est quand même droite
> L'allée d'arrivée ondule à peine : elle casse volontairement la règle du « pas tout droit ». C'est la *Main Street*, elle existe pour montrer le but. La règle s'applique ensuite, dans les quartiers. 🧭
