# Huss Basket (Roblox)

Code du jeu, version 13 (extrait de `Huss_Basket_v7.rbxlx`, puis corrigé). Les 40 personnages 3D restent dans
le fichier Roblox : ils ne sont pas ici.

Dans Studio, tous les scripts sont dans `Workspace > UsBasketDev`. Le nom du fichier avant
le premier point est le nom du script. `Client` est un `Script` avec `RunContext = Client`,
`Serveur` un `Script` normal, le reste des `ModuleScript`.
Modifier un fichier ici ne change pas le jeu : il faut recréer le fichier
Roblox avec `python3 outils/construire.py ancien.rbxlx nouveau.rbxlx`.

| Fichier | Rôle |
|---|---|
| `Config` | Tous les réglages : force, distances, prix, chances, bonus |
| `Serveur` | Argent, tirs, gains, achats, quêtes, boucle AFK, sauvegarde |
| `Sauvegarde` | Lecture et écriture DataStore, avec nouvelles tentatives |
| `Client` | Animations, caméra, barre de tir, vol de la balle, apparitions, banc |
| `Bonshommes` | Les 40 personnages : raretés, tailles, versions, tirage, construction |
| `Balles` | Les 20 balles et 11 traînées du shop |
| `Quetes` | Les 4 chaînes de quêtes |
| `Menus`, `Kit` | Banc, shop, index ; briques graphiques |
| `Telephone` | 3 mini-jeux et boutique de bonus |
| `Guide` | Affichage des quêtes et tutoriel |
| `Monde`, `Paysage`, `Styles` | Décor commun, paysage lointain, style des zones |
| `Galerie` | Allée des 40 personnages |
| `Animations` | Styles de mouvement et profil de chacun des 40 personnages |
| `Clips` | Mouvements du joueur |
| `Sons` | Effets, décor sonore par zone, musique et voix « HUSS » |

## Interface

Style « studs », police Montserrat. Les plots sur les boutons viennent d'une seule image, `ui/stud.png` : importe-la dans Roblox
(Image) et colle son numéro dans `ID_PLOTS`, en haut de `src/Kit.luau`. À 0, les boutons sont lisses.

## Effets visuels

Tout est dans la table `VFX` de `src/Client.client.luau` (ondes, éclats, étincelles, poussière, confettis, éclairs, comète, rayons).
Ils n'utilisent que des images fournies avec Roblox : rien à importer.

## Sons

`sons/huss_effets.ogg` (32 effets dans un seul fichier) et `sons/huss_musique.ogg` (boucle de 57,6 s) sont fabriqués
par `python3 outils/sons.py` (demande `numpy` et `ffmpeg`). Le script écrit aussi la table des positions dans `src/Sons.luau` :
après une modification, il faut donc réimporter le fichier d'effets dans Roblox **et** recréer le `.rbxlx`.
Les numéros Roblox des deux fichiers se collent en haut de `src/Sons.luau`. À 0, le jeu garde les bruits de base.
