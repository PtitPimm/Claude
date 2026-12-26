---
title: Ouvrir et modifier la map
tags: [ma-map, tutoriel]
---

# Ouvrir et modifier la map

## Les trois fichiers

Ils sont dans le dossier `jeu-roblox/map/`, à côté de ce vault.

| Fichier | Pour quoi faire |
|---|---|
| `IlesDuPhare.rbxl` | La map complète. **Commence par celui-ci.** |
| `IlesDuPhare_Blockout.rbxl` | La même en volumes simples, pour revoir le plan |
| `IlesDuPhare.rbxm` | À insérer dans un jeu existant |

## Ouvrir

1. Installe **Roblox Studio** (gratuit) depuis [create.roblox.com](https://create.roblox.com).
2. Double-clique sur `IlesDuPhare.rbxl`, ou dans Studio : **File > Open from File**.
3. Appuie sur **Play** (`F5`) et marche jusqu'au phare.
4. Pour garder ton travail en ligne : **File > Save to Roblox**. C'est aussi ce qui permet d'activer SLIM, voir [[Optimisation et streaming]].

> [!warning] Première ouverture
> Je n'ai pas Roblox Studio dans mon environnement. Le fichier a été écrit puis **relu sans erreur** par le même outil (*lune*), mais **jamais ouvert dans Studio**. Si quelque chose te semble étrange, note le message affiché : ça se corrige vite.

## S'y retrouver dans l'Explorer

```text
Workspace
└─ IlesDuPhare
   ├─ Terrain      le sol, découpé en secteurs de 60 studs
   ├─ Eau, Mer
   ├─ Escaliers, Ponts
   ├─ Quartiers    Arrivee, Place, Parcelles, Port, Foret, Ruines, Phare, Crique, Extension
   ├─ Decor        arbres, rochers, fleurs
   ├─ Horizon      les trois îlots lointains
   ├─ Limites      murs invisibles, au large
   └─ Zones        8 boîtes invisibles, étiquetées « Zone », prêtes pour tes scripts
```

Chaque parcelle porte un attribut `Numero`. Les ailes du moulin sont un modèle à part, `Moulin_Ailes`, pour pouvoir les animer.

## Deux façons de modifier

**À la main, dans Studio.** La plus simple. Déplace, recolore, supprime.

**Par la configuration.** Pour changer un grand morceau d'un coup : les hauteurs, les chemins et les couleurs sont dans `jeu-roblox/source/config.luau`. Le mode d'emploi est dans `jeu-roblox/README.md`.

> [!danger] Ne mélange pas les deux
> Régénérer la map **écrase** les fichiers du dossier `map/`. Dès que tu commences à travailler à la main, enregistre sous un autre nom.
