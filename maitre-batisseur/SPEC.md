# Maître Bâtisseur : instructions pour Claude Code

1 janv. 2027 · @Martin

## Démarrer avec Claude Code

1.  Crée un dossier vide maitre-batisseur et ouvre Claude Code dedans.

2.  Exporte ce document en Markdown et enregistre-le dans le dossier sous le nom SPEC.md.

3.  Exporte les [croquis de la V1](https://claude.ai/artifact/Fz3aUToHkdZikhLrxXLHNK) en PNG dans docs/croquis/. Claude Code s’en servira comme référence visuelle.

4.  Colle le message ci-dessous.

Lis SPEC.md en entier, puis regarde les images dans docs/croquis/.  
Tu vas coder la V1 de ce mod Minecraft Fabric, étape par étape, dans l'ordre de la section « Étapes de développement ».  
  
Règles :  
- Commence par l'étape 0 seulement. Arrête-toi à la fin de chaque étape.  
- À chaque fin d'étape : lance ./gradlew build, corrige les erreurs, puis explique-moi en français simple quoi tester en jeu.  
- Ne passe à l'étape suivante que quand je te dis que le test est bon.  
- Vérifie chaque classe et méthode de Minecraft dans les sources 26.3 décompilées. N'écris rien de mémoire.  
- N'ajoute aucune fonction qui n'est pas dans SPEC.md. Si un point est flou, pose-moi la question.  
- Crée un fichier CLAUDE.md qui résume ces règles et les commandes du projet.

## Le projet et la V1

Maître Bâtisseur rend la construction utile en survie : le jeu reconnaît un vrai bâtiment, active un bonus autour de lui et débloque un métier. La V1 contient un seul bâtiment, la forge, et un seul métier, forgeron.

Une partie type :

1.  Le joueur construit une forge et pose le Cachet de bâtisseur à l’intérieur.

2.  Le mod vérifie le bâtiment et affiche ce qui manque, ou l’active.

3.  Dans la forge, le joueur fabrique son arme à la main : chauffer, fondre, couler, marteler, refroidir.

4.  L’arme est un peu meilleure que celle de l’établi, selon la précision du joueur.

5.  Chaque objet forgé fait monter le métier, et le niveau rend le forgeage plus facile.

**Dans la V1 :** la reconnaissance de la forge, le forgeage de l’épée, de la hache et de la pioche, en fer et en diamant, les qualités, les niveaux de forgeron, les bonus de zone.

**Hors V1 :** les autres métiers, la dague, les armures, la netherite, le vieillissement des bâtiments et le villageois réparateur. Ne pas les coder, mais ne pas bloquer leur ajout.

Le craft normal de l’établi reste inchangé, partout.

## Base technique

Le projet part du modèle officiel Fabric, branche 26.3, avec les versions de ce modèle.

| Élément            | Valeur                                 |
|--------------------|----------------------------------------|
| Minecraft          | 26.3, Java Edition                     |
| Java               | 25                                     |
| Fabric Loader      | 0.20.1                                 |
| Fabric API         | 0.170.0+26.3                           |
| Plugin Gradle      | net.fabricmc.fabric-loom 1.20-SNAPSHOT |
| Gradle (wrapper)   | 9.9.4                                  |
| Identifiant du mod | maitre_batisseur                       |
| Langues            | fr_fr et en_us                         |

Versions relevées le 1er janvier 2027 dans le [modèle officiel 26.3](https://github.com/FabricMC/fabric-example-mod/tree/26.3).

**Pièges de cette version**

- Le code de Minecraft n’est plus obfusqué depuis la 26.1. Utiliser les noms officiels, sans Yarn ni remap. Beaucoup de tutoriels en ligne sont donc périmés.

- Selon l’[annonce Fabric 26.3](https://fabricmc.net/2026/09/15/263.html), SDL remplace GLFW. Pour la souris et le clavier, passer par InputConstants et les touches du jeu, jamais par des codes GLFW.

- La même annonce indique que les codecs de blocs et le registre block_type sont supprimés, et que FuelRegistry a disparu.

- Pour tout le rendu (blocs animés, interface, objets en main), lire les sources 26.3 avant d’écrire.

**Organisation du code**

- Séparer main et client, comme dans le modèle. Aucune classe client dans main.

- Le serveur décide de tout : reconnaissance, score, qualité, XP. Le client affiche et envoie les actions.

- Isoler la logique pure (validation, score, XP) dans des classes sans dépendance au jeu, avec des tests JUnit.

- Décrire chaque bâtiment par une interface BuildingType. La forge en est la première implémentation.

- Stocker le niveau et l’XP avec les [data attachments](https://docs.fabricmc.net/develop/serialization/data-attachments) de Fabric : persistants, synchronisés avec le joueur, conservés à la mort.

- Mettre les valeurs d’équilibrage dans config/maitre_batisseur.json.

- Limiter les mixins au four et à l’enclume. Préférer les événements Fabric partout ailleurs.

## Reconnaître la forge

Un clic droit sur le Cachet de bâtisseur lance la vérification. La forge s’active seulement si les cinq conditions sont remplies.

| Condition    | Règle vérifiée par le mod                                                              |
|--------------|----------------------------------------------------------------------------------------|
| Pièce fermée | Aucune fuite vers l’extérieur, au moins une porte                                      |
| Toit         | Un bloc plein au-dessus de chaque case de la pièce, hors conduit de cheminée           |
| Enclume      | Au moins 1 enclume vanilla, même abîmée, avec une case libre au-dessus                 |
| Fourneaux    | Au moins 2 fours ou hauts fourneaux vanilla                                            |
| Cheminée     | Un conduit au-dessus du Foyer de forge, qui dépasse du toit de 2 blocs et voit le ciel |

### Algorithme

1.  Chercher un Foyer de forge dans un rayon de 16 blocs autour du Cachet.

2.  Depuis le foyer, monter tout droit. Le conduit fait 1 × 1, il est vide et entouré de blocs pleins sur ses 4 côtés, jusqu’à l’air libre.

3.  Marquer le conduit comme fermé. Sinon, la cheminée compterait comme une fuite et aucune forge ne serait valide.

4.  Depuis le Cachet, remplir l’espace de proche en proche dans les 6 directions.

5.  Les blocs pleins, portes, trappes, vitres et panneaux de verre arrêtent le remplissage, même ouverts. Les fours arrêtent aussi le remplissage et sont comptés dès qu’ils touchent la pièce, même encastrés dans un mur. Les blocs non pleins (enclume, coffre, chaudron) sont traversés et comptés.

6.  Échec « pièce ouverte » si le remplissage dépasse 2 048 cases ou s’éloigne de plus de 16 blocs du Cachet.

7.  Compter les éléments trouvés dans la pièce et renvoyer un résultat par condition.

### Comportement

- Le résultat s’affiche sous forme de liste : chaque condition est validée ou non, avec une phrase qui dit quoi corriger.

- Pour une fuite, montrer l’endroit avec des particules pendant 5 secondes.

- Revérifier toutes les 5 secondes si un joueur est à moins de 32 blocs, et au début de chaque forgeage.

- Si le bâtiment est abîmé, les bonus s’arrêtent et le Cachet s’éteint. Ils reviennent après réparation.

- Ne jamais charger un chunk pour vérifier. Si un chunk manque, garder le dernier état connu.

- Un seul Cachet actif par pièce. L’état survit au redémarrage du monde.

## Forger une arme

Tout se passe dans le monde, à la première personne, sans menu de craft. Le forgeage est impossible hors d’une forge active : le jeu affiche alors « Il te faut une forge reconnue ».

### Objets et blocs à créer

| Nom                        | Identifiant                        | Rôle                                          | Recette proposée                    |
|----------------------------|------------------------------------|-----------------------------------------------|-------------------------------------|
| Cachet de bâtisseur        | builder_seal                       | Lance et garde la reconnaissance              | 4 planches, 1 lingot d’or, 1 papier |
| Foyer de forge             | forge_hearth                       | Chauffe le métal, base de la cheminée         | 7 briques, 1 feu de camp            |
| Creuset                    | crucible                           | Fond le métal, puis se porte pour verser      | 5 briques, 1 lingot de fer          |
| Pince                      | tongs                              | Saisit le métal brûlant                       | 3 lingots de fer                    |
| Marteau de forgeron        | smith_hammer                       | Frappe la lame                                | 3 lingots de fer, 2 bâtons          |
| Moules épée, hache, pioche | mold_sword, mold_axe, mold_pickaxe | Donnent la forme, réutilisables               | 4 argiles chacun, cuites au four    |
| Pièce en cours             | forge_work                         | Bloc technique posé sur l’enclume, sans objet | Aucune                              |

L’enclume vanilla ne peut pas contenir de données. Poser un moule dessus crée donc le bloc fin forge_work dans la case juste au-dessus. Il garde l’état du travail et disparaît si l’enclume est retirée, en rendant le moule et le métal.

### Les étapes

| Étape                | Action du joueur                                              | Réaction du jeu                                                                           |
|----------------------|---------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| 1\. Chauffer         | Clic droit sur le foyer avec 1 à 3 lingots de fer ou diamants | Le métal rougit en 10 s, jusqu’à 1 420 °C                                                 |
| 2\. Saisir           | Clic droit avec la pince sur le métal prêt                    | La pince prend tout le métal du foyer, visible en main                                    |
| 3\. Fondre           | Clic droit avec la pince sur le creuset                       | Le métal devient liquide en 3 s                                                           |
| 4\. Choisir le moule | Clic droit avec un moule sur l’enclume                        | Le moule apparaît sur l’enclume. S’il manque du métal dans le creuset, le jeu dit combien |
| 5\. Couler           | Maintenir clic droit avec le creuset sur le moule             | Le moule se remplit de 0 à 100 % en 3 s                                                   |
| 6\. Marteler         | 5 clics gauches avec le marteau, au bon moment                | Étincelles, son et note à chaque coup                                                     |
| 7\. Refroidir        | Prendre la lame à la pince, clic droit sur un chaudron d’eau  | Vapeur, puis l’arme finie et sa qualité                                                   |

Quantités, comme à l’établi : épée 2 matériaux et 1 bâton, hache et pioche 3 matériaux et 2 bâtons. Les bâtons sont pris dans l’inventaire au premier coup de marteau. S’il en manque, rien n’est consommé et le jeu le dit. Une pièce ne mélange pas deux matériaux.

### Le coulage

- Relâcher entre 90 et 100 % donne 1 point.

- Sous 90 %, le joueur peut reprendre.

- Au-delà de 100 %, le métal déborde : 1 point en moins, et le moule reste plein.

### Le mini-jeu du marteau

- Un curseur va et vient sur une barre de 0 à 100. Position : 50 - 48 × cos(2,6 × t), avec t en secondes.

- Zone parfaite : à moins de 4 + 0,5 × niveau du centre, 3 points.

- Zone correcte : à moins de 12 + 1,2 × niveau du centre, 2 points. Ailleurs, 0 point.

- Les coups 1 à 4 sont des clics simples. Au 5e, le joueur maintient pour charger, puis relâche dans la zone.

- Le serveur fixe le départ du curseur. Le client envoie l’instant du coup, et le serveur recalcule le score avec 250 ms de tolérance au plus.

- Un seul joueur travaille sur une pièce à la fois.

### La température

Le métal passe sous 700 °C 60 secondes après sa sortie du foyer ou du creuset. Il devient alors gris et le martelage s’arrête. Le joueur le reprend à la pince et le réchauffe au foyer, sans perdre ses points.

### Cas à gérer

- Déconnexion, mort ou fermeture du monde : le travail reste sur l’enclume.

- Enclume, foyer ou creuset cassé : les matériaux tombent au sol.

- Métal tenu à la pince puis jeté ou rangé : il redevient le matériau de départ.

- Aucune suite d’actions ne doit dupliquer ou détruire un matériau.

## Qualité, niveaux et bonus

Une arme forgée à la main est toujours au moins un peu meilleure que la version de l’établi. Toutes les valeurs ci-dessous sont des points de départ, modifiables dans la configuration.

### Qualité

Le score additionne les 5 coups (15 points au plus) et le point du coulage.

| Qualité    | Score                                    | Dégâts (épée, hache) | Vitesse de minage (pioche) | Durabilité |
|------------|------------------------------------------|----------------------|----------------------------|------------|
| Normale    | 0 à 6                                    | +0                   | +0 %                       | +5 %       |
| Bonne      | 7 à 11                                   | +1                   | +5 %                       | +15 %      |
| Excellente | 12 et plus                               | +2                   | +10 %                      | +30 %      |
| Rare       | Excellente au niveau 10, 1 chance sur 10 | +3                   | +15 %                      | +45 %      |

- L’objet obtenu reste l’épée, la hache ou la pioche vanilla, modifiée par ses composants de données. Enchantements, réparation et autres mods continuent ainsi de fonctionner.

- Un composant maitre_batisseur:forged garde la qualité et le nom du forgeron. L’infobulle les affiche.

### Métier de forgeron

Le métier va du niveau 1 au niveau 10. Passer au niveau suivant demande 100 × niveau actuel XP.

| Objet             | Niveau requis | XP  |
|-------------------|---------------|-----|
| Épée en fer       | 1             | 40  |
| Hache en fer      | 2             | 50  |
| Pioche en fer     | 3             | 50  |
| Épée en diamant   | 6             | 120 |
| Hache en diamant  | 7             | 140 |
| Pioche en diamant | 8             | 140 |

- Le premier exemplaire de chaque objet rapporte le double d’XP.

- Chaque niveau élargit les zones du mini-jeu, selon les formules du marteau.

- Ces niveaux remplacent ceux du croquis du carnet, qui comptait aussi la dague.

### Bonus de la zone

Dans un rayon de 16 blocs autour du Cachet, tant que la forge est active :

- les fours et hauts fourneaux cuisent 2 fois plus vite, sans consommer plus de combustible par objet ;

- l’enclume coûte 25 % de niveaux d’expérience en moins, avec un minimum de 1 ;

- deux forges proches ne cumulent pas leurs bonus.

## Visuels et interface

La sensation de forge compte autant que les règles : le joueur doit voir le métal rougir, couler et jeter des étincelles. Les [croquis](https://claude.ai/artifact/Fz3aUToHkdZikhLrxXLHNK) donnent l’ambiance à atteindre.

| Croquis                   | Ce qu’il montre                                        |
|---------------------------|--------------------------------------------------------|
| 1\. La forge reconnue     | Les 5 conditions et l’allure du bâtiment               |
| 3\. Mini-jeu du marteau   | Le rythme et la barre, jouable                         |
| 4\. Le carnet des métiers | La liste des objets et des niveaux                     |
| 5 à 8                     | Pince, moules, coulage, martelage en première personne |
| 9 et 10                   | L’arme finie et sa qualité                             |

### Dans le monde

- Textures 16 × 16, style proche du jeu de base, toutes originales. Ne reprendre aucune image ou texture d’un autre mod ou d’une vidéo.

- Le métal chaud brille dans le noir. Sa couleur suit sa température : gris, rouge, orange, jaune. Le diamant fondu reste bleu clair.

- Pince, creuset et marteau ont un modèle 3D en main. La pince montre le métal qu’elle tient.

- Le moule se remplit à vue d’œil pendant le coulage.

- Forge active : braises dans le foyer et fumée au sommet de la cheminée.

- Sons du jeu de base : enclume pour les coups, lave pour le coulage, extinction pour l’eau.

### À l’écran

- Pendant une étape : nom de l’étape en haut à gauche, niveau de forgeron et XP en haut à droite, action attendue en bas.

- Coulage : jauge de remplissage. Martelage : barre, 5 repères de coups et température.

- Après chaque coup : « Parfait ! », « Bien » ou « Raté ».

- À la fin : une carte avec l’arme, sa qualité, ses bonus et l’XP gagnée, pendant 5 secondes.

- Carnet des métiers, ouvert avec une touche modifiable (K par défaut) : objets, matériaux, niveaux requis, XP. Il informe seulement et ne fabrique rien.

- Panneaux brun très foncé \#181211, bordure \#75645A, titres \#FFB566, accent \#FF9A3C, texte \#F6F1EA.

- L’interface suit l’échelle choisie dans les options du jeu et reste lisible à toutes les tailles.

## Étapes de développement

Chaque étape donne quelque chose de testable en jeu. Claude Code s’arrête après chacune et attend ton accord.

| Étape                     | À construire                                        | C’est bon quand                                           |
|---------------------------|-----------------------------------------------------|-----------------------------------------------------------|
| 0\. Projet                | Modèle Fabric 26.3 renommé, CLAUDE.md               | Le jeu se lance avec le mod dans la liste                 |
| 1\. Reconnaissance        | Cachet, Foyer, vérification, messages               | Une forge correcte s’active, une forge trouée dit où      |
| 2\. Bonus                 | Four 2 fois plus rapide, enclume moins chère        | Le bonus s’arrête à 17 blocs et quand on casse le toit    |
| 3\. Chauffer et couler    | Pince, creuset, moule épée, forge_work              | Un moule d’épée se remplit sur l’enclume                  |
| 4\. Marteler et refroidir | Mini-jeu, score, qualité, épée en fer               | Une épée « Bonne » a bien +1 dégât et +15 % de durabilité |
| 5\. Métier                | XP, niveaux, hache, pioche, diamant, carnet         | Le niveau reste après une mort et un redémarrage          |
| 6\. Finitions             | Modèles, particules, sons, traductions, équilibrage | La partie type se joue sans commande ni bug               |

Aux étapes 1 à 5, des textures simples suffisent.

### Commandes de test

Réservées aux opérateurs :

- /batisseur scan : affiche le résultat complet de la vérification ;

- /batisseur niveau \<joueur\> \<1-10\> : change le niveau de forgeron ;

- /batisseur forge : construit une forge valide devant le joueur.

### Tests automatiques

- **Logique pure (JUnit) :** score vers qualité aux limites 6, 7, 11 et 12, calcul des niveaux, réduction de l’enclume.

- **En jeu (GameTest) :** forge valide, mur troué, toit troué, cheminée bouchée, un seul four, pas d’enclume, pièce trop grande.

- **Objets :** casser l’enclume à chaque étape rend exactement les matériaux investis.

- **Serveur dédié :** le mod démarre sans erreur de classe client.

### La V1 est finie quand

- [ ] ./gradlew build et tous les tests passent

- [ ] Un nouveau joueur comprend quoi faire grâce aux messages du jeu

- [ ] Deux joueurs peuvent utiliser la même forge sur un serveur

- [ ] Aucune duplication ni perte d’objet n’a été trouvée

- [ ] Le fichier .jar fonctionne dans une installation Fabric normale

## Décisions à confirmer

Ces choix sont des propositions. Sans réponse, Claude Code garde la valeur indiquée.

- **Foyer de forge obligatoire :** la cheminée part d’un bloc ajouté par le mod, qui sert aussi à chauffer le métal.

- **Rayon de la zone :** 16 blocs.

- **Chiffres :** dégâts, durabilité, XP, niveaux, recettes et durées sont à régler après les premiers tests.

- **Dague :** reportée après la V1, car c’est une arme qui n’existe pas dans le jeu de base.

## Après la V1

Les métiers suivants reprennent le même principe : un bâtiment reconnu, un geste à maîtriser, un niveau qui monte.

- **Métiers déjà dessinés :** pêcheur, archer, cuisinier, bûcheron.

- **Métiers à dessiner :** mineur, fermier.

- **Second mod, séparé :** des bâtiments qui vieillissent sans s’effondrer, et un villageois réparateur qui a besoin de son propre bâtiment reconnu. Il réutilisera la reconnaissance de ce mod.
