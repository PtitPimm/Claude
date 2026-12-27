---
name: roblox-mobs-viraux
description: Explique comment créer des mobs Roblox dans le style viral qui marche le mieux (type Steal An Egg - tenons « studs », gros yeux carrés, familiers en blocs, grands gardiens endormis, œufs assortis). Donne les proportions, la recette de l'œil, les couleurs, la méthode pour les familiers, les gardiens, les œufs et les variantes (or, argent...), la montée en qualité par biome, les erreurs à éviter et une check-list. À utiliser dès que l'utilisateur veut créer, améliorer ou corriger un mob, animal, pet, familier, monstre, boss, gardien, créature ou œuf Roblox pour un jeu « viral », simulateur, tycoon ou « vole un… », même s'il ne parle pas de style ou de tenons. Pour les décors, biomes et hubs, utiliser roblox-map-virale.
---

# Créer des mobs Roblox dans le style qui marche le mieux

Repères de confiance : **[vu]** = observé sur des images du jeu ; **[lu]** = lu dans une source citée ; **[conseil]** = règle de travail déduite de l'analyse, à ajuster.

## 1. Le style choisi, et pourquoi

Le modèle à suivre est celui de *Steal An Egg* : **826 371 joueurs en direct** le 27/12/2026 à 10 h 26 UTC, contre 104 252 pour *Steal a Brainrot* et 66 938 pour *Grow a Garden* [lu, API Roblox]. Le style n'explique pas tout ce succès, mais ses mobs font bien leur travail : on les reconnaît en une seconde, on veut les collectionner, on voit tout de suite lequel est rare.

**L'idée centrale : un mob = une silhouette + une grande idée + trois couleurs.** Si on ne le reconnaît pas en ombre noire et en tout petit, on ajoute du détail pour rien.

## 2. Les trois sortes de créatures

| | Familier (à collectionner) | Gardien (à fuir) | Œuf (à voler) |
|---|---|---|---|
| Rôle | donner envie | faire peur, avec humour | promettre quelque chose |
| Taille | 4 à 10 studs | 20 à 45 studs de long | 4 à 9 studs |
| Forme [vu] | blocs aux arêtes coupées | corps arrondi, tout en courbes | dalles empilées en gradins |
| Tenons [vu] | sur toutes les faces | posés sur les courbes, comme du plastique moulé | sur toutes les faces |
| Détail | yeux et museau | dents, rayures, griffes | **un seul** rappel de l'animal |

Le joueur mesure 5 studs : toujours le poser à côté. Le gardien doit le rendre ridicule, le familier doit pouvoir être porté.

Familier en blocs et gardien arrondi : cette différence est voulue. Elle dit sans texte « celui-là est à toi, celui-là non ».

## 3. La règle que tout le monde oublie : la qualité monte avec le biome

C'est visible quand on compare le premier biome et un biome avancé du jeu [vu] :

| | Premier biome (forêt) | Biome avancé (cerisiers) |
|---|---|---|
| Familier | 10 à 20 blocs, 2 ou 3 couleurs | formes sculptées, motifs, accessoires |
| Œuf | gros gradins, un panneau en relief | gradins fins, emblème, ailes ou cornes |
| Animaux | poule, chien, renard, ours | grue, panda roux, cerf, tigre à cornes |
| Impression | mignon, simple | précieux |

Donc **ne pas mettre toute sa force dans le premier mob**. Si la poule de départ est déjà magnifique, le joueur n'a plus rien à espérer. Prévoir dès le début une échelle :

| Palier [conseil] | Pièces | Couleurs | En plus |
|---|---|---|---|
| 1. Commun | 10 à 20 | 2 à 3 | rien |
| 2. Rare | 20 à 35 | 3 | un motif (taches, rayures) |
| 3. Épique | 30 à 50 | 3 à 4 | un accessoire (cornes, crinière, selle) |
| 4. Légendaire | 50 à 80 | 4 | une partie lumineuse |
| 5. Mythique | libre | 4 et un dégradé clair-foncé | particules, animal imaginaire |

## 4. Remplir la fiche avant de modeler

```
Animal ou idée        :
Sorte                 : familier / gardien / œuf
Biome et palier       :
Grande idée (1 seule) : ex. queue énorme, défenses, crinière de feu
3 couleurs            : principale (60-70 %), claire (20-30 %), foncée (10 %)
Expression            : naïf, grognon, endormi, fier...
```

Trouver la grande idée : prendre **ce qu'un enfant dessinerait en premier**, puis le grossir deux fois.

