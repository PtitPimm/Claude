-- LES EFFETS VISUELS : de vraies particules en couches (préparation, éclair, corps, éclats, fumée).
-- Pour changer un effet, on modifie sa liste de couches dans EFFETS : le reste du fichier ne sait que les jouer.
local TweenService = game:GetService("TweenService")
local Effets = {}

-- ===== IMAGES : colle ici les numéros donnés par Roblox après l'import des fichiers de vfx/textures =====
-- 0 = pas encore importée : le jeu utilise une image fournie avec Roblox (moins jolie, mais tout marche)
local PARTICULES = "rbxasset://textures/particles/"
Effets.Images = {
	fumee = { id = 0, secours = PARTICULES .. "smoke_main.dds", planche = "une fois" }, -- huss_fumee.flipbook.png
	eclat = { id = 0, secours = PARTICULES .. "sparkles_main.dds", planche = "une fois" }, -- huss_eclat.flipbook.png
	confetti = { id = 0, secours = PARTICULES .. "sparkles_main.dds", planche = "en boucle" }, -- huss_confetti.flipbook.png
	anneau = { id = 0, secours = PARTICULES .. "explosion01_shockwave_main.dds" }, -- huss_anneau.png
	etoile = { id = 0, secours = PARTICULES .. "sparkles_main.dds" }, -- huss_etoile.png
	trait = { id = 0, secours = PARTICULES .. "explosion01_implosion_main.dds", squash = 1.5 }, -- huss_trait.png
	ruban = { id = 0, secours = PARTICULES .. "explosion01_implosion_main.dds" }, -- huss_ruban.png
	soleil = { id = 0, secours = PARTICULES .. "explosion01_implosion_main.dds" }, -- huss_soleil.png
	lueur = { id = 0, secours = PARTICULES .. "explosion01_implosion_main.dds" }, -- rond flou de Roblox : rien à importer
}
function Effets.Texture(nom: string): string
	local image = Effets.Images[nom]
	return if image.id ~= 0 then "rbxassetid://" .. image.id else image.secours
end
-- Met une image sur un émetteur, avec son animation si c'est une planche de 16 dessins
function Effets.Habiller(e: ParticleEmitter, nom: string)
	local image = Effets.Images[nom]
	e.Texture = Effets.Texture(nom)
	if image.id ~= 0 and image.planche then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		if image.planche == "en boucle" then
			e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
			e.FlipbookFramerate = NumberRange.new(16, 26)
			e.FlipbookStartRandom = true
		else
			e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		end
	end
end

-- ===== COULEURS =====
local rgb = Color3.fromRGB
local BLANC, NOIR = Color3.new(1, 1, 1), Color3.new(0, 0, 0)
local CREME, FEU, BRAISE = rgb(255, 240, 200), rgb(255, 160, 45), rgb(150, 45, 10)
local SABLE, TERRE = rgb(238, 218, 184), rgb(165, 135, 105)
local OR, VIOLET, NUIT = rgb(255, 205, 70), rgb(165, 75, 255), rgb(45, 20, 90)
-- « T » = la teinte donnée quand on joue l'effet, puis ses nuances : claire, presque blanche, sombre
local function nuance(c, teinte: Color3): Color3
	if c == "T" then
		return teinte
	elseif c == "T+" then
		return teinte:Lerp(BLANC, 0.5)
	elseif c == "T++" then
		return teinte:Lerp(BLANC, 0.85)
	elseif c == "T-" then
		return teinte:Lerp(NOIR, 0.62)
	end
	return c
end

