-- Construit tout le décor d'un joueur : terrain, couloir d'environnements, salle d'entraînement et stade.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(script.Parent:FindFirstChild("Config") or ReplicatedStorage:WaitForChild("Config"))
local Styles = require(script.Parent:FindFirstChild("Styles") or ReplicatedStorage:WaitForChild("Styles"))
local Monde = {}

local BOULE, CYLINDRE = Enum.PartType.Ball, Enum.PartType.Cylinder
local DEBOUT = CFrame.Angles(0, 0, math.pi / 2)
local M = Enum.Material
local rgb = Color3.fromRGB
local BLANC = Color3.new(1, 1, 1)
local SOL = 1 -- hauteur du dessus du terrain et du couloir
local PISTE = 56 -- largeur de la piste centrale du couloir
local D = PISTE / 2 -- demi-largeur
local FOND = 32 -- la ligne de fond : les environnements commencent exactement ici

function Monde.Part(nom, taille, cf, couleur, parent, materiau, forme)
	local p = Instance.new("Part")
	p.Name = nom
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = materiau or M.SmoothPlastic
	if forme then
		p.Shape = forme
	end
	p.Parent = parent
	return p
end
local part = Monde.Part

-- décor traversable
local function deco(...)
	local p = part(...)
	p.CanCollide = false
	return p
end

local function ecrireSur(p, face, texte, couleur)
	local g = Instance.new("SurfaceGui")
	g.Face = face
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 25
	g.Parent = p
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextScaled = true
	t.Text = texte
	t.TextColor3 = couleur
	t.Parent = g
	return t
end

-- ===== COULOIR D'ENVIRONNEMENTS =====
-- Chaque fonction pose un groupe d'objets sur le côté. s = côté (-1 ou 1), k = échelle
local objets = {}

function objets.Jardin(f, h, x, y, z, s, k, n)
	local function poser(taille, cf, couleur, matiere, forme)
		return deco("Plante", taille, cf, couleur, f, matiere, forme)
	end
	if n % 3 ~= 0 then
		Styles.Arbre(poser, Vector3.new(x, y, z), h:NextNumber(1, 1.35) * k, h)
	else
		for i, e in { { 0, 5.4 }, { 3, 4 }, { -2.6, 3.6 } } do
			poser(Vector3.one * e[2] * k, CFrame.new(x + (i - 2), y + 0.9, z + e[1]), rgb(70 + i * 12, 158 + i * 10, 74), nil, BOULE)
		end
	end
	for _ = 1, 3 do -- fleurs le long du couloir
		local cx, fz = f:GetAttribute("X") + s * h:NextNumber(D + 1.8, D + 4.5), z + h:NextNumber(-3.4, 3.4)
		local ht = h:NextNumber(0.9, 1.6)
		poser(Vector3.new(0.2, ht, 0.2), CFrame.new(cx, y + ht / 2, fz), rgb(74, 160, 70))
		poser(Vector3.one * h:NextNumber(0.8, 1.2), CFrame.new(cx, y + ht + 0.2, fz), ({ rgb(255, 104, 138), rgb(255, 214, 84), rgb(186, 124, 255), BLANC })[h:NextInteger(1, 4)], nil, BOULE)
	end
	-- barrière blanche
	poser(Vector3.new(0.3, 0.35, 6.9), CFrame.new(f:GetAttribute("X") + s * (D + 0.9), y + 1.6, z), BLANC)
	poser(Vector3.new(0.5, 2.3, 0.5), CFrame.new(f:GetAttribute("X") + s * (D + 0.9), y + 1.1, z), BLANC)
end

function objets.Toits(f, h, x, y, z, s, k, n)
	local ht, l = h:NextNumber(16, 40) * k, h:NextNumber(9.5, 11.5) * k
	local function poser(taille, cf, couleur, matiere, forme)
		return deco("Immeuble", taille, cf, couleur, f, matiere, forme)
	end
	Styles.Immeuble(poser, Vector3.new(x, y, z), ht, l, h, true)
	if n % 3 == 0 then
		poser(Vector3.new(5, 5, 5), CFrame.new(x - s * 1.5, y + ht + 4.4, z + 2) * DEBOUT, rgb(176, 116, 84), M.Wood, CYLINDRE)
		Styles.Pic(poser, Vector3.new(x - s * 1.5, y + ht + 6.9, z + 2), 2.6, 0.4, rgb(120, 78, 90))
	elseif n % 3 == 1 then -- store coloré au-dessus de la vitrine
		poser(Vector3.new(2.6, 0.4, l * 0.8), CFrame.new(x - s * (l / 2 + 1.1), y + 4.4, z) * CFrame.Angles(0, 0, s * 0.35), ({ rgb(255, 96, 140), rgb(64, 190, 200), rgb(255, 190, 70) })[h:NextInteger(1, 3)])
	end
	local lx = f:GetAttribute("X") + s * (D + 1.3)
	poser(Vector3.new(0.4, 9, 0.4), CFrame.new(lx, y + 4.5, z + 5), rgb(74, 58, 104))
	poser(Vector3.one * 1.5, CFrame.new(lx, y + 9.3, z + 5), rgb(255, 226, 160), M.Neon, BOULE)
