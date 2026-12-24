-- LE GRAND PAYSAGE : tout ce qu'on voit autour du couloir pendant le vol (plus jamais de vide).
-- Construit seulement sur l'écran du joueur, petit à petit : rien à calculer pour le serveur.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")
local Config = require(script.Parent:FindFirstChild("Config") or ReplicatedStorage:WaitForChild("Config"))
local Paysage = {}

local BOULE, CYLINDRE = Enum.PartType.Ball, Enum.PartType.Cylinder
local DEBOUT = CFrame.Angles(0, 0, math.pi / 2)
local M = Enum.Material
local rgb = Color3.fromRGB
local BLANC = Color3.new(1, 1, 1)
local BORD = 54 -- le paysage commence juste après les côtés du couloir
local LARGEUR = 1000 -- et va jusque-là de chaque côté

local dossier
local compte = 0
local function p(taille, cf, couleur, materiau, forme)
	local x = Instance.new("Part")
	x.Anchored = true
	x.CanCollide = false
	x.CanQuery = false
	x.CanTouch = false
	x.CastShadow = false
	x.TopSurface = Enum.SurfaceType.Smooth
	x.BottomSurface = Enum.SurfaceType.Smooth
	x.Size = taille
	x.CFrame = cf
	x.Color = couleur
	x.Material = materiau or M.SmoothPlastic
	if forme then
		x.Shape = forme
	end
	x.Parent = dossier
	compte += 1
	if compte % 60 == 0 then
		task.wait() -- pas de saccade au démarrage
	end
	return x
end

local function sol(x, de, a, couleur, materiau, y)
	-- deux grandes dalles, une par côté (2048 studs maximum par pièce)
	local d = de
	while d < a do
		local long = math.min(1800, a - d)
		p(Vector3.new(LARGEUR * 2, 2, long), CFrame.new(x, y - 1, -(d + long / 2)), couleur, materiau)
		d += long
	end
end

-- appelle poser(x, z, eloignement) sur une grille irrégulière des deux côtés ; eloignement va de 0 à 1
local function semer(h, x, de, a, pasZ, dePres, loin, rangs, poser)
	for d = de + pasZ / 2, a - pasZ / 3, pasZ do
		for _, s in { -1, 1 } do
			for r = 1, rangs do
				local e = (r - 1) / math.max(rangs - 1, 1)
				local dx = dePres + (loin - dePres) * e ^ 1.5
				poser(x + s * (dx + h:NextNumber(0, 0.18) * dx), -(d + h:NextNumber(-0.35, 0.35) * pasZ), e, s)
			end
		end
	end
end

local function arbre(h, x, z, k)
	local ht = h:NextNumber(8, 12) * k
	p(Vector3.new(ht, 2 * k, 2 * k), CFrame.new(x, ht / 2, z) * DEBOUT, rgb(120, 80, 45), M.Wood, CYLINDRE)
	local vert = rgb(h:NextInteger(50, 95), h:NextInteger(145, 195), 60)
	p(Vector3.one * 12 * k, CFrame.new(x, ht + 2 * k, z), vert, M.Grass, BOULE)
	p(Vector3.one * 8 * k, CFrame.new(x + 3 * k, ht + 6 * k, z + 2 * k), vert, M.Grass, BOULE)
end

local function maison(h, x, z)
	local mur = ({ rgb(250, 225, 180), rgb(240, 180, 160), rgb(180, 215, 240), rgb(245, 245, 235) })[h:NextInteger(1, 4)]
	local c = CFrame.new(x, 0, z) * CFrame.Angles(0, h:NextNumber(-0.5, 0.5), 0)
	p(Vector3.new(18, 13, 16), c * CFrame.new(0, 6.5, 0), mur)
	for _, s in { -1, 1 } do -- toit en pente
		p(Vector3.new(13.5, 1.4, 19), c * CFrame.new(s * 5, 16.5, 0) * CFrame.Angles(0, 0, -s * 0.68), rgb(200, 75, 60))
	end
	p(Vector3.new(4, 7, 0.4), c * CFrame.new(0, 3.5, 8.1), rgb(110, 70, 45), M.Wood)
	for _, s in { -1, 1 } do
		p(Vector3.new(3.4, 3.4, 0.4), c * CFrame.new(s * 5.6, 7.5, 8.1), rgb(255, 235, 160), M.Neon)
	end
end

local function colline(h, x, z, r)
	p(Vector3.one * r * 2, CFrame.new(x, -r * 0.72, z), rgb(h:NextInteger(70, 100), h:NextInteger(150, 180), 80), M.Grass, BOULE)
end

local function montagne(h, x, z, ht)
	for i = 0, 3 do
		local neige = i >= 2
		local l = ht * (1.05 - i * 0.26)
		p(Vector3.new(l, ht * 0.42, l), CFrame.new(x, ht * (0.1 + i * 0.25), z) * CFrame.Angles(h:NextNumber(-0.14, 0.14), h:NextNumber(0, 3), h:NextNumber(-0.14, 0.14)), if neige then rgb(240, 246, 255) else rgb(105 - i * 8, 110 - i * 8, 128), if neige then M.Snow else M.Slate)
	end
