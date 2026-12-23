-- Script dans ServerScriptService : c'est le serveur qui décide de tout
-- (force, paniers, pièces, achats). Les joueurs ne peuvent pas tricher
-- en modifiant leur propre jeu.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local DataStoreService = game:GetService("DataStoreService")
local Config = require(ReplicatedStorage:WaitForChild("Config"))
local Sauvegarde = require(ServerScriptService:WaitForChild("Sauvegarde"))

-- Échoue si le jeu n'est pas encore publié : on joue alors sans sauvegarde
local magasinOk, magasin = pcall(function()
	return DataStoreService:GetDataStore("Progression_v1")
end)
if not magasinOk then
	warn("[Sauvegarde] désactivée : publie le jeu pour l'activer. " .. tostring(magasin))
end

local tirer = Instance.new("RemoteEvent")
tirer.Name = "Tirer"
tirer.Parent = ReplicatedStorage
local volBalle = Instance.new("RemoteEvent")
volBalle.Name = "VolBalle"
volBalle.Parent = ReplicatedStorage
-- RemoteFunction : le joueur demande, le serveur répond (ok, message)
local boutique = Instance.new("RemoteFunction")
boutique.Name = "Boutique"
boutique.Parent = ReplicatedStorage

local function creerPart(nom, taille, cframe, couleur, parent)
	local p = Instance.new("Part")
	p.Name = nom
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = taille
	p.CFrame = cframe
	p.Color = couleur
	p.Parent = parent
	return p
end

-- ===== DÉCOR : une bande de sol par zone =====
local decor = Instance.new("Folder")
decor.Name = "Decor"
decor.Parent = workspace

local debut = -60
for i, zone in Config.Zones do
	local fin = if i == #Config.Zones
		then Config.Distance(Config.NiveauMax) + 200
		else (Config.Distance(zone.dernierNiveau) + Config.Distance(zone.dernierNiveau + 1)) / 2
	local z = debut
	while z < fin do -- une Part ne peut pas dépasser 2048 studs
		local longueur = math.min(1000, fin - z)
		creerPart(zone.nom, Vector3.new(1000, 4, longueur), CFrame.new(0, -2, -(z + longueur / 2)), zone.couleur, decor)
		z += longueur
	end
	debut = fin
end

-- ===== PANIER =====
local function creerPanier(nom)
	local m = Instance.new("Model")
	m.Name = nom
	local centre = creerPart("Centre", Vector3.new(1, 1, 1), CFrame.new(), Color3.new(1, 1, 1), m)
	centre.Transparency = 1
	centre.CanCollide = false
	creerPart("Planche", Vector3.new(10, 7, 0.6), CFrame.new(0, 2.5, -3.6), Color3.new(1, 1, 1), m)
	creerPart("Carre", Vector3.new(4, 3, 0.7), CFrame.new(0, 2, -3.5), Color3.fromRGB(230, 60, 50), m)
	for i = 1, 16 do
		local a = i / 16 * math.pi * 2
		local cf = CFrame.Angles(0, a, 0) * CFrame.new(0, 0, 3)
		creerPart("Anneau", Vector3.new(1.3, 0.4, 0.4), cf, Color3.fromRGB(255, 110, 20), m).CanCollide = false
	end
	m.PrimaryPart = centre

	local panneau = Instance.new("BillboardGui")
	panneau.Name = "Panneau"
	panneau.Size = UDim2.fromOffset(200, 50)
	panneau.StudsOffsetWorldSpace = Vector3.new(0, 10, 0)
	panneau.AlwaysOnTop = true
	panneau.MaxDistance = math.huge
	panneau.Adornee = centre
	local texte = Instance.new("TextLabel")
	texte.Name = "Texte"
	texte.Size = UDim2.fromScale(1, 1)
	texte.BackgroundTransparency = 1
	texte.Font = Enum.Font.FredokaOne
	texte.TextSize = 22
	texte.TextColor3 = Color3.new(1, 1, 1)
	texte.TextStrokeTransparency = 0
	texte.Parent = panneau
	panneau.Parent = centre
	m.Parent = workspace
	return m
end

