# Huss Basket (Roblox)

Code du jeu, version 11 (extrait de `Huss_Basket_v7.rbxlx`, puis corrigé). Les 40 personnages 3D restent dans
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
| `Sons` | Effets sonores et voix « HUSS » |
