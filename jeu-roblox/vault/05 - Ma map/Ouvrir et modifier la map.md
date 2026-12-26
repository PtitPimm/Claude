---
title: Ouvrir et modifier la map
tags: [ma-map, tutoriel]
---

# Ouvrir et modifier la map

> [!abstract] En bref
> Deux fichiers, trois gestes : **ouvrir** l'île, **importer** le kit d'objets, **coller une ligne**. Compte une dizaine de minutes, surtout d'attente. 🧭

## Les deux fichiers

Ils sont dans `jeu-roblox/map/`, à côté de ce vault.

| Fichier | Ce qu'il contient |
|---|---|
| `IlesDuPhare.rbxl` | L'île : relief, eau, herbe, ciel, lumière, zones, et l'**Assembleur** |
| `KitIlesDuPhare.glb` | Les 100 modèles lisses et leurs textures |

> [!question] Pourquoi pas un seul fichier ?
> Dans Roblox, les meshes et les images importés doivent être **envoyés sur ton compte**. Je ne peux pas le faire à ta place. Studio s'en charge pendant l'import, et l'Assembleur pose ensuite les 1 468 objets tout seul.

## Étape 1 : ouvrir l'île

1. Installe **Roblox Studio** (gratuit) depuis [create.roblox.com](https://create.roblox.com) et connecte-toi.
2. **File > Open from File**, choisis `IlesDuPhare.rbxl`. Tu vois l'île nue : relief, plage, mer.
3. **File > Save to Roblox**. Cela crée le jeu sur ton compte ; il reste **privé** tant que tu ne le rends pas public.

## Étape 2 : importer le kit

1. **File > Import**, choisis `KitIlesDuPhare.glb`. 🟢 [Importer](https://create.roblox.com/docs/studio/importer)
2. Laisse **tous les réglages par défaut**. Vérifie seulement que **Add to Workspace** est coché et **Merge Meshes** décoché.
3. Clique sur **Import** et attends la fin de l'envoi.
4. Un modèle apparaît dans la scène, avec tous les objets alignés. **Ne le déplace pas, ne le renomme pas.**

## Étape 3 : une seule ligne

1. Ouvre la **barre de commande** : **Window > Script > Command Bar**, ou `Ctrl + 9` (`⌘ 9` sur Mac). 🟢 [Command Bar](https://create.roblox.com/docs/studio/overview#command-bar)
2. Colle cette ligne, puis **Entrée** (ou le bouton **Run**) :

```lua
require(game.ServerStorage.Assembleur)()
```

3. La fenêtre **Output** affiche une ligne ✅ avec le nombre de pièces posées : **1946** attendues.
4. **Play** (`F5`). Marche jusqu'au phare, puis enregistre.

> [!warning] Ce que je n'ai pas pu vérifier
> Je n'ai pas Roblox Studio dans mon environnement. Le fichier a été écrit puis **relu à l'identique**, et l'Assembleur a réussi cinq essais **simulés** : voir [[Contrôles effectués]]. Mais **l'import réel n'a jamais été fait**. Si un message t'étonne, copie-le-moi.

## Si quelque chose coince

| Message ou symptôme | Que faire |
|---|---|
| « Kit introuvable » | L'étape 2 n'est pas finie : importe le `.glb`, puis relance la ligne |
| « Le kit a été déplacé ou déformé » | Supprime le kit, réimporte-le sans y toucher |
| « pièces sans texture » | L'envoi des images n'est pas fini. Attends une minute et réimporte. Des pannes de ce genre ont déjà été signalées. 🟡 [DevForum](https://devforum.roblox.com/t/pbr-textures-fail-to-load-in-game-and-texturepack-uploads-return-http-429/5045469) |
| Certains objets sont absents, puis arrivent | Ils sont en cours de vérification par Roblox : patiente |
| Pas d'herbe en volume quand tu édites | C'est normal : elle pousse seulement en jeu, autour du joueur. Lance **Play** |
| L'herbe traverse ta construction | Donne-lui l'étiquette `SansHerbe` (fenêtre **Properties**, section **Tags**) |
| Tu veux recommencer | Relance la ligne : elle efface d'abord ce qu'elle avait posé |

> [!danger] Relancer la ligne efface tes déplacements
> Elle remet **tous** les objets à leur place d'origine. Range tes propres ajouts dans un dossier à toi, hors de `Objets`.

## S'y retrouver dans l'Explorer

```text
Workspace
├─ Terrain       relief, eau, herbe, nuages
├─ Objets        créé par l'Assembleur
│  ├─ Reperes    phare, moulin, arbre géant, arche, voilier, portail
│  ├─ Batiments, Mobilier, Rochers, Nature
│  ├─ Ouvrages    ponts, cascades, rubans d'écume
├─ Jouable       point d'arrivée, 8 zones, 6 parcelles, limites
└─ Vie           fumée, embruns, lucioles
StarterPlayer > StarterPlayerScripts
├─ Ambiance      ailes du moulin, écume, effets
└─ Nature        l'herbe autour du joueur
ReplicatedStorage
└─ Prairie       les 9 carrés d'herbe, créés par l'Assembleur
ServerStorage
├─ Assembleur
└─ KitIlesDuPhare   le kit, prêt pour tes ajouts
```

Les zones portent l'étiquette « Zone », les parcelles « Parcelle » avec un attribut `Numero` : tes scripts pourront les retrouver.

## Ajouter un objet

1. Dans `Workspace > Objets`, copie un objet qui te plaît (`Ctrl + D`).
2. Déplace-le, tourne-le, agrandis-le.
3. Pour changer sa couleur : ouvre l'objet, sélectionne `Texture`, puis sa propriété `Color`.

## Régler l'herbe

Ouvre `StarterPlayer > StarterPlayerScripts > Nature`. Les réglages sont en haut du script :

| Réglage | Valeur | Effet |
|---|---|---|
| `PRES` | 56 | Jusqu'où poussent les brins fins |
| `LOIN` | 136 | Jusqu'où poussent les brins larges |
| `VENT` | 40 | Jusqu'où l'herbe ondule |

Pour ne plus avoir d'herbe à un endroit, peins le terrain avec une autre matière que *Grass* ou *LeafyGrass*.

## Changer le plan entier (facultatif)

Relief, chemins, parcelles et bâtiments sont décrits dans `jeu-roblox/source/plan.py`. Le mode d'emploi est dans `jeu-roblox/README.md`. Régénérer **remplace** les fichiers de `map/` : garde une copie de ton travail.