-- ===== TRIBUNE : deux marches où s'installent les fans =====
-- (les fans eux-mêmes sont dessinés par chaque joueur, voir le script Client)
local function creerTribune(nom, x)
	local t = Instance.new("Folder")
	t.Name = nom
	local bois = Color3.fromRGB(110, 75, 55)
	creerPart("Marche1", Vector3.new(6, 2, 16), CFrame.new(x + 13, 1, 2), bois, t).Material = Enum.Material.WoodPlanks
	creerPart("Marche2", Vector3.new(6, 4, 16), CFrame.new(x + 19, 2, 2), bois:Lerp(Color3.new(0, 0, 0), 0.15), t).Material =
		Enum.Material.WoodPlanks
	t.Parent = workspace
	return t
end

local donnees = {} -- [joueur] = { place, x, panier, poteau, spawn, tribune, enTir, charge, pret, balles, fans, ... }
local placesPrises = {}

local function centrePanier(d, niveau)
	return Vector3.new(d.x, Config.HauteurPanier(niveau), -Config.Distance(niveau))
end

local function placerPanier(joueur)
	local d = donnees[joueur]
	local niveau = joueur:GetAttribute("Niveau")
	local distance = Config.Distance(niveau)
	local echelle = 1 + distance / 600 -- plus gros au loin pour rester visible
	local c = centrePanier(d, niveau)
	d.panier:ScaleTo(echelle)
	d.panier:PivotTo(CFrame.new(c))
	d.poteau.Size = Vector3.new(echelle, c.Y, echelle)
	d.poteau.CFrame = CFrame.new(c.X, c.Y / 2, c.Z - 4.4 * echelle)
	local panneau = d.panier.PrimaryPart.Panneau
	panneau.StudsOffsetWorldSpace = Vector3.new(0, 9 * echelle, 0)
	panneau.Texte.Text = `{joueur.DisplayName} • {math.floor(distance)} studs`
end

-- ===== PIÈCES, BALLES ET FANS =====
local function pieces(d)
	return d.piecesGagnees - d.piecesDepensees
end

-- Bonus de force donné par tous les fans possédés (0.25 = +25 %)
local function bonusFans(d)
	local total = 0
	for id in d.fans do
		local fan = Config.Trouver(Config.Fans, id)
		if fan then
			total += fan.bonus
		end
	end
	return total
end

