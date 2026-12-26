--!strict
-- CONFIGURATION DE LA MAP
-- Toutes les décisions de layout sont ici : changer un chiffre, relancer
-- `lune run construire`, et les deux fichiers .rbxl sont régénérés.
-- Unités : studs. Nord = -Z, Est = +X. 1 stud = 28 cm (doc Roblox « Roblox units »).

local Config = {}

Config.Nom = "IlesDuPhare"
Config.Graine = 7 -- graine du hasard : même graine = même map

-- Motif des tenons (« studs »)
-- false : SurfaceType, visible immédiatement, aucun asset à importer.
-- true  : MaterialVariant « Universal », « StudsNoGrid », « Weld », « Studs »,
--         à créer d'abord dans MaterialService (rendu plus net, sur toutes les faces).
Config.UtiliserVariantes = false

-- Métriques joueur (valeurs par défaut du moteur)
Config.Joueur = {
	Vitesse = 16, -- studs/s (Humanoid.WalkSpeed)
	Saut = 7.2, -- studs (Humanoid.JumpHeight)
}

-- Hauteurs (Y du sol). Règle : un écart <= 6 se saute, un écart de 8 exige un escalier.
Config.Niveaux = {
	Mer = 0,
	Sable = 2,
	Quai = 4,
	Base = 8,
	Terrasse = 12,
	Arrivee = 16,
	Haut = 20,
	Plateau = 28,
}

-- Contour de l'île principale (polygone, sens horaire vu du dessus)
Config.Contour = {
	{ -60, -232 }, { 0, -240 }, { 60, -232 },
	{ 120, -220 }, { 176, -188 }, { 196, -140 }, { 188, -96 },
	{ 180, -60 }, { 172, 0 }, { 172, 76 },
	{ 176, 112 }, { 164, 152 }, { 120, 176 },
	{ 60, 188 }, { 0, 192 }, { -60, 188 },
	{ -100, 176 }, { -112, 140 }, { -136, 124 }, { -168, 120 },
	{ -204, 92 }, { -222, 50 }, { -226, 0 }, { -218, -56 },
	{ -204, -100 }, { -196, -150 }, { -172, -192 }, { -120, -220 },
}

-- Reliefs, appliqués dans l'ordre (le dernier gagne)
-- forme "ellipse" : x, z, rx, rz | forme "rect" : x1, z1, x2, z2
Config.Reliefs = {
	-- Arrivée (sud) : belvédère d'où l'on voit toute l'île
	{ forme = "ellipse", x = 0, z = 156, rx = 60, rz = 42, h = 12 },
	{ forme = "ellipse", x = 0, z = 154, rx = 42, rz = 30, h = 16 },
	-- Forêt (nord-ouest)
	{ forme = "ellipse", x = -140, z = -132, rx = 58, rz = 58, h = 12 },
	{ forme = "ellipse", x = -128, z = -178, rx = 60, rz = 28, h = 20 },
	-- Ruines (nord-est)
	{ forme = "ellipse", x = 136, z = -128, rx = 48, rz = 42, h = 12 },
	{ forme = "ellipse", x = 124, z = -182, rx = 54, rz = 22, h = 20 },
	-- Cap du phare (nord)
	{ forme = "ellipse", x = 0, z = -168, rx = 76, rz = 62, h = 28 },
	-- Port (est) : quai bas au ras de l'eau
	{ forme = "rect", x1 = 108, z1 = -56, x2 = 176, z2 = 72, h = 4 },
	-- Colline du futur pont (sud-est)
	{ forme = "ellipse", x = 116, z = 128, rx = 40, rz = 26, h = 12 },
}

