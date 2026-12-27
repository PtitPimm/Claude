# Famille B : style « allée / voxel » (type Snipe For Animals)

Observé sur des images de vidéos publiques, puis reproduit dans `mobs_voxel.py` et `maps.py:allee()`.

## Les mobs

- **1 cube = 1 stud = 1 tenon.** Pas de demi-cube, pas de rotation : c'est la règle la plus importante.
- Largeur paire, symétrie gauche-droite (`Vox.sym()`), 12 à 26 cubes de long.
- **Contour noir** autour de tout le mob : on le reconnaît à 200 studs. Dans Roblox : un `Highlight`, remplissage invisible.
- Œil : 1 à 2 cubes noirs et 1 cube blanc.
- Aplats très saturés ; motifs francs (taches, rayures, tapis de selle), pas de dégradé.
- Pattes de 2 × 2 ou 3 × 3, bien séparées, visibles de loin.
- **Variantes** : même mob repeint en une seule teinte (Or, Argent, Rubis) en gardant clair, foncé et les **yeux noirs** (`variante()`). Beaucoup de contenu pour presque aucun travail.
- **Œuf** : même grille de cubes, les 3 couleurs dominantes de l'animal en bandes ondulées (automatique).

## La map

Mesures employées par la démo (en studs) :

| Élément | Valeur |
|---|---|
| Hub | 192 × 128 |
| Allée | 96 de large |
| Une zone | 112 de long, sol 4 studs plus haut à chaque zone |
| Départ de l'allée | 10 studs **sous** le quai de tir |
| Falaises | 44 à 50 de haut, damier de 8 |
| Tenons du décor | 2 studs |

- **Quai de tir** en haut, bordure à damier jaune et orange, ligne blanche lumineuse. On tire vers le bas, puis le sol remonte : toutes les zones restent visibles.
- **Falaises** : damier de terre, herbe qui pend de 8, 12, 16 ou 20 studs, jamais deux longueurs égales de suite. Au-dessus, trois terrasses plantées.
- **Grottes** : ouverture noire en escalier, cadre clair. C'est de là que sortent les animaux ; deux par côté et par zone.
- **Distances écrites** dans l'allée (100m, 200m…), grosses, blanches, contour noir, sur une ligne blanche en travers, en alternant gauche et droite.
- **Arbres** : tronc carré, 4 à 6 dalles de feuillage décalées ; une forme par zone (acacia plat, sapin, arbre mort).
- **Hub** : 4 enclos au fond, un mannequin d'entraînement devant chacun, armurerie, échoppe, coffre.
- **Changer toute la palette** à chaque zone (sol, herbe, roche, cadre) : de loin, on doit voir des bandes de couleur nettes.