-- Copie les données du serveur dans des attributs : les attributs d'un
-- joueur sont visibles par tous les clients (pour l'affichage seulement).
local function publier(joueur, d)
	joueur:SetAttribute("Pieces", pieces(d))
	joueur:SetAttribute("Balles", Config.VersTexte(d.balles))
	joueur:SetAttribute("Fans", Config.VersTexte(d.fans))
	joueur:SetAttribute("BonusFans", bonusFans(d))
end

-- ===== SAUVEGARDE =====
local enregistrementsEnCours = 0

local function enregistrer(joueur, d)
	-- si le chargement a échoué, on n'écrit rien pour ne pas abîmer la vraie sauvegarde
	if not d.charge then
		return
	end
	enregistrementsEnCours += 1
	local ok = Sauvegarde.Enregistrer(magasin, "joueur_" .. joueur.UserId, {
		Force = joueur:GetAttribute("Force"),
		Niveau = joueur:GetAttribute("Niveau"),
		Paniers = joueur:GetAttribute("Paniers"),
		PiecesGagnees = d.piecesGagnees,
		PiecesDepensees = d.piecesDepensees,
		Balles = d.balles,
		Fans = d.fans,
		BalleEquipee = joueur:GetAttribute("Balle"),
	})
	enregistrementsEnCours -= 1
	joueur:SetAttribute("Sauvegarde", if ok then "ok" else "erreur")
end

-- Après un achat on sauvegarde vite, mais au plus une fois toutes les 6 s
-- (Roblox limite le nombre d'écritures par minute)
local function sauvegarderBientot(joueur, d)
	if d.sauvegardePrevue then
		return
	end
	d.sauvegardePrevue = true
	task.delay(6, function()
		d.sauvegardePrevue = false
		if donnees[joueur] == d then
			enregistrer(joueur, d)
		end
	end)
end

local function charger(joueur, d)
	local ok, sauvegarde = false, nil
	if magasinOk then
		ok, sauvegarde = Sauvegarde.Charger(magasin, "joueur_" .. joueur.UserId)
	end
	if donnees[joueur] ~= d then
		return -- parti pendant le chargement
	end
	if type(sauvegarde) == "table" then
		joueur:SetAttribute("Force", tonumber(sauvegarde.Force) or 0)
		joueur:SetAttribute("Niveau", math.clamp(tonumber(sauvegarde.Niveau) or 1, 1, Config.NiveauMax))
		joueur:SetAttribute("Paniers", tonumber(sauvegarde.Paniers) or 0)
		d.piecesGagnees = tonumber(sauvegarde.PiecesGagnees) or 0
		d.piecesDepensees = tonumber(sauvegarde.PiecesDepensees) or 0
		for _, id in (if type(sauvegarde.Balles) == "table" then sauvegarde.Balles else {}) do
			if Config.Trouver(Config.Balles, id) then
				d.balles[id] = true
			end
		end
		for _, id in (if type(sauvegarde.Fans) == "table" then sauvegarde.Fans else {}) do
			if Config.Trouver(Config.Fans, id) then
				d.fans[id] = true
			end
		end
		if d.balles[sauvegarde.BalleEquipee] then
			joueur:SetAttribute("Balle", sauvegarde.BalleEquipee)
		end
	end
	d.charge = ok
	d.pret = true
	d.enTir = false
	publier(joueur, d)
	joueur:SetAttribute("Sauvegarde", if ok then "ok" else "erreur")
end

local function arriveeJoueur(joueur)
	if donnees[joueur] then
		return
	end
	local place = 1
	while placesPrises[place] do
		place += 1
	end
	placesPrises[place] = true
	-- places réparties au centre : 0, 1, -1, 2, -2...
	local rang = math.floor(place / 2) * (if place % 2 == 0 then 1 else -1)
	local x = rang * Config.EcartTerrains

	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "Terrain_" .. joueur.Name
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Duration = 0
	spawn.Size = Vector3.new(24, 1, 24)
	spawn.CFrame = CFrame.new(x, 0.5, 0)
	spawn.Color = Color3.fromRGB(225, 160, 90)
	spawn.Material = Enum.Material.WoodPlanks
	spawn.Parent = workspace

	donnees[joueur] = {
		place = place,
		x = x,
		spawn = spawn,
		panier = creerPanier("Panier_" .. joueur.Name),
		poteau = creerPart("Poteau", Vector3.one, CFrame.new(), Color3.fromRGB(70, 70, 80), workspace),
		tribune = creerTribune("Tribune_" .. joueur.Name, x),
		enTir = true, -- pas de tir avant la fin du chargement
		charge = false,
		pret = false,
		piecesGagnees = 0,
		piecesDepensees = 0,
		balles = { classique = true },
		fans = {},
	}
	local d = donnees[joueur]
	joueur:SetAttribute("Force", 0)
	joueur:SetAttribute("Niveau", 1)
	joueur:SetAttribute("Paniers", 0)
	joueur:SetAttribute("Balle", "classique")
	joueur:SetAttribute("TerrainX", x) -- les clients en ont besoin pour placer les fans
	publier(joueur, d)

	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"
	for _, nom in { "Force", "Niveau", "Paniers" } do
		local v = Instance.new("NumberValue")
		v.Name = nom
		v.Value = joueur:GetAttribute(nom)
		joueur:GetAttributeChangedSignal(nom):Connect(function()
			v.Value = joueur:GetAttribute(nom)
		end)
		v.Parent = stats
	end
	stats.Parent = joueur

	placerPanier(joueur)
	joueur.RespawnLocation = spawn

	local function placerPerso(perso)
		perso:WaitForChild("HumanoidRootPart", 10)
		task.wait(0.2)
		if perso.Parent and donnees[joueur] then
			perso:PivotTo(CFrame.new(x, 5, 0))
		end
	end
	joueur.CharacterAdded:Connect(placerPerso)
	if joueur.Character then
		task.spawn(placerPerso, joueur.Character)
	end

	charger(joueur, d)
	if donnees[joueur] ~= d then
		return
	end
	placerPanier(joueur)

	-- LA BOUCLE AFK : chaque « us » donne de la force (+ le bonus des fans)
	while joueur.Parent == Players do
		task.wait(Config.TempsEntreUs)
		if joueur.Parent == Players then
			local gain = Config.GainParUs(joueur:GetAttribute("Niveau")) * (1 + bonusFans(d))
			joueur:SetAttribute("Force", joueur:GetAttribute("Force") + math.max(1, math.floor(gain + 0.5)))
		end
	end
end

Players.PlayerAdded:Connect(arriveeJoueur)
for _, joueur in Players:GetPlayers() do
	task.spawn(arriveeJoueur, joueur)
end

Players.PlayerRemoving:Connect(function(joueur)
	local d = donnees[joueur]
	if d then
		donnees[joueur] = nil
		placesPrises[d.place] = nil
		d.panier:Destroy()
		d.poteau:Destroy()
		d.spawn:Destroy()
		d.tribune:Destroy()
		enregistrer(joueur, d)
	end
end)

-- Sauvegarde automatique régulière
task.spawn(function()
	while true do
		task.wait(Config.TempsEntreSauvegardes)
		for joueur, d in table.clone(donnees) do
			task.spawn(enregistrer, joueur, d)
		end
	end
end)

-- Fermeture du serveur : on sauvegarde tout le monde avant l'arrêt
game:BindToClose(function()
	for joueur, d in table.clone(donnees) do
		task.spawn(enregistrer, joueur, d)
	end
	task.wait(1)
	local limite = os.clock() + 25
	while enregistrementsEnCours > 0 and os.clock() < limite do
		task.wait(0.1)
	end
end)

-- ===== BOUTIQUE : le serveur vérifie tout =====
-- Le client envoie seulement une DEMANDE ; le prix est lu ici, dans Config.
boutique.OnServerInvoke = function(joueur, action, categorie, id)
	local d = donnees[joueur]
	if not d or not d.pret then
		return false, "Chargement en cours..."
	end
	if type(id) ~= "string" then
		return false, "Demande invalide"
	end

	if categorie == "balle" then
		local balle = Config.Trouver(Config.Balles, id)
		if not balle then
			return false, "Balle inconnue"
		end
		if action == "acheter" and not d.balles[id] then
			if pieces(d) < balle.prix then
				return false, "Pas assez de pièces !"
			end
			d.piecesDepensees += balle.prix
			d.balles[id] = true
		end
		if not d.balles[id] then
			return false, "Tu n'as pas cette balle"
		end
		joueur:SetAttribute("Balle", id) -- acheter = équiper tout de suite
		publier(joueur, d)
		sauvegarderBientot(joueur, d)
		return true, `{balle.nom} équipée !`
	elseif categorie == "fan" and action == "acheter" then
		local fan = Config.Trouver(Config.Fans, id)
		if not fan then
			return false, "Fan inconnu"
		end
		if d.fans[id] then
			return false, "Ce fan te suit déjà"
		end
		if pieces(d) < fan.prix then
			return false, "Pas assez de pièces !"
		end
		d.piecesDepensees += fan.prix
		d.fans[id] = true
		publier(joueur, d)
		sauvegarderBientot(joueur, d)
		return true, `{fan.nom} rejoint ta tribune !`
	end
	return false, "Demande invalide"
end

-- ===== TIR : c'est le serveur qui décide si ça rentre =====
tirer.OnServerEvent:Connect(function(joueur, precision)
	local d = donnees[joueur]
	if not d or d.enTir or type(precision) ~= "number" or precision ~= precision then
		return
	end
	local perso = joueur.Character
	local racine = perso and perso:FindFirstChild("HumanoidRootPart")
	if not racine then
		return
	end
	d.enTir = true

	local niveau = joueur:GetAttribute("Niveau")
	local distance = Config.Distance(niveau)
	local portee = Config.Portee(joueur:GetAttribute("Force")) * Config.BonusPrecision(precision)
	local reussi = portee >= distance
	local depart = Vector3.new(d.x, 6, 0)
	local arrivee = if reussi then centrePanier(d, niveau) else Vector3.new(d.x, 1.5, -portee)
	local duree = Config.DureeVol(math.min(portee, distance))
	local gain = if reussi then Config.PiecesParPanier(niveau) else 0

	volBalle:FireAllClients(joueur, depart, arrivee, reussi, duree, math.floor(portee / distance * 100), gain)

	task.delay(duree + 0.8, function()
		if donnees[joueur] ~= d then
			return
		end
		if reussi then
			joueur:SetAttribute("Paniers", joueur:GetAttribute("Paniers") + 1)
			d.piecesGagnees += gain
			publier(joueur, d)
			if niveau < Config.NiveauMax then
				joueur:SetAttribute("Niveau", niveau + 1)
				placerPanier(joueur)
			end
		end
		d.enTir = false
	end)
end)
