---
name: roblox-map-virale
description: Explique comment créer une map Roblox dans le style viral qui marche le mieux (type Steal An Egg - tenons « studs », long couloir de biomes, hub avec enclos, gardiens et nids). Donne le plan, les mesures, les palettes par biome, la composition du hub, la progression, l'ordre de construction, les erreurs à éviter et une check-list. À utiliser dès que l'utilisateur veut faire, agrandir ou corriger une map, un biome, un hub, une zone, un décor ou un monde Roblox pour un jeu « viral », simulateur, tycoon ou « vole un… », même s'il ne parle pas de style ou de tenons. Pour les créatures et les œufs, utiliser roblox-mobs-viraux.
---

# Créer une map Roblox dans le style qui marche le mieux

Repères de confiance dans ce document : **[vu]** = observé sur des images du jeu ; **[lu]** = lu dans une source citée ; **[conseil]** = règle de travail déduite de l'analyse, à ajuster.

## 1. Le style choisi, et pourquoi

Le modèle à suivre est le **couloir de biomes à tenons**, celui de *Steal An Egg*.

| Jeu à tenons | Joueurs en direct, 27/12/2026 à 10 h 26 UTC [lu, API Roblox] |
|---|---|
| **Steal An Egg** | **826 371** |
| Steal a Brainrot | 104 252 |
| Grow a Garden | 66 938 |

Deux limites à garder en tête. Le style n'explique pas tout : la boucle de jeu compte au moins autant. Et les modes changent : avant un gros projet, relire les chiffres avec
`https://games.roblox.com/v1/games?universeIds=10563114921,7709344486,7436755782`.

**L'idée centrale : la map est la règle du jeu.** Un enfant qui arrive doit comprendre sans lire : je suis à l'abri ici, le trésor est là-bas, un monstre le garde, plus loin c'est mieux. Chaque choix ci-dessous sert cette lecture.

## 2. Remplir la fiche avant de construire

Écrire ces lignes d'abord. Si l'une est floue, la map le sera aussi.

```
Verbe du jeu (1 mot)        : voler / courir / tirer / creuser...
Ce qu'on rapporte à la base : œuf, animal, graine...
Ce qui bloque la route      : gardien, vitesse, distance...
Joueurs par serveur         : 6 à 8, donc autant d'enclos
Biomes, du facile au rare   : 5 pour commencer
Pour chaque biome           : sol, mur, corniche, 1 accent lumineux, 1 gardien, 3 décors
```

Peu de joueurs par serveur est voulu : 7 dans *Steal An Egg*, 8 dans *Steal a Brainrot* [lu]. Chacun a sa base et tout le monde se voit.

## 3. Le plan

```
        ┌──────── mur du fond, sombre, on devine la suite ────────┐
        │  BIOME 5   gardien à droite   nids autour de lui        │
        │  BIOME 4   gardien à gauche                             │
        │  BIOME 3   gardien à droite                             │
        │  BIOME 2   gardien à gauche                             │
        │  BIOME 1   gardien à droite, petit, facile              │
   ┌────┴═══════════ ligne ZONE SÛRE, d'un mur à l'autre ═════════┴────┐
   │ enclos 1                                               enclos 4   │
   │ enclos 2              grand vide au milieu             enclos 5   │
   │ enclos 3                                               enclos 6   │
   │        vente        machine à fusion        boutique              │
   └───────────────────────── mur ─────────────────────────────────────┘
```

Mesures de départ, en studs [conseil, estimées à l'œil d'après des images] :

| Élément | Taille | Raison |
|---|---|---|
| Hub | 220 × 180 | on voit tous les enclos d'un coup |
| Couloir | 130 de large | assez pour contourner un gardien de 40 |
| Un biome | 130 à 140 de long | on voit toujours le suivant |
| Murs | 44 de haut | on ne voit que le ciel : aucun décor à faire derrière |
| Corniche | 3 de haut, déborde de 1 à 2 | trait de couleur qui annonce le biome |
| Enclos | 46 × 42, entrée de 13 | tient 8 à 12 familiers |
| Cases du damier | 8 | donne l'échelle et la sensation de vitesse |

**Le joueur mesure 5 studs.** Poser un personnage repère dès le début : presque toutes les erreurs de taille viennent de son absence.

## 4. Construire dans cet ordre

