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
| Pentes habillées de rochers | ✅ 87 % de la roche nue recouverte par 221 modèles |
| Objets posés au sol | ✅ 1 083 sur 1 084 à moins de 2,2 studs du relief ; un rocher à 3 studs, recalé par l'Assembleur |

## La technique

| Contrôle | Résultat |
|---|---|
| Triangles par mesh | ✅ 6 184 au maximum (limite : 20 000) |
| Triangles dans le champ de vision | ✅ ≈ 498 000 au pire, **herbe comprise**, estimation sur 8 points de vue |
| Prairie | ✅ 106 000 triangles au pire dans le champ, une seule image de 256 px, aucune transparence |
| Plantes visibles du dessus | ✅ au moins 86 % de la surface des feuilles et des pétales |
| Textures | ✅ 58 images, 1024 px au maximum |
| Raccord des textures répétables | ✅ aucun bord visible |
| Effets d'eau | ✅ 14 particules par seconde et par chute, pour un plafond que je me fixe à 25 |
| Terrain relu dans le fichier | ✅ identique à l'octet près |
| Kit relu par un autre logiciel (Blender) | ✅ les images de ce vault en viennent |

## L'Assembleur, essayé sur des imports simulés

| Essai | Pièces posées | Écart |
|---|---|---|
| Import normal | 1 946 sur 1 946 | 0 stud |
| Mauvaise unité (cm), tourné de 90°, déplacé | 1 946 sur 1 946 | 0 stud |
| Agrandi, retourné, incliné | 1 946 sur 1 946 | 0 stud |
| Pièces renommées par l'import `.glb` | 1 946 sur 1 946 | 0 stud |
| Un objet bougé à la main par erreur | Refusé, avec un message clair | – |

À chaque essai, l'eau est vérifiée aussi : 6 filets sur la courbe des chutes, 13 rubans d'écume, 6 effets avec leur image. Il se relance sans créer de doublon.

## La prairie, essayée hors de Roblox

Le script `Nature` tourne dans un faux jeu, avec le vrai relief.

| Essai | Résultat |
|---|---|
| L'herbe pousse là où il faut, sur 4 points de vue | ✅ tous les carrés attendus retrouvés, à 0,10 stud près |
| Recyclage : on se promène, puis on revient | ✅ 1 553 pièces en tout, pas une de plus au retour |
| Le jeu rame (20 images/s) | ✅ 854 carrés, réduits à 179 |
| Le terrain n'est pas encore chargé | ✅ aucun carré, puis tout pousse |
| Téléphone | ✅ 331 carrés au lieu de 854 |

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
| **Des fleurs sans pétales**, des fougères invisibles | Planche des plantes, vue d'en haut | Faces retournées vers le ciel, et un contrôle ajouté |
| Des collines semblables à une nappe peinte | Ta remarque, images à l'appui | Vrais brins, vraies parois : [[Herbe et roches en volume]] |
| Des boules d'écume semblables à des œufs | Vue de près | Écume aplatie, comme posée sur l'eau |

> [!tip] La leçon
> **Aucun** de ces défauts n'apparaissait dans les chiffres au départ. Regarde ton monde à hauteur de joueur, souvent.

## Ce qui reste à vérifier par toi

- [ ] L'import réel du kit et la ligne ✅ dans *Output*
- [ ] Le rendu de la lumière : mes images viennent de Blender, pas de Roblox
- [ ] Les filets d'eau, l'écume et la fumée : leurs images viennent du kit importé. Au pire, ils sont invisibles.
- [ ] Le nombre d'appels de dessin (`Maj + F2`)
- [ ] L'herbe, le vent et la mousse des rochers : voir la liste dans [[Herbe et roches en volume]]
- [ ] La fluidité sur un vrai téléphone, surtout **en forêt** et **dans le pré**
- [ ] Le test avec un joueur qui découvre : [[Questions de playtest]]

Pour relancer ces contrôles : `python controler.py` dans `jeu-roblox/source/`.