end

function objets.Montagne(f, h, x, y, z, s, k, n)
	local function poser(taille, cf, couleur, matiere, forme)
		return deco("Roche", taille, cf, couleur, f, matiere, forme)
	end
	local cx = f:GetAttribute("X")
	local ht = h:NextNumber(12, 24) * k
	Styles.Pic(poser, Vector3.new(cx + s * (D + 5 + ht * 0.92), y - 0.5, z), ht, h:NextNumber(0, 2), rgb(118, 134, 180):Lerp(rgb(150, 162, 204), h:NextNumber()), nil, 0.5)
	for i = 1, 2 do -- sapins devant
		Styles.Sapin(poser, Vector3.new(cx + s * h:NextNumber(D + 4, D + 9), y, z + (i - 1.4) * 8), h:NextNumber(0.8, 1.25), n % 2 == 0)
	end
end

function objets.Nuages(f, h, x, y, z, s, k, n)
	local base = h:NextNumber(2, 34)
	for _ = 1, 4 do
		local r = h:NextNumber(9, 16)
		local p = deco("Nuage", Vector3.one * r, CFrame.new(x + h:NextNumber(-4, 4), y + base + h:NextNumber(-3, 3), z + h:NextNumber(-9, 9)), BLANC, f, nil, BOULE)
		p.CastShadow = false
	end
	if n % 4 == 0 and s == 1 then -- arc-en-ciel au-dessus du couloir
		local cx = f:GetAttribute("X")
		for c, couleur in { rgb(255, 80, 80), rgb(255, 170, 50), rgb(255, 235, 80), rgb(90, 220, 110), rgb(80, 150, 255) } do
			local r = D + 16 - c * 1.6
			for i = 0, 9 do
				local a = (i + 0.5) / 10 * math.pi
				deco("Arc", Vector3.new(1.6, r * math.pi / 10 + 0.6, 1.6), CFrame.new(cx + math.cos(a) * r, y + math.sin(a) * r, z) * CFrame.Angles(0, 0, a), couleur, f, M.Neon).CastShadow = false
			end
		end
	elseif n % 4 == 2 then
		deco("Etoile", Vector3.one * 3, CFrame.new(x, y + base + 16, z) * CFrame.Angles(0.7, 0.7, 0), rgb(255, 220, 90), f, M.Neon)
	end
end

function objets.Lune(f, h, x, y, z, s, k, n)
	if n % 3 == 0 then
		local r = h:NextNumber(11, 15)
		deco("Cratere", Vector3.new(1.6, r, r), CFrame.new(x, y + 0.5, z) * DEBOUT, rgb(172, 152, 220), f, nil, CYLINDRE)
		deco("Creux", Vector3.new(1.8, r * 0.75, r * 0.75), CFrame.new(x, y + 0.6, z) * DEBOUT, rgb(84, 62, 138), f, nil, CYLINDRE)
	elseif n % 3 == 1 then
		local ht = h:NextNumber(10, 24)
		for i = 0, 2 do -- cristaux
			deco("Cristal", Vector3.new(2.6, ht * (1 - i * 0.28), 2.6), CFrame.new(x + (i - 1) * 3, y + ht * 0.35, z + i * 2) * CFrame.Angles(h:NextNumber(-0.3, 0.3), 0.7, h:NextNumber(-0.3, 0.3)), ({ rgb(170, 90, 255), rgb(80, 220, 255), rgb(255, 110, 220) })[h:NextInteger(1, 3)], f, M.Neon)
		end
	else
		deco("Rocher", Vector3.new(11, 9, 11), CFrame.new(x, y + 2.5, z) * CFrame.Angles(h:NextNumber(0, 3), h:NextNumber(0, 3), 0), rgb(130, 110, 186), f, nil)
		deco("Fusee", Vector3.new(12, 3.4, 3.4), CFrame.new(x, y + 13, z) * DEBOUT, rgb(240, 240, 245), f, nil, CYLINDRE)
		deco("Pointe", Vector3.one * 3.4, CFrame.new(x, y + 19, z), rgb(230, 60, 60), f, nil, BOULE)
	end
end

-- piste = couleur du couloir, cote = sol des côtés, pas = espace entre deux groupes de décor
local STYLES = {
	Jardin = { piste = rgb(94, 190, 120), cote = rgb(126, 200, 92), matiere = M.Grass, pas = 7, k = 1 },
	Toits = { piste = rgb(226, 112, 92), cote = rgb(168, 138, 165), matiere = M.SmoothPlastic, pas = 13, k = 1 },
	Montagne = { piste = rgb(112, 172, 228), cote = rgb(236, 243, 255), matiere = M.SmoothPlastic, pas = 19, k = 1.1 },
	Nuages = { piste = rgb(150, 190, 255), cote = rgb(250, 244, 255), matiere = M.SmoothPlastic, pas = 26, k = 1 },
	Lune = { piste = rgb(92, 66, 158), cote = rgb(126, 108, 178), matiere = M.SmoothPlastic, pas = 38, k = 1, ligne = rgb(120, 240, 255) },
}

