-- LE GRAND PAYSAGE : tout ce qu'on voit autour du couloir pendant le vol (plus jamais de vide).
-- Construit seulement sur l'écran du joueur, petit à petit : rien à calculer pour le serveur.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")
local Config = require(script.Parent:FindFirstChild("Config") or ReplicatedStorage:WaitForChild("Config"))
local Styles = require(script.Parent:FindFirstChild("Styles") or ReplicatedStorage:WaitForChild("Styles"))
local TweenService = game:GetService("TweenService")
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
	x.CastShadow = math.abs(cf.Position.X) < 130 -- les ombres coûtent cher : seulement près du couloir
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
	Styles.Arbre(p, Vector3.new(x, 0, z), 1.5 * k, h)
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
	-- jamais sur la piste : la largeur suit la hauteur
	local s = if x < 0 then -1 else 1
	x = s * math.max(math.abs(x), 50 + ht * 0.95)
	local roche = rgb(112, 128, 172):Lerp(rgb(150, 160, 200), h:NextNumber())
	Styles.Pic(p, Vector3.new(x, 0, z), ht, h:NextNumber(0, 2), roche, nil, 0.45)
	for i = -1, 1, 2 do -- deux épaules plus basses
		local k = h:NextNumber(0.45, 0.65)
		Styles.Pic(p, Vector3.new(x + s * ht * 0.15, 0, z + i * ht * h:NextNumber(0.6, 0.8)), ht * k, h:NextNumber(0, 2), roche:Lerp(rgb(80, 95, 145), 0.25), nil, if k > 0.52 then 0.35 else nil)
	end
end


local decors = {}

-- un moulin, repère du jardin
local function moulin(x, z)
	for i = 0, 3 do
		local d = 17 - i * 2.6
		p(Vector3.new(9, d, d), CFrame.new(x, 4.5 + i * 9, z) * DEBOUT, if i % 2 == 0 then rgb(255, 246, 228) else rgb(244, 226, 198), nil, CYLINDRE)
	end
	p(Vector3.one * 12, CFrame.new(x, 36, z), rgb(214, 88, 72), nil, BOULE)
	for i = 0, 3 do
		local aile = CFrame.new(x, 33, z + 8) * CFrame.Angles(0, 0, i * math.pi / 2 + 0.5)
		p(Vector3.new(1, 24, 0.8), aile * CFrame.new(0, 12, 0), rgb(128, 86, 60), M.Wood)
		p(Vector3.new(5, 18, 0.4), aile * CFrame.new(2.6, 14, 0), rgb(255, 250, 240))
	end
end

function decors.Jardin(h, x, de, a)
	moulin(-104, -88)
	moulin(150, -30)
	-- tout autour du terrain aussi, même derrière
	sol(x, -700, a, rgb(126, 200, 92), M.Grass, 0.2)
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
	sol(x, de, a, rgb(150, 120, 150), M.SmoothPlastic, 0.2)
	semer(h, x, de, a, 37, BORD + 16, 620, 8, function(px, pz, e)
		-- la ville commence basse au bord du jardin et grandit : on ne se cogne plus à un mur de tours
		local monte = math.clamp((-pz - de) / 160, 0.35, 1)
		Styles.Immeuble(p, Vector3.new(px, 0, pz), (h:NextNumber(34, 70) + 120 * e) * monte, h:NextNumber(23, 30) + 26 * e, h, e < 0.2)
	end)
end

function decors.Montagne(h, x, de, a)
	sol(x, de, a, rgb(236, 243, 255), M.SmoothPlastic, 0.2)
	semer(h, x, de, a, 74, BORD + 75, 760, 4, function(px, pz, e)
		montagne(h, px, pz, h:NextNumber(90, 130) + 130 * e)
	end)
	semer(h, x, de, a, 24, BORD + 4, 120, 3, function(px, pz) -- forêt de sapins
		Styles.Sapin(p, Vector3.new(px, 0, pz), h:NextNumber(1.3, 2.3), h:NextNumber() < 0.6)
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
	sol(x, de, a + 900, rgb(126, 108, 178), M.SmoothPlastic, 0.2)
	semer(h, x, de, a + 500, 105, BORD + 45, 850, 6, function(px, pz, e)
		local n = h:NextInteger(1, 4)
		local k = 1 + 1.6 * e
		if n == 1 then -- cratère
			p(Vector3.new(5, 74 * k, 74 * k), CFrame.new(px, 0.5, pz) * DEBOUT, rgb(172, 152, 220), M.SmoothPlastic, CYLINDRE)
			p(Vector3.new(5.4, 58 * k, 58 * k), CFrame.new(px, 0.6, pz) * DEBOUT, rgb(84, 62, 138), M.SmoothPlastic, CYLINDRE)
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
			p(Vector3.one * r * 2, CFrame.new(px, -r * 0.62, pz), rgb(112, 92, 168), M.SmoothPlastic, BOULE)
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

-- LA LUMIÈRE. Passe en douceur à l'ambiance d'une zone (Styles.Ambiances) ; duree = 0 : tout de suite
local function unSeul(classe, nom)
	local e = Lighting:FindFirstChild(nom) or Lighting:FindFirstChildOfClass(classe)
	if not e then
		e = Instance.new(classe)
		e.Name = nom
		e.Parent = Lighting
	end
	return e
end
local image -- à part : le jeu a déjà son propre réglage de couleurs pour les scènes de tir
function Paysage.Ambiance(zone: string, duree: number?)
	local a = Styles.Ambiances[zone]
	if not image then
		image = Instance.new("ColorCorrectionEffect")
		image.Name = "AmbianceZone"
		image.Parent = Lighting
		Lighting.GlobalShadows = true
		Lighting.EnvironmentDiffuseScale = 0.6
		Lighting.EnvironmentSpecularScale = 0.6
		Lighting.Ambient = rgb(70, 66, 90)
		Lighting.ShadowSoftness = 0.25
		local halo = unSeul("BloomEffect", "Bloom")
		halo.Intensity, halo.Size, halo.Threshold = 0.5, 28, 1.6
		local rayons = unSeul("SunRaysEffect", "Rayons")
		rayons.Intensity, rayons.Spread = 0.06, 0.7
	end
	local buts = {
		[unSeul("Atmosphere", "Atmosphere")] = { Density = a.densite, Haze = a.brume, Color = a.air, Decay = a.loin, Glare = 0.2, Offset = 0.15 },
		[Lighting] = { OutdoorAmbient = a.ombre, ColorShift_Top = a.soleil:Lerp(Color3.new(), 0.75), Brightness = a.force },
		[image] = { TintColor = a.teinte, Saturation = a.saturation, Contrast = 0.06 },
	}
	for objet, valeurs in buts do
		if duree == 0 then
			for cle, v in valeurs do
				objet[cle] = v
			end
		else
			TweenService:Create(objet, TweenInfo.new(duree or 0.8), valeurs):Play()
		end
	end
end

-- x = le terrain du joueur
function Paysage.Construire(x: number)
	dossier = Instance.new("Folder")
	dossier.Name = "Paysage"
	dossier.Parent = workspace
	Paysage.Ambiance(Config.Zones[1].nom, 0)
	local h = Random.new(11)
	for i, zone in Config.Zones do
		local de, a = Config.LimitesZone(i)
		decors[zone.nom](h, x, de, a)
	end
end

return Paysage
