---
title: Contrôles effectués
tags: [ma-map, qualité]
date: 2026-12-26
---

# Contrôles effectués

> [!abstract] En résumé
> Tous les contrôles automatiques sont réussis : le relief, les objets et l'assemblage sont sains **sur le papier**. Ils ne prouvent **ni le rendu exact dans Studio, ni la fluidité sur téléphone, ni le plaisir de jeu**.

## La map

| Contrôle | Résultat |
|---|---|
| Pente des chemins | ✅ 24° au maximum, pour un plafond de 35° |
| Raccord des ponts avec les berges | ✅ 0,8 stud d'écart au plus |
| Relief franchissable depuis l'arrivée | ✅ 9 lieux sur 9, 6 parcelles sur 6 |
| Phare visible dès l'arrivée | ✅ 17 points de la tour sur 17 |
| Chemins dégagés | ✅ aucun arbre ni rocher planté dedans |
| Cascades portées par la roche | ✅ 50 points sur 50 du bord arrière enfoncés d'au moins 2,5 studs |
| Objets posés au sol | ✅ 841 sur 842 à moins de 2,2 studs du relief ; un rocher à 3 studs, recalé par l'Assembleur |

## La technique

| Contrôle | Résultat |
|---|---|
| Triangles par mesh | ✅ 9 300 au maximum (limite : 20 000) |
| Triangles dans le champ de vision | ✅ ≈ 382 000 au pire, **estimation** sur 6 points de vue |
| Textures | ✅ 55 images, 1024 px au maximum |
| Raccord des textures répétables | ✅ aucun bord visible |
| Effets d'eau | ✅ 14 particules par seconde et par chute, pour un plafond que je me fixe à 25 |
| Terrain relu dans le fichier | ✅ identique à l'octet près |
| Kit relu par un autre logiciel (Blender) | ✅ les images de ce vault en viennent |

## L'Assembleur, essayé sur des imports simulés

| Essai | Pièces posées | Écart |
|---|---|---|
| Import normal | 1 652 sur 1 652 | 0 stud |
| Mauvaise unité (cm), tourné de 90°, déplacé | 1 652 sur 1 652 | 0 stud |
| Agrandi, retourné, incliné | 1 652 sur 1 652 | 0 stud |
| Pièces renommées par l'import `.glb` | 1 652 sur 1 652 | 0 stud |
| Un objet bougé à la main par erreur | Refusé, avec un message clair | – |

À chaque essai, l'eau est vérifiée aussi : 6 filets sur la courbe des chutes, 13 rubans d'écume, 6 effets avec leur image. Il se relance sans créer de doublon.

## Les défauts trouvés puis corrigés

C'est la partie la plus instructive.

| Défaut | Comment je l'ai vu | Correction |
|---|---|---|
| Feuillage tout noir | Image de contrôle | Un calcul d'ombre invalide, puis des normales limitées |
| Feuilles trop grandes sur l'arbre géant | Image de contrôle | Des cartes plus petites et plus nombreuses |
| Poutres qui perçaient le toit | Vue de près | Murs et poutres abaissés |
| Ruines semblables à des briques collées | Vue de près | De vraies pierres arrondies, inégales |
| Un tas de sable bouchait la rivière | Vue aérienne | Embouchure redessinée |
| La porte de l'arbre géant flottait devant le tronc | Vue de la forêt | Porte encastrée, racines écartées |
| Des étals tournaient le dos à l'arrivée | Vue du joueur | Étals pivotés |
| Un rocher en équilibre au sommet du volcan | Vue du port | Rochers descendus au pied |
| **La cascade tombait devant le vide**, son dos visible en dents de scie | Vue depuis le phare | Roche avancée sous la lèvre, volume fermé |
| Des boules d'écume semblables à des œufs | Vue de près | Écume aplatie, comme posée sur l'eau |

> [!tip] La leçon
> **Aucun** de ces défauts n'apparaissait dans les chiffres. Regarde ton monde à hauteur de joueur, souvent.

## Ce qui reste à vérifier par toi

- [ ] L'import réel du kit et la ligne ✅ dans *Output*
- [ ] Le rendu de la lumière : mes images viennent de Blender, pas de Roblox
- [ ] Les filets d'eau, l'écume et la fumée : leurs images viennent du kit importé. Au pire, ils sont invisibles.
- [ ] Le nombre d'appels de dessin (`Maj + F2`)
- [ ] La fluidité sur un vrai téléphone, surtout **en forêt**
- [ ] Le test avec un joueur qui découvre : [[Questions de playtest]]

Pour relancer ces contrôles : `python controler.py` dans `jeu-roblox/source/`.