local function creerCouloir(x, parent)
	local h = Random.new(7)
	for i, zone in Config.Zones do
		local f = Instance.new("Folder")
		f.Name = zone.nom
		f:SetAttribute("X", x)
		f.Parent = parent
		local style = STYLES[zone.nom]
		local debut, fin = Config.LimitesZone(i)
		local d = debut
		while d < fin do
			local long = math.min(900, fin - d)
			local z = -(d + long / 2)
			-- le terrain de basket se prolonge : même largeur, même hauteur, mêmes lignes
			part("Piste", Vector3.new(PISTE, 2, long), CFrame.new(x, SOL - 1, z), style.piste, f, M.SmoothPlastic)
			for _, s in { -1, 1 } do
				part("Cote", Vector3.new(17, 2, long), CFrame.new(x + s * (D + 8.5), SOL - 1.3, z), style.cote, f, style.matiere)
				deco("Ligne", Vector3.new(0.5, 0.06, long), CFrame.new(x + s * (D - 0.6), SOL + 0.03, z), style.ligne or BLANC, f, if style.ligne then M.Neon else nil)
			end
			d += long
		end
		-- lignes de terrain qui rythment la distance
		local ecart = math.max(24, (fin - debut) / 14)
		for dl = debut + ecart, fin - 4, ecart do
			deco("Ligne", Vector3.new(PISTE - 1.2, 0.06, 0.6), CFrame.new(x, SOL + 0.03, -dl), BLANC, f)
			deco("Rond", Vector3.new(0.05, 14, 14), CFrame.new(x, SOL + 0.03, -dl) * DEBOUT, BLANC, f, nil, CYLINDRE)
			deco("Rond", Vector3.new(0.07, 13, 13), CFrame.new(x, SOL + 0.03, -dl) * DEBOUT, style.piste, f, nil, CYLINDRE)
		end
		Styles.Arche(zone.nom, x, -debut, D, f)
		-- décor serré des deux côtés, jamais au milieu
		local n = 0
		for dl = debut + style.pas * 0.6, fin - style.pas * 0.4, style.pas do
			n += 1
			for _, s in { -1, 1 } do
				objets[zone.nom](f, h, x + s * h:NextNumber(D + 8, D + 10.5), SOL - 0.3, -dl + h:NextNumber(-1, 1), s, style.k, n + (if s == 1 then 0 else 1))
			end
		end
	end
	deco("Terre", Vector3.one * 700, CFrame.new(x + 500, 600, -Config.DistanceMax() - 1100), rgb(70, 140, 230), parent, nil, BOULE)
end