-- Escaliers : `x,z` = milieu du bord haut ; `sens` = direction de la montée.
-- Chaque escalier force un palier plat en bas et en haut.
Config.Escaliers = {
	{ nom = "Arrivee", x = 0, z = 128, sens = "S", largeur = 16, bas = 8, haut = 16 },
	{ nom = "Quai", x = 108, z = 0, sens = "O", largeur = 16, bas = 4, haut = 8 },
	{ nom = "QuaiNord", x = 132, z = -56, sens = "N", largeur = 12, bas = 4, haut = 8 },
	{ nom = "ForetBasse", x = -92, z = -100, sens = "O", largeur = 12, bas = 8, haut = 12 },
	{ nom = "ForetHaute", x = -140, z = -156, sens = "N", largeur = 12, bas = 12, haut = 20 },
	{ nom = "ForetPhare", x = -72, z = -180, sens = "E", largeur = 12, bas = 20, haut = 28 },
	{ nom = "RuinesBasses", x = 92, z = -108, sens = "E", largeur = 12, bas = 8, haut = 12 },
	{ nom = "RuinesHautes", x = 136, z = -164, sens = "N", largeur = 12, bas = 12, haut = 20 },
	{ nom = "RuinesPhare", x = 72, z = -184, sens = "O", largeur = 12, bas = 20, haut = 28 },
	{ nom = "Crique", x = -120, z = 116, sens = "N", largeur = 8, bas = 2, haut = 8 },
	{ nom = "Plage", x = 148, z = 72, sens = "S", largeur = 12, bas = 4, haut = 8 },
	{ nom = "Colline", x = 100, z = 104, sens = "S", largeur = 10, bas = 8, haut = 12 },
}

