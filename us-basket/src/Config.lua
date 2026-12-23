-- TOUS LES RÉGLAGES DU JEU SONT ICI
-- (ModuleScript dans ReplicatedStorage : le serveur ET les joueurs le lisent)
local Config = {}

-- Colle ici l'identifiant de TON enregistrement du « us »
-- Exemple : "rbxassetid://123456789". Vide = pas de son.
Config.SonUs = ""

Config.TempsEntreUs = 0.8 -- secondes entre deux « us »
Config.TempsEntreSauvegardes = 60 -- secondes
Config.NiveauMax = 25
Config.EcartTerrains = 70 -- distance entre les terrains des joueurs
Config.FansMax = 8 -- nombre de fans visibles dans ta tribune

Config.Zones = {
	{ nom = "Jardin", dernierNiveau = 5, couleur = Color3.fromRGB(92, 180, 80) },
	{ nom = "Toits", dernierNiveau = 10, couleur = Color3.fromRGB(190, 100, 75) },
	{ nom = "Montagne", dernierNiveau = 15, couleur = Color3.fromRGB(125, 125, 135) },
	{ nom = "Nuages", dernierNiveau = 20, couleur = Color3.fromRGB(225, 240, 255) },
	{ nom = "Lune", dernierNiveau = 25, couleur = Color3.fromRGB(165, 160, 185) },
}

-- ===== BALLES (apparences) =====
-- id : ne jamais le changer une fois le jeu publié (il est sauvegardé)
-- matiere : nom d'un Enum.Material ; trainee : couleur de la traînée en vol
-- effet : "feu", "etincelles", "fumee" ou nil
Config.Balles = {
	{ id = "classique", nom = "Classique", prix = 0, couleur = Color3.fromRGB(255, 125, 30), matiere = "SmoothPlastic" },
	{ id = "pasteque", nom = "Pastèque", prix = 60, couleur = Color3.fromRGB(70, 170, 70), matiere = "SmoothPlastic", trainee = Color3.fromRGB(255, 90, 110) },
	{ id = "bubblegum", nom = "Bubble-gum", prix = 180, couleur = Color3.fromRGB(255, 140, 210), matiere = "SmoothPlastic", trainee = Color3.fromRGB(255, 200, 240) },
	{ id = "glace", nom = "Glaçon", prix = 450, couleur = Color3.fromRGB(170, 230, 255), matiere = "Ice", trainee = Color3.fromRGB(210, 245, 255), effet = "etincelles" },
	{ id = "lave", nom = "Lave", prix = 1000, couleur = Color3.fromRGB(255, 80, 20), matiere = "Neon", trainee = Color3.fromRGB(255, 160, 40), effet = "feu" },
	{ id = "toxique", nom = "Toxique", prix = 2200, couleur = Color3.fromRGB(120, 255, 60), matiere = "Neon", trainee = Color3.fromRGB(80, 255, 80), effet = "fumee" },
	{ id = "galaxie", nom = "Galaxie", prix = 5000, couleur = Color3.fromRGB(90, 50, 200), matiere = "ForceField", trainee = Color3.fromRGB(180, 120, 255), effet = "etincelles" },
	{ id = "or", nom = "Or massif", prix = 12000, couleur = Color3.fromRGB(255, 200, 40), matiere = "Foil", trainee = Color3.fromRGB(255, 230, 120), effet = "etincelles" },
}

