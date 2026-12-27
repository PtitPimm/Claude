# Jeux viraux étudiés (relevé du 27 décembre 2026)

Fiabilité : **[API]** = lu dans l'API officielle Roblox ; **[lu]** = page ouverte et lue ; **[résumé]** = vu seulement dans un résumé de recherche, à revérifier ; **[images]** = observé sur des images de vidéos.

## Chiffres officiels [API]

Source : `https://games.roblox.com/v1/games?universeIds=10563114921,7436755782,7709344486`, 27/12/2026 à 09 h 59 UTC.

| Jeu | Créé le | Joueurs en direct | Visites | Joueurs par serveur | Genre |
|---|---|---|---|---|---|
| Steal An Egg | 25/07/2026 | 853 236 | 14,1 milliards | 7 | Simulation / Tycoon |
| Steal a Brainrot | 16/05/2025 | 101 241 | 75,0 milliards | 8 | Simulation / Tycoon |
| Grow a Garden | 25/03/2025 | 63 438 | 36,1 milliards | 4 | Simulation / Tycoon |

À retenir : les trois sont des « Simulation / Tycoon » avec **peu de joueurs par serveur (4 à 8)**. Chacun a donc sa base, et tout le monde se voit.

## Steal An Egg (famille A)

- **Boucle** : s'entraîner sur un tapis de course (vitesse) → courir jusqu'à un biome → voler un œuf dans un nid → le gardien se réveille et poursuit → poser l'œuf dans son enclos → attendre l'éclosion → le familier rapporte de l'argent par seconde → améliorer. [API : description du jeu] [lu]
- **Paliers de vitesse** [lu] : Forêt 0, Lac 900, Désert 10K, Jungle 40K, Neige 170K, Volcan 700K, Abysses 2,5M, Préhistoire ≈ 18M (T-Rex), Cosmique ≈ 700M. Les sources ne s'accordent pas sur les derniers.
- **Extras** [lu] : mutations et tailles, vol entre joueurs, batte, machine à fusion, la nuit fait pousser plus vite.
- Sources : [paliers par biome](https://allthings.how/every-steal-an-egg-biome-and-its-speed-requirement/), [secrets](https://allthings.how/steal-an-egg-every-hidden-secret-worth-knowing-roblox/), [liste des biomes](https://stealanegg.wikirealm.com/biomes/all-biomes/) [résumé].

## Snipe For Animals (famille B) : « tir à distance pour un animal »

- **Boucle** [lu] : tirer sur un mannequin (portée) → viser dans une longue allée → toucher un animal → tirage de chance → l'œuf grandit → variante Argent / Or / Rubis / Arc-en-ciel → l'enclos rapporte par seconde → meilleur fusil.
- **18 zones × 8 animaux = 144**, 12 raretés. Portée demandée [lu] : Ferme 0, Forêt 25, Savane 750, Jungle 3K, Désert 15K, Neige 50K, Marais 200K, Océan 750K, Abysses 2,5M, Dinos 10M, Cirque 40M, Hanté 200M, Volcan 750M, Sakura 3 Md, Robots 15 Md, Royaume 75 Md, Mythes 300 Md, Extraterrestre 2 000 Md.
- Par Marde Studios, sorti le 14/11/2026, 6 joueurs par serveur [résumé]. Le nombre de visites varie beaucoup selon les sites : ne pas le citer sans revérifier.
- Sources : [tous les animaux par zone](https://allthings.how/snipe-for-animals-every-animal-guide-by-area-and-rarity/) [lu], [fiche Rolimons](https://www.rolimons.com/game/134649509355224) [résumé].

## Les autres repères

- **Steal a Brainrot** : record de 25,4 millions de joueurs simultanés le 7/10/2025 ([pocketgamer.biz](https://www.pocketgamer.biz/robloxs-steal-a-brainrot-becomes-first-game-to-surpass-25m-concurrent-players/)) [résumé]. Sol vert plat à tenons, tapis roulant rouge au centre, bases des deux côtés, noms et prix flottants [images].
- **Grow a Garden** : pic de 21 à 22 millions mi-2025 ([tubefilter](https://www.tubefilter.com/2025/08/25/roblox-grow-garden-steal-brainrot-admin-war-record/)) [résumé]. Sol vert à tenons, bois foncé, auvents rayés rouge/blanc et bleu/blanc, parcelles brunes [images].
- **Yeet a Brainrot** (2026) : mobs voxel, piste néon, distance écrite au sol [images].
- **Anime Pixel Legends** : premier des classements fin décembre 2026 [résumé], mais en pixel art 2D. Un succès n'a donc pas forcément des tenons.

## Pourquoi ça marche (analyse, pas un fait mesuré)

1. **On comprend en 3 secondes** : le titre est la règle du jeu (« vole un œuf », « tire sur des animaux »).
2. **Le prochain but est visible** : la ligne droite montre le biome d'après et le nombre à atteindre.
3. **Un chiffre monte tout le temps**, même sans rien faire.
4. **Une surprise à chaque essai** : rareté, taille, variante.
5. **Du risque ou du regard des autres** : on se fait poursuivre, voler, ou on montre son enclos.
6. **Des pièces simples** : les tenons donnent du détail partout pour presque rien, donc on ajoute des biomes très vite et ça tourne sur téléphone.

## Refaire le relevé

- Joueurs et visites : `https://games.roblox.com/v1/games?universeIds=<id>` (Steal An Egg = 10563114921).
- Images de référence : `https://i.ytimg.com/vi/<id>/maxres1.jpg` (aussi `2` et `3`). Identifiants utiles : `0eXSX4g-yBc` (allée de tir), `4k1zl6Mnef4` (enclos, ligne de tir), `cUhKZnWSfMs` (boutique, coffre), `GSphx6Id-yg` (T-Rex, machine à fusion), `yLKQqHpQ76g` et `KVdzk9fzqX8` (couloir), `wCMJeBaxvZQ` (tapis), `9dZrrCbEqzI` (œufs).
- **Regarder pour apprendre, ne jamais copier ces images dans le dépôt** : elles appartiennent à leurs auteurs et montrent parfois des visages.
- Il faut que l'environnement autorise `games.roblox.com` et `i.ytimg.com`.
