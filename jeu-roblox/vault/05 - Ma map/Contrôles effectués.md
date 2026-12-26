---
title: Contrôles effectués
tags: [ma-map, qualité]
date: 2026-12-26
---

# Contrôles effectués

> [!abstract] En résumé
> Douze contrôles automatiques, tous réussis. Ils prouvent que la géométrie est saine. Ils ne prouvent **ni la fluidité sur téléphone, ni le plaisir de jeu**.

| Contrôle | Résultat |
|---|---|
| Triangles | ✅ 78 948, sous le repère de 500 000 |
| Tout est ancré | ✅ |
| `CanTouch` coupé, sauf au point d'apparition | ✅ |
| Deux matières seulement (plastique, néon) | ✅ |
| 212 modèles SLIM, tous ≤ 64 studs | ✅ |
| Aucune paire de faces superposées visible | ✅ parmi les pièces droites |
| 13 lieux accessibles à pied **sans sauter** | ✅ |
| Aucun trou sans issue | ✅ |
| Phare visible à 100 % depuis l'apparition | ✅ |
| Chaque quartier montre son repère à l'entrée | ✅ |
| Aucun objet n'en traverse un autre | ✅ parmi les pièces droites |
| Socles et poteaux posés au sol | ✅ |

## Les défauts trouvés puis corrigés

C'est la partie la plus instructive.

| Défaut | Comment je l'ai vu | Correction |
|---|---|---|
| Le portique coupait le sommet du phare | Vue à hauteur de joueur | Linteau relevé de 16 à 22 studs |
| Le voilier traversait la jetée | Contrôle automatique | Bateau et jetée déplacés |
| Le pin géant était caché depuis la lisière | Calcul de ligne de vue | Un couloir sans arbres |
| La grande arche était masquée par une colonne | Calcul de ligne de vue | Colonnes décalées |
| Des centaines de faces superposées scintillaient | Contrôle automatique | Décalages minuscules |
| On voyait les raccords dans l'eau | Image de contrôle | Une seule dalle par plan d'eau |

## Ce qui reste à vérifier par toi

- [ ] Ouverture dans Roblox Studio
- [ ] Rendu réel de la lumière et des studs (mes images sont des **aperçus approchés**, faits hors de Roblox)
- [ ] Nombre d'appels de dessin (`Maj + F2`)
- [ ] Fluidité sur un vrai téléphone
- [ ] Le test avec un joueur qui découvre : [[Questions de playtest]]

> [!note]- Rapport complet du contrôle
> ```text
> Pièces visibles : 6579   Triangles (12 par bloc) : 78948
>   avec ombre : 3169  avec collision : 4434  transparentes : 9  lumières : 38
>      2593 Terrain
>      2125 Decor
>      1371 Quartiers
>       176 Escaliers
>       133 Mer
>       114 Eau
>        38 Ponts
>        29 Horizon
> ✅ Triangles sous 500 000 (repère communautaire mobile) 78948
> ✅ Tout est ancré 
> ✅ CanTouch coupé partout sauf le point d'apparition 
> ✅ Un seul type de matière + néon 
>   pièces néon : 68
> ✅ 212 modèles SLIM, tous ≤ 64 studs []
> ✅ Aucune paire de faces coplanaires visibles 0
> Trajets à pied sans sauter, à 16 studs/s :
>     Fontaine (place)          190 studs (grille)  ≈   12 s
>     Parcelle 3                308 studs (grille)  ≈   19 s
>     Moulin                    350 studs (grille)  ≈   22 s
>     Port                      306 studs (grille)  ≈   19 s
>     Bout de la jetée sud      332 studs (grille)  ≈   21 s
>     Pont du voilier           364 studs (grille)  ≈   23 s
>     Forêt, campement          400 studs (grille)  ≈   25 s
>     Pin géant                 418 studs (grille)  ≈   26 s
>     Ruines, Grande Arche      428 studs (grille)  ≈   27 s
>     Ruines hautes             482 studs (grille)  ≈   30 s
>     Phare, porte              608 studs (grille)  ≈   38 s
>     Crique, coffre            154 studs (grille)  ≈   10 s
>     Pont interrompu           260 studs (grille)  ≈   16 s
> ✅ Tous les lieux accessibles à pied, sans saut obligatoire []
> ✅ Aucun trou sans issue (en sautant) 0 cases []
> Visibilité des repères (part des points visibles) :
>     phare   depuis caméra, point d'apparition     100% []
>     phare   depuis yeux du joueur, apparition     100% []
>     phare   depuis haut des marches               100% []
>     phare   depuis place, côté sud                 87% [('Fontaine/MiniToit', 3), ('Fontaine/MiniFeu', 1)]
>     phare   depuis entrée de la forêt               3% [('Arbre/Feuillage', 21), ('Arbre/Bosse', 6), ('Secteur_3_2/Bord', 2)]
>     phare   depuis pont des ruines                 63% [('Arbre/Feuillage', 5), ('Arbre/Bosse', 3), ('Secteur_5_2/Bord', 2)]
>     moulin       depuis l'entrée du quartier 100% []
>     voilier      depuis l'entrée du quartier 100% []
>     pin géant    depuis l'entrée du quartier 100% []
>     Grande Arche depuis l'entrée du quartier 100% []
>     depuis le meilleur point du bord de la place : {'phare': '100%', 'moulin': '100%', 'voilier': '100%', 'pin géant': '100%', 'Grande Arche': '100%'}
> ✅ Le phare est entièrement visible au point d'apparition 
> ✅ Chaque quartier montre son repère dès l'entrée (≥ 50 %) 
> ✅ Aucun objet distinct n'en traverse un autre []
> ✅ Socles et poteaux posés au niveau du sol []
> 
> RÉSULTAT : tout est bon
> ```