--[[ UNE COUCHE :
	image, n (combien d'un coup) ou debit (par seconde, pour les effets qui durent), delai, vie = { min, max }
	taille, transparence = un nombre ou { { moment 0-1, valeur }, ... }
	couleur = une couleur, "T", ou { { moment, couleur }, ... }
	vitesse = { min, max }, cone (angle autour de l'axe), bas = true (part vers le bas), frein, poids (négatif = tombe)
	sens = "plat" (couché en travers de l'axe) ou "file" (pointe vers l'avant) ; sinon face à la caméra
	tourne = degrés par seconde, z = avance vers la caméra, haut = hauteur au-dessus du sol de l'effet
	lumiere (Brightness), emission (0 = dessin plein, 1 = lumière), eclaire (0 = sa couleur, 1 = éclairé par le décor)
	zone = { forme, taille }, aspire = true (vers l'intérieur), suit = true (reste collé au support)
	mini = force minimum pour que la couche existe, luxe = true : retirée quand la qualité graphique est basse ]]
local DISPARAIT = { { 0, 0 }, { 0.55, 0.1 }, { 1, 1 } }
local FONDU = { { 0, 1 }, { 0.35, 0.35 }, { 0.65, 0.35 }, { 1, 1 } } -- pour les formes qui durent
local PAPIER = { { 0, 1.15 }, { 0.85, 1.05 }, { 1, 0 } } -- taille d'un confetti
local SCINTILLE = { { 0, 0 }, { 0.22, 2 }, { 1, 0 } }

local EFFETS = {
	-- LE DRIBBLE, force 0 à 1 : discret au début, sec et nerveux quand on est fort
	dribble = {
		portee = 130,
		couches = {
			{ image = "anneau", n = 1, sens = "plat", vie = { 0.26, 0.26 }, taille = { { 0, 1 }, { 0.5, 3.8 }, { 1, 4.6 } }, transparence = { { 0, 0 }, { 0.5, 0.2 }, { 1, 1 } }, couleur = "T++", tourne = 60, z = 0.2 },
			{ image = "fumee", n = 5, vie = { 0.3, 0.5 }, taille = { { 0, 0.8 }, { 1, 1.8 } }, transparence = { { 0, 0.1 }, { 0.6, 0.25 }, { 1, 0.7 } }, couleur = { { 0, CREME }, { 1, SABLE } }, vitesse = { 9, 17 }, cone = 88, frein = 5, eclaire = 0.5 },
			{ image = "eclat", n = 1, sens = "plat", mini = 0.3, vie = { 0.15, 0.15 }, taille = 2.9, couleur = "T", lumiere = 1.5, z = 0.3 },
			{ image = "trait", n = 7, sens = "file", mini = 0.55, luxe = true, vie = { 0.16, 0.28 }, taille = { { 0, 0.75 }, { 1, 0.2 } }, couleur = { { 0, CREME }, { 1, "T" } }, vitesse = { 14, 24 }, cone = 78, poids = -45, lumiere = 2 },
			{ image = "anneau", n = 1, sens = "plat", mini = 0.55, delai = 0.05, vie = { 0.34, 0.34 }, taille = { { 0, 1 }, { 0.5, 5 }, { 1, 6.2 } }, transparence = { { 0, 0.35 }, { 1, 1 } }, couleur = "T", tourne = -60, z = 0.1 },
		},
	},

	-- LE TIR : l'axe est la direction de la balle
	depart = {
		portee = 260,
		couches = {
			{ image = "etoile", n = 1, vie = { 0.09, 0.09 }, taille = { { 0, 9 }, { 1, 12 } }, transparence = { { 0, 0 }, { 1, 0.7 } }, couleur = CREME, lumiere = 3, emission = 1, z = 2 },
			{ image = "eclat", n = 1, delai = 0.02, vie = { 0.24, 0.24 }, taille = 7, couleur = { { 0, CREME }, { 0.4, OR }, { 1, FEU } }, lumiere = 1.8, z = 1 },
			{ image = "eclat", n = 1, delai = 0.02, vie = { 0.3, 0.3 }, taille = 9.5, couleur = { { 0, FEU }, { 0.6, BRAISE }, { 1, BRAISE } } },
			{ image = "anneau", n = 1, delai = 0.03, sens = "plat", vie = { 0.36, 0.36 }, taille = { { 0, 1.5 }, { 0.45, 10 }, { 1, 13 } }, transparence = { { 0, 0 }, { 0.4, 0.2 }, { 1, 1 } }, couleur = BLANC, tourne = 40, z = 0.5 },
			{ image = "trait", n = 12, delai = 0.03, sens = "file", vie = { 0.2, 0.34 }, taille = { { 0, 2.4 }, { 1, 0.5 } }, couleur = { { 0, CREME }, { 1, FEU } }, vitesse = { 35, 80 }, cone = 24, frein = 4, lumiere = 2, z = 1 },
			{ image = "fumee", n = 6, delai = 0.04, bas = true, vie = { 0.5, 0.85 }, taille = { { 0, 2 }, { 1, 3.4 } }, transparence = { { 0, 0.05 }, { 1, 0.5 } }, couleur = { { 0, CREME }, { 0.3, SABLE }, { 1, TERRE } }, vitesse = { 10, 20 }, cone = 70, frein = 5, eclaire = 0.4, z = -1 },
		},
	},
	souffleSol = {
		portee = 260,
		couches = {
			{ image = "anneau", n = 1, sens = "plat", vie = { 0.42, 0.42 }, taille = { { 0, 3 }, { 0.45, 15 }, { 1, 19 } }, transparence = { { 0, 0.1 }, { 0.4, 0.3 }, { 1, 1 } }, couleur = CREME, tourne = -40, z = 0.3 },
			{ image = "fumee", n = 9, vie = { 0.5, 0.9 }, taille = { { 0, 1.4 }, { 1, 2.8 } }, transparence = { { 0, 0.05 }, { 1, 0.5 } }, couleur = { { 0, SABLE }, { 1, TERRE } }, vitesse = { 18, 34 }, cone = 88, frein = 5, eclaire = 0.6 },
		},
	},
	-- la balle perce l'air : un anneau qu'elle traverse, et l'air qui file derrière
	percee = {
		portee = 500,
		couches = {
			{ image = "anneau", n = 1, sens = "plat", vie = { 0.45, 0.45 }, taille = { { 0, 1 }, { 0.4, 4 }, { 1, 5 } }, transparence = { { 0, 0.1 }, { 0.4, 0.35 }, { 1, 1 } }, couleur = BLANC, tourne = 90 },
			{ image = "trait", n = 4, luxe = true, sens = "file", bas = true, vie = { 0.25, 0.4 }, taille = { { 0, 0.8 }, { 1, 0.3 } }, transparence = 0.25, couleur = BLANC, vitesse = { 8, 20 }, cone = 35, lumiere = 1.3 },
		},
	},
	-- elle entre dans une nouvelle zone : une porte de la couleur de la zone
	passage = {
		portee = 500,
		couches = {
			{ image = "anneau", n = 1, sens = "plat", vie = { 0.7, 0.7 }, taille = { { 0, 4 }, { 0.25, 13 }, { 1, 18 } }, transparence = DISPARAIT, couleur = "T", lumiere = 1.1, tourne = 120 },
			{ image = "anneau", n = 1, luxe = true, delai = 0.06, sens = "plat", vie = { 0.7, 0.7 }, taille = { { 0, 3 }, { 0.25, 9 }, { 1, 12 } }, transparence = { { 0, 0.1 }, { 1, 1 } }, couleur = "T+", tourne = -160 },
			{ image = "trait", n = 20, sens = "file", vie = { 0.35, 0.6 }, taille = { { 0, 1.6 }, { 1, 0.4 } }, couleur = { { 0, "T+" }, { 0.3, "T" }, { 1, "T" } }, vitesse = { 14, 36 }, cone = 85, frein = 2, lumiere = 1.2 },
		},
	},

	-- LE TIR SPÉCIAL : or et violet
	auraSpeciale = {
		couches = {
			{ image = "lueur", debit = 4, suit = true, vie = { 0.8, 0.8 }, taille = 13, transparence = FONDU, couleur = NUIT, z = -3 },
			{ image = "trait", debit = 46, sens = "file", vie = { 0.35, 0.6 }, taille = { { 0, 1 }, { 0.3, 2.8 }, { 1, 0.6 } }, couleur = { { 0, CREME }, { 0.35, OR }, { 1, VIOLET } }, vitesse = { 11, 20 }, cone = 6, lumiere = 1.6, zone = { "Cylinder", Vector3.new(6, 2, 6) }, haut = -2 },
			{ image = "trait", debit = 38, sens = "file", aspire = true, vie = { 0.36, 0.42 }, taille = { { 0, 0.3 }, { 0.6, 1.8 }, { 1, 0.4 } }, couleur = { { 0, VIOLET }, { 1, CREME } }, vitesse = { 17, 21 }, lumiere = 2, zone = { "Sphere", Vector3.new(18, 18, 18) } },
			{ image = "anneau", debit = 4, suit = true, sens = "plat", vie = { 0.7, 0.7 }, taille = { { 0, 11 }, { 1, 7 } }, transparence = FONDU, couleur = OR, tourne = 160, haut = -2.8, lumiere = 1.4 },
			{ image = "eclat", debit = 7, luxe = true, vie = { 0.14, 0.2 }, taille = 2.6, couleur = { { 0, CREME }, { 1, OR } }, lumiere = 2, z = 1, zone = { "Sphere", Vector3.new(7, 7, 7) } },
		},
	},
	aspirationSol = {
		couches = {
			{ image = "anneau", n = 1, sens = "plat", vie = { 0.38, 0.38 }, taille = { { 0, 22 }, { 1, 2 } }, transparence = { { 0, 1 }, { 0.3, 0.3 }, { 1, 0 } }, couleur = "T", tourne = 220, lumiere = 1.3 },
		},
	},
	-- tout se tait : l'énergie rentre d'un coup, et il ne reste qu'un reflet
	silence = {
		couches = {
			{ image = "anneau", n = 1, vie = { 0.16, 0.16 }, taille = { { 0, 13 }, { 1, 0 } }, couleur = CREME, tourne = 500, lumiere = 2, z = 2 },
			{ image = "etoile", n = 1, delai = 0.18, vie = { 0.24, 0.24 }, taille = { { 0, 0 }, { 0.3, 4 }, { 1, 0 } }, couleur = CREME, lumiere = 3, emission = 1, tourne = 90, z = 2 },
		},
	},
	departSpecial = {
		portee = 600,
		lumiere = { 6, 40, 0.5, OR },
		couches = {
			{ image = "etoile", n = 1, vie = { 0.1, 0.1 }, taille = { { 0, 20 }, { 1, 28 } }, transparence = { { 0, 0 }, { 1, 0.6 } }, couleur = CREME, lumiere = 4, emission = 1, z = 4 },
			{ image = "eclat", n = 1, delai = 0.02, vie = { 0.3, 0.3 }, taille = 12, couleur = { { 0, CREME }, { 1, OR } }, lumiere = 2.4, z = 3 },
			{ image = "eclat", n = 2, delai = 0.03, vie = { 0.36, 0.42 }, taille = 17, couleur = { { 0, OR }, { 0.5, VIOLET }, { 1, NUIT } }, lumiere = 1.4, z = 1 },
			{ image = "eclat", n = 1, delai = 0.03, vie = { 0.5, 0.5 }, taille = 22, couleur = NUIT, z = -1 },
			{ image = "anneau", n = 1, delai = 0.05, sens = "plat", vie = { 0.5, 0.5 }, taille = { { 0, 3 }, { 0.45, 19 }, { 1, 24 } }, transparence = DISPARAIT, couleur = OR, lumiere = 1.6, tourne = 60, z = 1 },
			{ image = "anneau", n = 1, delai = 0.14, sens = "plat", vie = { 0.5, 0.5 }, taille = { { 0, 3 }, { 0.45, 25 }, { 1, 31 } }, transparence = DISPARAIT, couleur = VIOLET, lumiere = 1.6, tourne = -60, z = 1 },
			{ image = "anneau", n = 1, luxe = true, delai = 0.24, sens = "plat", vie = { 0.5, 0.5 }, taille = { { 0, 3 }, { 0.45, 30 }, { 1, 38 } }, transparence = { { 0, 0.3 }, { 1, 1 } }, couleur = CREME, tourne = 60 },
			{ image = "trait", n = 26, delai = 0.03, sens = "file", vie = { 0.3, 0.55 }, taille = { { 0, 4.2 }, { 1, 0.6 } }, couleur = { { 0, CREME }, { 0.4, OR }, { 1, VIOLET } }, vitesse = { 45, 130 }, cone = 40, frein = 4, lumiere = 2, z = 2 },
			{ image = "fumee", n = 9, delai = 0.05, bas = true, vie = { 0.8, 1.3 }, taille = { { 0, 3.5 }, { 1, 6.5 } }, transparence = { { 0, 0 }, { 1, 0.5 } }, couleur = { { 0, OR }, { 0.25, VIOLET }, { 1, NUIT } }, vitesse = { 18, 38 }, cone = 80, frein = 4, z = -2 },
			{ image = "etoile", n = 14, delai = 0.12, luxe = true, vie = { 0.6, 1.1 }, taille = SCINTILLE, couleur = CREME, vitesse = { 12, 40 }, cone = 180, frein = 3, lumiere = 2, emission = 0.6, z = 2 },
		},
	},

	-- LE PANIER : le métal fait des étincelles, la planche claque, le sol fait de la poussière
	arceau = {
		portee = 260,
		couches = {
			{ image = "eclat", n = 1, vie = { 0.18, 0.18 }, taille = 4.4, couleur = { { 0, CREME }, { 1, FEU } }, lumiere = 2, z = 1.5 },
			{ image = "eclat", n = 1, vie = { 0.24, 0.24 }, taille = 6, couleur = { { 0, FEU }, { 1, BRAISE } }, z = 1 },
			{ image = "trait", n = 14, delai = 0.02, sens = "file", vie = { 0.3, 0.55 }, taille = { { 0, 1.3 }, { 1, 0.2 } }, couleur = { { 0, CREME }, { 0.4, OR }, { 1, FEU } }, vitesse = { 16, 34 }, cone = 85, poids = -65, lumiere = 2.2, z = 1 },
			{ image = "anneau", n = 1, delai = 0.02, sens = "plat", vie = { 0.3, 0.3 }, taille = { { 0, 1 }, { 0.5, 6 }, { 1, 7.5 } }, transparence = { { 0, 0.1 }, { 1, 1 } }, couleur = FEU, z = 0.5 },
		},
	},
	planche = {
		portee = 260,
		couches = {
			{ image = "eclat", n = 1, sens = "plat", vie = { 0.2, 0.2 }, taille = 6, couleur = BLANC, lumiere = 1.8, z = 0.6 },
			{ image = "anneau", n = 1, delai = 0.02, sens = "plat", vie = { 0.32, 0.32 }, taille = { { 0, 1.5 }, { 0.5, 7 }, { 1, 8.5 } }, transparence = { { 0, 0 }, { 0.4, 0.25 }, { 1, 1 } }, couleur = rgb(170, 225, 255), z = 0.4 },
			{ image = "trait", n = 9, delai = 0.02, sens = "file", vie = { 0.2, 0.35 }, taille = { { 0, 1.5 }, { 1, 0.3 } }, couleur = { { 0, BLANC }, { 1, rgb(90, 170, 255) } }, vitesse = { 16, 30 }, cone = 75, frein = 3, lumiere = 1.8, z = 1 },
			{ image = "fumee", n = 3, delai = 0.03, vie = { 0.4, 0.6 }, taille = { { 0, 1 }, { 1, 2 } }, transparence = { { 0, 0.15 }, { 1, 0.6 } }, couleur = rgb(225, 235, 245), vitesse = { 6, 12 }, cone = 80, frein = 4, eclaire = 0.4 },
		},
	},
	sol = {
		portee = 260,
		couches = {
			{ image = "eclat", n = 1, vie = { 0.18, 0.18 }, taille = 4.5, couleur = { { 0, CREME }, { 1, SABLE } }, lumiere = 1.4, z = 1 },
			{ image = "anneau", n = 1, sens = "plat", vie = { 0.38, 0.38 }, taille = { { 0, 1.5 }, { 0.5, 8 }, { 1, 10 } }, transparence = { { 0, 0.1 }, { 0.4, 0.3 }, { 1, 1 } }, couleur = CREME, tourne = 40, z = 0.2 },
			{ image = "fumee", n = 9, delai = 0.02, vie = { 0.45, 0.8 }, taille = { { 0, 1.2 }, { 1, 2.6 } }, transparence = { { 0, 0 }, { 1, 0.5 } }, couleur = { { 0, SABLE }, { 1, TERRE } }, vitesse = { 12, 24 }, cone = 86, frein = 5, eclaire = 0.5 },
		},
	},
	panier = {
		portee = 400,
		lumiere = { 3, 22, 0.4, OR },
		couches = {
			{ image = "etoile", n = 1, vie = { 0.12, 0.12 }, taille = { { 0, 10 }, { 1, 14 } }, transparence = { { 0, 0 }, { 1, 0.7 } }, couleur = CREME, lumiere = 3, emission = 1, z = 3 },
			{ image = "eclat", n = 1, delai = 0.02, vie = { 0.3, 0.3 }, taille = 9, couleur = { { 0, CREME }, { 0.5, OR }, { 1, FEU } }, lumiere = 1.8, z = 1 },
			{ image = "eclat", n = 1, delai = 0.02, vie = { 0.38, 0.38 }, taille = 12, couleur = { { 0, FEU }, { 1, BRAISE } }, z = -1 },
			{ image = "anneau", n = 1, delai = 0.04, sens = "plat", vie = { 0.45, 0.45 }, taille = { { 0, 4 }, { 0.45, 12 }, { 1, 15 } }, transparence = { { 0, 0 }, { 0.4, 0.2 }, { 1, 1 } }, couleur = OR, lumiere = 1.3, tourne = 50, z = 0.5 },
			{ image = "fumee", n = 5, delai = 0.05, bas = true, vie = { 0.5, 0.8 }, taille = { { 0, 1.4 }, { 1, 2.6 } }, transparence = { { 0, 0.1 }, { 1, 0.6 } }, couleur = rgb(240, 243, 250), vitesse = { 10, 18 }, cone = 35, frein = 4, eclaire = 0.4 },
			{ image = "confetti", n = 14, delai = 0.06, vie = { 1, 1.6 }, taille = PAPIER, couleur = rgb(255, 210, 50), vitesse = { 16, 38 }, cone = 60, frein = 1.2, poids = -26, tourne = 200, eclaire = 0.3, z = 1 },
			{ image = "confetti", n = 14, delai = 0.06, vie = { 1, 1.6 }, taille = PAPIER, couleur = rgb(255, 75, 140), vitesse = { 16, 38 }, cone = 60, frein = 1.2, poids = -26, tourne = -200, eclaire = 0.3, z = 1 },
			{ image = "confetti", n = 14, delai = 0.06, luxe = true, vie = { 1, 1.6 }, taille = PAPIER, couleur = rgb(60, 195, 255), vitesse = { 16, 38 }, cone = 60, frein = 1.2, poids = -26, tourne = 200, eclaire = 0.3, z = 1 },
			{ image = "etoile", n = 8, delai = 0.16, luxe = true, vie = { 0.4, 0.8 }, taille = SCINTILLE, couleur = CREME, vitesse = { 6, 18 }, cone = 180, frein = 3, lumiere = 2, emission = 0.6, z = 2 },
		},
	},
	-- RATÉ : gris et mou, rien ne brille
	rate = {
		portee = 260,
		couches = {
			{ image = "anneau", n = 1, sens = "plat", vie = { 0.45, 0.45 }, taille = { { 0, 2 }, { 0.5, 8 }, { 1, 9.5 } }, transparence = { { 0, 0.25 }, { 1, 1 } }, couleur = rgb(190, 195, 210), z = 0.2 },
			{ image = "fumee", n = 11, vie = { 0.7, 1.2 }, taille = { { 0, 1.6 }, { 1, 3.4 } }, transparence = { { 0, 0 }, { 1, 0.45 } }, couleur = { { 0, rgb(205, 205, 215) }, { 1, rgb(110, 112, 130) } }, vitesse = { 9, 20 }, cone = 86, frein = 4, eclaire = 0.4 },
		},
	},

	-- LE PERSONNAGE GAGNÉ. Pendant la charge tout est blanc et bleu nuit : la couleur de la rareté reste secrète
	chargeBalle = {
		couches = {
			{ image = "lueur", debit = 4, suit = true, vie = { 0.8, 0.8 }, taille = 13, transparence = { { 0, 1 }, { 0.35, 0.25 }, { 0.65, 0.25 }, { 1, 1 } }, couleur = rgb(20, 28, 75), z = -4 },
			{ image = "trait", debit = 34, sens = "file", aspire = true, vie = { 0.36, 0.42 }, taille = { { 0, 0.3 }, { 0.6, 1.9 }, { 1, 0.4 } }, couleur = { { 0, rgb(150, 200, 255) }, { 1, BLANC } }, vitesse = { 15, 19 }, lumiere = 2, zone = { "Sphere", Vector3.new(16, 16, 16) } },
			{ image = "anneau", debit = 3, suit = true, vie = { 0.7, 0.7 }, taille = { { 0, 10 }, { 1, 4.5 } }, transparence = FONDU, couleur = BLANC, tourne = 260, z = -1 },
		},
	},
	aspiration = {
		couches = {
			{ image = "anneau", n = 1, sens = "plat", vie = { 0.34, 0.34 }, taille = { { 0, 14 }, { 1, 1 } }, transparence = { { 0, 1 }, { 0.3, 0.25 }, { 1, 0 } }, couleur = BLANC, tourne = 240, lumiere = 1.3 },
		},
	},
	-- force = le rang de 1 à 5 : chaque rang ajoute des couches
	explosion = {
		portee = 400,
		foule = 0.2, -- et 20 % de particules en plus par rang
		lumiere = { 7, 34, 0.6 },
		foudre = { 4, 9, 24, 0.45 }, -- éclairs tombés du ciel : rang minimum, distance du centre, hauteur, largeur
		couches = {
			{ image = "etoile", n = 1, vie = { 0.1, 0.1 }, taille = { { 0, 14 }, { 1, 20 } }, transparence = { { 0, 0 }, { 1, 0.6 } }, couleur = "T++", lumiere = 4, emission = 1, haut = 2.5, z = 5 },
			{ image = "eclat", n = 1, delai = 0.02, vie = { 0.26, 0.26 }, taille = 10, couleur = { { 0, "T++" }, { 1, "T+" } }, lumiere = 2.4, haut = 2.5, z = 3 },
			{ image = "eclat", n = 2, delai = 0.03, vie = { 0.34, 0.42 }, taille = 15, couleur = { { 0, "T+" }, { 0.35, "T" }, { 1, "T-" } }, lumiere = 1.4, haut = 2.5, z = 1 },
			{ image = "eclat", n = 1, delai = 0.03, vie = { 0.5, 0.5 }, taille = 20, couleur = "T-", haut = 2.5, z = -1 },
			{ image = "anneau", n = 1, delai = 0.04, sens = "plat", vie = { 0.5, 0.5 }, taille = { { 0, 3 }, { 0.45, 14 }, { 1, 17 } }, transparence = DISPARAIT, couleur = "T+", lumiere = 1.4, tourne = 50, z = 0.4 },
			{ image = "trait", n = 12, delai = 0.03, sens = "file", vie = { 0.35, 0.6 }, taille = { { 0, 2.8 }, { 1, 0.4 } }, couleur = { { 0, "T++" }, { 0.5, "T" }, { 1, "T-" } }, vitesse = { 35, 75 }, cone = 80, frein = 4, lumiere = 1.8, haut = 1.5, z = 2 },
			{ image = "fumee", n = 7, delai = 0.05, vie = { 0.5, 0.85 }, taille = { { 0, 3 }, { 1, 5.5 } }, transparence = { { 0, 0 }, { 1, 0.4 } }, couleur = { { 0, "T+" }, { 0.25, "T" }, { 1, "T-" } }, vitesse = { 16, 28 }, cone = 86, frein = 5, eclaire = 0.2, z = -2 },
			-- rare
			{ image = "confetti", n = 14, mini = 2, delai = 0.08, vie = { 1.2, 2 }, taille = PAPIER, couleur = "T", vitesse = { 18, 44 }, cone = 55, frein = 1.2, poids = -24, tourne = 200, eclaire = 0.2, haut = 1.5, z = 1 },
			{ image = "confetti", n = 10, mini = 2, delai = 0.08, vie = { 1.2, 2 }, taille = PAPIER, couleur = "T++", vitesse = { 18, 44 }, cone = 55, frein = 1.2, poids = -24, tourne = -200, eclaire = 0.2, haut = 1.5, z = 1 },
			{ image = "anneau", n = 1, mini = 2, delai = 0.14, sens = "plat", vie = { 0.55, 0.55 }, taille = { { 0, 3 }, { 0.45, 18 }, { 1, 22 } }, transparence = { { 0, 0.2 }, { 1, 1 } }, couleur = "T", tourne = -50, z = 0.3 },
			-- épique
			{ image = "trait", n = 14, mini = 3, delai = 0.08, sens = "file", vie = { 0.5, 0.8 }, taille = { { 0, 4.5 }, { 1, 0.6 } }, couleur = { { 0, "T+" }, { 0.5, "T" }, { 1, "T-" } }, vitesse = { 40, 100 }, cone = 35, frein = 3, lumiere = 1.6, haut = 1, z = 1 },
			{ image = "etoile", n = 10, mini = 3, delai = 0.18, vie = { 0.6, 1.3 }, taille = SCINTILLE, couleur = "T++", vitesse = { 10, 28 }, cone = 90, frein = 2.5, lumiere = 2, emission = 0.6, haut = 2, z = 2 },
			-- légendaire
			{ image = "fumee", n = 8, mini = 4, delai = 0.1, vie = { 0.6, 0.95 }, taille = { { 0, 4 }, { 1, 7.5 } }, transparence = { { 0, 0 }, { 1, 0.4 } }, couleur = { { 0, "T" }, { 0.4, "T-" }, { 1, NUIT } }, vitesse = { 18, 28 }, cone = 88, frein = 4.5, eclaire = 0.2, z = -5 },
			{ image = "confetti", n = 16, mini = 4, luxe = true, delai = 0.3, vie = { 1.6, 2.6 }, taille = PAPIER, couleur = "T+", vitesse = { 30, 58 }, cone = 40, frein = 1.2, poids = -20, tourne = 200, eclaire = 0.2, haut = 1.5 },
			-- secret : une deuxième détonation, noire
			{ image = "eclat", n = 1, mini = 5, delai = 0.14, vie = { 0.6, 0.6 }, taille = 27, couleur = { { 0, NOIR }, { 1, "T-" } }, haut = 3, z = -3 },
			{ image = "anneau", n = 1, mini = 5, delai = 0.2, vie = { 0.6, 0.6 }, taille = { { 0, 4 }, { 0.45, 22 }, { 1, 28 } }, transparence = DISPARAIT, couleur = { { 0, "T++" }, { 1, "T" } }, lumiere = 1.6, tourne = 80, haut = 3, z = -2 },
		},
	},
	-- la lumière derrière lui, tant qu'il est à l'écran
	rayons = {
		lent = true,
		faisceaux = { -- { rang minimum, largeur, inclinaison, tour, durée }
			{ 1, 4, 0, 0, 2 }, { 3, 6, 0, 0, 2.6 }, { 3, 2.6, 0.55, 0, 2.4 }, { 3, 2.6, 0.55, 2.1, 2.4 }, { 3, 2.6, 0.55, 4.2, 2.4 },
			{ 4, 3, 0.95, 1, 2.8 }, { 4, 3, 0.95, 3.1, 2.8 }, { 5, 3, 0.95, 5.2, 2.8 },
		},
		couches = {
			{ image = "lueur", debit = 1.6, suit = true, vie = { 2, 2 }, taille = 15, transparence = { { 0, 1 }, { 0.35, 0.45 }, { 0.65, 0.45 }, { 1, 1 } }, couleur = "T-", haut = 3, z = -4 },
			{ image = "soleil", debit = 1.6, suit = true, vie = { 2, 2 }, taille = { { 0, 17 }, { 1, 20 } }, transparence = { { 0, 1 }, { 0.35, 0.3 }, { 0.65, 0.3 }, { 1, 1 } }, couleur = "T", tourne = 16, lumiere = 1.3, emission = 0.2, haut = 3, z = -3.5 },
			{ image = "soleil", debit = 1.6, mini = 3, suit = true, vie = { 2, 2 }, taille = { { 0, 24 }, { 1, 28 } }, transparence = { { 0, 1 }, { 0.35, 0.4 }, { 0.65, 0.4 }, { 1, 1 } }, couleur = "T+", tourne = -11, emission = 0.3, haut = 3, z = -4.5 },
			{ image = "etoile", debit = 7, mini = 2, vie = { 0.8, 1.5 }, taille = { { 0, 0 }, { 0.3, 1.1 }, { 1, 0 } }, couleur = "T++", vitesse = { 1.5, 4 }, cone = 12, lumiere = 1.8, emission = 0.5, zone = { "Cylinder", Vector3.new(11, 3, 11) }, haut = 1.5 },
			{ image = "trait", debit = 12, mini = 4, luxe = true, sens = "file", vie = { 0.7, 1.1 }, taille = { { 0, 0.2 }, { 0.3, 1.6 }, { 1, 0.2 } }, couleur = { { 0, "T++" }, { 1, "T" } }, vitesse = { 7, 13 }, cone = 4, lumiere = 1.6, zone = { "Cylinder", Vector3.new(14, 1, 14) }, haut = 0.5, z = -2 },
		},
	},
	atterrissage = {
		couches = {
			{ image = "anneau", n = 1, sens = "plat", vie = { 0.4, 0.4 }, taille = { { 0, 2 }, { 0.5, 8 }, { 1, 9.5 } }, transparence = { { 0, 0 }, { 0.4, 0.2 }, { 1, 1 } }, couleur = BLANC, tourne = 40, z = 0.2 },
			{ image = "fumee", n = 9, vie = { 0.5, 0.85 }, taille = { { 0, 0.9 }, { 1, 1.9 } }, transparence = { { 0, 0 }, { 1, 0.5 } }, couleur = { { 0, SABLE }, { 1, TERRE } }, vitesse = { 14, 26 }, cone = 88, frein = 5, eclaire = 0.4 },
			{ image = "trait", n = 8, sens = "file", vie = { 0.25, 0.4 }, taille = { { 0, 1 }, { 1, 0.2 } }, couleur = "T+", vitesse = { 14, 26 }, cone = 75, poids = -45, lumiere = 1.6, z = 0.5 },
			{ image = "confetti", n = 12, mini = 3, delai = 0.04, vie = { 0.9, 1.5 }, taille = { { 0, 0.8 }, { 0.85, 0.7 }, { 1, 0 } }, couleur = "T", vitesse = { 14, 30 }, cone = 60, frein = 1.2, poids = -24, tourne = 200, eclaire = 0.2 },
		},
	},
}

-- ===== LES 11 TRAÎNÉES : un ruban (couleurs dans Balles) et ce qu'il sème. « D » et « F » = première et dernière couleur =====
local TRAINEES = {
	["Feu"] = { vie = 0.45, lumiere = 1.15, coeur = CREME, seme = { image = "fumee", debit = 34, vie = { 0.25, 0.5 }, taille = { { 0, 1.5 }, { 1, 0.7 } }, couleur = { { 0, OR }, { 0.4, FEU }, { 1, BRAISE } }, vitesse = { 1, 4 }, cone = 180, poids = 10, lumiere = 1.5 } },
	["Craie"] = { vie = 0.4, lumiere = 1, seme = { image = "fumee", debit = 26, vie = { 0.5, 0.9 }, taille = { { 0, 0.8 }, { 1, 1.8 } }, transparence = { { 0, 0.1 }, { 1, 0.7 } }, couleur = { { 0, "D" }, { 1, "F" } }, vitesse = { 1, 3 }, cone = 180, eclaire = 0.4 } },
	["Menthe"] = { vie = 0.45, lumiere = 1.2, seme = { image = "confetti", debit = 26, vie = { 0.6, 1 }, taille = { { 0, 0.8 }, { 1, 0.2 } }, couleur = { { 0, "D" }, { 1, "F" } }, vitesse = { 2, 6 }, cone = 180, poids = -8, tourne = 180 } },
	["Océan"] = { vie = 0.5, lumiere = 1.3, coeur = rgb(225, 248, 255), seme = { image = "trait", debit = 36, sens = "file", vie = { 0.4, 0.7 }, taille = { { 0, 1.1 }, { 1, 0.3 } }, couleur = { { 0, "D" }, { 1, "F" } }, vitesse = { 5, 12 }, cone = 180, poids = -45, lumiere = 1.4 } },
	["Barbe à papa"] = { vie = 0.45, lumiere = 1.1, seme = { image = "fumee", debit = 30, vie = { 0.5, 0.9 }, taille = { { 0, 1.2 }, { 1, 2.3 } }, transparence = { { 0, 0 }, { 1, 0.4 } }, couleur = { { 0, "D" }, { 1, "F" } }, vitesse = { 1, 3 }, cone = 180 } },
	["Poison"] = { vie = 0.55, lumiere = 1, seme = { image = "fumee", debit = 30, vie = { 0.5, 1 }, taille = { { 0, 0.5 }, { 0.6, 1.7 }, { 1, 1.9 } }, transparence = { { 0, 0 }, { 1, 0.4 } }, couleur = { { 0, "D" }, { 0.5, "F" }, { 1, rgb(45, 20, 70) } }, vitesse = { 1, 4 }, cone = 180, poids = 7, lumiere = 1.2 } },
	["Électrique"] = { vie = 0.3, lumiere = 1.4, coeur = BLANC, seme = { image = "eclat", debit = 32, vie = { 0.12, 0.24 }, taille = { { 0, 2.4 }, { 1, 3 } }, couleur = { { 0, "D" }, { 1, "F" } }, vitesse = { 0, 8 }, cone = 180, lumiere = 2.4 } },
	["Lave en fusion"] = { vie = 0.55, lumiere = 1.15, coeur = CREME, seme = { image = "fumee", debit = 34, vie = { 0.5, 0.9 }, taille = { { 0, 1.5 }, { 1, 0.6 } }, couleur = { { 0, "D" }, { 0.35, FEU }, { 0.7, "F" }, { 1, rgb(40, 10, 10) } }, vitesse = { 2, 7 }, cone = 180, poids = -32, lumiere = 1.8 } },
	["Fantôme"] = { vie = 0.8, lumiere = 1, voile = 0.4, seme = { image = "fumee", debit = 18, vie = { 0.8, 1.3 }, taille = { { 0, 1 }, { 1, 3 } }, transparence = { { 0, 0.5 }, { 1, 0.8 } }, couleur = { { 0, "D" }, { 1, "F" } }, vitesse = { 1, 2 }, cone = 180, poids = 4, emission = 0.3 } },
	["Arc-en-ciel"] = { vie = 0.75, large = 1.35, lumiere = 1.1, seme = { image = "etoile", debit = 24, vie = { 0.4, 0.8 }, taille = { { 0, 0 }, { 0.3, 1.8 }, { 1, 0 } }, couleur = BLANC, vitesse = { 2, 7 }, cone = 180, lumiere = 2, emission = 0.5 } },
	["Galaxie"] = { vie = 0.85, large = 1.35, lumiere = 1.1, coeur = rgb(255, 225, 255), seme = { image = "etoile", debit = 30, vie = { 0.6, 1.2 }, taille = SCINTILLE, couleur = { { 0, BLANC }, { 1, "D" } }, vitesse = { 1, 6 }, cone = 180, lumiere = 2.4, emission = 0.6 }, fond = { image = "fumee", debit = 16, vie = { 0.7, 1.1 }, taille = { { 0, 1.5 }, { 1, 3.2 } }, transparence = { { 0, 0.15 }, { 1, 0.6 } }, couleur = { { 0, "F" }, { 1, rgb(15, 5, 45) } }, vitesse = { 1, 3 }, cone = 180, z = -1 } },
}
Effets.Liste, Effets.ModelesTrainee = EFFETS, TRAINEES

-- ===== QUALITÉ : version allégée quand le joueur a baissé les graphismes, ou au téléphone en réglage automatique =====
local leger, prochaineLecture = false, 0
local function allege(): boolean
	if os.clock() >= prochaineLecture then
		prochaineLecture = os.clock() + 5
		pcall(function()
			local niveau = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
			-- 0 = automatique : Roblox ne dit pas le niveau, on se fie à l'appareil
			leger = if niveau == 0 then game:GetService("UserInputService").TouchEnabled else niveau <= 3
		end)
	end
	return leger
end

-- ===== FABRICATION DES ÉMETTEURS =====
local function nombres(v, echelle: number?): NumberSequence
	local k = echelle or 1
	if type(v) == "number" then
		return NumberSequence.new(v * k)
	end
	local cles = {}
	for i, c in v do
		cles[i] = NumberSequenceKeypoint.new(c[1], c[2] * k)
	end
	return NumberSequence.new(cles)
end
local function couleurs(v, teinte: Color3): ColorSequence
	if type(v) ~= "table" then
		return ColorSequence.new(nuance(v, teinte))
	end
	local cles = {}
	for i, c in v do
		cles[i] = ColorSequenceKeypoint.new(c[1], nuance(c[2], teinte))
	end
	return ColorSequence.new(cles)
end
-- ce qui dépend de la taille de l'effet
local function agrandir(e: ParticleEmitter, c, k: number)
	e.Size = nombres(c.taille, k)
	e.ZOffset = (c.z or 0) * k
	-- « plat » a besoin d'une minuscule vitesse, sinon Roblox ne l'affiche pas
	e.Speed = if c.vitesse then NumberRange.new(c.vitesse[1] * k, c.vitesse[2] * k) else NumberRange.new(0.001)
	e.Acceleration = Vector3.new(0, (c.poids or 0) * k, 0)
end
local function emetteur(c, parent: Instance): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = c.image
	e.Enabled = false
	Effets.Habiller(e, c.image)
	e.Rate = c.debit or 0
	e.Lifetime = NumberRange.new(c.vie[1], c.vie[2])
	e.Transparency = nombres(c.transparence or 0)
	e.EmissionDirection = if c.bas then Enum.NormalId.Bottom else Enum.NormalId.Top
	local cone = c.cone or 0
	e.SpreadAngle = Vector2.new(cone, cone)
	e.Drag = c.frein or 0
	e.Brightness = c.lumiere or 1
	e.LightEmission = c.emission or 0
	e.LightInfluence = c.eclaire or 0
	e.LockedToPart = c.suit == true
	local tourne = c.tourne or 0
	e.RotSpeed = NumberRange.new(math.min(tourne * 0.7, tourne), math.max(tourne * 0.7, tourne))
	if c.sens == "file" then
		e.Orientation = Enum.ParticleOrientation.VelocityParallel
		e.Rotation = NumberRange.new(-90) -- la pointe du dessin part devant
	else
		if c.sens == "plat" then
			e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
		end
		-- le grand reflet reste presque droit, le reste tombe au hasard
		e.Rotation = if c.image == "etoile" and c.n == 1 then NumberRange.new(-12, 12) else NumberRange.new(0, 360)
	end
	local image = Effets.Images[c.image]
	if image.id == 0 and image.squash then
		e.Squash = NumberSequence.new(image.squash) -- l'image de secours est ronde : on l'étire
	end
	if c.zone then
		e.Shape = Enum.ParticleEmitterShape[c.zone[1]]
		if c.aspire then
			e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
			e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
		end
	end
	e.Parent = parent
	return e
end

-- ===== SUPPORTS : des blocs invisibles qui portent les émetteurs. On les réutilise au lieu d'en recréer =====
local dossier: Folder?
local function bloc(taille: Vector3): Part
	if not dossier or not dossier.Parent then
		local d = Instance.new("Folder")
		d.Name = "Effets"
		d.Parent = workspace
		dossier = d
	end
	local p = Instance.new("Part")
	p.Name = "Support"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = taille
	p.Parent = dossier
	return p
end
local function attache(parent: BasePart, position: Vector3?): Attachment
	local a = Instance.new("Attachment")
	a.Position = position or Vector3.zero
	a.Parent = parent
	return a
end

local HAUTEUR_FAISCEAU = 60
local function creerSupport(nom: string)
	local def = EFFETS[nom]
	local s = { def = def, base = bloc(Vector3.one * 0.2), pieces = {}, points = {}, faisceaux = {}, libre = 0, duree = 0, numero = 0 }
	local attaches = {} -- une attache par hauteur
	for i, c in def.couches do
		local parent, zone
		if c.zone then
			zone = bloc(c.zone[2])
			parent = zone
		else
			local haut = c.haut or 0
			if not attaches[haut] then
				attaches[haut] = attache(s.base)
				table.insert(s.points, { attaches[haut], haut })
			end
			parent = attaches[haut]
		end
		s.pieces[i] = { e = emetteur(c, parent), c = c, zone = zone }
		s.duree = math.max(s.duree, (c.delai or 0) + c.vie[2])
	end
	for i, f in def.faisceaux or {} do
		local haut = attache(s.base)
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = attache(s.base), haut
		b.Texture = Effets.Texture("ruban")
		b.TextureMode = Enum.TextureMode.Stretch
		b.FaceCamera = true
		b.Segments = 4
		b.ZOffset = -3 -- derrière le personnage
		b.LightEmission, b.LightInfluence = 0.35, 0
		b.Transparency = nombres({ { 0, 0.15 }, { 0.3, 0.4 }, { 1, 1 } })
		b.Enabled = false
		b.Parent = s.base
		s.faisceaux[i] = { b = b, haut = haut, direction = (CFrame.Angles(0, f[4], 0) * CFrame.Angles(f[3], 0, 0)).UpVector, f = f }
	end
	if def.lumiere then
		local l = Instance.new("PointLight")
		l.Range = def.lumiere[2]
		l.Brightness = 0
		l.Enabled = false
		l.Parent = s.base
		s.lampe = l
	end
	return s
end

local reserves = {} -- [nom] = supports déjà fabriqués
local MAX_SUPPORTS = 10 -- par effet
local function prendre(nom: string, creer)
	local liste = reserves[nom] or {}
	reserves[nom] = liste
	local t, vieux = os.clock(), nil
	for _, s in liste do
		if s.libre <= t then
			return s
		elseif not vieux or s.libre < vieux.libre then
			vieux = s
		end
	end
	if #liste >= MAX_SUPPORTS and vieux.libre ~= math.huge then -- trop d'effets en même temps : on reprend le plus ancien
		return vieux
	end
	local s = creer(nom)
	table.insert(liste, s)
	return s
end

local function placer(s, cf: CFrame)
	s.base.CFrame = cf
	for _, p in s.pieces do
		if p.zone then
			p.zone.CFrame = cf * CFrame.new(0, (p.c.haut or 0) * s.echelle, 0)
		end
	end
end
-- Taille et couleur : on ne touche aux réglages que s'ils changent
local function preparer(s, echelle: number, teinte: Color3)
	if s.echelle ~= echelle then
		s.echelle = echelle
		for _, p in s.pieces do
			agrandir(p.e, p.c, echelle)
			if p.zone then
				p.zone.Size = p.c.zone[2] * echelle
			end
		end
		for _, a in s.points do
			a[1].Position = Vector3.new(0, a[2] * echelle, 0)
		end
		for _, f in s.faisceaux do
			f.haut.Position = f.direction * HAUTEUR_FAISCEAU * echelle
		end
	end
	if s.teinte ~= teinte then
		s.teinte = teinte
		for _, p in s.pieces do
			p.e.Color = couleurs(p.c.couleur, teinte)
		end
		for _, f in s.faisceaux do
			f.b.Color = ColorSequence.new(nuance("T+", teinte), teinte)
		end
		if s.lampe then
			s.lampe.Color = s.def.lumiere[4] or teinte
		end
	end
end

-- Un repère dont le haut (axe Y) suit l'axe donné : la normale du sol, de la planche, ou la direction de la balle
function Effets.Axe(pos: Vector3, axe: Vector3): CFrame
	local y = axe.Unit
	local x = y:Cross(if math.abs(y.X) > 0.9 then Vector3.zAxis else Vector3.xAxis).Unit
	return CFrame.fromMatrix(pos, x, y)
end

-- options = { force, echelle, teinte }
local function reserver(nom: string, ou, options)
	local def = EFFETS[nom]
	assert(def, "Effet inconnu : " .. nom)
	local cf = if typeof(ou) == "Vector3" then CFrame.new(ou) else ou
	local cam = workspace.CurrentCamera
	if cam and (cam.CFrame.Position - cf.Position).Magnitude > (def.portee or math.huge) then
		return nil -- trop loin pour être vu
	end
	local s = prendre(nom, creerSupport)
	-- arrondi : sinon la taille changerait un tout petit peu à chaque fois
	preparer(s, math.max(math.round((options.echelle or 1) * 20) / 20, 0.05), options.teinte or BLANC)
	placer(s, cf)
	s.numero += 1
	return s
end

-- ===== ÉCLAIR : une ligne brisée d'un point à un autre, qui change de forme deux fois puis s'éteint =====
local BOUTS = 6
local function creerEclair()
	local s = { base = bloc(Vector3.one * 0.2), attaches = {}, traits = {}, libre = 0, numero = 0 }
	for i = 0, BOUTS do
		s.attaches[i] = attache(s.base)
		if i > 0 then
			for couche = 1, 2 do -- la couleur derrière, le cœur blanc devant
				local b = Instance.new("Beam")
				b.Attachment0, b.Attachment1 = s.attaches[i - 1], s.attaches[i]
				b.FaceCamera = true
				b.Segments = 1
				b.LightInfluence = 0
				b.Brightness = if couche == 1 then 1.4 else 3
				b.ZOffset = couche * 0.3
				b.Enabled = false
				b.Parent = s.base
				table.insert(s.traits, { b = b, coeur = couche == 2, i = i })
			end
		end
	end
	return s
end
function Effets.Eclair(de: Vector3, a: Vector3, teinte: Color3, large: number)
	local s = prendre("eclair", creerEclair)
	s.libre = os.clock() + 0.3
	s.numero += 1
	local numero = s.numero
	local repere = Effets.Axe(de, a - de)
	local long = (a - de).Magnitude
	s.base.CFrame = repere
	for _, t in s.traits do
		t.b.Color = ColorSequence.new(if t.coeur then nuance("T++", teinte) else teinte)
	end
	local function dessiner(epaisseur: number)
		if s.numero ~= numero then
			return
		end
		for i = 0, BOUTS do
			local ecart = if i == 0 or i == BOUTS then 0 else long * 0.09
			s.attaches[i].Position = Vector3.new((math.random() * 2 - 1) * ecart, long * i / BOUTS, (math.random() * 2 - 1) * ecart)
		end
		for _, t in s.traits do
			local l = large * epaisseur * (if t.coeur then 0.4 else 1)
			-- de plus en plus fin vers le bout
			t.b.Width0, t.b.Width1 = l * (1.3 - (t.i - 1) / BOUTS), l * (1.3 - t.i / BOUTS)
			t.b.Enabled = epaisseur > 0
		end
	end
	dessiner(1)
	task.delay(0.06, dessiner, 0.7)
	task.delay(0.13, dessiner, 0.4)
	task.delay(0.19, dessiner, 0)
end

-- ===== JOUER UN EFFET BREF =====
function Effets.Jouer(nom: string, ou, options)
	options = options or {}
	local s = reserver(nom, ou, options)
	if not s then
		return
	end
	local def, numero, force, leg = s.def, s.numero, options.force or 1, allege()
	local foule = (1 + (def.foule or 0) * math.max(force - 1, 0)) * (if leg then 0.6 else 1)
	s.libre = os.clock() + s.duree + 0.1
	for _, p in s.pieces do
		local c = p.c
		if force < (c.mini or 0) or (leg and c.luxe) then
			continue
		end
		local n = if c.n <= 2 then c.n else math.max(math.round(c.n * foule), 1)
		if c.delai then
			task.delay(c.delai, function()
				if s.numero == numero then
					p.e:Emit(n)
				end
			end)
		else
			p.e:Emit(n)
		end
	end
	if def.lumiere and not leg then
		local duree = def.lumiere[3]
		s.lampe.Enabled = true
		s.lampe.Brightness = def.lumiere[1]
		TweenService:Create(s.lampe, TweenInfo.new(duree), { Brightness = 0 }):Play()
		task.delay(duree, function()
			if s.numero == numero then
				s.lampe.Enabled = false
			end
		end)
	end
	local f = def.foudre
	if f and force >= f[1] then
		local nombre = 3 * (force - f[1] + 1) -- 3 éclairs pour un légendaire, 6 pour un secret
		for i = 1, nombre do
			task.delay(0.1 + i * 0.09, function()
				local angle = (i + math.random() * 0.5) / nombre * math.pi * 4
				local pied = s.base.Position + Vector3.new(math.cos(angle), 0, math.sin(angle)) * f[2] * s.echelle
				local ciel = pied + Vector3.new((math.random() - 0.5) * 8, f[3] * s.echelle, (math.random() - 0.5) * 8)
				Effets.Eclair(ciel, pied, s.teinte, f[4] * s.echelle)
			end)
		end
	end
end

-- ===== LANCER UN EFFET QUI DURE : il faut l'arrêter =====
-- Rend { Placer(cf), Regler(0 à 1), Arreter() }
function Effets.Lancer(nom: string, ou, options)
	options = options or {}
	local effet = {}
	local s = reserver(nom, ou, options)
	if not s then
		local function rien() end
		return { Placer = rien, Regler = rien, Arreter = rien }
	end
	local force, leg = options.force or 1, allege()
	s.libre = math.huge
	local actifs = {}
	for _, p in s.pieces do
		if force >= (p.c.mini or 0) and not (leg and p.c.luxe) then
			table.insert(actifs, p)
			p.e.Enabled = true
			if s.def.lent then
				p.e:Emit(1) -- sinon les formes lentes mettraient une seconde à apparaître
			end
		end
	end
	local palier = -1
	function effet.Regler(niveau: number)
		local nouveau = math.ceil(math.clamp(niveau, 0, 1) * 4) / 4 -- quatre paliers : pas de réglage à chaque image
		if nouveau ~= palier then
			palier = nouveau
			for _, p in actifs do
				-- les grandes formes gardent leur débit : seules les pluies de particules s'intensifient
				p.e.Rate = p.c.debit * (if p.c.debit < 5 then 1 else nouveau * (if leg then 0.5 else 1))
			end
		end
	end
	effet.Regler(1)
	function effet.Placer(cf: CFrame)
		placer(s, cf)
	end
	for _, f in s.faisceaux do
		local d = f.f
		if force >= d[1] then
			f.b.Width0, f.b.Width1 = d[2] * s.echelle, d[2] * s.echelle * 1.6
			f.b.Enabled = true
			TweenService:Create(f.b, TweenInfo.new(d[5], Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Width0 = 0, Width1 = 0 }):Play()
		end
	end
	local fini = false
	function effet.Arreter()
		if fini then
			return
		end
		fini = true
		for _, p in actifs do
			p.e.Enabled = false
		end
		for _, f in s.faisceaux do
			f.b.Enabled = false
		end
		s.libre = os.clock() + s.duree + 0.1 -- le temps que les dernières particules s'éteignent
	end
	return effet
end

-- ===== TRAÎNÉE D'UNE BALLE =====
-- modele = une ligne de Balles.Trainees. Elle disparaît avec la balle ; Arreter() la coupe avant
function Effets.Trainee(balle: BasePart, modele, tailleFin: number, duree: number)
	local t = TRAINEES[modele.nom] or TRAINEES["Feu"]
	local cles = modele.couleur.Keypoints
	local debut, fin = cles[1].Value, cles[#cles].Value
	local leg = allege()
	local pieces = {}
	local function ruban(largeur: number, vie: number, couleur: ColorSequence, lumiere: number, voile: number)
		local tr = Instance.new("Trail")
		local cotes = {}
		for i, cote in { 1, -1 } do
			cotes[i] = attache(balle, Vector3.new(cote * balle.Size.X / 2 * largeur, 0, 0))
			-- le ruban grandit avec la balle
			TweenService:Create(cotes[i], TweenInfo.new(duree), { Position = Vector3.new(cote * tailleFin / 2 * largeur, 0, 0) }):Play()
		end
		tr.Attachment0, tr.Attachment1 = cotes[1], cotes[2]
		tr.Texture = Effets.Texture("ruban")
		tr.TextureMode = Enum.TextureMode.Stretch
		tr.FaceCamera = true
		tr.Lifetime = vie
		tr.Brightness = lumiere
		tr.LightEmission, tr.LightInfluence = 0.15, 0
		tr.Color = couleur
		tr.Transparency = nombres({ { 0, voile }, { 0.5, voile + 0.1 }, { 1, 1 } })
		tr.WidthScale = nombres({ { 0, 1 }, { 1, 0.5 } })
		tr.Parent = balle
		table.insert(pieces, tr)
	end
	-- toutes les couleurs dans la première moitié du ruban : la caméra suit de près, le reste passe derrière elle
	local serrees = {}
	for i, k in cles do
		serrees[i] = ColorSequenceKeypoint.new(k.Time * 0.45, k.Value)
	end
	table.insert(serrees, ColorSequenceKeypoint.new(1, fin))
	ruban(t.large or 1.1, t.vie, ColorSequence.new(serrees), t.lumiere, t.voile or 0)
	if t.coeur and not leg then
		ruban(0.28, t.vie * 0.4, ColorSequence.new(t.coeur, debut), 1.6, 0)
	end
	local function semer(c)
		local e = emetteur(c, attache(balle))
		agrandir(e, c, 1)
		local couleur = {}
		for i, k in if type(c.couleur) == "table" then c.couleur else { { 0, c.couleur }, { 1, c.couleur } } do
			couleur[i] = ColorSequenceKeypoint.new(k[1], if k[2] == "D" then debut elseif k[2] == "F" then fin else k[2])
		end
		e.Color = ColorSequence.new(couleur)
		e.Rate = c.debit * (if leg then 0.5 else 1)
		e.Enabled = true
		table.insert(pieces, e)
	end
	semer(t.seme)
	if t.fond and not leg then
		semer(t.fond)
	end
	return {
		Arreter = function()
			for _, p in pieces do
				p.Enabled = false
			end
		end,
	}
end

-- À appeler une fois au début : charge les images et fabrique un support de chaque, pour que le premier effet soit prêt
function Effets.Preparer()
	task.spawn(function()
		local images = {}
		for nom in Effets.Images do
			local d = Instance.new("Decal") -- PreloadAsync demande un objet qui utilise l'image
			d.Texture = Effets.Texture(nom)
			table.insert(images, d)
		end
		for nom in EFFETS do
			if not reserves[nom] then
				reserves[nom] = { creerSupport(nom) }
				task.wait()
			end
		end
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync(images)
		end)
	end)
end

return Effets
