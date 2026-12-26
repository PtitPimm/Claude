---
title: Apprendre Blender pour Roblox
tags: [3d, blender, parcours]
---

# Apprendre Blender pour Roblox

> [!abstract] À retenir
> N'apprends que ce dont ta map a besoin. L'ordre ci-dessous va du plus utile au plus spécialisé. 🧭

## Le parcours

- [ ] **Étape 1. Un rocher.** Déplacer, extruder, redimensionner. Objectif : moins de 100 triangles.
- [ ] **Étape 2. Un arbre low-poly.** Assembler deux objets, garder des faces nettes.
- [ ] **Étape 3. Une caisse et un tonneau.** Travailler la **silhouette** : reconnaissable en noir sur blanc ?
- [ ] **Étape 4. La couleur.** Une seule petite image de palette partagée par tous tes objets.
- [ ] **Étape 5. Un kit de murs.** Mur, angle, porte, fenêtre qui s'emboîtent parfaitement.
- [ ] **Étape 6. Les UV et une *trim sheet*.** Seulement si ton style a besoin de textures.

> [!tip] L'exercice parfait
> Reprends **un seul objet** de la map et remplace-le par ton modèle : l'arbre rond, présent une cinquantaine de fois. Un petit effort, un changement visible partout.

## Les règles d'un bon export

🟢 [Specifications](https://create.roblox.com/docs/art/modeling/specifications) · [Develop polished assets](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets)

- [ ] Moins de 20 000 triangles (vise plutôt quelques centaines pour un décor)
- [ ] Objet fermé, sans trou
- [ ] Des quads, pas de faces à plus de 4 côtés
- [ ] Aucune face d'épaisseur nulle
- [ ] **Un seul** matériau et un seul jeu d'UV par mesh
- [ ] Point de pivot au même endroit pour toutes les pièces d'un kit
- [ ] Dimensions multiples de la plus petite pièce (par exemple 5 studs)
- [ ] Objets importés **séparément**, pas la map entière d'un bloc 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)

Roblox fournit aussi un module Blender officiel pour envoyer les modèles vers Studio : [Roblox Blender plugin](https://create.roblox.com/docs/art/modeling/roblox-blender-plugin).
