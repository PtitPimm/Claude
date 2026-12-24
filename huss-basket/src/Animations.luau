-- Animations du Yéti, préparées dans Blender. Ne pas modifier à la main.
-- Angles en degrés dans les axes du personnage : il regarde vers -Z, +X est sa droite.
return {
	repos = { duree = 2.6, cles = {
		{ t = 0, BrasG = { 0, 0, 2 }, BrasD = { 0, 0, -2 } },
		{ t = 0.65, Tete = { 0, 0, 3 }, Queue = { 0, 15, 0 }, BrasG = { 0, 0, -3 }, BrasD = { 0, 0, 3 }, tasse = 0.035 },
		{ t = 1.3, Tronc = { -2, 0, 0 }, Tete = { 2, 0, 0 }, BrasG = { 0, 0, -6 }, BrasD = { 0, 0, 6 }, tasse = 0.06 },
		{ t = 1.95, Tete = { 0, 0, -3 }, Queue = { 0, -15, 0 }, BrasG = { 0, 0, -3 }, BrasD = { 0, 0, 3 }, tasse = 0.035 },
	} },
	marche = { duree = 0.56, cles = {
		{ t = 0, JambeG = { 30, 0, 0 }, JambeD = { -28, 0, 0 }, BrasG = { -28, 0, -4 }, BrasD = { 30, 0, 4 }, Tronc = { -4, 5, 3 }, Tete = { 2, -4, -4 }, Queue = { 0, 18, 0 }, haut = 0 },
		{ t = 0.14, Tronc = { -4, 0, 0 }, Tete = { 3, 0, 0 }, JambeG = { 6, 0, 0 }, JambeD = { 6, 0, 0 }, haut = 0.2, tasse = 0.02 },
		{ t = 0.28, JambeD = { 30, 0, 0 }, JambeG = { -28, 0, 0 }, BrasD = { -28, 0, 4 }, BrasG = { 30, 0, -4 }, Tronc = { -4, -5, -3 }, Tete = { 2, 4, 4 }, Queue = { 0, -18, 0 }, haut = 0 },
		{ t = 0.42, Tronc = { -4, 0, 0 }, Tete = { 3, 0, 0 }, JambeG = { 6, 0, 0 }, JambeD = { 6, 0, 0 }, haut = 0.2, tasse = 0.02 },
	} },
	danse = { duree = 1.2, cles = {
		{ t = 0, Tronc = { -3, 8, 7 }, Tete = { 4, -6, -10 }, BrasG = { 15, 0, -105 }, BrasD = { 20, 0, -8 }, MainG = { 0, 0, -20 }, JambeD = { 14, 0, 0 }, Queue = { 0, 25, 0 }, tasse = -0.06, haut = 0 },
		{ t = 0.3, Tronc = { 4, 0, 0 }, Tete = { -6, 0, 0 }, BrasG = { 30, 0, -45 }, BrasD = { 30, 0, 45 }, tasse = -0.2, haut = 0 },
		{ t = 0.6, Tronc = { -3, -8, -7 }, Tete = { 4, 6, 10 }, BrasD = { 15, 0, 105 }, BrasG = { 20, 0, 8 }, MainD = { 0, 0, 20 }, JambeG = { 14, 0, 0 }, Queue = { 0, -25, 0 }, tasse = -0.06, haut = 0 },
		{ t = 0.9, Tronc = { 4, 0, 0 }, Tete = { -6, 0, 0 }, BrasG = { 30, 0, -45 }, BrasD = { 30, 0, 45 }, tasse = -0.2, haut = 0 },
	} },
	joie = { duree = 1.8, cles = {
		{ t = 0, Tronc = { -8, 0, 0 }, Tete = { 8, 0, 0 }, BrasG = { -30, 0, -5 }, BrasD = { -30, 0, 5 }, tasse = -0.3, haut = 0 },
		{ t = 0.3, Tronc = { 6, 0, 0 }, Tete = { 12, 0, 0 }, BrasG = { 10, 0, -98 }, BrasD = { 10, 0, 98 }, MainG = { 0, 0, -15 }, MainD = { 0, 0, 15 }, JambeG = { -10, 0, -14 }, JambeD = { -10, 0, 14 }, Queue = { 25, 0, 0 }, haut = 1.1 },
		{ t = 0.62, Tronc = { -5, 0, 0 }, Tete = { 4, 0, 0 }, BrasG = { 12, 0, -85 }, BrasD = { 12, 0, 85 }, tasse = -0.22, haut = 0 },
		{ t = 0.85, Tronc = { 2, 0, 6 }, Tete = { 6, 0, 8 }, BrasG = { 8, 0, -100 }, BrasD = { 8, 0, 80 }, tasse = -0.03, haut = 0, Queue = { 0, 25, 0 } },
		{ t = 1.1, Tronc = { 2, 0, -6 }, Tete = { 6, 0, -8 }, BrasD = { 8, 0, 100 }, BrasG = { 8, 0, -80 }, tasse = -0.03, haut = 0, Queue = { 0, -25, 0 } },
		{ t = 1.35, Tronc = { 2, 0, 6 }, Tete = { 6, 0, 8 }, BrasG = { 8, 0, -100 }, BrasD = { 8, 0, 80 }, tasse = -0.03, haut = 0, Queue = { 0, 25, 0 } },
		{ t = 1.6, Tronc = { 2, 0, -6 }, Tete = { 6, 0, -8 }, BrasD = { 8, 0, 100 }, BrasG = { 8, 0, -80 }, tasse = -0.03, haut = 0, Queue = { 0, -25, 0 } },
	} },
}
