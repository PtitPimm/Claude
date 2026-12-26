--!strict
-- DÉCOR DISPERSÉ : arbres, rochers, fleurs, herbes.
-- Trois règles : jamais sur un chemin, jamais dans un objet,
-- jamais dans le couloir de vue entre l'arrivée et le phare.

local Config = require("./config")
local Grille = require("./grille")
local Pieces = require("./pieces")
local Nature = require("./nature")
local CF, angle = Pieces.CF, Pieces.angle

local Decor = {}

local PAS = 2
local occupe = {}

local function cle(x: number, z: number): number
	return math.floor(x / PAS + 0.5) * 10000 + math.floor(z / PAS + 0.5)
end

local function marquer(x1, z1, x2, z2)
	for x = x1, x2 + PAS, PAS do
		for z = z1, z2 + PAS, PAS do
			occupe[cle(x, z)] = true
		end
	end
end

function Decor.masquer(racine)
	for _, p in racine:GetDescendants() do
		if p:IsA("BasePart") then
			local demi = p.Size / 2
			local r, u, l = p.CFrame.RightVector, p.CFrame.UpVector, p.CFrame.LookVector
			local ex = math.abs(r.X) * demi.X + math.abs(u.X) * demi.Y + math.abs(l.X) * demi.Z
			local ez = math.abs(r.Z) * demi.X + math.abs(u.Z) * demi.Y + math.abs(l.Z) * demi.Z
			local o = p.CFrame.Position
			marquer(o.X - ex, o.Z - ez, o.X + ex, o.Z + ez)
		end
	end
end

local CHEMIN = { Chemin = true, CheminB = true, PavesRuines = true, Place = true, PlaceB = true, FondEau = true, Quai = true, QuaiB = true, Ecume = true }

-- Le disque de rayon r est-il libre, plat et hors chemin ? Renvoie la hauteur du sol.
local function libre(x: number, z: number, r: number): number?
	local c = Grille.case(x, z)
	if not c then return nil end
	for dx = -r, r, PAS do
		for dz = -r, r, PAS do
			if dx * dx + dz * dz <= r * r + 1 then
				if occupe[cle(x + dx, z + dz)] then return nil end
				local v = Grille.case(x + dx, z + dz)
				if not v or v.h ~= c.h or CHEMIN[v.genre] then return nil end
			end
		end
	end
	return c.h
end

-- Couloir de vue : trapèze qui part du spawn et contient le phare
local function dansVue(x: number, z: number, marge: number): boolean
	if z > 150 or z < -160 then return false end
	return math.abs(x) < 20 + marge
end

-- Garde libre l'axe entre l'entrée d'un quartier et son repère
local function degager(ax, az, bx, bz, demi)
	local n = math.ceil(math.sqrt((bx - ax) ^ 2 + (bz - az) ^ 2) / PAS)
	for i = 0, n do
		local x, z = ax + (bx - ax) * i / n, az + (bz - az) * i / n
		marquer(x - demi, z - demi, x + demi, z + demi)
	end
end

