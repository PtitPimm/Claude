# Les sons de Huss Basket

**Do majeur, 120 à la minute** (une mesure = 2 s pile), pour toutes les boucles. Aucune parole.
Le motif, joué partout : **mi – sol – DO !** (deux petites notes qui rebondissent, une longue qui s'envole).

## Musique

| Morceau | Rôle | Fichier | Place | Durée | Instruments | Niveau |
|---|---|---|---|---|---|---|
| `theme` | À la base, pendant l'entraînement | `huss_musique.ogg` | tout le fichier | 64 s (32 mesures) | Cuivres, trompette, marimba, flûte, guitare funk, basse, batterie, dribbles | -18 LUFS |
| `Jardin` | Balle au-dessus du Jardin | `huss_zones.ogg` | 0,5 s | 16 s | Flûte à bec, ukulélé, marimba, cordes pincées | -18 LUFS |
| `Toits` | … des Toits | `huss_zones.ogg` | 18 s | 16 s | Saxophone, basse slap, clavinet, guitare funk, cuivres | -18 LUFS |
| `Montagne` | … de la Montagne | `huss_zones.ogg` | 35,5 s | 16 s | Cors, trompette, cordes, timbales, taiko, flûte de pan | -18 LUFS |
| `Nuages` | … des Nuages | `huss_zones.ogg` | 53 s | 16 s | Boîte à musique, célesta, harpe, chœur | -18 LUFS |
| `Lune` | … de la Lune | `huss_zones.ogg` | 70,5 s | 16 s | Synthé, vibraphone, nappe, boîte à rythmes 808 | -18 LUFS |
| `suspense` | Pendant la visée | `huss_zones.ogg` | 88 s | 8 s | Timbale (battement de cœur), cordes pincées et tremblantes | -18 LUFS |

Thème : A (mélodie aux cuivres), A' (trompette et tierce), B (flûte), pause « dribble », puis montée.
Les 5 zones ont la même mélodie et les mêmes accords : en passant de l'une à l'autre, la phrase continue.
Accords de A : Do, Sol/Si, La m, Fa, Do, Sol/Si, Ré m – Sol, Do. Le suspense reste sur une basse de sol ; le départ de la balle le libère.

## Jingles (dans `huss_effets.ogg`, -14 LUFS ; la musique se baisse pendant qu'ils jouent)

| Nom | Quand | Durée |
|---|---|---|
| `panier` | Mini-jeu du téléphone réussi | 1,8 s |
| `quete` | Quête réussie | 2,4 s |
| `rate` | Tir raté (trompette bouchée qui descend) | 1,55 s |
| `montee` | Charge avant l'arrivée d'un personnage ; 5 longueurs, une par rareté | 2,04 à 5,44 s |
| `gain_Commun`, `gain_Rare`, `gain_Epique` | Récompense, de plus en plus grande | 1,6 / 2,1 / 2,8 s |
| `gain_Legendaire` (= `legendaire`) | Fanfare d'orchestre | 4,2 s |
| `gain_Secret` | Début étrange, puis le motif en très grand | 5,2 s |

## Bruitages (dans `huss_effets.ogg`)

Plusieurs variantes, jamais deux fois la même de suite : `rebond` (6), `crissement` (4), `lancer`, `arceau`, `planche`, `filet`, `clic` (3),
`piece`, `explosion`, `foule_joie`, `foule_rate` (2). Une seule : `fusee`, `charge`, `achat`, `ouvrir`, `tic`, `stop`, et les ambiances `zone_…`.
Les places exactes et les volumes sont dans la table `<planche>` de `src/Sons.luau`, écrite par le script.

## Numéros Roblox

| Fichier | Durée | Taille | Numéro |
|---|---|---|---|
| `huss_effets.ogg` | 136,9 s | 2,3 Mo | à importer |
| `huss_musique.ogg` | 64 s | 1,4 Mo | à importer |
| `huss_zones.ogg` | 97 s | 2,0 Mo | à importer |

Limites de Roblox, lues dans des extraits de recherche web le 24/12/2026 (create.roblox.com n'était pas joignable directement) :
- 7 minutes et 20 Mo par fichier ; mp3, ogg, wav ou flac ([Usage guide for assets](https://create.roblox.com/docs/cloud/guides/usage-assets)) ;
- 48 kHz au plus ([Audio assets](https://create.roblox.com/docs/en-us/audio/assets.md)) ;
- quota : les deux pages se contredisent (10 par mois sans vérification d'identité et 100 avec, ou 100 et 2 000 par 30 jours). Trois imports passent dans tous les cas, s'il reste au moins 3 imports ce mois-ci ;
- un fichier audio ne se remplace pas : après une modification, il faut l'importer à nouveau et changer le numéro.

## Licences

- Notes, arrangements et bruitages calculés : créés pour le jeu.
- Instruments, cymbales, taiko, applaudissements et un chant d'oiseau : SoundFont **MuseScore_General 0.2.1** (paquet Ubuntu
  `musescore-general-soundfont`), licence **MIT**, avec des parties dans le domaine public ou CC0. L'usage dans un jeu, même vendu, est permis.
  Le fichier d'instruments n'est pas redistribué ici, seulement la musique jouée avec.
  Crédits : S. Christian Collins, Michael Cowgill, Frank Wen (Fluid R3), Ethan Winer, Michael Schorsch, Amir Oosman, Sam Gossner (VSCO/VCSL).
  Texte complet : `/usr/share/doc/musescore-general-soundfont/copyright`.