-- ===== TERRAIN =====
local function creerTerrain(x, parent)
	local LARGEUR, ARRIERE = 36, 16
	-- esplanade autour du terrain, jusqu'à la ligne de fond
	-- la place continue derrière le terrain, avec une salle et un banc par joueur : jamais de salle dans le vide
	local loin = math.max(178, Config.Base(game:GetService("Players").MaxPlayers).salle.Z + Config.TailleEntrainement / 2 + 4)
	part("Esplanade", Vector3.new(124, 2, loin + FOND), CFrame.new(x, SOL - 1.5, (loin - FOND) / 2), rgb(236, 214, 184), parent)
	for z = -FOND + 12, loin - 8, 24 do -- grandes dalles alternées
		part("Dalles", Vector3.new(124, 0.06, 12), CFrame.new(x, SOL - 0.49, z), rgb(226, 198, 166), parent)
	end
	for _, s in { -1, 1 } do
		part("Allee", Vector3.new(8, 0.1, loin + FOND - 4), CFrame.new(x + s * 24, SOL - 0.44, (loin - FOND) / 2), rgb(214, 134, 108), parent)
		-- haie fleurie, bancs et lampadaires au bord de la place
		part("Bac", Vector3.new(3.6, 1.4, loin + FOND - 4), CFrame.new(x + s * 60, SOL + 0.1, (loin - FOND) / 2), rgb(250, 240, 226), parent)
		part("Haie", Vector3.new(2.6, 2, loin + FOND - 5), CFrame.new(x + s * 60, SOL + 1.6, (loin - FOND) / 2), rgb(84, 166, 84), parent)
		local n = 0
		for z = -FOND + 8, loin - 6, 7 do
			n += 1
			deco("Fleur", Vector3.one * 1.3, CFrame.new(x + s * 59.4, SOL + 2.7, z), ({ rgb(255, 104, 138), rgb(255, 214, 84), BLANC })[n % 3 + 1], parent, nil, BOULE)
			if n % 4 == 0 then
				part("Lampadaire", Vector3.new(0.6, 12, 0.6), CFrame.new(x + s * 56.6, SOL + 5.5, z), rgb(66, 58, 104), parent)
				part("Bras", Vector3.new(3.4, 0.5, 0.5), CFrame.new(x + s * 55.2, SOL + 11.4, z), rgb(66, 58, 104), parent)
				deco("Lampe", Vector3.one * 1.8, CFrame.new(x + s * 53.6, SOL + 10.6, z), rgb(255, 232, 176), parent, M.Neon, BOULE)
			end
		end
		-- deux arbres en pot entre le terrain et la boutique
		part("Pot", Vector3.new(2, 4.6, 4.6), CFrame.new(x + s * 15, SOL + 0.4, 25) * DEBOUT, rgb(250, 240, 226), parent, nil, CYLINDRE)
		Styles.Arbre(function(taille, cf, couleur, matiere, forme)
			return deco("Arbre", taille, cf, couleur, parent, matiere, forme)
		end, Vector3.new(x + s * 15, SOL + 1.2, 25), 0.65, Random.new(3 + s))
		-- projecteurs aux coins du terrain
		for _, z in { -FOND + 5, ARRIERE - 1 } do
			part("Mat", Vector3.new(0.9, 26, 0.9), CFrame.new(x + s * 21.4, SOL + 12.5, z), rgb(66, 58, 104), parent)
			local tete = CFrame.lookAt(Vector3.new(x + s * 21, SOL + 26, z), Vector3.new(x, 0, -8))
			part("Projecteur", Vector3.new(5, 3.2, 0.9), tete, rgb(66, 58, 104), parent)
			for i = -1, 1 do
				deco("Ampoule", Vector3.new(1.3, 2.4, 0.3), tete * CFrame.new(i * 1.55, 0, -0.5), rgb(255, 246, 214), parent, M.Neon)
			end
		end
	end
	-- bordure bleue autour du parquet
	part("Bordure", Vector3.new(LARGEUR + 7, 0.3, ARRIERE + FOND + 3.5), CFrame.new(x, SOL - 0.5, (ARRIERE - FOND) / 2 + 1.75), rgb(52, 104, 190), parent)
	part("Parquet", Vector3.new(LARGEUR, 1, ARRIERE + FOND), CFrame.new(x, SOL - 0.5, (ARRIERE - FOND) / 2), rgb(236, 172, 104), parent, M.WoodPlanks)

	local function ligne(x1, z1, x2, z2)
		local a, b = Vector3.new(x + x1, SOL + 0.03, z1), Vector3.new(x + x2, SOL + 0.03, z2)
		deco("Ligne", Vector3.new(0.45, 0.08, (b - a).Magnitude + 0.4), CFrame.lookAt((a + b) / 2, b), BLANC, parent).CastShadow = false
	end
	local function arc(cz, rayon, de, a, morceaux)
		for i = 1, morceaux do
			local t1, t2 = de + (a - de) * (i - 1) / morceaux, de + (a - de) * i / morceaux
			ligne(math.sin(t1) * rayon, cz + math.cos(t1) * rayon, math.sin(t2) * rayon, cz + math.cos(t2) * rayon)
		end
	end
	local b, f = LARGEUR / 2 - 0.6, -FOND + 0.4
	ligne(-b, ARRIERE - 0.6, -b, f)
	ligne(b, ARRIERE - 0.6, b, f)
	ligne(-b, f, b, f)
	ligne(-b, ARRIERE - 0.6, b, ARRIERE - 0.6)
	local cz, rayon, coin = -28, 22, 15.5
	local ouverture = math.asin(coin / rayon)
	arc(cz, rayon, -ouverture, ouverture, 20)
	local zCoin = cz + math.cos(ouverture) * rayon
	ligne(-coin, zCoin, -coin, f)
	ligne(coin, zCoin, coin, f)
	deco("Raquette", Vector3.new(12, 0.06, 16), CFrame.new(x, SOL + 0.01, f + 8), rgb(225, 85, 45), parent)
	ligne(-6, f, -6, f + 16)
	ligne(6, f, 6, f + 16)
	ligne(-6, f + 16, 6, f + 16)
	arc(f + 16, 6, -math.pi / 2, math.pi / 2, 12)

	local case = part("ZoneTir", Vector3.new(Config.TailleTir, 1, Config.TailleTir), CFrame.new(x, SOL - 0.48, 0), rgb(240, 180, 110), parent, M.WoodPlanks)
	local demi = Config.TailleTir / 2
	for _, e in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
		local taille = if e[1] ~= 0 then Vector3.new(0.5, 0.15, demi * 2) else Vector3.new(demi * 2, 0.15, 0.5)
		deco("Bord", taille, CFrame.new(x + e[1] * demi, SOL + 0.08, e[2] * demi), rgb(255, 125, 30), case, M.Neon)
	end
	Monde.Panneau(case, "ZONE DE TIR", rgb(255, 150, 60), 11, 12)
	return case
end

function Monde.Panneau(sol, nom, couleur, hauteur, largeur)
	local g = Instance.new("BillboardGui")
	g.Name = "PanneauZone"
	g.Size = UDim2.fromScale(largeur, largeur / 5)
	g.StudsOffsetWorldSpace = Vector3.new(0, hauteur, 0)
	g.MaxDistance = 160
	g.Adornee = sol
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextScaled = true
	t.TextColor3 = couleur
	t.TextStrokeTransparency = 0
	t.Text = nom
	t.Parent = g
	g.Parent = sol