end

local function immeuble(h, x, z, ht, l)
	local mur = ({ rgb(180, 90, 70), rgb(200, 165, 125), rgb(95, 110, 150), rgb(140, 75, 100), rgb(70, 80, 110) })[h:NextInteger(1, 5)]
	p(Vector3.new(l, ht, l), CFrame.new(x, ht / 2, z), mur, M.Concrete)
	p(Vector3.new(l + 2, 2, l + 2), CFrame.new(x, ht + 1, z), rgb(55, 55, 70))
	local etages = math.clamp(math.floor(ht / 16), 2, 6)
	for i = 1, etages do -- une ceinture de fenêtres éclairées par étage
		p(Vector3.new(l + 0.5, 3.2, l + 0.5), CFrame.new(x, ht * i / (etages + 0.6), z), if h:NextNumber() < 0.75 then rgb(255, 215, 130) else rgb(120, 200, 255), M.Neon)
	end
	if h:NextNumber() < 0.25 then -- enseigne ou antenne sur le toit
		p(Vector3.new(l * 0.7, 7, 1), CFrame.new(x, ht + 7, z), ({ rgb(255, 60, 140), rgb(60, 220, 255), rgb(120, 255, 90) })[h:NextInteger(1, 3)], M.Neon)
	end
end

local decors = {}

function decors.Jardin(h, x, de, a)
	-- tout autour du terrain aussi, même derrière
	sol(x, -700, a, rgb(100, 185, 85), M.Grass, 0.2)
	semer(h, x, de, a, 19, BORD + 6, 330, 6, function(px, pz, e)
		if h:NextNumber() < 0.2 and e < 0.6 then
			maison(h, px, pz)
		else
			arbre(h, px, pz, 1.2 + e * 1.6)
		end
	end)
	semer(h, x, -40, a, 75, 520, 900, 2, function(px, pz)
		colline(h, px, pz, h:NextNumber(110, 190))
	end)
	for i = -5, 5 do -- le fond, derrière le terrain
		local px = x + i * 62 + h:NextNumber(-12, 12)
		arbre(h, px, h:NextNumber(195, 215), 1.8)
		if i % 2 == 0 then
			maison(h, px + 30, 205)
		end
		colline(h, x + i * 170, h:NextNumber(430, 520), h:NextNumber(130, 200))
	end
	for z = -20, 180, 24 do -- des arbres et des maisons le long de la place
		for _, s in { -1, 1 } do
			arbre(h, x + s * h:NextNumber(72, 80), z + h:NextNumber(-6, 6), 1.5)
			if h:NextNumber() < 0.5 then
				maison(h, x + s * h:NextNumber(105, 125), z)
			else
				arbre(h, x + s * h:NextNumber(100, 130), z, 2)
			end
		end
	end
end

function decors.Toits(h, x, de, a)
	sol(x, de, a, rgb(72, 74, 88), M.Asphalt, 0.2)
	semer(h, x, de, a, 37, BORD + 16, 620, 9, function(px, pz, e)
		immeuble(h, px, pz, h:NextNumber(40, 85) + 110 * e, h:NextNumber(23, 30) + 26 * e)
	end)
end

function decors.Montagne(h, x, de, a)
	sol(x, de, a, rgb(228, 236, 248), M.Snow, 0.2)
	semer(h, x, de, a, 74, BORD + 75, 760, 4, function(px, pz, e)
		montagne(h, px, pz, h:NextNumber(90, 130) + 130 * e)
	end)
	semer(h, x, de, a, 24, BORD + 4, 120, 3, function(px, pz) -- forêt de sapins
		local k = h:NextNumber(1.2, 2)
		for i = 0, 2 do
			p(Vector3.new(6 * k, (11 - i * 3.2) * k, (11 - i * 3.2) * k), CFrame.new(px, (4 + i * 5) * k, pz) * DEBOUT, if i == 2 then rgb(235, 243, 255) else rgb(35, 100 + i * 20, 75), M.Grass, CYLINDRE)
		end
	end)
end

