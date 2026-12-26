---
title: Apprendre Blender pour Roblox
tags: [3d, blender, parcours]
---

# Apprendre Blender pour Roblox

> [!abstract] À retenir
> N'apprends que ce dont ta map a besoin. L'ordre ci-dessous va du plus utile au plus spécialisé. 🧭

## Le parcours

- [ ] **Étape 1. Un galet.** Une sphère (*Ico Sphere*), déformée, puis aplatie dessous. Clic droit > **Shade Smooth**.
- [ ] **Étape 2. Une caisse arrondie.** Un cube, un modificateur **Bevel**, puis **Shade Auto Smooth**. Compare avant et après : tu as compris le « smooth ».
- [ ] **Étape 3. Un tronc.** Une courbe épaissie, large au pied, fine en haut. Travailler la **silhouette** : reconnaissable en noir sur blanc ?
- [ ] **Étape 4. Les UV.** Déplier le tronc et y poser l'écorce fournie dans `textures/`.
- [ ] **Étape 5. Un buisson.** Des cartes de feuilles autour d'une sphère, avec transfert de normales. Voir [[Arbres et végétation]].
- [ ] **Étape 6. Une petite maison.** Murs plus larges en bas, toit courbe, cadres en relief.
- [ ] **Étape 7. Ta propre texture peinte.** Voir [[Peindre de belles textures]].

> [!tip] L'exercice parfait
> Reprends **un seul objet** de la map et remplace-le par ton modèle : l'arbre rond, présent 41 fois. Un petit effort, un changement visible partout.
> `KitIlesDuPhare.glb` s'ouvre aussi **dans Blender** (*File > Import > glTF 2.0*) : tu peux observer comment chaque objet est fait.

## Les règles d'un bon export

🟢 [Specifications](https://create.roblox.com/docs/art/modeling/specifications) · [Develop polished assets](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets)

- [ ] Moins de 20 000 triangles (vise 300 à 1 500 pour un décor répété)
- [ ] Objet fermé, sans trou
- [ ] Des quads, pas de faces à plus de 4 côtés
- [ ] Aucune face d'épaisseur nulle
- [ ] **Un seul** matériau et un seul jeu d'UV par mesh : un objet à trois matières s'exporte en trois meshes
- [ ] Point de pivot au même endroit pour toutes les pièces d'un kit
- [ ] Dimensions multiples de la plus petite pièce (par exemple 5 studs)
- [ ] Objets importés **séparément**, pas la map entière d'un bloc 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)

Roblox fournit aussi un module Blender officiel pour envoyer les modèles vers Studio : [Roblox Blender plugin](https://create.roblox.com/docs/art/modeling/roblox-blender-plugin).