-- Chemins : suites de points. Le chemin suit le relief ; il ne crée pas de pente.
Config.Chemins = {
	-- Arrivée -> place centrale (le chemin le plus large : c'est la voie évidente)
	{ nom = "Arrivee", largeur = 16, points = { { 0, 164 }, { 0, 40 } } },
	-- Place -> parcelles
	{ nom = "Allee", largeur = 16, points = { { -40, 0 }, { -204, 0 } } },
	-- Place -> port
	{ nom = "Port", largeur = 16, points = { { 40, 0 }, { 108, 0 } } },
	-- Place -> forêt -> phare
	{ nom = "Foret", largeur = 12, points = {
		{ -30, -30 }, { -62, -52 }, { -62, -100 }, { -140, -100 }, { -140, -180 }, { -72, -180 }, { -24, -180 },
	} },
	-- Place -> ruines -> phare
	{ nom = "Ruines", largeur = 12, points = {
		{ 30, -30 }, { 62, -52 }, { 62, -108 }, { 136, -108 }, { 136, -184 }, { 72, -184 }, { 24, -184 },
	} },
	-- Raccourcis de la boucle extérieure
	{ nom = "BoucleOuest", largeur = 12, points = { { -62, 0 }, { -62, -60 } } },
	{ nom = "BoucleEst", largeur = 12, points = { { 132, -56 }, { 132, -100 } } },
	-- Sentiers discrets (étroits : ils récompensent la curiosité)
	{ nom = "SentierCrique", largeur = 6, points = { { -8, 116 }, { -56, 100 }, { -120, 92 }, { -120, 120 } } },
	{ nom = "SentierColline", largeur = 6, points = { { 8, 116 }, { 60, 92 }, { 100, 92 }, { 100, 128 }, { 152, 128 } } },
	{ nom = "SentierPlage", largeur = 6, points = { { 148, 72 }, { 148, 92 }, { 100, 92 } } },
}

-- Place centrale
Config.Place = { x = 0, z = 0, rayon = 48 }

-- Eau douce : bassin, source du plateau et ruisseau
Config.Eau = {
	-- l'ordre compte : la première forme qui contient la case gagne
	{ nom = "Source", forme = "rect", x1 = -8, z1 = -136, x2 = 8, z2 = -104, fond = 24, surface = 26.5 },
	{ nom = "Bassin", forme = "ellipse", x = 0, z = -90, rx = 28, rz = 20, fond = 4, surface = 6.5 },
	{ nom = "Ruisseau", forme = "rect", x1 = 20, z1 = -84, x2 = 200, z2 = -72, fond = 4, surface = 6.5 },
}

-- Parcelles de jeu : 6 emplacements identiques, donc équitables
Config.Parcelles = {
	taille = 36,
	centres = {
		{ -94, 32 }, { -138, 32 }, { -182, 32 },
		{ -94, -32 }, { -138, -32 }, { -182, -32 },
	},
}

-- Repères : le phare (repère n°1) et un petit repère par quartier
Config.Reperes = {
	Phare = { x = 0, z = -184, sol = 28 },
	Moulin = { x = -212, z = 0, sol = 8 },
	Voilier = { x = 214, z = 18, sol = 0 },
	PinGeant = { x = -164, z = -124, sol = 12 },
	Arche = { x = 160, z = -132, sol = 12 },
	Portique = { x = 0, z = 132, sol = 16 },
}

-- Point d'apparition : regarde vers -Z, donc vers le phare
Config.Spawn = { x = 0, z = 160, sol = 16 }

-- Boîtes invisibles qui délimitent les zones, prêtes pour de futurs scripts
Config.Zones = {
	{ nom = "Arrivee", x1 = -44, z1 = 108, x2 = 44, z2 = 190 },
	{ nom = "Place", x1 = -50, z1 = -50, x2 = 50, z2 = 50 },
	{ nom = "Parcelles", x1 = -204, z1 = -54, x2 = -72, z2 = 54 },
	{ nom = "Port", x1 = 108, z1 = -56, x2 = 236, z2 = 72 },
	{ nom = "Foret", x1 = -204, z1 = -214, x2 = -76, z2 = -76 },
	{ nom = "Ruines", x1 = 76, z1 = -210, x2 = 196, z2 = -88 },
	{ nom = "Phare", x1 = -72, z1 = -232, x2 = 72, z2 = -108 },
	{ nom = "Crique", x1 = -184, z1 = 116, x2 = -100, z2 = 188 },
}

-- Palette : 1 famille de couleur par quartier
Config.Palette = {
	Herbe = { 124, 196, 76 },
	HerbeB = { 110, 184, 68 },
	HerbeForet = { 78, 156, 92 },
	HerbeForetB = { 68, 142, 84 },
	HerbeRuines = { 156, 204, 130 },
	HerbeRuinesB = { 142, 192, 120 },
	Chemin = { 238, 204, 152 },
	CheminB = { 228, 190, 138 },
	Place = { 188, 190, 230 },
	PlaceB = { 170, 172, 216 },
	PavesRuines = { 178, 172, 214 },
	Quai = { 206, 168, 128 },
	QuaiB = { 194, 154, 114 },
	Sable = { 250, 228, 174 },
	FondEau = { 226, 206, 158 },
	TerreHaute = { 236, 150, 122 },
	TerreMoyenne = { 218, 122, 104 },
	TerreBasse = { 190, 98, 96 },
	Mer = { 62, 190, 230 },
	Ecume = { 214, 244, 252 },
	Eau = { 110, 214, 242 },
	Pierre = { 166, 168, 212 },
	PierreSombre = { 136, 138, 188 },
	PierreClaire = { 204, 206, 238 },
	Bois = { 176, 116, 78 },
	BoisSombre = { 140, 88, 62 },
	BoisClair = { 214, 162, 110 },
	Tronc = { 232, 126, 120 },
	TroncB = { 218, 110, 108 },
	Blanc = { 250, 250, 246 },
	Rouge = { 238, 82, 82 },
	Orange = { 255, 160, 70 },
	Jaune = { 255, 214, 84 },
	Bleu = { 74, 136, 232 },
	Turquoise = { 72, 206, 196 },
	Rose = { 255, 164, 200 },
	RoseB = { 246, 142, 186 },
	Encre = { 62, 58, 92 },
	Lumiere = { 255, 236, 160 },
	Cristal = { 190, 130, 255 },
}

return Config
