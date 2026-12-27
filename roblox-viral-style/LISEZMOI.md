# Mobs et maps dans le style des jeux Roblox viraux

Créatures et maps **originales**, dans les deux styles à tenons (« studs ») qui marchent en ce moment.

| Dossier | Contenu |
|---|---|
| `apercus/` | les images : à regarder en premier |
| `maps/` | `Map_Couloir.rbxl` (courir et voler un œuf) et `Map_Allee_de_tir.rbxl` (tirer de loin sur les animaux) |
| `mobs/` | 34 modèles `.glb` : mobs, œufs, nid |

## Les ouvrir dans Roblox Studio

1. **Ouvre une map** : double-clic sur le `.rbxl`.
2. **Ajoute les beaux tenons carrés**
   - importe `stud_color.png` et `stud_normal.png` dans l'Asset Manager. Ils sont dans `.claude/skills/roblox-viral-style/assets/textures/` ;
   - ouvre `InstallerTenons.luau` (dossier `assets/luau/` à côté), mets les deux identifiants en haut ;
   - colle tout dans la barre de commande, puis Entrée.
3. **Ajoute les mobs du couloir**
   - importe les fichiers `couloir_….glb` avec l'importeur 3D, en laissant « Ignore Vertex Colors » **décoché** ;
   - colle `PlacerMobs.luau` dans la barre de commande : chaque mob va sur son repère jaune.

Dans l'allée de tir, les animaux sont déjà en place.

## Bon à savoir

- Ce sont des **décors et des modèles**, pas encore un jeu : pas de scripts de vol d'œuf, de tir ou d'argent.
- Les fichiers ont été relus et contrôlés automatiquement, mais **pas encore ouverts dans Roblox Studio**. Si quelque chose cloche, une capture d'écran suffit pour corriger.
- La recherche, avec les sources, est dans `.claude/skills/roblox-viral-style/references/jeux-viraux.md`.
