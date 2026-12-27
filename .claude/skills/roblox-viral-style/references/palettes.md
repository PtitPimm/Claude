# Palettes

## Mesurées sur des images de vidéos

Couleurs **éclairées** (soleil et ombre compris). Pour une pièce Roblox, prendre un peu plus clair que la valeur moyenne.

| Élément | Case foncée | Case claire |
|---|---|---|
| **B** sol de départ | 67, 235, 21 | 88, 255, 28 |
| **B** herbe qui pend | 44, 193, 6 | 72, 236, 13 |
| **B** terre des falaises | 91, 57, 51 | 118, 76, 67 |
| **B** sol de la 2ᵉ zone | 152, 176, 28 | 177, 205, 44 |
| **B** ligne de tir | 229, 145, 9 | 250, 205, 33 |
| **A** sol de départ | 143, 226, 53 | 154, 234, 59 |
| **A** mur de forêt | 191, 131, 78 | 208, 151, 91 |
| **A** mur de désert | 141, 115, 37 | 154, 128, 41 |
| **A** sable | 201, 174, 93 | 213, 186, 101 |

Teintes seules : **B** cadre de grotte 115, 190, 230 ; feuillage violet 153, 43, 144 ; ciel 11, 104, 240. **A** lisse de clôture 168, 82, 21 ; poteau 78, 57, 65 ; ciel 94, 187, 220.

**Contraste du damier** : case foncée ÷ case claire ≈ 0,95 en A, ≈ 0,80 en B.

## Choisies pour les démos

Elles sont dans `BIOMES_A` et `BIOMES_B` (`scripts/maps.py`), prêtes à copier. Ordre des colonnes en commentaire dans le fichier.

## Fabriquer une palette pour un nouveau biome

1. Partir du **sol** : une teinte vive et claire. Case foncée = × 0,95 (A) ou × 0,85 environ (B).
2. **Mur ou roche** : teinte voisine ou opposée, 30 à 40 % plus sombre que le sol, pour que le chemin ressorte.
3. **Corniche ou herbe** : la couleur la plus vive du biome.
4. **Accent lumineux** : un seul par biome (lave, cristal, champignon).
5. Vérifier que le gardien **ne se fond pas** dans le mur derrière lui.

Interface : revenu en vert clair, prix en jaune, danger en rouge, titres en blanc, toujours avec contour noir.
