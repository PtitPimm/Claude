-- LE STYLE DE CHAQUE ZONE : écriture de la chance, panier et arche d'entrée
local Styles = {}
local rgb = Color3.fromRGB
local M = Enum.Material
local BLANC = Color3.new(1, 1, 1)
local BOULE, CYLINDRE = Enum.PartType.Ball, Enum.PartType.Cylinder
local DEBOUT = CFrame.Angles(0, 0, math.pi / 2)

local function bandes(...)
	local liste, points = { ... }, {}
	for i, c in liste do
		points[i] = ColorSequenceKeypoint.new((i - 1) / (#liste - 1), c)
	end
	return ColorSequence.new(points)
end

Styles.Zones = {
	Jardin = { police = Enum.Font.FredokaOne, degrade = bandes(rgb(230, 255, 150), rgb(90, 215, 70), rgb(35, 140, 45)), contour = rgb(25, 70, 25), epaisseur = 5,
		planche = { rgb(190, 130, 75), M.WoodPlanks, 0 }, carre = rgb(80, 180, 70), anneau = { rgb(70, 160, 60), M.Grass }, filet = rgb(240, 235, 200), poteau = { rgb(120, 80, 45), M.Wood } },
	Toits = { police = Enum.Font.Bangers, degrade = bandes(rgb(255, 235, 120), rgb(255, 90, 160), rgb(170, 60, 255)), contour = rgb(45, 10, 70), epaisseur = 5,
		planche = { rgb(45, 48, 65), M.DiamondPlate, 0 }, carre = rgb(255, 60, 140), anneau = { rgb(255, 60, 140), M.Neon }, filet = rgb(90, 230, 255), poteau = { rgb(60, 62, 75), M.Metal } },
	Montagne = { police = Enum.Font.LuckiestGuy, degrade = bandes(BLANC, rgb(190, 240, 255), rgb(70, 175, 255), rgb(200, 245, 255)), contour = rgb(20, 70, 140), epaisseur = 6, glacons = true,
		planche = { rgb(170, 225, 255), M.Ice, 0.15 }, carre = rgb(60, 150, 255), anneau = { rgb(130, 215, 255), M.Ice }, filet = rgb(225, 245, 255), poteau = { rgb(150, 210, 245), M.Glacier } },
	Nuages = { police = Enum.Font.FredokaOne, degrade = bandes(BLANC, rgb(255, 215, 240), rgb(170, 205, 255)), contour = rgb(100, 120, 220), epaisseur = 5,
		planche = { rgb(250, 250, 255), M.SmoothPlastic, 0 }, carre = rgb(255, 160, 210), anneau = { rgb(255, 215, 90), M.Neon }, filet = BLANC, poteau = { rgb(235, 240, 255), M.SmoothPlastic } },
	Lune = { police = Enum.Font.SciFi, degrade = bandes(rgb(210, 255, 130), rgb(60, 255, 130), rgb(170, 80, 255)), contour = rgb(35, 5, 70), epaisseur = 5,
		planche = { rgb(50, 30, 95), M.SmoothPlastic, 0 }, carre = rgb(90, 255, 140), anneau = { rgb(90, 255, 140), M.Neon }, filet = rgb(200, 120, 255), poteau = { rgb(80, 60, 130), M.Metal } },
}

local function piece(parent, nom, taille, cf, couleur, matiere, forme)
	local p = Instance.new("Part")
	p.Name = nom
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = matiere or M.SmoothPlastic
	if forme then
		p.Shape = forme
	end
	p.Parent = parent
	return p
end

-- Le panier de la zone. Son pivot est au centre de l'anneau, à 14 studs du sol
function Styles.Panier(zone: string): Model
	local s = Styles.Zones[zone]
	local m = Instance.new("Model")
	m.Name = "Panier"
	local centre = piece(m, "Centre", Vector3.one, CFrame.new(), BLANC)
	centre.Transparency = 1
	m.PrimaryPart = centre
	local planche = piece(m, "Planche", Vector3.new(10, 7, 0.6), CFrame.new(0, 2.5, -3.6), s.planche[1], s.planche[2])
	planche.Transparency = s.planche[3]
	-- cadre de visée : quatre barres
	for _, b in { { 0, 3.6, 4, 0.35 }, { 0, 0.9, 4, 0.35 }, { -1.85, 2.25, 0.35, 3 }, { 1.85, 2.25, 0.35, 3 } } do
		piece(m, "Carre", Vector3.new(b[3], b[4], 0.2), CFrame.new(b[1], b[2], -3.25), s.carre, M.Neon)
	end
	for i = 1, 20 do
		piece(m, "Anneau", Vector3.new(1.05, 0.4, 0.4), CFrame.Angles(0, i / 20 * math.pi * 2, 0) * CFrame.new(0, 0, 3), s.anneau[1], s.anneau[2])
	end
	for i = 1, 14 do
		local a = i / 14 * math.pi * 2
		local haut = Vector3.new(math.sin(a) * 2.9, -0.2, math.cos(a) * 2.9)
		local bas = Vector3.new(math.sin(a + 0.35) * 1.7, -3.6, math.cos(a + 0.35) * 1.7)
		piece(m, "Filet", Vector3.new(0.14, 0.14, (haut - bas).Magnitude), CFrame.lookAt((haut + bas) / 2, bas), s.filet).CastShadow = false
	end
	piece(m, "Poteau", Vector3.new(1.1, 16, 1.1), CFrame.new(0, -6, -4.5), s.poteau[1], s.poteau[2])

	if zone == "Jardin" then
		for i = 0, 7 do -- lierre et fleurs sur la planche
			piece(m, "Lierre", Vector3.one * (1 + (i % 3) * 0.3), CFrame.new(-4.9 + i * 1.4, 6, -3.5), rgb(60, 150 + (i % 3) * 20, 60), M.Grass, BOULE)
		end
		for i, c in { rgb(255, 90, 120), rgb(255, 215, 60), rgb(190, 110, 255) } do
			piece(m, "Fleur", Vector3.one * 0.8, CFrame.new(-6 + i * 3, 6.4, -2.9), c, nil, BOULE)
		end
	elseif zone == "Toits" then
		for _, x in { -5.1, 5.1 } do
			piece(m, "Neon", Vector3.new(0.35, 7.4, 0.35), CFrame.new(x, 2.5, -3.5), rgb(90, 230, 255), M.Neon)
		end
		piece(m, "Neon", Vector3.new(10.5, 0.35, 0.35), CFrame.new(0, 6.2, -3.5), rgb(90, 230, 255), M.Neon)
	elseif zone == "Montagne" then
		for i = 0, 9 do -- glaçons sous l'anneau et sous la planche
			local a = i / 10 * math.pi * 2
			local l = 1 + (i * 7 % 5) * 0.35
			piece(m, "Glacon", Vector3.new(0.35, l, 0.35), CFrame.new(math.sin(a) * 3, -0.2 - l / 2, math.cos(a) * 3), rgb(190, 235, 255), M.Ice)
			local l2 = 0.8 + (i * 3 % 4) * 0.5
			piece(m, "Glacon", Vector3.new(0.5, l2, 0.4), CFrame.new(-4.5 + i, -1 - l2 / 2, -3.6), rgb(200, 240, 255), M.Ice)
		end
		for i = 0, 5 do -- neige posée dessus
			piece(m, "Neige", Vector3.one * (1.8 + (i % 2) * 0.5), CFrame.new(-4.4 + i * 1.75, 6, -3.6), BLANC, M.Snow, BOULE)
		end
	elseif zone == "Nuages" then
		for i = 0, 5 do
			piece(m, "Nuage", Vector3.one * (2.4 + (i % 3) * 0.6), CFrame.new(-4.6 + i * 1.85, 6.1 + (i % 2) * 0.4, -3.8), BLANC, nil, BOULE)
			piece(m, "Nuage", Vector3.one * (2.6 + (i % 2) * 0.8), CFrame.new(math.cos(i) * 1.6, -13 + (i % 2) * 0.6, -4.5 + math.sin(i) * 1.6), BLANC, nil, BOULE)
		end
	elseif zone == "Lune" then
		for _, x in { -1, 1 } do
			piece(m, "Antenne", Vector3.new(0.2, 3, 0.2), CFrame.new(x * 4, 7.4, -3.6) * CFrame.Angles(0, 0, -x * 0.35), rgb(200, 205, 220), M.Metal)
			piece(m, "Boule", Vector3.one * 0.9, CFrame.new(x * 4.55, 8.9, -3.6), rgb(90, 255, 140), M.Neon, BOULE)
		end
		piece(m, "Soucoupe", Vector3.new(0.3, 8, 8), CFrame.new(0, -0.45, 0) * DEBOUT, rgb(170, 80, 255), M.ForceField, CYLINDRE)
	end
	return m
end

-- L'ARCHE D'ENTRÉE d'une zone. demi = demi-largeur de la piste
function Styles.Arche(zone: string, x: number, z: number, demi: number, parent)
	local h = Random.new(5)
	local f = Instance.new("Folder")
	f.Name = "Arche"
	local rayon, haut = demi + 7, 40
	local function surArc(k, plus) -- k de 0 (gauche) à 1 (droite)
		local a = math.pi * (1 - k)
		return Vector3.new(x + math.cos(a) * (rayon + (plus or 0)), 1 + math.sin(a) * (haut + (plus or 0)), z)
	end
	local fond
	if zone == "Montagne" then -- une arche taillée dans la glace, prise dans la roche
		for i = 0, 18 do
			local p = surArc(i / 18, h:NextNumber(0, 3))
			local t = h:NextNumber(9, 13)
			piece(f, "Glace", Vector3.new(t, t, 12), CFrame.new(p) * CFrame.Angles(h:NextNumber(-0.3, 0.3), h:NextNumber(-0.5, 0.5), h:NextNumber(0, 3)), rgb(130 + h:NextInteger(0, 40), 205, 250), if i % 3 == 0 then M.Glacier else M.Ice).Transparency = 0.08
			local r = h:NextNumber(12, 17)
			piece(f, "Roche", Vector3.new(r, r, 11), CFrame.new(surArc(i / 18, 11) + Vector3.new(0, 0, -5)) * CFrame.Angles(h:NextNumber(0, 1), h:NextNumber(0, 3), h:NextNumber(0, 3)), rgb(95, 105, 130), M.Slate)
			if i > 2 and i < 16 then
				piece(f, "Neige", Vector3.one * h:NextNumber(10, 14), CFrame.new(surArc(i / 18, 17)), BLANC, M.Snow, BOULE)
				local l = h:NextNumber(3, 9)
				piece(f, "Glacon", Vector3.new(1.3, l, 1.3), CFrame.new(surArc(i / 18, -6) - Vector3.new(0, l / 2, 0)), rgb(205, 240, 255), M.Ice)
			end
		end
		fond = { rgb(110, 190, 245), M.Ice }
	elseif zone == "Toits" then -- deux tours de brique, une passerelle et des néons
		for _, c in { -1, 1 } do
			piece(f, "Tour", Vector3.new(11, 46, 11), CFrame.new(x + c * (demi + 7), 24, z), rgb(165, 80, 65), M.Brick)
			piece(f, "Toit", Vector3.new(13, 2, 13), CFrame.new(x + c * (demi + 7), 48, z), rgb(55, 55, 70))
			for y = 8, 40, 8 do
				piece(f, "Fenetre", Vector3.new(6, 4, 0.4), CFrame.new(x + c * (demi + 7), y, z + 5.6), if h:NextNumber() < 0.7 then rgb(255, 225, 140) else rgb(90, 200, 255), M.Neon)
			end
			piece(f, "Neon", Vector3.new(0.8, 44, 0.8), CFrame.new(x + c * (demi + 1.2), 23, z + 5.8), rgb(255, 60, 140), M.Neon)
		end
		piece(f, "Neon", Vector3.new(demi * 2 + 3, 0.8, 0.8), CFrame.new(x, 45, z + 5.8), rgb(90, 230, 255), M.Neon)
		fond = { rgb(30, 25, 45), M.SmoothPlastic }
	elseif zone == "Nuages" then -- arche de nuages, bordée d'un arc-en-ciel
		for i = 0, 22 do
			piece(f, "Nuage", Vector3.one * h:NextNumber(11, 17), CFrame.new(surArc(i / 22, h:NextNumber(0, 4)) + Vector3.new(0, 0, h:NextNumber(-3, 3))), if i % 5 == 0 then rgb(255, 225, 240) else BLANC, nil, BOULE).CastShadow = false
		end
		fond = nil
	elseif zone == "Lune" then -- cristaux géants penchés l'un vers l'autre
		for i = 0, 12 do
			local k = i / 12
			local c = ({ rgb(170, 80, 255), rgb(90, 255, 140), rgb(255, 90, 220) })[i % 3 + 1]
			local p = surArc(k)
			piece(f, "Cristal", Vector3.new(6, h:NextNumber(16, 24), 6), CFrame.new(p) * CFrame.Angles(0, 0.7, (0.5 - k) * math.pi) * CFrame.Angles(0, 0, h:NextNumber(-0.3, 0.3)), c, if i % 2 == 0 then M.Neon else M.Glass)
		end
		piece(f, "Soucoupe", Vector3.new(4, 34, 34), CFrame.new(x, 70, z) * DEBOUT, rgb(140, 145, 165), M.Metal, CYLINDRE)
		piece(f, "Soucoupe", Vector3.one * 16, CFrame.new(x, 73, z), rgb(90, 255, 140), M.Glass, BOULE).Transparency = 0.3
		fond = { rgb(35, 15, 70), M.SmoothPlastic }
	else
		f:Destroy()
		return
	end
	-- le nom de la zone, dans son écriture
	local plaque = piece(f, "Nom", Vector3.new(40, 11, 2), CFrame.new(x, haut - 1, z + 8), if fond then fond[1] else BLANC, if fond then fond[2] else nil)
	if not fond then
		plaque.Transparency = 1
	end
	local g = Instance.new("SurfaceGui")
	g.Face = Enum.NormalId.Back
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 10 -- un texte ne dépasse jamais 100 pixels : moins de pixels = lettres plus grandes
	g.LightInfluence = 0
	g.Parent = plaque
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(0.94, 0.9)
	t.Position = UDim2.fromScale(0.03, 0.05)
	t.BackgroundTransparency = 1
	t.Text = string.upper(zone)
	t.TextScaled = true
	t.Parent = g
	Styles.Ecrire(t, zone, 6)
	f.Parent = parent
end

-- Donne à un texte l'écriture de la zone (police, dégradé, contour)
function Styles.Ecrire(t: TextLabel, zone: string, epaisseur: number?)
	local s = Styles.Zones[zone]
	t.Font = s.police
	t.TextColor3 = BLANC
	t.TextStrokeTransparency = 1
	local g = t:FindFirstChildOfClass("UIGradient") or Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = s.degrade
	g.Parent = t
	local c = t:FindFirstChildOfClass("UIStroke") or Instance.new("UIStroke")
	c.Thickness = epaisseur or s.epaisseur
	c.Color = s.contour
	c.LineJoinMode = Enum.LineJoinMode.Round
	c.Parent = t
end

return Styles