| Animal | Grande idée | Trois couleurs |
|---|---|---|
| Poule | crête et bavette rouges | blanc cassé, jaune, rouge |
| Renard | queue en panache | orange, crème, brun foncé |
| Ours | oreilles rondes, museau clair | brun, beige, noir |
| Grenouille | yeux sur le dessus de la tête | vert, jaune pâle, orange (pieds) |
| Lapin | oreilles deux fois trop longues | blanc, rose, gris |
| Hibou | sourcils en V | brun, crème, jaune (yeux) |
| Tortue | carapace en gradins | vert, brun, sable |
| Pingouin | gros ventre blanc | bleu nuit, blanc, orange |
| Mammouth | défenses et frange de poils | brun, brun foncé, ivoire |
| Dinosaure | mâchoire pleine de dents | vert ou orange, ventre clair, rayures foncées |
| Dragon | flammes sur le cou et la queue | noir, gris, orange lumineux |

## 5. Construire un familier

Regarde vers l'avant, posé au sol, symétrique gauche-droite. Pour un familier d'environ 8 studs de haut [conseil, tiré d'essais réussis] :

1. **Corps** : 4 large × 5 long × 3,5 haut.
2. **Tête** : aussi large que le corps ou un peu plus, 4 × 3,5 × 3,5, **posée en avant et en haut**. C'est elle qui rend mignon.
3. **Museau ou bec** : bloc plus clair qui sort de 1 à 1,5, avec le nez au bout.
4. **Yeux** (§ 6).
5. **Pattes** : 4 blocs courts de 1 à 1,6 large, hauteur au plus un tiers du corps, bouts dans la couleur foncée.
6. **Grande idée** : oreilles, queue, crête… plus grosse que ce qui semble raisonnable.
7. **Ventre et intérieur des oreilles** dans la couleur claire.
8. **Arêtes coupées** de 0,2 à 0,5 stud sur tous les gros blocs : elles accrochent la lumière et font « jouet ».

S'arrêter là et regarder. En dessous de 20 blocs, on est presque toujours au bon niveau pour un commun.

## 6. L'œil : la signature

C'est l'élément le plus important. Un mob moyen avec de bons yeux plaît, un beau mob avec de mauvais yeux paraît mort.

- **Rectangle noir debout**, environ 0,75 large × 1,15 haut pour une tête de 4 [vu : grands yeux carrés noirs].
- **Reflet blanc** en haut, vers le nez, un tiers de l'œil.
- **Petit reflet coloré** en bas, du côté opposé : bleu, vert ou orange selon l'animal.
- **Lisses, sans tenons**, et en avant de la peau d'environ 0,1.
- Écartés : l'espace entre les deux yeux vaut au moins deux largeurs d'œil.
- Visibles **de face et de trois quarts**. C'est l'angle sous lequel le joueur les voit.
- Expression : sourcil incliné vers le nez = méchant ; œil à moitié couvert = endormi ; pas de sourcil = naïf.

## 7. Couleurs et matière

- **Une couleur unie par pièce.** Taches et rayures sont des blocs ou des rubans posés dessus, jamais une texture peinte.
- Vives mais naturelles : un renard orange franc, pas fluo. Garder le fluo pour les paliers 4 et 5.
- Vérifier la différence de clarté entre les trois couleurs : en noir et blanc, on doit encore les séparer.
- **Tenons carrés à bords biseautés**, environ un par stud, sur tout sauf les yeux, dents, griffes et parties lumineuses.
- **Contour noir** pour les images de catalogue et de boutique [vu]. En jeu, le garder pour le mob visé ou porté : Roblox n'affiche que 255 `Highlight` à la fois [lu].

Si le projet demande un rendu lisse, sans tenons : garder silhouette, proportions, yeux, couleurs et paliers, et remplacer seulement les tenons par une matière lisse travaillée.

## 8. Construire un gardien

Un gardien raconte la règle du jeu : **il dort, donc on peut voler ; il se réveille, donc il faut courir.**

1. **Corps d'un seul élan**, de la queue au cou, en sections arrondies. Pas d'empilement de cubes.
2. **Tête énorme** : un quart à un tiers de la longueur. La mâchoire est une pièce à part, pour pouvoir s'ouvrir.
3. **Dents** blanches, grosses, visibles même bouche fermée [vu : large rangée de dents sur le dinosaure endormi].
4. **Ventre clair**, dos coloré.
5. **Rayures ou plaques** dans la couleur foncée, en alternant longues et courtes, sur le corps **et** les cuisses.
6. **Pattes** épaisses, griffes claires.
7. **Deux états prévus dès le début** :

| | Endormi | Réveillé |
|---|---|---|
| Position | couché, tête au sol | debout, tête en avant |
| Œil | fermé, simple trait | ouvert, sourcil incliné |
| Signe | « Zz » bleu clair géant [vu] | bandeau rouge « RUN!! » [vu] |
| Son | ronflement | rugissement court |

8. **Devant lui** : le panneau en bois avec la vitesse conseillée [vu].
9. **Le détacher du mur** derrière lui par sa couleur.

Rester un peu drôle : dents trop grandes, ronflement, petites pattes avant. Le public est jeune ; un monstre réaliste fait fuir pour de vrai.

## 9. Construire un œuf

L'œuf doit laisser deviner l'animal, sans le montrer.

1. **Forme** : 6 à 8 dalles empilées, la plus large au tiers inférieur, la plus petite en haut [vu].
2. **Couleurs** : exactement celles de l'animal, en bandes horizontales.
3. **Un panneau carré en relief** sur la face avant [vu, premiers biomes], ou un emblème pour les biomes avancés.
4. **Un seul rappel** : crête pour la poule, queue rayée pour le renard, cornes pour le dragon.
5. **Affinage par palier** : dalles de 1 stud au début, de 0,3 à 0,5 ensuite, puis ailes, cornes ou partie lumineuse.
6. **Nid** : anneau de rondins bruns, trois à quatre œufs de tailles différentes par gardien.

Test : montrer l'œuf seul et demander à quel animal il appartient. Deux réponses possibles, c'est parfait ; aucune, il manque le rappel.

## 10. Variantes : beaucoup de contenu, peu de travail

- **Or, argent, rubis, arc-en-ciel** : le même mob repeint dans **une seule teinte**, en gardant clair et foncé. **Les yeux restent noirs**, sinon il devient une statue.
- **Tailles** : le même mob à × 1, × 1,5, × 2,5, × 5. Une créature commune géante impressionne plus qu'une rare minuscule.
- **Saison** : bonnet, écharpe, citrouille. Un accessoire, pas un nouveau mob.
- Afficher au-dessus, contour noir : **rareté** (dans sa couleur), **nom**, **argent par seconde** en vert [vu].

## 11. Donner vie

Des mouvements simples suffisent [conseil] :
- **Repos** : le corps monte et descend de 0,2 stud toutes les secondes, clignement toutes les 3 à 5 secondes.
- **Marche** : petits sauts, le corps s'écrase un peu à l'arrivée.
- **Éclosion** : l'œuf tremble trois fois, de plus en plus fort, puis éclat de blocs aux couleurs de l'œuf.
- **Réveil du gardien** : œil qui s'ouvre, une demi-seconde d'arrêt, puis rugissement. Cette pause fait monter la peur et laisse une chance.

## 12. Fabriquer et importer

- **Ébauche** : avec des `Part` dans Studio (code au § 15), pour valider la silhouette avant tout.
- **Version finale** : sous Blender, arêtes coupées, tenons par texture, export `.glb` ou `.fbx`.
- **20 000 triangles au plus par maillage** [lu]. Viser moins de 2 000 pour un familier et 6 000 pour un gardien : il y en a beaucoup à l'écran.
- Avant de la créature vers **−Z** dans Roblox, pivot **entre les pieds**, 1 unité = 1 stud.
- Couleurs portées par les sommets : laisser « Ignore Vertex Colors » décoché à l'import [lu].
- Collisions simplifiées : une boîte invisible, pas la forme exacte.
- Les tenons gardent la même taille sur tous les mobs : agrandir la **texture** avec le mob géant seulement si l'effet « géant » est voulu.

Si le dossier `.claude/skills/roblox-viral-style/` existe, il contient des scripts Blender/Python qui fabriquent des `.glb` avec tenons. Ne s'en servir que si l'utilisateur demande des fichiers.

## 13. Check-list avant de dire « fini »

- [ ] Reconnu en ombre noire, réduit à la taille d'un pouce.
- [ ] Une seule grande idée, clairement exagérée.
- [ ] Trois couleurs, séparées même en noir et blanc.
- [ ] Les deux yeux visibles de trois quarts, avec leur reflet.
- [ ] Taille juste à côté d'un personnage de 5 studs.
- [ ] Plus simple que les mobs du biome suivant, plus riche que ceux d'avant.
- [ ] L'œuf laisse deviner l'animal.
- [ ] Rien ne flotte, rien ne traverse, rien ne scintille.
- [ ] Créature originale : ni nom, ni logo, ni modèle repris d'un jeu ou d'un film.

## 14. Erreurs fréquentes

| Erreur | Effet | Correction |
|---|---|---|
| Petite tête, longues pattes | animal réaliste, sans charme | grossir la tête, raccourcir les pattes |
| Yeux trop petits ou sans reflet | regard vide | refaire l'œil du § 6 |
| Cinq détails au lieu d'un | silhouette illisible | en garder un, le doubler |
| Tout d'une seule couleur | on ne voit plus les volumes | ventre clair, pattes foncées |
| Cubes à arêtes vives | paraît inachevé | couper les arêtes |
| Tenons sur les yeux ou les dents | sale | les laisser lisses |
| Premier mob trop beau | plus de progression | suivre les paliers du § 3 |
| Gardien de la couleur du mur | on ne le voit pas | changer l'un des deux |

## 15. Exemple : ébauche d'un ourson (barre de commande de Studio)

Une liste de blocs suffit. Copier, puis changer tailles et couleurs pour un autre animal. `double` pose la même pièce à gauche et à droite.

```lua
local BRUN, BEIGE, NOIR, BLANC = Color3.fromRGB(122, 74, 43), Color3.fromRGB(217, 169, 108), Color3.fromRGB(23, 23, 28), Color3.new(1, 1, 1)
local REFLET = Color3.fromRGB(255, 179, 71)
-- nom, x, y, z (avant = -Z), largeur, hauteur, longueur, couleur, double, lisse
local BLOCS = {
	{ "Corps", 0, 3.2, 0.6, 4.2, 3.8, 5, BRUN },
	{ "Ventre", 0, 3, -1.95, 2.8, 2.6, 0.4, BEIGE },
	{ "Tete", 0, 6.4, -1.7, 4.8, 4, 4, BRUN },
	{ "Museau", 0, 5.6, -4, 2.4, 1.8, 1.2, BEIGE },
	{ "Nez", 0, 6.15, -4.65, 1, 0.7, 0.4, NOIR, false, true },
	{ "Oeil", 1.45, 6.9, -3.73, 0.75, 1.15, 0.2, NOIR, true, true },
	{ "RefletHaut", 1.3, 7.2, -3.8, 0.3, 0.36, 0.2, BLANC, true, true },
	{ "RefletBas", 1.62, 6.56, -3.8, 0.24, 0.22, 0.2, REFLET, true, true },
	{ "Oreille", 1.85, 8.7, -1.6, 1.8, 1.8, 1, BRUN, true },
	{ "OreilleInterieur", 1.85, 8.7, -2.15, 1, 1, 0.2, BEIGE, true, true },
	{ "PatteAvant", 1.25, 1, -1, 1.6, 2, 1.8, BRUN:Lerp(NOIR, 0.12), true },
	{ "PatteArriere", 1.25, 1, 2.2, 1.6, 2, 1.8, BRUN:Lerp(NOIR, 0.12), true },
	{ "Queue", 0, 4.2, 3.3, 1.2, 1.2, 0.8, BEIGE },
}
local ourson = Instance.new("Model")
ourson.Name = "Ourson"
for _, b in BLOCS do
	for _, cote in if b[9] then { -1, 1 } else { 1 } do
		local p = Instance.new("Part")
		p.Name = b[1]
		p.Anchored = true
		p.CanCollide = false
		p.Material = if b[10] then Enum.Material.SmoothPlastic else Enum.Material.Plastic
		p.Color = b[8]
		p.Size = Vector3.new(b[5], b[6], b[7])
		p.CFrame = CFrame.new(b[2] * cote, b[3], b[4])
		p.Parent = ourson
	end
end
ourson.Parent = workspace
```

Cette ébauche n'a ni arêtes coupées ni tenons : elle sert à valider les proportions et le regard.

## 16. Sources

- Chiffres : [API officielle Roblox](https://games.roblox.com/v1/games?universeIds=10563114921,7709344486,7436755782), 27/12/2026.
- Limites techniques : documentation Roblox, [maillages](https://github.com/Roblox/creator-docs/blob/main/content/en-us/art/modeling/specifications.md), [importeur](https://github.com/Roblox/creator-docs/blob/main/content/en-us/studio/importer.md), [Highlight](https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/Highlight.yaml).
- Observations visuelles : images publiques de vidéos YouTube `9dZrrCbEqzI` (œufs et animaux par biome), `GSphx6Id-yg` (dinosaure endormi, panneau), `gzk-dV13OfA` (poursuite, enclos), visibles à `https://i.ytimg.com/vi/<id>/maxres1.jpg` (aussi `2` et `3`). S'en inspirer, ne pas les copier.
