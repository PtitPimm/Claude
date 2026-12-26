---
title: Sources
tags: [sources]
date: 2026-12-26
---

# Sources

> [!important] Comment j'ai travaillé, en toute transparence
> Mon environnement **bloque la plupart des sites web**. J'ai donc distingué ce que j'ai vraiment lu de ce que je connais seulement par des résumés de recherche. Pour les sources 🟡 et 🟠, ouvre la page avant de t'appuyer dessus.

## 🟢 Lues en entier

Documentation officielle Roblox, lue depuis son [dépôt public GitHub](https://github.com/Roblox/creator-docs) (version du 24 décembre 2026) :

| Thème | Pages |
|---|---|
| Performance | [Design](https://create.roblox.com/docs/performance-optimization/design) · [Improve](https://create.roblox.com/docs/performance-optimization/improve) · [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware) · [Scene analysis](https://create.roblox.com/docs/performance-optimization/scene-analysis) |
| Streaming | [Vue d'ensemble](https://create.roblox.com/docs/workspace/streaming) · [Techniques](https://create.roblox.com/docs/workspace/streaming/techniques) · [SLIM](https://create.roblox.com/docs/workspace/streaming/slim) |
| Modélisation | [Specifications](https://create.roblox.com/docs/art/modeling/specifications) · [Textures](https://create.roblox.com/docs/art/modeling/texture-specifications) · [Meshes](https://create.roblox.com/docs/parts/meshes) · [Solid modeling](https://create.roblox.com/docs/parts/solid-modeling) |
| Construire une map | [Greybox](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/greybox-your-environment) · [Polished assets](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets) · [Asset library](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/assemble-an-asset-library) |
| Études de cas | [Beyond the Dark](https://create.roblox.com/docs/resources/beyond-the-dark/building-architecture) · [Duvall Drive](https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/construct-the-house) · [Materialize the world](https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/materialize-the-world) |
| Joueurs | [Design for Roblox](https://create.roblox.com/docs/production/game-design/design-for-roblox) · [Onboarding](https://create.roblox.com/docs/production/game-design/onboarding) · [Onboarding techniques](https://create.roblox.com/docs/production/game-design/onboarding-techniques) · [Core loops](https://create.roblox.com/docs/production/game-design/core-loops) · [Discovery](https://create.roblox.com/docs/discovery) |
| Lumière et unités | [Lighting](https://create.roblox.com/docs/environment/lighting) · [Units](https://create.roblox.com/docs/physics/units) · [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid) |

**Scott Rogers**, *Everything I Learned About Level Design I Learned from Disneyland* : [vidéo](https://www.youtube.com/watch?v=P4uPwhSqW8Q). J'ai lu la transcription automatique, soit environ 90 % de la conférence (pas la toute fin).

**Guide *studify*** : les règles du style à studs, installées comme compétence sur ton compte. Ce sont des conseils de créateur, pas des règles officielles. Sa [galerie d'images](https://roclicks.gg/assets#stud-references) n'a pas pu être consultée.

> [!note] Lecture partielle
> *Asset library*, *Discovery*, [Model generation](https://create.roblox.com/docs/parts/model-generation) et [Procedural models](https://create.roblox.com/docs/parts/procedural-models) : lues sur les parties utiles à la map, pas ligne à ligne.

## 🟡 Connues par des résumés de recherche

- David Shaver, *Invisible Intuition*, GDC 2018 : [diapositives](http://davidshaver.net/DShaver_Invisible_Intuition_GDC2018.pdf) · [version longue](http://davidshaver.net/DShaver_Invisible_Intuition_DirectorsCut.pdf)
- *The Level Design Book* : [blockout](https://book.leveldesignbook.com/process/blockout) · [wayfinding](https://book.leveldesignbook.com/process/blockout/wayfinding) · [flow](https://book.leveldesignbook.com/process/layout/flow) · [verticality](https://book.leveldesignbook.com/process/layout/verticality)
- Dan Taylor, *Ten Principles for Good Level Design* : [GDC Vault](https://www.gdcvault.com/play/1017803)
- [Étude de Wellesley](https://cs.wellesley.edu/~pmwh/mvmap/papers/open_world_elements/open_world_elements.html) sur les cinq éléments de Kevin Lynch
- Compte rendu de la conférence RDC 2024 : [Note](https://note.com/moze_inc/n/nae78ec59ae77?hl=en)
- Popularité : [Beebom](https://beebom.com/roblox-2026-replay-stats-revealed/) · [Statroblox](https://statroblox.com/top-100/2026)

## 🟠 Avis de la communauté

- Taille des maps : [simulateur](https://devforum.roblox.com/t/whats-a-good-stud-size-for-a-simulator-map/592733) · [lobby](https://devforum.roblox.com/t/how-many-studs-should-i-make-a-lobby/1458696)
- Optimisation : [blocs remplacés par des meshes](https://devforum.roblox.com/t/how-to-reduce-lag-and-optimize-map-with-many-parts/4323047)
- Apprentissage de la 3D : [Nilo](https://nilo.io/articles/beginner-guide-roblox-3d-modeling), éditeur d'un outil concurrent

## Contradictions repérées

| Sujet | Une source dit | Une autre dit | Mon choix |
|---|---|---|---|
| Hauteur de saut | 5 studs (tutoriel greybox) | 7,2 studs (référence de l'API) | 7,2, avec marge |
| Texture maximale | 4096 × 4096 | 1024 × 1024, même page | ≤ 1024 |
| Budget de triangles | 1 000 000 (exemple officiel) | 500 000 (comptes rendus RDC) | Le plus prudent |