end

-- ===== BORNE D'AMÉLIORATION : un bouton physique à côté de la zone =====
function Monde.Borne(position, regard, couleur, parent)
	local m = Instance.new("Model")
	m.Name = "Borne"
	local cf = CFrame.lookAt(position, position + regard)
	part("Socle", Vector3.new(4, 0.6, 3), cf * CFrame.new(0, 0.3, 0), rgb(35, 36, 50), m)
	part("Pied", Vector3.new(1.2, 2.6, 1), cf * CFrame.new(0, 1.8, 0.2), rgb(50, 52, 70), m, M.Metal)
	local ecran = part("Bouton", Vector3.new(6.4, 3.6, 0.5), cf * CFrame.new(0, 4.7, 0), rgb(24, 26, 40), m)
	part("Cadre", Vector3.new(6.9, 4.1, 0.4), cf * CFrame.new(0, 4.7, 0.15), couleur, m, M.Neon)
	local g = Instance.new("SurfaceGui")
	g.Face = Enum.NormalId.Front
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 60
	g.Parent = ecran
	local textes = {}
	for i, e in { { 0.04, 0.24, couleur:Lerp(BLANC, 0.3) }, { 0.32, 0.24, BLANC }, { 0.62, 0.3, rgb(120, 255, 130) } } do
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1
		t.Position = UDim2.fromScale(0.04, e[1])
		t.Size = UDim2.fromScale(0.92, e[2])
		t.Font = Enum.Font.FredokaOne
		t.TextScaled = true
		t.TextColor3 = e[3]
		t.Text = ""
		t.Parent = g
		textes[i] = t
	end
	-- une dalle lumineuse au sol : on marche dessus et l'amélioration s'achète toute seule
	local dalle = deco("Dalle", Vector3.new(0.12, 7, 7), cf * CFrame.new(0, 0.08, -5) * DEBOUT, couleur, m, M.Neon, CYLINDRE)
	deco("DalleCentre", Vector3.new(0.14, 6.2, 6.2), cf * CFrame.new(0, 0.09, -5) * DEBOUT, rgb(24, 26, 40), m, nil, CYLINDRE)
	local jauge = deco("Jauge", Vector3.new(0.16, 0.2, 0.2), cf * CFrame.new(0, 0.1, -5) * DEBOUT, rgb(120, 255, 130), m, M.Neon, CYLINDRE)
	m.Parent = parent
	return { modele = m, textes = textes, dalle = dalle, jauge = jauge }
end

-- déplace tout un décor construit autour de l'origine
local function placer(f, cf)
	for _, p in f:GetDescendants() do
		if p:IsA("BasePart") then
			p.CFrame = cf * p.CFrame
		end
	end
end

-- ===== SALLE D'ENTRAÎNEMENT : s'enrichit avec son niveau =====
local TEINTES_SALLE = { rgb(60, 110, 190), rgb(45, 150, 130), rgb(150, 70, 190), rgb(200, 70, 60), rgb(215, 160, 40) }