function Decor.disperser(parent)
	local dossier = Pieces.dossier(parent, "Decor")
	local h = Pieces.hasard(Config.Graine)
	local modeles = {}
	local COTE = 48 -- secteur de 48 studs : même avec le feuillage, chaque modèle reste < 64
	local function secteur(x, z)
		local a, b = math.floor(x / COTE), math.floor(z / COTE)
		local k = a * 100 + b
		if not modeles[k] then
			modeles[k] = Pieces.modele(dossier, `Decor_{a}_{b}`, true)
		end
		return modeles[k]
	end

	-- n objets dans un rectangle, chacun gardant `r` studs libres autour de lui
	local function semer(n: number, x1, z1, x2, z2, r: number, vue: boolean, poser)
		local fait = 0
		for _ = 1, n * 60 do
			if fait >= n then break end
			local x, z = math.round(h.reel(x1, x2)), math.round(h.reel(z1, z2))
			local y = libre(x, z, r)
			if y and not (vue and dansVue(x, z, r)) then
				poser(secteur(x, z), CF.new(x, y, z) * angle(h.entier(0, 23) * 15), Grille.case(x, z), x, z)
				marquer(x - r * 0.7, z - r * 0.7, x + r * 0.7, z + r * 0.7)
				fait += 1
			end
		end
		return fait
	end

	degager(-62, -60, -164, -124, 5) -- lisière -> pin géant
	degager(92, -108, 160, -132, 4) -- entrée des ruines -> Grande Arche
	degager(-50, 0, -212, 0, 4) -- place -> moulin

	local compte = {}
	local function arbre(f1, f2)
		return function(m, cf, c)
			if string.find(c.genre, "Herbe") then Nature.arbre(m, cf, h, h.choix(f1), f2) end
		end
	end
	local verts = { "HerbeB", { 100, 178, 60 }, { 134, 206, 84 } }

	-- Arbres ronds : peu nombreux et grands, en rideau au bord de l'île
	compte.arrivee = semer(9, -100, 96, 96, 186, 8, true, arbre(verts, "Herbe"))
	compte.ouest = semer(10, -200, 56, -70, 116, 8, true, arbre(verts, "Herbe"))
	compte.ouestNord = semer(7, -214, -76, -70, -54, 7, true, arbre(verts, "Herbe"))
	compte.est = semer(7, 52, -56, 104, 90, 7, true, arbre(verts, "Herbe"))
	compte.sudEst = semer(6, 104, 78, 172, 176, 7, true, arbre(verts, "Herbe"))
	compte.bassin = semer(5, -60, -104, 58, -56, 6, true, arbre({ "Rose", "RoseB" }, "Rose"))
	compte.plateau = semer(6, -68, -226, 68, -114, 7, true, arbre({ "Rose", "RoseB" }, "Rose"))

	-- Forêt : dense, on ne voit pas la sortie d'un coup
	compte.foret = semer(44, -200, -214, -74, -78, 5, false, function(m, cf)
		Nature.sapin(m, cf, h, h.choix({ "HerbeForet", "HerbeForetB", { 88, 166, 120 } }))
	end)
	compte.champignons = semer(9, -196, -204, -78, -82, 3, false, function(m, cf)
		Nature.champignon(m, cf, h, h.reel(0.5, 1))
	end)
	-- Ruines : ouvertes, quelques arbres pâles seulement, jamais devant la Grande Arche
	marquer(118, -150, 176, -92)
	compte.ruines = semer(7, 78, -206, 192, -90, 7, false, arbre({ { 214, 178, 244 }, { 200, 166, 236 } }, "Cristal"))

	-- Rochers
	local gris, rose = { "Pierre", "PierreSombre", "PierreClaire" }, { "TerreHaute", "TerreMoyenne", "Pierre" }
	compte.rochers = semer(34, -214, -224, 190, 184, 3.5, false, function(m, cf, c)
		Nature.rocher(m, cf, h, if c.genre == "Sable" then rose else gris)
	end)
	compte.rochersSable = semer(14, -236, -230, 210, 200, 3, false, function(m, cf, c)
		if c.genre == "Sable" then Nature.rocher(m, cf, h, rose, h.reel(0.6, 1)) end
	end)

	-- Petites touches près des chemins : l'œil les suit
	compte.fleurs = semer(90, -210, -220, 186, 184, 1.5, false, function(m, cf, c, x, z)
		if string.find(c.genre, "Herbe") then
			local q = Grille.quartier(x, z)
			Nature.fleur(m, cf, h, if q == "Ruines" then "Cristal" elseif q == "Foret" then "Blanc" else h.choix({ "Rose", "Blanc", "Orange", "Rouge" }))
		end
	end)
	compte.touffes = semer(110, -214, -226, 190, 188, 1.5, false, function(m, cf, c, x, z)
		if string.find(c.genre, "Herbe") then
			local q = Grille.quartier(x, z)
			Nature.touffe(m, cf, h, if q == "Foret" then "HerbeForetB" elseif q == "Ruines" then "HerbeRuinesB" else "HerbeB")
		end
	end)
	return compte
end

return Decor