function decors.Nuages(h, x, de, a)
	sol(x, de, a, rgb(214, 232, 252), M.SmoothPlastic, -6)
	-- une mer de nuages
	semer(h, x, de, a, 62, BORD + 30, 880, 7, function(px, pz, e)
		local r = h:NextNumber(30, 46) + 75 * e
		p(Vector3.one * r * 2, CFrame.new(px, -r * 0.45, pz), if h:NextNumber() < 0.25 then rgb(255, 232, 240) else BLANC, nil, BOULE)
	end)
	-- îles volantes et montgolfières
	semer(h, x, de, a, 150, BORD + 62, 380, 2, function(px, pz, e)
		local y = h:NextNumber(45, 95)
		if h:NextNumber() < 0.5 then
			local k = 1.2 + e
			p(Vector3.new(6 * k, 50 * k, 50 * k), CFrame.new(px, y, pz) * DEBOUT, rgb(95, 185, 85), M.Grass, CYLINDRE)
			p(Vector3.new(12 * k, 38 * k, 38 * k), CFrame.new(px, y - 8 * k, pz) * DEBOUT, rgb(135, 100, 75), M.Slate, CYLINDRE)
			p(Vector3.new(12 * k, 20 * k, 20 * k), CFrame.new(px, y - 18 * k, pz) * DEBOUT, rgb(115, 85, 65), M.Slate, CYLINDRE)
			for _, s in { -1, 1 } do -- petit château
				p(Vector3.new(22 * k, 8 * k, 8 * k), CFrame.new(px + s * 11 * k, y + 13 * k, pz) * DEBOUT, rgb(250, 240, 250), nil, CYLINDRE)
				p(Vector3.one * 9 * k, CFrame.new(px + s * 11 * k, y + 25 * k, pz), rgb(255, 130, 180), nil, BOULE)
			end
			p(Vector3.new(16 * k, 14 * k, 7 * k), CFrame.new(px, y + 9 * k, pz), rgb(245, 230, 245))
		else
			local c = ({ rgb(255, 90, 80), rgb(255, 190, 50), rgb(90, 200, 120), rgb(170, 110, 255) })[h:NextInteger(1, 4)]
			p(Vector3.one * 34, CFrame.new(px, y + 20, pz), c, nil, BOULE)
			p(Vector3.new(7, 34.6, 34.6), CFrame.new(px, y + 20, pz) * DEBOUT, BLANC, nil, CYLINDRE)
			p(Vector3.new(7, 6, 7), CFrame.new(px, y - 7, pz), rgb(150, 100, 60), M.Wood)
		end
	end)
end

function decors.Lune(h, x, de, a)
	sol(x, de, a + 900, rgb(160, 155, 182), M.Slate, 0.2)
	semer(h, x, de, a + 500, 105, BORD + 45, 850, 6, function(px, pz, e)
		local n = h:NextInteger(1, 4)
		local k = 1 + 1.6 * e
		if n == 1 then -- cratère
			p(Vector3.new(5, 74 * k, 74 * k), CFrame.new(px, 0.5, pz) * DEBOUT, rgb(200, 195, 218), M.Slate, CYLINDRE)
			p(Vector3.new(5.4, 58 * k, 58 * k), CFrame.new(px, 0.6, pz) * DEBOUT, rgb(95, 88, 120), M.Slate, CYLINDRE)
		elseif n == 2 then -- cristaux géants
			local c = ({ rgb(170, 90, 255), rgb(80, 220, 255), rgb(255, 110, 220) })[h:NextInteger(1, 3)]
			for i = -1, 1 do
				local ht = h:NextNumber(38, 70) * k
				p(Vector3.new(9 * k, ht, 9 * k), CFrame.new(px + i * 11 * k, ht * 0.35, pz) * CFrame.Angles(0, 0.7, -i * 0.35), c, M.Neon)
			end
		elseif n == 3 then -- base lunaire
			p(Vector3.one * 46 * k, CFrame.new(px, 0, pz), rgb(225, 230, 240), nil, BOULE)
			p(Vector3.new(3, 47 * k, 47 * k), CFrame.new(px, 4, pz) * DEBOUT, rgb(90, 220, 255), M.Neon, CYLINDRE)
		else -- colline
			local r = 55 * k
			p(Vector3.one * r * 2, CFrame.new(px, -r * 0.62, pz), rgb(140, 134, 165), M.Slate, BOULE)
		end
	end)
	-- des planètes dans le ciel
	for i, c in { rgb(255, 150, 90), rgb(120, 220, 190), rgb(230, 120, 200) } do
		local s = if i % 2 == 0 then 1 else -1
		local cf = CFrame.new(x + s * (420 + i * 60), 330 + i * 40, -(de + (a - de) * (0.15 + i * 0.28)))
		p(Vector3.one * (120 + i * 30), cf, c, nil, BOULE)
		p(Vector3.new(3, 230 + i * 40, 230 + i * 40), cf * CFrame.Angles(0.35, 0, math.pi / 2 - 0.4), c:Lerp(BLANC, 0.5), M.Neon, CYLINDRE).Transparency = 0.45
	end
end

-- x = le terrain du joueur
function Paysage.Construire(x: number)
	dossier = Instance.new("Folder")
	dossier.Name = "Paysage"
	dossier.Parent = workspace
	-- une brume légère fond le bord du monde dans le ciel
	local air = Lighting:FindFirstChildOfClass("Atmosphere") or Instance.new("Atmosphere")
	air.Density = 0.24
	air.Offset = 0.1
	air.Color = rgb(200, 222, 250)
	air.Decay = rgb(150, 185, 235)
	air.Haze = 1
	air.Glare = 0
	air.Parent = Lighting
	local h = Random.new(11)
	for i, zone in Config.Zones do
		local de, a = Config.LimitesZone(i)
		decors[zone.nom](h, x, de, a)
	end
end

return Paysage