function Monde.Salle(centre: Vector3, cote: number, niveau, parent)
	local x = 0
	local ancien = parent:FindFirstChild("Salle")
	if ancien then
		ancien:Destroy()
	end
	local f = Instance.new("Folder")
	f.Name = "Salle"
	local c = Config.TailleEntrainement / 2
	local palier = math.min(math.floor(niveau / 5) + 1, #TEINTES_SALLE)
	local teinte = TEINTES_SALLE[palier]
	-- dalles de salle de sport en damier
	for i = 0, 3 do
		for j = 0, 3 do
			local l = c / 2
			deco("Dalle", Vector3.new(l - 0.1, 0.08, l - 0.1), CFrame.new(x - c + l * (i + 0.5), SOL + 0.04, -c + l * (j + 0.5)), if (i + j) % 2 == 0 then teinte else teinte:Lerp(rgb(20, 20, 30), 0.35), f, M.Fabric)
		end
	end
	-- cercle central où dribbler
	deco("Cercle", Vector3.new(0.1, 9, 9), CFrame.new(x, SOL + 0.09, 0) * DEBOUT, BLANC, f, nil, CYLINDRE)
	deco("Cercle", Vector3.new(0.12, 8.2, 8.2), CFrame.new(x, SOL + 0.1, 0) * DEBOUT, teinte:Lerp(BLANC, 0.15), f, nil, CYLINDRE)
	-- mur du fond avec miroirs et titre, côté extérieur
	part("Mur", Vector3.new(1, 11, c * 2), CFrame.new(x + c - 0.5, SOL + 5.5, 0), teinte:Lerp(BLANC, 0.55), f)
	for i = -1, 1 do
		part("Miroir", Vector3.new(0.2, 6, 5.6), CFrame.new(x + c - 1.1, SOL + 4.2, i * 6.6), rgb(175, 215, 235), f, M.Glass).Reflectance = 0.25
	end
	local bandeau = part("Bandeau", Vector3.new(0.5, 2.6, c * 2 - 2), CFrame.new(x + c - 1.2, SOL + 9.2, 0), teinte:Lerp(rgb(30, 20, 70), 0.55), f)
	ecrireSur(bandeau, Enum.NormalId.Left, `SALLE HUSS  NIV. {niveau}`, teinte:Lerp(BLANC, 0.5))
	-- râtelier de ballons
	part("Ratelier", Vector3.new(7, 0.3, 1.6), CFrame.new(x - 5, SOL + 1.2, c - 1.4), rgb(60, 62, 78), f, M.Metal)
	part("Ratelier", Vector3.new(7, 0.3, 1.6), CFrame.new(x - 5, SOL + 3, c - 1.4), rgb(60, 62, 78), f, M.Metal)
	for i = 0, 7 do
		deco("Ballon", Vector3.one * 1.5, CFrame.new(x - 7.6 + (i % 4) * 1.75, SOL + (if i < 4 then 2.1 else 3.9), c - 1.4), rgb(255, 125, 30), f, nil, BOULE)
	end
	-- haltères : une paire de plus à chaque niveau
	for i = 1, math.min(niveau + 1, 6) do
		local px, pz, r = x - 8 + i * 2.6, -c + 1.6, 0.9 + i * 0.13
		deco("Barre", Vector3.new(2, 0.3, 0.3), CFrame.new(px, SOL + r / 2 + 0.1, pz) * CFrame.Angles(0, math.pi / 2, 0), rgb(190, 195, 205), f, M.Metal, CYLINDRE)
		for _, s in { -1, 1 } do
			deco("Poids", Vector3.new(0.5, r, r), CFrame.new(px, SOL + r / 2 + 0.1, pz + s * 0.9) * CFrame.Angles(0, math.pi / 2, 0), teinte, f, M.Metal, CYLINDRE)
		end
	end
	if niveau >= 2 then -- sac de frappe
		part("Potence", Vector3.new(0.5, 9, 0.5), CFrame.new(x + 7.5, SOL + 4.5, c - 1.5), rgb(60, 62, 78), f, M.Metal)
		part("Potence", Vector3.new(0.5, 0.5, 4), CFrame.new(x + 7.5, SOL + 9, c - 3.2), rgb(60, 62, 78), f, M.Metal)
		deco("Sac", Vector3.new(4.6, 2, 2), CFrame.new(x + 7.5, SOL + 5.4, c - 4.8) * DEBOUT, rgb(190, 45, 45), f, M.Leather, CYLINDRE)
	end
	if niveau >= 4 then -- banc de musculation
		part("BancMuscu", Vector3.new(2, 0.6, 5), CFrame.new(x + 6.5, SOL + 1.6, -c + 4.5), rgb(30, 30, 38), f, M.Leather)
		deco("Barre", Vector3.new(8, 0.3, 0.3), CFrame.new(x + 6.5, SOL + 3.8, -c + 3), rgb(200, 205, 215), f, M.Metal, CYLINDRE)
		for _, s in { -1, 1 } do
			deco("Poids", Vector3.new(0.7, 3, 3), CFrame.new(x + 6.5 + s * 3.4, SOL + 3.8, -c + 3), teinte, f, M.Metal, CYLINDRE)
		end
	end
	if niveau >= 6 then -- arches de néons
		for _, z in { -c + 0.4, c - 0.4 } do
			for _, s in { -1, 1 } do
				deco("Neon", Vector3.new(0.5, 12, 0.5), CFrame.new(x + s * (c - 0.4), SOL + 6, z), teinte:Lerp(BLANC, 0.25), f, M.Neon)
			end
			deco("Neon", Vector3.new(c * 2 - 0.4, 0.5, 0.5), CFrame.new(x, SOL + 12, z), teinte:Lerp(BLANC, 0.25), f, M.Neon)
		end
	end
	if niveau >= 9 then -- trophée doré
		deco("Trophee", Vector3.new(3, 2.4, 2.4), CFrame.new(x + c - 3, SOL + 2.5, -c + 2) * DEBOUT, rgb(255, 200, 50), f, M.Foil, CYLINDRE)
		deco("Trophee", Vector3.one * 2.6, CFrame.new(x + c - 3, SOL + 5, -c + 2), rgb(255, 200, 50), f, M.Foil, BOULE)
	end
	placer(f, CFrame.new(centre) * CFrame.Angles(0, if cote == 1 then 0 else math.pi, 0))
	f.Parent = parent
end

-- ===== STADE : du banc en bois à la grande salle =====
Monde.NomsStade = { [0] = "Banc de quartier", "Banc du club", "Petit gymnase", "Salle pro", "Grande arena", "Stade légendaire" }

local function spectateur(pos, regard, h, f)
	local cf = CFrame.lookAt(pos, pos + regard)
	local maillot = ({ rgb(230, 60, 60), rgb(60, 120, 240), rgb(255, 200, 50), rgb(80, 200, 120), rgb(240, 240, 245), rgb(160, 80, 220) })[h:NextInteger(1, 6)]
	local peau = ({ rgb(255, 215, 180), rgb(210, 160, 115), rgb(140, 95, 65), rgb(95, 65, 45) })[h:NextInteger(1, 4)]
	deco("Public", Vector3.new(1.3, 1.6, 0.9), cf * CFrame.new(0, 0.8, 0), maillot, f)
	deco("Public", Vector3.one * 1.15, cf * CFrame.new(0, 2.1, 0), peau, f, nil, BOULE)
	if h:NextNumber() < 0.4 then
		for _, s in { -1, 1 } do
			deco("Public", Vector3.new(0.35, 1.5, 0.35), cf * CFrame.new(s * 0.8, 2.1, 0) * CFrame.Angles(0, 0, -s * 0.3), peau, f)
		end
	end
end

-- gradins : rangées qui montent. origine = bas du premier rang, recul = vers l'arrière
local function gradins(origine, recul, longueur, rangs, couleur, h, f)
	local le_long = recul:Cross(Vector3.yAxis)
	for r = 0, rangs - 1 do
		local centre = origine + recul * (r * 2.4 + 1.2)
		local haut = 1.4 + r * 1.5
		part("Gradin", Vector3.new(longueur, haut, 2.4), CFrame.lookAt(centre + Vector3.new(0, haut / 2, 0), centre + Vector3.new(0, haut / 2, 0) + recul), couleur:Lerp(rgb(25, 25, 35), 0.35 + (r % 2) * 0.15), f)
		for p = -longueur / 2 + 1.2, longueur / 2 - 1.2, 2.1 do
			if h:NextNumber() < 0.82 then
				spectateur(centre + le_long * p + Vector3.new(0, haut, 0), -recul, h, f)
			end
		end
	end
end

-- Le banc regarde vers +X du repère, les gradins montent derrière
function Monde.Stade(repere: CFrame, niveau, parent, nom)
	local ancien = parent:FindFirstChild("Stade")
	if ancien then
		ancien:Destroy()
	end
	local f = Instance.new("Folder")
	f.Name = "Stade"
	local h = Random.new(11)
	local places = Config.Places(niveau)
	local long = places * 2.4 + 1
	local OR, BLEU = rgb(255, 200, 60), rgb(45, 85, 190)
	local assise = if niveau == 0 then rgb(130, 85, 50) elseif niveau >= 5 then OR elseif niveau >= 3 then rgb(190, 40, 50) else BLEU
	local matiere = if niveau == 0 then M.Wood elseif niveau >= 5 then M.Foil else M.Leather
	local tapis = part("ZoneBanc", Vector3.new(9, 0.5, 21), CFrame.new(0, SOL - 0.2, 0), if niveau == 0 then rgb(95, 100, 110) elseif niveau >= 4 then rgb(150, 25, 40) else rgb(50, 60, 95), f, if niveau == 0 then M.Concrete else M.Fabric)
	if niveau == 0 then
		part("Banc", Vector3.new(2.4, 0.4, long), CFrame.new(-2, SOL + 1, 0), assise, f, matiere)
		for _, s in { -1, 1 } do
			part("Pied", Vector3.new(2, 1, 0.5), CFrame.new(-2, SOL + 0.5, s * (long / 2 - 1)), rgb(60, 60, 70), f)
		end
	else
		for i = 1, places do -- un vrai siège par supporter
			local z = (i - (places + 1) / 2) * 2.4
			part("Siege", Vector3.new(2.4, 0.7, 2.1), CFrame.new(-2, SOL + 0.85, z), assise, f, matiere)
			part("Dossier", Vector3.new(0.6, 3, 2.1), CFrame.new(-3.4, SOL + 2.4, z), assise, f, matiere)
			part("Pied", Vector3.new(1.2, 0.6, 1.2), CFrame.new(-2, SOL + 0.3, z), rgb(45, 45, 58), f, M.Metal)
		end
	end
	local couleurStade = if niveau >= 5 then rgb(120, 40, 160) elseif niveau >= 4 then rgb(170, 35, 50) else BLEU
	local rangs = ({ [0] = 0, 1, 2, 4, 6, 7 })[niveau]
	if rangs > 0 then
		gradins(Vector3.new(-5.5, SOL - 0.5, 0), Vector3.new(-1, 0, 0), 20, rangs, couleurStade, h, f)
	end
	local fond, sommet = -5.5 - rangs * 2.4 - 1, SOL + 2 + rangs * 1.5
	if niveau >= 3 then -- mur du fond et fanions
		part("MurStade", Vector3.new(1, sommet + 5, 21), CFrame.new(fond, (sommet + 5) / 2, 0), couleurStade:Lerp(rgb(20, 20, 30), 0.5), f, M.Concrete)
		for i = -2, 2 do
			local fanion = deco("Fanion", Vector3.new(0.2, 4, 3), CFrame.new(fond + 0.7, sommet + 2.4, i * 4), if i % 2 == 0 then OR else couleurStade, f, M.Fabric)
			ecrireSur(fanion, Enum.NormalId.Right, "HUSS", BLANC)
		end
	end
	if niveau >= 4 then -- projecteurs
		for _, z in { -11, 11 } do
			part("Mat", Vector3.new(1, 24, 1), CFrame.new(fond + 1, SOL + 12, z), rgb(70, 72, 90), f, M.Metal)
			local cadre = CFrame.lookAt(Vector3.new(fond + 1, SOL + 25, z), Vector3.new(14, 0, 0))
			part("Projecteur", Vector3.new(6, 4, 1), cadre, rgb(40, 42, 55), f)
			for i = 0, 5 do
				deco("Ampoule", Vector3.new(1.5, 1.5, 0.4), cadre * CFrame.new(-1.9 + (i % 3) * 1.9, if i < 3 then 0.9 else -0.9, -0.6), rgb(255, 250, 225), f, M.Neon)
			end
		end
	end
	if niveau >= 5 then -- écran géant et contour lumineux
		local ecran = part("EcranGeant", Vector3.new(1.2, 8, 20), CFrame.new(fond, sommet + 10.5, 0), rgb(20, 20, 32), f)
		part("Contour", Vector3.new(1, 9.2, 21.2), CFrame.new(fond - 0.4, sommet + 10.5, 0), OR, f, M.Neon)
		ecrireSur(ecran, Enum.NormalId.Right, "HUSS ARENA", OR)
		for _, z in { -10.4, 10.4 } do
			deco("Neon", Vector3.new(rangs * 2.4 + 2, 0.5, 0.5), CFrame.new(fond / 2 - 2.5, sommet / 2 + 1, z) * CFrame.Angles(0, 0, -0.56), rgb(190, 90, 255), f, M.Neon)
		end
	end
	Monde.Panneau(tapis, if nom then `SUPPORTERS DE {string.upper(nom)}` else "SUPPORTERS", rgb(120, 255, 150), 8, 14)
	placer(f, repere)
	f.Parent = parent
end

-- ===== BOUTIQUE DE BALLES derrière le terrain =====
function Monde.Boutique(centre: Vector3, balles, parent)
	local f = Instance.new("Folder")
	f.Name = "Boutique"
	local cf = CFrame.new(centre) -- elle regarde le terrain (-Z)
	part("Sol", Vector3.new(30, 0.3, 16), cf * CFrame.new(0, SOL - 0.4, 0), rgb(120, 60, 40), f, M.WoodPlanks)
	part("Comptoir", Vector3.new(26, 3.4, 2.6), cf * CFrame.new(0, SOL + 1.6, -4), rgb(200, 110, 50), f, M.WoodPlanks)
	part("Plateau", Vector3.new(27, 0.5, 3.4), cf * CFrame.new(0, SOL + 3.5, -4), rgb(255, 235, 200), f, M.Marble)
	part("MurBoutique", Vector3.new(28, 13, 1), cf * CFrame.new(0, SOL + 6.5, 7), rgb(255, 226, 190), f)
	for _, s in { -1, 1 } do
		part("Pilier", Vector3.new(1.2, 13, 1.2), cf * CFrame.new(s * 14, SOL + 6.5, -5), rgb(235, 235, 240), f)
	end
	for i = 0, 9 do -- auvent rayé
		part("Auvent", Vector3.new(3, 0.5, 8), cf * CFrame.new(-13.5 + i * 3, SOL + 12.2, -4.4) * CFrame.Angles(-0.35, 0, 0), if i % 2 == 0 then rgb(255, 120, 40) else BLANC, f, M.Fabric)
	end
	local enseigne = part("Enseigne", Vector3.new(24, 5, 1), cf * CFrame.new(0, SOL + 16.5, -5), rgb(112, 52, 150), f)
	part("CadreEnseigne", Vector3.new(25, 6, 0.8), cf * CFrame.new(0, SOL + 16.5, -4.8), rgb(255, 150, 50), f, M.Neon)
	ecrireSur(enseigne, Enum.NormalId.Front, "BALLES & CO", rgb(255, 220, 120))
	for i, b in balles do -- toutes les balles du jeu sur les étagères
		local rang, col = math.floor((i - 1) / 10), (i - 1) % 10
		if col == 0 then
			part("Etagere", Vector3.new(27, 0.3, 2.4), cf * CFrame.new(0, SOL + 4.2 + rang * 3.4, 5.4), rgb(255, 235, 200), f, M.Wood)
		end
		deco("Balle", Vector3.one * 2.1, cf * CFrame.new(-12 + col * 2.66, SOL + 5.4 + rang * 3.4, 5.2), b.couleur, f, b.matiere, BOULE)
	end
	f.Parent = parent
end

-- Le décor commun à tous les joueurs : terrain, couloir et boutique
function Monde.Construire(balles)
	local commun = Instance.new("Model")
	commun.Name = "MondeCommun"
	creerCouloir(0, commun)
	creerTerrain(0, commun)
	Monde.Boutique(Config.Stand, balles, commun)
	commun.Parent = workspace
end

return Monde