1. **Volumes gris** : hub, couloir, murs, sans couleur. Courir dedans. Si c'est ennuyeux en gris, la couleur ne sauvera rien.
2. **Couleurs des sols et des murs**, biome par biome. Regarder depuis le départ : on doit distinguer au moins trois bandes de couleur.
3. **Gardiens et nids**, avec de simples boîtes à la bonne taille.
4. **Hub** : enclos, tapis, boutiques, ligne de sécurité.
5. **Décors**, en dernier, contre les murs.
6. **Tenons, textes, lumière**.
7. **Contrôle** avec la check-list du § 11.

L'ordre compte : les décors posés trop tôt cachent les défauts du plan et on n'ose plus rien déplacer.

## 5. Les surfaces

- **Tenons carrés à bords biseautés** sur tout le jouable : sol, murs, clôtures, arbres, machines [vu]. Un tenon par stud.
- **Une couleur unie par pièce.** Le détail vient du relief et du volume, pas d'une texture peinte.
- **Damier très doux** sur le sol et les murs [vu] : case foncée = case claire × 0,95. Plus fort, cela fatigue l'œil et cache les objets.
- **Corniche** fine en haut du mur, dans la couleur la plus vive du biome [vu : vert vif au-dessus d'un mur brun-orangé].
- **Lisse ou lumineux** uniquement pour ce qui sert : écrans, flèches, lave, ligne de sécurité.

Dans Roblox, le bon outil est un `MaterialVariant` (couleur + relief) sur le matériau `Plastic`, avec les faces en `Smooth`. L'ancien type de surface `Studs` marche en dépannage. Un `MaterialVariant` se crée depuis Studio, pas depuis un script de jeu [lu].

Si le projet demande un rendu lisse, sans tenons : garder le plan, les mesures, les palettes et la progression, et ne remplacer que ce paragraphe.

## 6. Les biomes

Un biome se résume à **un sol, un mur, une corniche, un accent, un gardien, trois décors**. Ajouter plus brouille la lecture.

| Biome | Sol | Mur | Corniche | Accent | Décors contre les murs |
|---|---|---|---|---|---|
| Forêt | 143,226,53 • | 191,131,78 • | 87,200,31 | fleurs | haies en gradins, bambous, arbres en dalles |
| Lac | 63,208,106 | 138,90,60 | 53,185,60 | eau 57,189,245 | nénuphars, roseaux, rive de sable |
| Désert | 201,174,93 • | 141,115,37 • | 233,226,122 | or | pyramide à degrés, cactus, rochers |
| Jungle | 60,150,70 | 95,80,50 | 120,210,60 | fruits | lianes, souches, grandes feuilles |
| Neige | 238,246,255 | 143,180,220 | 255,255,255 | cristal 143,225,255 | sapins étagés, pics de glace |
| Volcan | 90,70,84 | 67,52,63 | 255,106,31 | lave 255,90,31 | cône à degrés, coulées, aiguilles noires |
| Cerisiers | 245,190,215 | 120,95,120 | 255,120,190 | rose vif | cerisiers, lanternes, dalles de pierre |
| Abysses | 40,90,140 | 25,45,80 | 60,200,220 | corail lumineux | coraux, algues, épaves |

• = mesuré sur une image du jeu ; le reste est un [conseil].

Pour inventer un biome :
1. **Sol** clair et vif : c'est lui qu'on voit le plus.
2. **Mur** 30 à 40 % plus sombre, dans une teinte voisine ou opposée : le chemin ressort.
3. **Corniche** : la couleur la plus vive.
4. **Un seul accent lumineux** : l'œil sait où regarder.
5. **Contraste avec le biome d'avant** : jamais deux biomes verts ou deux biomes sombres de suite, sauf à la fin.
6. **Le gardien se détache de son mur.** Plisser les yeux : s'il disparaît, changer sa couleur ou celle du mur.

### Décors
- 3 à 6 types par biome, 2 à 4 teintes chacun, **en gradins** : on empile des pavés de plus en plus petits.
- Contre les murs et dans les coins. **Le milieu reste vide** : on y court, souvent poursuivi.
- Varier la taille plutôt que le nombre. Trois arbres de tailles différentes valent mieux que dix pareils.
- Une seule grande pièce par biome, visible de loin : pyramide, volcan, lac. C'est elle dont on se souvient.

## 7. Le hub

Chaque objet du hub répond à une question du joueur. Un objet qui ne répond à rien s'enlève.

| Objet [vu] | Question | À quoi il ressemble |
|---|---|---|
| Enclos | « Où sont mes animaux ? » | clôture brun-roux à croisillons, poteaux foncés, ouverte vers le centre |
| Panneau d'amélioration | « Que faire de mon argent ? » | panneau bleu nuit, « Niveau 6 > Niveau 7 », bouton rouge avec le prix |
| Tapis de course | « Comment devenir plus fort ? » | bande noire, flèches lumineuses qui défilent |
| Échoppe | « Où vendre ? » | auvent rayé rouge et blanc, texte flottant |
| Machine à fusion | « Que faire des doublons ? » | gros cube bleu, écran blanc avec « ? », compteur 0/3 |
| Classement | « Qui est le meilleur ? » | grand écran, visible depuis le départ |
| Ligne ZONE SÛRE | « Où suis-je à l'abri ? » | marquage au sol d'un mur à l'autre |

- **Le tapis change d'apparence avec le niveau** [vu : blanc, puis doré, puis cristaux bleus]. Le progrès se voit de loin et donne envie aux autres. Appliquer cette règle à tout ce qui s'améliore.
- **Les enclos se font face** : on voit ce que possèdent les voisins.
- **Le départ regarde le couloir**, jamais un mur.
- Laisser le centre vide : c'est là que passent les joueurs et les voleurs.

## 8. La progression

- Vitesse conseillée dans *Steal An Egg* [lu] : 0, 900, 10K, 40K, 170K, 700K, 2,5M. Après le désert, chaque biome demande **environ 4 fois plus** que le précédent.
- Le premier biome est **gratuit et réussi en moins d'une minute** [conseil]. Le deuxième demande un peu d'entraînement.
- Écrire le nombre à atteindre sur un **panneau en bois devant chaque gardien** [vu : « 18M recommended »]. Le joueur sait exactement ce qui lui manque.
- **Alterner gauche et droite** pour les gardiens : la course serpente.
- Gardien à environ 35 studs de l'axe, nids autour de lui. Voler demande de s'approcher, passer reste possible.
- Le retour compte autant que l'aller. Avec la vitesse conseillée, le joueur doit rentrer avec une ou deux secondes d'avance : c'est ce frisson qui fait rejouer [conseil, à régler en jouant].
- Le mur du fond laisse deviner la suite : sombre, bordé de violet, avec « BIENTÔT ».

## 9. Textes et lumière

- Police ronde et épaisse, **contour noir**, posée dans le monde [vu]. Vert = ce qu'on gagne, rouge = prix ou danger, jaune = rare, blanc = le reste.
- Sur un panneau, texte **à plat** (`SurfaceGui`). Au-dessus d'un objet, texte **flottant** (`BillboardGui`). Un texte flottant collé à un panneau se fait couper dès qu'on le regarde de biais.
- Pendant la poursuite : bandeau rouge « RUN!! », bord d'écran rouge, bouton « Drop » [vu].
- Ciel bleu clair avec quelques nuages, soleil haut, ombres douces. Éviter le brouillard : il cache le biome suivant.
- Cycle jour et nuit avec compte à rebours [vu] : il crée un rendez-vous.

## 10. Performance

Beaucoup de joueurs sont sur téléphone.
- Damier en texture plutôt qu'en pièces dès que la map grandit.
- Décors répétés : un seul modèle, copié.
- `StreamingEnabled` activé, tout le décor ancré, collisions coupées sur les petits détails.
- Aucune face exactement superposée à une autre : elles scintillent. Écarter d'au moins 0,05 stud.

## 11. Check-list avant de dire « fini »

- [ ] Au départ, on voit la ligne de sécurité, le premier gardien et au moins deux autres couleurs de biome.
- [ ] En cachant tous les textes, on comprend encore où aller.
- [ ] Un personnage de 5 studs est posé dans chaque zone et les tailles semblent justes.
- [ ] On court du départ au fond sans se cogner.
- [ ] Chaque gardien se détache de son mur.
- [ ] Un seul accent lumineux par biome.
- [ ] Deux biomes voisins ne se ressemblent pas.
- [ ] Rien ne flotte, rien ne scintille.
- [ ] Noms, logos, créatures et modèles sont originaux.

## 12. Erreurs fréquentes

| Erreur | Effet | Correction |
|---|---|---|
| Map ronde ou en étoile | on ne sait plus où aller | revenir à une ligne droite |
| Décors au milieu du couloir | on se cogne pendant la poursuite | tout contre les murs |
| Murs trop bas | on voit le vide derrière | 40 studs au moins |
| Damier trop contrasté | fatigue, objets invisibles | × 0,95 |
| Tout est lumineux | plus rien ne ressort | un accent par biome |
| Hub trop grand | il paraît désert avec 7 joueurs | le réduire avant d'ajouter des objets |
| Mélange de tenons et de textures réalistes | air d'assemblage | un seul langage partout |

## 13. Base de code (barre de commande de Studio)

Pose le sol, les murs, les corniches et les seuils à partir d'une liste. À lancer pour les étapes 1 et 2, puis compléter à la main.

```lua
local LARGE, LONG, HAUT, CASE = 128, 136, 44, 8
local BIOMES = { -- nom, sol, mur, corniche
	{ "Foret", Color3.fromRGB(143, 226, 53), Color3.fromRGB(191, 131, 78), Color3.fromRGB(87, 200, 31) },
	{ "Lac", Color3.fromRGB(63, 208, 106), Color3.fromRGB(138, 90, 60), Color3.fromRGB(53, 185, 60) },
	{ "Desert", Color3.fromRGB(201, 174, 93), Color3.fromRGB(141, 115, 37), Color3.fromRGB(233, 226, 122) },
	{ "Neige", Color3.fromRGB(238, 246, 255), Color3.fromRGB(143, 180, 220), Color3.fromRGB(255, 255, 255) },
	{ "Volcan", Color3.fromRGB(90, 70, 84), Color3.fromRGB(67, 52, 63), Color3.fromRGB(255, 106, 31) },
}
local function fonce(c: Color3): Color3
	return Color3.new(c.R * 0.95, c.G * 0.95, c.B * 0.95)
end
local function bloc(parent, nom: string, x, y, z, sx, sy, sz, couleur: Color3)
	local p = Instance.new("Part")
	p.Name = nom
	p.Anchored = true
	p.Material = Enum.Material.Plastic
	p.Color = couleur
	p.Size = Vector3.new(sx, sy, sz)
	p.CFrame = CFrame.new(x, y, z)
	p.Parent = parent
end
for i, b in BIOMES do
	local dossier = Instance.new("Folder")
	dossier.Name = "Biome_" .. b[1]
	dossier.Parent = workspace
	local z0 = -(i - 1) * LONG -- le couloir avance vers -Z, l'avant de Roblox
	local zm = z0 - LONG / 2
	bloc(dossier, "Sol", 0, -1, zm, LARGE, 2, LONG, b[2])
	for ix = 0, LARGE / CASE - 1 do -- damier doux : une case sur deux, 0,05 plus haute
		for iz = 0, LONG / CASE - 1 do
			if (ix + iz) % 2 == 0 then
				bloc(dossier, "Case", -LARGE / 2 + (ix + 0.5) * CASE, -0.45, z0 - (iz + 0.5) * CASE, CASE - 0.05, 1, CASE - 0.05, fonce(b[2]))
			end
		end
	end
	for _, cote in { -1, 1 } do
		bloc(dossier, "Mur", cote * (LARGE / 2 + 4), HAUT / 2, zm, 8, HAUT, LONG, b[3])
		bloc(dossier, "Corniche", cote * (LARGE / 2 + 3.2), HAUT + 1.5, zm, 9.6, 3, LONG, b[4])
	end
	bloc(dossier, "Seuil", 0, 0.1, z0 - 1.5, LARGE, 0.3, 3, b[4])
end
```

Si le dossier `.claude/skills/roblox-viral-style/` existe, il contient des scripts qui fabriquent une place `.rbxl` complète et des aperçus sans ouvrir Studio. Ne s'en servir que si l'utilisateur demande des fichiers. Si le skill `studify` est disponible, il aide pour le détail des bâtiments ; en cas de désaccord sur les couleurs ou le plan, suivre le présent document.

## 14. Sources

- Chiffres : [API officielle Roblox](https://games.roblox.com/v1/games?universeIds=10563114921,7709344486,7436755782), 27/12/2026.
- Vitesses par biome : [allthings.how](https://allthings.how/every-steal-an-egg-biome-and-its-speed-requirement/). Les sources ne s'accordent pas sur les derniers biomes.
- `MaterialVariant` : [documentation Roblox](https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/MaterialVariant.yaml).
- Observations visuelles : images publiques de vidéos YouTube `GSphx6Id-yg`, `KVdzk9fzqX8`, `yLKQqHpQ76g`, `wCMJeBaxvZQ`, `gzk-dV13OfA`, visibles à `https://i.ytimg.com/vi/<id>/maxres1.jpg`. S'en inspirer, ne pas les copier.
