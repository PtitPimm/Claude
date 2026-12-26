---
title: Quel niveau 3D faut-il
tags: [3d, débutant]
---

# Quel niveau 3D faut-il ?

> [!abstract] Réponse courte
> **Pour modifier cette map : aucun.** Le kit de 100 modèles est fourni ; tu poses, tournes, agrandis et teintes dans Studio.
> **Pour créer tes propres objets lisses : un niveau intermédiaire en Blender.** Il faut savoir arrondir, lisser et déplier un objet simple.
> **Pour du réalisme : un niveau avancé**, et souvent une équipe.

## L'échelle des niveaux

Ce découpage est le mien 🧭 ; les faits techniques sont sourcés.

| Niveau | Tu sais… | Outils | Ce que ça permet |
|---|---|---|---|
| **0. Placer** | Poser, tourner, teinter des objets existants | Studio | Agrandir cette île avec le kit |
| **1. Sculpter le sol** | Terrain, eau, lumière | Studio | Une île entière, belle avant même les objets |
| **2. Formes simples** | Modéliser puis **arrondir et lisser** | Blender | Rochers, caisses, clôtures, bancs |
| **3. Style peint** | Déplier (*UV*), textures, feuillage en cartes | Blender + peinture | Arbres, maisons : **le style de cette map** |
| **4. Réalisme** | Tout cela, plus photogrammétrie et optimisation fine | Souvent une équipe | Démos comme *Beyond the Dark* |

> [!tip] Le meilleur rapport effort / beauté 🧭
> Le **niveau 1**. Le terrain, la lumière et la palette font la plus grande partie de l'ambiance, sans une minute de Blender. Voir [[Terrain et eau]] et [[Lumière et ambiance]].

![[kit-mobilier.jpg]]
*Une partie du kit fourni : du mobilier prêt à poser.*

## Ce qui compte plus que la technique

1. **La silhouette.** Roblox conseille de garder juste assez de géométrie pour qu'on reconnaisse l'objet à sa forme. 🟢 [Develop polished assets](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets)
2. **La réutilisation.** Dans *Beyond the Dark*, 90 % de l'architecture vient d'une poignée de *trim sheets*. 🟢 [Building architecture](https://create.roblox.com/docs/resources/beyond-the-dark/building-architecture)
3. **La cohérence.** Dix objets simples du même style valent mieux qu'un chef-d'œuvre entouré d'objets étrangers. 🧭

> [!warning] L'erreur classique du débutant 🧭
> Apprendre Blender pendant des mois *avant* d'avoir une map qui se joue. Teste d'abord le plan. Tu sauras ensuite exactement **quels objets** méritent d'être modélisés.

## Combien de temps ?

Un éditeur d'outils 3D avance « un après-midi » pour débuter dans Studio, contre « des mois de pratique » pour Blender. 🟠 [Nilo](https://nilo.io/articles/beginner-guide-roblox-3d-modeling) — cette entreprise vend un outil concurrent, donc prends l'écart avec prudence.

## Et l'intelligence artificielle ?

Roblox propose deux aides officielles :

- **La génération de modèles** depuis un texte, avec un nombre maximum de triangles réglable. 🟢 [Model generation](https://create.roblox.com/docs/parts/model-generation)
- **Les modèles procéduraux** : un script construit l'objet selon des paramètres. 🟢 [Procedural models](https://create.roblox.com/docs/parts/procedural-models) C'est l'idée suivie ici : tout le kit sort d'un programme, `source/kit.py`.

Utile pour remplir un décor. Pour un repère important, garde la main : c'est lui qui donne son identité à la map. 🧭

➡️ Suite : [[Parts, MeshParts et unions]] · [[Apprendre Blender pour Roblox]]
