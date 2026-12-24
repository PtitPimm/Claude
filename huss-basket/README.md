# Huss Basket (Roblox)

Code du jeu, version 14 (extrait de `Huss_Basket_v7.rbxlx`, puis corrigé). Les 40 personnages 3D restent dans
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
| `Effets` | Effets visuels : particules, ondes, éclairs, traînées |
| `Sons` | Effets, décor sonore par zone, musique et voix « HUSS » |

## Interface

Style « studs », police Montserrat. Les plots sur les boutons viennent d'une seule image, `ui/stud.png` : importe-la dans Roblox
(Image) et colle son numéro dans `ID_PLOTS`, en haut de `src/Kit.luau`. À 0, les boutons sont lisses.

## Sons

Trois fichiers à importer dans Roblox, puis à coller en haut de `src/Sons.luau` :

| Fichier | Contenu | Ligne |
|---|---|---|
| `sons/huss_effets.ogg` | Bruitages (avec variantes), jingles, ambiances des zones | `ID_EFFETS` |
| `sons/huss_musique.ogg` | Le thème principal, boucle de 64 s | `ID_MUSIQUE` |
| `sons/huss_zones.ogg` | La musique des 5 zones et le suspense de la visée | `ID_ZONES` |

À 0, le jeu garde les bruits de base et se passe de musique. Morceaux, limites de Roblox et licences : `sons/cues.md`.

Pour refaire les sons (environ 1 min 30) :

```
sudo apt install ffmpeg fluidsynth musescore-general-soundfont python3-numpy
python3 outils/sons.py            # refait les trois fichiers, puis les mesure
python3 outils/sons.py mesurer    # niveaux, crêtes, tempo et jonction des boucles
```

La musique s'écrit dans `outils/sons_musique.py`, les bruitages dans `outils/sons.py` (niveaux : `CIBLE`).
Le script écrit aussi la table des positions dans `src/Sons.luau` : après une modification, il faut réimporter
les fichiers dans Roblox, changer les numéros **et** recréer le `.rbxlx`.

## Effets visuels

`vfx/textures/` contient les 8 images des effets, dessinées par `python3 vfx/textures.py` (demande `numpy` et le skill
`roblox-vfx`). Il faut les importer dans Roblox, puis coller leurs numéros en haut de `src/Effets.luau`.
À 0, le jeu utilise des images fournies avec Roblox. `vfx/apercu.png` montre une simulation, pas une capture du jeu.
