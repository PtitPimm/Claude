-- L'ALLÉE DES PERSONNAGES : les 40, alignés derrière la boutique, 20 de chaque côté, classés par zone
local Workspace = game:GetService("Workspace")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local function charger(nom)
	return require(script.Parent:FindFirstChild(nom) or ReplicatedStorage:WaitForChild(nom)) :: any
end
local Config, Bonshommes = charger("Config"), charger("Bonshommes")

local Galerie = {}
Galerie.Debut = 62 -- distance derrière la zone de tir
Galerie.Ecart = 5.1 -- entre deux personnages
Galerie.EntreZones = 1.6
Galerie.Cote = 9.5 -- distance au milieu de l'allée
local SOL = 0.5 -- dessus de la place

local function bloc(taille, cf, couleur, parent, neon)
	local p = Instance.new("Part")
	p.Anchored, p.Size, p.CFrame, p.Color = true, taille, cf, couleur
	p.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function etiquette(support, haut, lignes, largeur, distance)
	local g = Instance.new("BillboardGui")
	g.Size = UDim2.fromScale(largeur, #lignes * 0.75)
	g.StudsOffsetWorldSpace = Vector3.new(0, haut, 0)
	g.MaxDistance = distance
	g.Adornee = support
	for i, l in lignes do
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1
		t.Position, t.Size = UDim2.fromScale(0, (i - 1) / #lignes), UDim2.fromScale(1, 1 / #lignes)
		t.Font, t.TextScaled = Enum.Font.FredokaOne, true
		t.Text, t.TextColor3 = l[1], l[2]
		local c = Instance.new("UIStroke")
		c.Color, c.Thickness = Color3.fromRGB(26, 20, 52), 2
		c.Parent = t
		t.Parent = g
	end
	g.Parent = support
end

function Galerie.Creer()
	-- on laisse le serveur ranger les modèles 3D importés
	ReplicatedStorage:WaitForChild("Modeles", 15)
	local dossier = Instance.new("Folder")
	dossier.Name = "AlleeDesPersonnages"
	local tous = {}
	local z = Galerie.Debut
	for _, zone in Config.Zones do
		local n, debut = 0, z
		for _, b in Bonshommes.Liste do
			if b.zone == zone.nom then
				local cote = if n % 2 == 0 then -1 else 1
				local pz = debut + math.floor(n / 2) * Galerie.Ecart
				n += 1
				local rarete = Bonshommes.Raretes[b.rarete]
				local socle = bloc(Vector3.new(4.6, 1, 4.6), CFrame.new(cote * Galerie.Cote, SOL + 0.5, pz), zone.couleur:Lerp(Color3.new(1, 1, 1), 0.25), dossier)
				bloc(Vector3.new(4.9, 0.3, 4.9), CFrame.new(cote * Galerie.Cote, SOL + 0.3, pz), rarete.couleur, dossier, true)
				local m = Bonshommes.Construire(Bonshommes.Trouver(b.nom))
				local pose = CFrame.lookAt(Vector3.new(cote * Galerie.Cote, SOL + 1, pz), Vector3.new(0, SOL + 1, pz))
				m:PivotTo(pose)
				m.Parent = dossier
				etiquette(socle, 6.6, { { b.nom, Color3.new(1, 1, 1) }, { rarete.titre, rarete.couleur } }, 5, 55)
				table.insert(tous, { m = m, position = pose.Position, decalage = #tous * 0.31 })
			end
		end
		z = debut + math.ceil(n / 2) * Galerie.Ecart + Galerie.EntreZones
	end
	local entree = bloc(Vector3.new(1, 1, 1), CFrame.new(0, SOL + 0.5, Galerie.Debut - 5), Color3.new(), dossier)
	entree.Transparency, entree.CanCollide = 1, false
	etiquette(entree, 9, { { "ALLÉE DES PERSONNAGES", Color3.fromRGB(255, 214, 90) } }, 16, 140)
	dossier.Parent = Workspace
	-- ils s'animent quand on est près : ils respirent, et dansent si on passe devant
	RunService.Heartbeat:Connect(function()
		local oeil = Workspace.CurrentCamera.CFrame.Position
		local t = os.clock()
		for _, p in tous do
			local d = (p.position - oeil).Magnitude
			if d < 90 then
				Bonshommes.Animer(p.m, if d < 22 then "danse" else "repos", t + p.decalage)
			end
		end
	end)
	return #tous
end

return Galerie