-- ===== FANS (tes supporters dans la tribune) =====
-- forme : "animal", "oiseau", "poisson", "legume" ou "pain"
-- accessoire : "cornes", "corne", "ailes", "lunettes", "couronne", "casque", "feuilles" ou nil
-- bonus : force en plus à chaque « us » (0.05 = +5 %)
Config.Fans = {
	{ id = "poussin", nom = "Poussin Supporter", prix = 40, bonus = 0.05, forme = "oiseau", taille = 1.4, couleur = Color3.fromRGB(255, 225, 60), accessoire = nil, cri = "Piou piou !" },
	{ id = "capy", nom = "Capybara Zen", prix = 150, bonus = 0.08, forme = "animal", taille = 2, couleur = Color3.fromRGB(150, 105, 70), accessoire = "lunettes", cri = "Tranquille..." },
	{ id = "grenouille", nom = "Grenouille Rappeuse", prix = 350, bonus = 0.10, forme = "animal", taille = 1.6, couleur = Color3.fromRGB(80, 200, 90), accessoire = "casque", cri = "Yo yo US !" },
	{ id = "patatoro", nom = "Patatoro", prix = 800, bonus = 0.12, forme = "legume", taille = 1.8, couleur = Color3.fromRGB(200, 160, 90), accessoire = "cornes", cri = "PATATOROOO !" },
	{ id = "carotte", nom = "Carotte Ninja", prix = 1500, bonus = 0.15, forme = "legume", taille = 1.8, couleur = Color3.fromRGB(255, 130, 30), accessoire = "feuilles", cri = "Hiyaa !" },
	{ id = "licorne", nom = "Licorne Disco", prix = 3000, bonus = 0.20, forme = "animal", taille = 2.1, couleur = Color3.fromRGB(250, 220, 255), accessoire = "corne", cri = "Paillettes !" },
	{ id = "baguettino", nom = "Baguettino Muscolino", prix = 6000, bonus = 0.25, forme = "pain", taille = 2.4, couleur = Color3.fromRGB(215, 160, 80), accessoire = nil, cri = "CROUSTI-US !" },
	{ id = "requin", nom = "Requin Volant", prix = 10000, bonus = 0.30, forme = "poisson", taille = 2.2, couleur = Color3.fromRGB(100, 140, 190), accessoire = "ailes", cri = "Glouglou !" },
	{ id = "dragon", nom = "Bébé Dragon", prix = 16000, bonus = 0.40, forme = "animal", taille = 2.2, couleur = Color3.fromRGB(200, 50, 60), accessoire = "ailes", cri = "Grrr... US !" },
	{ id = "phenix", nom = "Phénix Royal", prix = 30000, bonus = 0.60, forme = "oiseau", taille = 2.4, couleur = Color3.fromRGB(255, 110, 30), accessoire = "couronne", cri = "Renais, champion !" },
}

-- Recherche par identifiant
function Config.Trouver(liste, id)
	for _, objet in liste do
		if objet.id == id then
			return objet
		end
	end
	return nil
end

-- Distance du panier : il recule de 20 % à chaque niveau
function Config.Distance(niveau: number): number
	return 40 * 1.2 ^ (niveau - 1)
end

-- Force gagnée à chaque « us » : augmente avec le niveau
function Config.GainParUs(niveau: number): number
	return math.floor(1.28 ^ (niveau - 1) + 0.5)
end

-- Pièces gagnées pour un panier réussi
function Config.PiecesParPanier(niveau: number): number
	return math.floor(10 * niveau ^ 1.5)
end

-- Distance que le joueur peut atteindre avec sa force
function Config.Portee(force: number): number
	return 22 + 5 * math.sqrt(force)
end

-- Précision de la jauge : 0 = raté, 1 = parfait
function Config.BonusPrecision(precision: number): number
	return 0.7 + 0.45 * math.clamp(precision, 0, 1)
end

function Config.HauteurPanier(niveau: number): number
	return 10 + Config.Distance(niveau) * 0.12
end

function Config.DureeVol(distance: number): number
	return math.clamp(0.9 + distance / 700, 1, 4.5)
end

function Config.Zone(niveau: number)
	for _, zone in Config.Zones do
		if niveau <= zone.dernierNiveau then
			return zone
		end
	end
	return Config.Zones[#Config.Zones]
end

-- "a,b,c" <-> { a = true, b = true, c = true }
-- (les attributs Roblox ne peuvent pas contenir de tableau, on passe par du texte)
function Config.VersTexte(ensemble): string
	local liste = {}
	for id in ensemble do
		table.insert(liste, id)
	end
	table.sort(liste)
	return table.concat(liste, ",")
end

function Config.DepuisTexte(texte: string?)
	local ensemble = {}
	for id in string.gmatch(texte or "", "[^,]+") do
		ensemble[id] = true
	end
	return ensemble
end

return Config
