# Famille A : style « couloir » (type Steal An Egg)

Observé sur des images de vidéos publiques, puis reproduit dans `mobs_couloir.py` et `maps.py:couloir()`.

## Les mobs

**Petits familiers** (3 à 10 studs)
- 10 à 25 blocs **chanfreinés** (arêtes coupées de 0,2 à 0,5 stud), pas de cubes à arêtes vives.
- Tête presque aussi grosse que le corps, pattes courtes, museau qui avance.
- Œil : rectangle noir 0,75 × 1,15, reflet blanc en haut, petit reflet coloré en bas (`eye()`).
- Bouts de pattes, intérieur des oreilles et museau dans une 2ᵉ ou 3ᵉ teinte.

**Gardiens** (20 à 40 studs de long)
- Corps **lissé** par sections (`loft`), pas d'empilement de cubes : c'est ce qui les distingue des familiers.
- Tenons projetés sur la surface courbe, comme si la créature était moulée en plastique.
- Rayures ou plaques en ruban posé sur le corps (`stripe`), jamais peintes.
- Dents, griffes, cornes : petites pyramides lisses, blanches ou ivoire.
- Couché, œil fermé, « Zz » bleu clair ; réveillé, œil ouvert et texte rouge « RUN! ».

**Œufs** : dalles empilées qui s'élargissent puis se resserrent (`oeuf()`), aux couleurs du familier, plus **un seul** rappel de l'animal (crête, cornes, flamme). Nid : anneau de rondins bruns.

## La map

Mesures employées par la démo (en studs) :

| Élément | Valeur |
|---|---|
| Hub | 224 × 176 |
| Couloir | 128 de large |
| Un biome | 136 de long |
| Murs | 44 de haut, damier doux de 8, corniche de 3 |
| Gardien | décalé de 34 sur le côté, tourné vers le passage |
| Nids | 4 par gardien, de tailles différentes, groupés près de lui |

- **Hub** : 6 enclos (3 par côté) à croisillons, un tapis de course et un panneau devant chacun, deux échoppes rayées, une machine à fusion, une ligne rouge et blanche « ZONE SÛRE ».
- **Seuil** : bande au sol de la couleur de la corniche du nouveau biome.
- **Panneau en bois** devant chaque gardien : « 10K conseillé » en jaune-vert.
- **Alterner gauche et droite** d'un biome à l'autre : le joueur zigzague.
- Garder le milieu du couloir dégagé : on y court, souvent poursuivi. Décors contre les murs.
- 3 à 6 décors par biome, 2 à 4 teintes chacun. Forêt : bambous, arbres en dalles, haies. Lac : nénuphars, roseaux. Désert : pyramide à degrés, cactus. Neige : sapins, cristaux. Volcan : cône, coulées lumineuses, aiguilles.
