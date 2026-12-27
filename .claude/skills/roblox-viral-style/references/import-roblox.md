# Mettre les fichiers dans Roblox Studio

**État : pas encore essayé dans Studio.** Les places ont été relues et contrôlées par `lune`, `InstallerTenons` a tourné dans un faux Studio, `PlacerMobs` a seulement été compilé.

## Étapes

1. **Ouvrir** `Map_Couloir.rbxl` ou `Map_Allee_de_tir.rbxl`. Sans rien installer, les pièces ont déjà l'ancien type de surface `Studs`.
2. **Beaux tenons carrés** : importer `stud_color.png` et `stud_normal.png` (Asset Manager), recopier les deux identifiants en haut de `InstallerTenons.luau`, coller le script dans la barre de commande.
3. **Mobs de la map couloir** : importer les `.glb` avec l'importeur 3D, **laisser « Ignore Vertex Colors » décoché** (les couleurs sont dans les sommets), garder les noms de fichiers, puis coller `PlacerMobs.luau`. Il les pose sur les repères jaunes `Emplacement_…`.
4. **Mobs de l'allée** : déjà dans la place, en vraies pièces.

## Ce que dit la documentation officielle

- 20 000 triangles au plus par maillage ; formats `.fbx`, `.gltf`, `.glb`, `.obj` ([maillages](https://github.com/Roblox/creator-docs/blob/main/content/en-us/art/modeling/specifications.md), [importeur 3D](https://github.com/Roblox/creator-docs/blob/main/content/en-us/studio/importer.md)).
- `MaterialVariant` : `ColorMap` et `NormalMap` ne se modifient que depuis Studio (barre de commande ou plugin), pas depuis un script de jeu ([référence](https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/MaterialVariant.yaml)).
- 255 `Highlight` au plus en même temps ([référence](https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/Highlight.yaml)).
- Unité d'import par défaut : le stud. Pivot du modèle placé à l'origine de la scène, donc sous les pieds du mob ([importeur 3D](https://github.com/Roblox/creator-docs/blob/main/content/en-us/studio/importer.md)).

## Si quelque chose cloche

| On voit | Essayer |
|---|---|
| Mob tout blanc ou gris | réimporter avec « Ignore Vertex Colors » décoché |
| Mob qui regarde du mauvais côté | tourner le repère `Emplacement_…` de 180°, relancer le script |
| Mob trop petit ou trop grand | « Scale Unit » de l'importeur sur « Studs » ; l'attribut `Echelle` du repère règle le reste |
| Tenons trop gros ou trop fins | changer `ECART` en haut d'`InstallerTenons.luau` |
| Pas de tenons sur les mobs importés | ils portent leur propre texture ; vérifier qu'elle a été importée avec le `.glb` |

## Pour un vrai jeu

- Fusionner le décor fixe d'un biome si le nombre de pièces gêne (l'allée en a près de 7 000) ; `StreamingEnabled` est déjà activé.
- Passer les mobs de l'allée en maillage (`voxel_*.glb`) dès qu'il y en a beaucoup à l'écran.
