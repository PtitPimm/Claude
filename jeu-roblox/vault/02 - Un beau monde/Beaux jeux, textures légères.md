---
title: Beaux jeux, textures légères
tags: [beauté, textures, performance]
date: 2026-12-26
---

# Beaux jeux, textures légères

> [!abstract] À retenir
> Les jeux qui paraissent riches avec de petites images ont tous la même astuce : **la forme porte le détail, la texture ne porte que la couleur**. La lumière et la composition font le reste.

![[17-prairie.jpg]]
*Toute l'herbe et toutes les plantes de cette image partagent **une seule** texture de 256 pixels.*

## Ce que font quatre jeux connus

| Jeu | Ce qu'il fait | Ce que j'en ai gardé |
|---|---|---|
| **Valheim** | Tient dans environ 1 Go, avec peu de polygones et des textures basse résolution. Ses auteurs misent sur la composition et la lumière. 🟡 [Entretien, VGTimes](https://vgtimes.com/vgtimes-interviews/115495-vgtimes-interview-with-a-valheim-developer-how-five-people-with-a-minimal-budget-created-a-hit-in-two-years.html) · [Screen Rant](https://screenrant.com/valheim-good-graphics-lighting-low-resolution-textures/) | De petites images, un beau soleil |
| **Zelda : Breath of the Wild** | Aucune texture au-delà de 1024 px, et des images de relief deux fois plus petites. 🟠 [Analyse, ResetEra](https://www.resetera.com/threads/interesting-technical-facts-about-breath-of-the-wilds-texture-work.134416/) | 1024 px au maximum |
| **Ghost of Tsushima** | Chaque brin est une vraie forme : environ 83 000 à l'écran, en 2,5 ms sur PlayStation 4. 🟡 [Résumé](https://hashnode.com/posts/what-we-can-learn-from-grass-in-ghost-of-tsushima-renders/69e130b2ffbb787634eb9ef4) · [conférence](https://gdcvault.com/play/1027214/contactUs) | De vrais brins, groupés en touffes |
| **Genshin Impact** | Herbe regroupée, versions simplifiées de loin et modèles allégés sur mobile. 🟡 [Conférence de 2021, résumée par un wiki](https://mihoyo.fandom.com/wiki/Game_Developers_Conference_2021) | Moins d'herbe sur téléphone |

## Les cinq règles à en tirer 🧭

1. **Mets le détail dans la silhouette.** Un brin, une fissure, un pétale en vraie géométrie se lisent de loin. La même chose dessinée à plat ne trompe personne.
2. **Une image pour toute une famille.** Mes 24 modèles de plantes piochent dans la même palette de 256 px.
3. **Fais varier par la couleur, pas par l'image.** Teinte et couleur par sommet sont presque gratuites.
4. **Calme la texture quand la forme est riche.** Une roche sculptée *et* une texture pleine de fissures se battent. J'ai donc retiré presque toutes les fissures de l'image.
5. **Laisse la lumière travailler.** Des formes simples sous un soleil bas valent mieux que des formes complexes sous une lumière plate.

> [!example] L'image à retenir
> Un poster de forêt collé sur un mur, même en très haute définition, reste un poster.
> Dix branches en papier découpé devant une lampe, et tu y crois.

## Pourquoi une petite image coûte vraiment moins

- La mémoire dépend du **nombre de pixels**, pas du poids du fichier : 1024 × 1024 prend quatre fois plus que 512 × 512. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve)
- Donc 1024 px prend **seize fois** plus que 256 px. 🧭
- Des objets qui partagent le même mesh **et** la même texture partent en un seul appel de dessin. 🟢 [Improve](https://create.roblox.com/docs/performance-optimization/improve#draw-calls)

➡️ Voir la mise en pratique : [[Herbe et roches en volume]] · Retour à [[Peindre de belles textures]]
