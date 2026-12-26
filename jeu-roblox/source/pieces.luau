--!strict
-- BRIQUES DE BASE
-- Toute pièce de la map passe par `Pieces.bloc`. C'est le seul endroit où l'on règle
-- la matière, l'ancrage, les collisions et les ombres : un réglage, partout.

local roblox = require("@lune/roblox")
local Config = require("./config")

local Pieces = {}

local V3, CF, C3 = roblox.Vector3.new, roblox.CFrame, roblox.Color3
local Enum = roblox.Enum
Pieces.V3, Pieces.CF = V3, CF

function Pieces.couleur(c): any
	if type(c) == "string" then
		c = assert(Config.Palette[c], "couleur inconnue : " .. c)
	end
	return C3.fromRGB(c[1], c[2], c[3])
end

-- Éclaircit (k > 0) ou assombrit (k < 0) une couleur de la palette
function Pieces.teinte(nom, k: number)
	local c = if type(nom) == "string" then Config.Palette[nom] else nom
	local cible = if k > 0 then 255 else 0
	local a = math.abs(k)
	return {
		math.round(c[1] + (cible - c[1]) * a),
		math.round(c[2] + (cible - c[2]) * a),
		math.round(c[3] + (cible - c[3]) * a),
	}
end

-- Hasard déterministe : la même graine redonne toujours la même map
function Pieces.hasard(graine: number)
	local etat = (graine * 7919 + 104729) % 2147483647
	local h = {}
	function h.reel(a: number, b: number): number
		etat = (etat * 48271) % 2147483647
		return a + (b - a) * (etat / 2147483647)
	end
	function h.entier(a: number, b: number): number
		return math.min(b, math.floor(h.reel(a, b + 1)))
	end
	function h.choix(liste)
		return liste[h.entier(1, #liste)]
	end
	function h.arrondi(a: number, b: number): number
		return math.round(h.reel(a, b) * 10) / 10 -- grille de 0,1 stud
	end
	return h
end

local FACES = { "TopSurface", "BottomSurface", "FrontSurface", "BackSurface", "LeftSurface", "RightSurface" }
local VERS_SURFACE = { Universal = "Universal", Weld = "Weld", Studs = "Studs", StudsNoGrid = "Studs" }

local function motif(p, nom: string?, taille)
	if nom == nil then return end
	if nom == "Roche" then -- creux sur le dessus, flancs lisses
		p.TopSurface = Enum.SurfaceType.Inlet
		return
	end
	if Config.UtiliserVariantes then
		p.MaterialVariant = nom
		return
	end
	local s = Enum.SurfaceType[VERS_SURFACE[nom]]
	for _, f in FACES do
		p[f] = s
	end
	p.BottomSurface = Enum.SurfaceType.Inlet
end

export type Options = {
	motif: string?, -- "Universal" | "StudsNoGrid" | "Weld" | "Studs" | "Roche" | "Lisse"
	classe: string?, -- "Part" | "WedgePart" | "CornerWedgePart" | "SpawnLocation"
	neon: boolean?,
	transparence: number?,
	solide: boolean?, -- collision
	ombre: boolean?,
}

function Pieces.bloc(parent, nom: string, taille, cf, couleur, o: Options?)
	local opt: Options = o or {}
	local p = roblox.Instance.new(opt.classe or "Part")
	p.Name = nom
	p.Size = taille
	p.CFrame = cf
	p.Color = Pieces.couleur(couleur)
	p.Anchored = true
	p.Material = if opt.neon then Enum.Material.Neon else Enum.Material.Plastic
	for _, f in FACES do
		p[f] = Enum.SurfaceType.Smooth
	end

	local grand = math.max(taille.X, taille.Y, taille.Z)
	local petit = math.min(taille.X, taille.Y, taille.Z)
	if not opt.neon and opt.motif ~= "Lisse" and grand >= 0.5 then
		motif(p, opt.motif or "Universal", taille)
	end

	-- Réglages de performance (doc Roblox « Improve performance ») :
	-- pas d'événement Touched, pas de requête ni d'ombre pour les petites pièces.
	local solide = if opt.solide == nil then grand >= 1.5 else opt.solide
	p.CanCollide = solide
	p.CanQuery = solide
	p.CanTouch = false
	p.Transparency = opt.transparence or 0
	p.CastShadow = if opt.ombre == nil
		then (grand >= 3 and petit >= 0.8 and not opt.neon and (opt.transparence or 0) < 0.1)
		else opt.ombre
	p.Parent = parent
	return p
end

function Pieces.dossier(parent, nom: string)
	local f = roblox.Instance.new("Folder")
	f.Name = nom
	f.Parent = parent
	return f
end

-- `racine` : modèle de premier niveau, pris en charge par SLIM (niveaux de détail automatiques)
function Pieces.modele(parent, nom: string, racine: boolean?)
	local m = roblox.Instance.new("Model")
	m.Name = nom
	if racine then
		m.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM
	end
	m.Parent = parent
	return m
end

-- Panneau de texte sur la face avant d'une pièce
function Pieces.texte(p, contenu: string, couleur, face: string?)
	local g = roblox.Instance.new("SurfaceGui")
	g.Face = Enum.NormalId[face or "Front"]
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 40
	local t = roblox.Instance.new("TextLabel")
	t.Size = roblox.UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Text = contenu
	t.TextScaled = true
	t.TextColor3 = Pieces.couleur(couleur)
	t.FontFace = roblox.Font.new("rbxasset://fonts/families/FredokaOne.json")
	t.Parent = g
	g.Parent = p
end

function Pieces.lumiere(p, couleur, portee: number, force: number)
	local l = roblox.Instance.new("PointLight")
	l.Color = Pieces.couleur(couleur)
	l.Range = portee
	l.Brightness = force
	l.Shadows = false
	l.Parent = p
end

function Pieces.angle(deg: number)
	return CF.Angles(0, math.rad(deg), 0)
end

return Pieces
