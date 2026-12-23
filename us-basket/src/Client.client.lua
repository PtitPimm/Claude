local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Debris = game:GetService("Debris")

local Config = require(ReplicatedStorage:WaitForChild("Config"))
local tirer = ReplicatedStorage:WaitForChild("Tirer")
local volBalle = ReplicatedStorage:WaitForChild("VolBalle")
local boutique = ReplicatedStorage:WaitForChild("Boutique")
local moi = Players.LocalPlayer
local ORANGE = Color3.fromRGB(255, 125, 30)

local function formater(n: number): string
	if n >= 1e6 then
		return string.format("%.1fM", n / 1e6)
	elseif n >= 1e3 then
		return string.format("%.1fK", n / 1e3)
	end
	return tostring(math.floor(n))
end

-- ===== INTERFACE =====
local gui = Instance.new("ScreenGui")
gui.Name = "Interface"
gui.ResetOnSpawn = false
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = moi:WaitForChild("PlayerGui")

local function creerTexte(position, taille, tailleTexte)
	local t = Instance.new("TextLabel")
	t.AnchorPoint = Vector2.new(0.5, 0)
	t.Position = position
	t.Size = taille
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextSize = tailleTexte
	t.TextColor3 = Color3.new(1, 1, 1)
	t.TextStrokeTransparency = 0
	t.Text = ""
	t.Parent = gui
	return t
end

local texteForce = creerTexte(UDim2.new(0.5, 0, 0, 10), UDim2.fromOffset(400, 40), 34)
local texteNiveau = creerTexte(UDim2.new(0.5, 0, 0, 50), UDim2.fromOffset(400, 28), 20)
local texteSauvegarde = creerTexte(UDim2.new(0.5, 0, 0, 108), UDim2.fromOffset(400, 20), 14)
local textePieces = creerTexte(UDim2.new(0.5, 0, 0, 78), UDim2.fromOffset(400, 28), 22)
textePieces.TextColor3 = Color3.fromRGB(255, 220, 80)
local message = creerTexte(UDim2.fromScale(0.5, 0.25), UDim2.fromOffset(500, 60), 42)
message.ZIndex = 10

local jauge = Instance.new("Frame")
jauge.AnchorPoint = Vector2.new(0.5, 1)
jauge.Position = UDim2.new(0.5, 0, 1, -100)
jauge.Size = UDim2.fromOffset(260, 22)
jauge.BackgroundColor3 = Color3.new(1, 1, 1)
jauge.BorderSizePixel = 0
jauge.Parent = gui
local degrade = Instance.new("UIGradient")
degrade.Color = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(230, 50, 50)),
	ColorSequenceKeypoint.new(0.3, Color3.fromRGB(250, 210, 50)),
	ColorSequenceKeypoint.new(0.5, Color3.fromRGB(60, 220, 90)),
	ColorSequenceKeypoint.new(0.7, Color3.fromRGB(250, 210, 50)),
	ColorSequenceKeypoint.new(1, Color3.fromRGB(230, 50, 50)),
})
degrade.Parent = jauge
local curseur = Instance.new("Frame")
curseur.AnchorPoint = Vector2.new(0.5, 0.5)
curseur.Size = UDim2.new(0, 6, 1, 12)
curseur.BackgroundColor3 = Color3.new(0, 0, 0)
curseur.BorderSizePixel = 0
curseur.Parent = jauge

local bouton = Instance.new("TextButton")
bouton.AnchorPoint = Vector2.new(0.5, 1)
bouton.Position = UDim2.new(0.5, 0, 1, -25)
bouton.Size = UDim2.fromOffset(200, 60)
bouton.BackgroundColor3 = ORANGE
bouton.Font = Enum.Font.FredokaOne
bouton.TextSize = 28
bouton.TextColor3 = Color3.new(1, 1, 1)
bouton.Text = "TIRER (E)"
bouton.Parent = gui
local coin = Instance.new("UICorner")
coin.CornerRadius = UDim.new(0, 16)
coin.Parent = bouton

local function rafraichir()
	local force = moi:GetAttribute("Force") or 0
	local niveau = moi:GetAttribute("Niveau") or 1
	local bonus = moi:GetAttribute("BonusFans") or 0
	local gain = math.max(1, math.floor(Config.GainParUs(niveau) * (1 + bonus) + 0.5))
	texteForce.Text = `💪 {formater(force)}  (+{formater(gain)} par us)`
	textePieces.Text = `🪙 {formater(moi:GetAttribute("Pieces") or 0)}  •  Fans +{math.floor(bonus * 100 + 0.5)} %`
	texteNiveau.Text = `{Config.Zone(niveau).nom} • Niveau {niveau} • Panier à {math.floor(Config.Distance(niveau))} • Portée {math.floor(Config.Portee(force))}`
end
moi:GetAttributeChangedSignal("Force"):Connect(rafraichir)
moi:GetAttributeChangedSignal("Niveau"):Connect(rafraichir)
moi:GetAttributeChangedSignal("Pieces"):Connect(rafraichir)
moi:GetAttributeChangedSignal("BonusFans"):Connect(rafraichir)
rafraichir()

local function etatSauvegarde()
	local etat = moi:GetAttribute("Sauvegarde")
	texteSauvegarde.Text = if etat == "ok"
		then "Sauvegarde automatique activée"
		elseif etat == "erreur" then "⚠ Progression non sauvegardée"
		else "Chargement..."
	texteSauvegarde.TextColor3 = if etat == "erreur" then Color3.fromRGB(255, 120, 90) else Color3.new(1, 1, 1)
end
moi:GetAttributeChangedSignal("Sauvegarde"):Connect(etatSauvegarde)
etatSauvegarde()

local numeroMessage = 0
local function afficher(texte, couleur)
	numeroMessage += 1
	local n = numeroMessage
	message.Text = texte
	message.TextColor3 = couleur
	task.delay(1.8, function()
		if n == numeroMessage then
			message.Text = ""
		end
	end)
end

-- ===== « US ! » =====
local secousse = 0

local function direUs(joueur)
	local perso = joueur.Character
	local tete = perso and perso:FindFirstChild("Head")
	if not tete then
		return
	end
	local puissance = math.log10((joueur:GetAttribute("Force") or 0) + 1) -- 0 au début, environ 6 à la fin

	local bulle = Instance.new("BillboardGui")
	bulle.Size = UDim2.fromOffset(200, 100)
	bulle.StudsOffset = Vector3.new(math.random(-15, 15) / 10, 2.5, 0)
	bulle.AlwaysOnTop = true
	bulle.MaxDistance = 200
	bulle.Adornee = tete
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.Text = if puissance >= 4 then "US !!!" else "us"
	t.TextSize = 18 + puissance * 8
	t.TextColor3 = Color3.fromRGB(255, 240, 200):Lerp(Color3.fromRGB(255, 60, 30), math.clamp(puissance / 6, 0, 1))
	t.TextStrokeTransparency = 0
	t.Parent = bulle
	bulle.Parent = tete
	TweenService:Create(bulle, TweenInfo.new(0.7), { StudsOffset = bulle.StudsOffset + Vector3.new(0, 3, 0) }):Play()
	TweenService:Create(t, TweenInfo.new(0.7), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
	Debris:AddItem(bulle, 0.8)

	if Config.SonUs ~= "" then
		local son = Instance.new("Sound")
		son.SoundId = Config.SonUs
		son.PlaybackSpeed = math.clamp(1.4 - puissance * 0.14, 0.5, 1.4) -- de plus en plus grave
		son.Volume = math.clamp(0.3 + puissance * 0.1, 0.3, 1)
		son.Parent = tete
		son:Play()
		Debris:AddItem(son, 4)
	end
	if joueur == moi and puissance >= 3 then
		secousse = (puissance - 2) * 0.06
	end
end

-- ===== BALLE QUI REBONDIT À CÔTÉ DE CHAQUE JOUEUR =====
-- Donne à une balle l'apparence choisie dans la boutique
local function habiller(b, id, enVol)
	b:ClearAllChildren()
	local style = Config.Trouver(Config.Balles, id) or Config.Balles[1]
	local taille = b.Size.X
	b.Color = style.couleur
	b.Material = Enum.Material[style.matiere]

	if style.effet == "feu" then
		local feu = Instance.new("Fire")
		feu.Size = math.clamp(taille * 2, 2, 30)
		feu.Parent = b
	elseif style.effet == "etincelles" then
		local e = Instance.new("Sparkles")
		e.SparkleColor = style.trainee
		e.Parent = b
	elseif style.effet == "fumee" then
		local f = Instance.new("Smoke")
		f.Color = style.couleur
		f.Opacity = 0.2
		f.Size = math.clamp(taille / 4, 0.3, 5)
		f.Parent = b
	end

	if enVol and style.trainee then
		-- une Trail se dessine entre deux points attachés à la balle
		local haut = Instance.new("Attachment")
		haut.Position = Vector3.new(taille / 2, 0, 0)
		haut.Parent = b
		local bas = Instance.new("Attachment")
		bas.Position = Vector3.new(-taille / 2, 0, 0)
		bas.Parent = b
		local trainee = Instance.new("Trail")
		trainee.Attachment0 = haut
		trainee.Attachment1 = bas
		trainee.Color = ColorSequence.new(style.trainee)
		trainee.Transparency = NumberSequence.new(0.2, 1)
		trainee.LightEmission = 0.6
		trainee.FaceCamera = true
		trainee.Lifetime = 0.6
		trainee.Parent = b
	end
end

local function creerBalle(taille, id, enVol)
	local b = Instance.new("Part")
	b.Shape = Enum.PartType.Ball
	b.Size = Vector3.one * taille
	b.Anchored = true
	b.CanCollide = false
	b.CanQuery = false
	b.CanTouch = false
	habiller(b, id, enVol)
	b.Parent = workspace
	return b
end

-- ===== FANS : construits avec de simples Parts, aucun modèle à importer =====
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)
local JAUNE = Color3.fromRGB(255, 205, 50)

-- L'origine du modèle est aux pieds du fan, son visage regarde vers -Z
local function construireFan(fan)
	local m = Instance.new("Model")
	m.Name = fan.nom
	local s = fan.taille
	local fonce = fan.couleur:Lerp(NOIR, 0.25)
	local clair = fan.couleur:Lerp(BLANC, 0.5)

	local function piece(taille, cf, couleur, forme)
		local p = Instance.new("Part")
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.Material = Enum.Material.SmoothPlastic
		p.Shape = forme or Enum.PartType.Block
		p.Size = taille
		p.CFrame = cf
		p.Color = couleur
		p.Parent = m
		return p
	end
	-- Une Part « Ball » reste toujours ronde ; un SpecialMesh permet les ovales
	local function ovale(taille, cf, couleur)
		local p = piece(taille, cf, couleur)
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = p
		return p
	end

	local racine = piece(Vector3.one * 0.2, CFrame.new(), BLANC)
	racine.Transparency = 1
	m.PrimaryPart = racine

	local tete, r -- centre et rayon de la tête, pour placer yeux et accessoire
	if fan.forme == "animal" then
		tete, r = Vector3.new(0, s * 1.05, -s * 0.2), s * 0.38
		ovale(Vector3.new(s, s * 0.9, s), CFrame.new(0, s * 0.45, 0), fan.couleur)
		ovale(Vector3.one * r * 2, CFrame.new(tete), fan.couleur)
		ovale(Vector3.new(r, r * 0.7, r * 0.7), CFrame.new(tete + Vector3.new(0, -r * 0.35, -r * 0.8)), clair)
		for _, cote in { -1, 1 } do
			ovale(Vector3.one * r * 0.6, CFrame.new(tete + Vector3.new(cote * r * 0.7, r * 0.75, 0)), fonce)
			ovale(Vector3.new(s * 0.3, s * 0.2, s * 0.45), CFrame.new(cote * s * 0.28, s * 0.1, -s * 0.35), fonce)
		end
	elseif fan.forme == "oiseau" then
		tete, r = Vector3.new(0, s * 0.6, 0), s * 0.5
		ovale(Vector3.new(s, s * 1.2, s), CFrame.new(tete), fan.couleur)
		ovale(Vector3.new(s * 0.25, s * 0.16, s * 0.35), CFrame.new(0, s * 0.55, -s * 0.55), Color3.fromRGB(255, 150, 30))
		for _, cote in { -1, 1 } do
			ovale(Vector3.new(s * 0.2, s * 0.6, s * 0.5), CFrame.new(cote * s * 0.52, s * 0.55, 0) * CFrame.Angles(0, 0, cote * 0.4), fonce)
		end
	elseif fan.forme == "poisson" then
		tete, r = Vector3.new(0, s * 0.95, -s * 0.45), s * 0.4
		ovale(Vector3.new(s * 0.9, s * 0.9, s * 1.8), CFrame.new(0, s * 0.9, 0), fan.couleur)
		ovale(Vector3.new(s * 0.7, s * 0.6, s * 1.5), CFrame.new(0, s * 0.72, -s * 0.05), BLANC)
		piece(Vector3.new(s * 0.1, s * 0.5, s * 0.35), CFrame.new(0, s * 1.4, 0) * CFrame.Angles(0.5, 0, 0), fonce)
		piece(Vector3.new(s * 0.1, s * 0.8, s * 0.3), CFrame.new(0, s * 0.95, s * 0.9), fonce)
	elseif fan.forme == "pain" then
		tete, r = Vector3.new(0, s * 1.05, 0), s * 0.3
		ovale(Vector3.new(s * 0.65, s * 1.5, s * 0.65), CFrame.new(0, s * 0.75, 0), fan.couleur)
		for i = 0, 2 do
			piece(Vector3.new(s * 0.4, s * 0.06, s * 0.06), CFrame.new(0, s * (0.35 + i * 0.17), -s * 0.3) * CFrame.Angles(0, 0, 0.5), clair)
		end
		for _, cote in { -1, 1 } do -- les gros biceps
			ovale(Vector3.one * s * 0.42, CFrame.new(cote * s * 0.48, s * 0.75, 0), fan.couleur)
			ovale(Vector3.new(s * 0.24, s * 0.5, s * 0.24), CFrame.new(cote * s * 0.62, s * 1.08, 0), fonce)
		end
	else -- legume
		tete, r = Vector3.new(0, s * 0.85, 0), s * 0.42
		ovale(Vector3.new(s * 0.9, s * 1.3, s * 0.9), CFrame.new(0, s * 0.65, 0), fan.couleur)
		for _, cote in { -1, 1 } do
			piece(Vector3.new(s * 0.12, s * 0.5, s * 0.12), CFrame.new(cote * s * 0.52, s * 0.8, 0) * CFrame.Angles(0, 0, -cote * 0.6), fonce)
		end
	end

	-- Yeux
	for _, cote in { -1, 1 } do
		ovale(Vector3.one * r * 0.5, CFrame.new(tete + Vector3.new(cote * r * 0.4, r * 0.25, -r * 0.8)), BLANC)
		ovale(Vector3.one * r * 0.26, CFrame.new(tete + Vector3.new(cote * r * 0.4, r * 0.25, -r * 1.0)), NOIR)
	end

	-- Accessoire
	local function surTete(x, y, z)
		return CFrame.new(tete + Vector3.new(x, y, z) * r)
	end
	local a = fan.accessoire
	if a == "corne" then
		piece(Vector3.new(0.2, 1.1, 0.2) * r, surTete(0, 1.4, -0.3) * CFrame.Angles(-0.3, 0, 0), JAUNE).Material = Enum.Material.Neon
	elseif a == "lunettes" then
		piece(Vector3.new(1.6, 0.45, 0.15) * r, surTete(0, 0.25, -1.15), NOIR)
	elseif a == "couronne" then
		piece(Vector3.new(0.35, 1.1, 1.1) * r, surTete(0, 1.2, 0) * CFrame.Angles(0, 0, math.pi / 2), JAUNE, Enum.PartType.Cylinder)
		for i = 1, 5 do
			local angle = i / 5 * math.pi * 2
			piece(Vector3.new(0.2, 0.4, 0.2) * r, surTete(math.cos(angle) * 0.42, 1.5, math.sin(angle) * 0.42), JAUNE)
		end
	elseif a == "casque" then
		piece(Vector3.new(2.2, 0.15, 0.3) * r, surTete(0, 1.05, 0), NOIR)
		for _, cote in { -1, 1 } do
			piece(Vector3.new(0.15, 1, 0.3) * r, surTete(cote * 1.05, 0.55, 0), NOIR)
			piece(Vector3.new(0.3, 0.8, 0.8) * r, surTete(cote * 1.05, 0, 0), Color3.fromRGB(230, 40, 60), Enum.PartType.Cylinder)
		end
	elseif a == "feuilles" then
		for i = -1, 1 do
			ovale(Vector3.new(0.3, 1.2, 0.3) * r, surTete(i * 0.35, 1.4, 0) * CFrame.Angles(0, 0, -i * 0.5), Color3.fromRGB(60, 180, 70))
		end
	elseif a == "cornes" then
		for _, cote in { -1, 1 } do
			ovale(Vector3.new(0.3, 1, 0.3) * r, surTete(cote * 0.7, 1.15, 0) * CFrame.Angles(0, 0, -cote * 0.5), Color3.fromRGB(245, 235, 210))
		end
	elseif a == "ailes" then
		for _, cote in { -1, 1 } do
			ovale(Vector3.new(s * 0.9, s * 0.5, s * 0.12), CFrame.new(cote * s * 0.75, s * 0.95, s * 0.25) * CFrame.Angles(0, 0, cote * 0.5), fonce)
		end
	end
	return m
end

local tribunes = {} -- [joueur] = { fans = { { modele, base, def } }, humeur, finHumeur }

local function remplirTribune(joueur)
	local tribune = tribunes[joueur]
	local x = joueur:GetAttribute("TerrainX")
	if not tribune or not x then
		return
	end
	for _, f in tribune.fans do
		f.modele:Destroy()
	end
	tribune.fans = {}

	-- les plus rares d'abord (ils sont à la fin de la liste Config.Fans)
	local possedes = Config.DepuisTexte(joueur:GetAttribute("Fans"))
	for i = #Config.Fans, 1, -1 do
		local def = Config.Fans[i]
		local n = #tribune.fans
		if possedes[def.id] and n < Config.FansMax then
			local rang = n // 4 -- 4 fans par marche
			local pos = Vector3.new(x + 13 + rang * 6, 2 + rang * 2, -4 + (n % 4) * 4)
			local base = CFrame.lookAt(pos, Vector3.new(x, pos.Y, -6))
			local modele = construireFan(def)
			modele:PivotTo(base)
			modele.Parent = workspace
			table.insert(tribune.fans, { modele = modele, base = base, def = def })
		end
	end
end

local function humeur(joueur, nom, duree)
	local tribune = tribunes[joueur]
	if tribune then
		tribune.humeur = nom
		tribune.finHumeur = os.clock() + duree
	end
end

local function faireParler(joueur, texte)
	local tribune = tribunes[joueur]
	if not tribune or #tribune.fans == 0 then
		return
	end
	local f = tribune.fans[math.random(#tribune.fans)]
	local bulle = Instance.new("BillboardGui")
	bulle.Size = UDim2.fromOffset(220, 40)
	bulle.StudsOffset = Vector3.new(0, f.def.taille * 2 + 1, 0)
	bulle.AlwaysOnTop = true
	bulle.MaxDistance = 150
	bulle.Adornee = f.modele.PrimaryPart
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextSize = 20
	t.TextColor3 = BLANC
	t.TextStrokeTransparency = 0
	t.Text = texte or f.def.cri
	t.Parent = bulle
	bulle.Parent = f.modele.PrimaryPart
	Debris:AddItem(bulle, 1.6)
end

local function animerFans(joueur, phase)
	local tribune = tribunes[joueur]
	if not tribune then
		return
	end
	local t = os.clock()
	local etat = if t < tribune.finHumeur then tribune.humeur else "normal"
	for i, f in tribune.fans do
		local cf
		if etat == "fete" then
			cf = CFrame.new(0, 2.5 * math.abs(math.sin(t * 7 + i)), 0) * CFrame.Angles(0, t * 8, 0)
		elseif etat == "triste" then
			cf = CFrame.Angles(-0.35, math.sin(t * 5 + i) * 0.3, 0)
		else -- petit saut en rythme avec le « us »
			cf = CFrame.new(0, 0.5 * math.sin(phase * math.pi), 0) * CFrame.Angles(0, 0, math.sin(t * 2 + i) * 0.08)
		end
		f.modele:PivotTo(f.base * cf)
	end
end

local dribbles = {} -- [joueur] = { balle, dernierUs, enVol }
local function suivre(joueur)
	local d = { balle = creerBalle(1.6, joueur:GetAttribute("Balle")), dernierUs = os.clock(), enVol = false }
	dribbles[joueur] = d
	joueur:GetAttributeChangedSignal("Force"):Connect(function()
		d.dernierUs = os.clock()
		direUs(joueur)
		if math.random() < 0.12 then
			faireParler(joueur, "US !")
		end
	end)
	joueur:GetAttributeChangedSignal("Balle"):Connect(function()
		habiller(d.balle, joueur:GetAttribute("Balle"))
	end)

	tribunes[joueur] = { fans = {}, humeur = "normal", finHumeur = 0 }
	local function maj()
		remplirTribune(joueur)
	end
	joueur:GetAttributeChangedSignal("Fans"):Connect(maj)
	joueur:GetAttributeChangedSignal("TerrainX"):Connect(maj)
	maj()
end
Players.PlayerAdded:Connect(suivre)
for _, joueur in Players:GetPlayers() do
	suivre(joueur)
end
Players.PlayerRemoving:Connect(function(joueur)
	if dribbles[joueur] then
		dribbles[joueur].balle:Destroy()
		dribbles[joueur] = nil
	end
	if tribunes[joueur] then
		for _, f in tribunes[joueur].fans do
			f.modele:Destroy()
		end
		tribunes[joueur] = nil
	end
end)

local position = 0 -- position du curseur, de -1 à 1
RunService:BindToRenderStep("UsBasket", Enum.RenderPriority.Camera.Value + 1, function(dt)
	position = math.sin(os.clock() * 3.2)
	curseur.Position = UDim2.fromScale(0.5 + position / 2, 0.5)

	for joueur, d in dribbles do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		local visible = racine ~= nil and not d.enVol
		d.balle.Transparency = if visible then 0 else 1
		for _, effet in d.balle:GetChildren() do
			if effet:IsA("Fire") or effet:IsA("Smoke") or effet:IsA("Sparkles") then
				effet.Enabled = visible
			end
		end
		-- la balle touche le sol pile au moment du « us », les fans sautent avec
		local phase = ((os.clock() - d.dernierUs) / Config.TempsEntreUs) % 1
		animerFans(joueur, phase)
		if racine then
			local hauteur = 4 * phase * (1 - phase) * 2.6
			d.balle.CFrame = racine.CFrame * CFrame.new(1.8, -2.2 + hauteur, -1.2)
		end
	end

	if secousse > 0.01 then
		local cam = workspace.CurrentCamera
		cam.CFrame *= CFrame.new((math.random() - 0.5) * secousse, (math.random() - 0.5) * secousse, 0)
		secousse *= math.exp(-8 * dt)
	end
end)

-- ===== TIR =====
local monTir = false
local function demanderTir()
	if monTir or not moi.Character then
		return
	end
	monTir = true
	bouton.BackgroundColor3 = Color3.fromRGB(120, 120, 120)
	tirer:FireServer(1 - math.abs(position))
	-- sécurité : si le serveur ne répond pas, on libère le bouton
	task.delay(8, function()
		if monTir and not dribbles[moi].enVol then
			monTir = false
			bouton.BackgroundColor3 = ORANGE
		end
	end)
end
bouton.Activated:Connect(demanderTir)
UserInputService.InputBegan:Connect(function(input, dejaTraite)
	if not dejaTraite and input.KeyCode == Enum.KeyCode.E then
		demanderTir()
	end
end)

volBalle.OnClientEvent:Connect(function(joueur, depart, arrivee, reussi, duree, pourcent, gain)
	local d = dribbles[joueur]
	if not d then
		return
	end
	d.enVol = true
	local cestMoi = joueur == moi
	local cam = workspace.CurrentCamera
	local distance = (arrivee - depart).Magnitude
	local balle = creerBalle(2 + distance / 250, joueur:GetAttribute("Balle"), true)
	local hauteurArc = distance * 0.3 + 5
	if cestMoi then
		cam.CameraType = Enum.CameraType.Scriptable
	end

	local t0 = os.clock()
	while true do
		local t = math.min((os.clock() - t0) / duree, 1)
		local pos = depart:Lerp(arrivee, t) + Vector3.new(0, hauteurArc * 4 * t * (1 - t), 0)
		balle.CFrame = CFrame.new(pos) * CFrame.Angles(-t * 25, 0, 0)
		if cestMoi then
			local recul = 18 + distance * 0.06
			cam.CFrame = CFrame.lookAt(pos + Vector3.new(recul * 0.4, recul * 0.4, recul), pos)
		end
		if t >= 1 then
			break
		end
		RunService.RenderStepped:Wait()
	end

	humeur(joueur, if reussi then "fete" else "triste", if reussi then 4 else 2.5)
	if cestMoi then
		if reussi then
			afficher(`PANIER ! +{formater(gain)} 🪙`, Color3.fromRGB(90, 255, 120))
		else
			afficher(`Raté ! {pourcent} % du chemin`, Color3.fromRGB(255, 120, 90))
		end
	end
	if reussi then
		TweenService:Create(balle, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			CFrame = balle.CFrame - Vector3.new(0, 8 + distance * 0.02, 0),
		}):Play()
	end
	task.wait(0.9)
	-- la caméra revient au terrain : c'est là qu'on voit les fans réagir
	faireParler(joueur, if reussi then nil else "Oh nooon...")
	balle:Destroy()
	d.enVol = false
	if cestMoi then
		cam.CameraType = Enum.CameraType.Custom
		monTir = false
		bouton.BackgroundColor3 = ORANGE
	end
end)

-- ===== BOUTIQUE =====
local function arrondir(objet, rayon)
	local u = Instance.new("UICorner")
	u.CornerRadius = rayon
	u.Parent = objet
end

local function creerBouton(texte, taille, position, parent)
	local b = Instance.new("TextButton")
	b.Size = taille
	b.Position = position
	b.BackgroundColor3 = ORANGE
	b.Font = Enum.Font.FredokaOne
	b.TextSize = 18
	b.TextColor3 = BLANC
	b.Text = texte
	b.Parent = parent
	arrondir(b, UDim.new(0, 12))
	return b
end

local ouvrir = creerBouton("🛒 BOUTIQUE (B)", UDim2.fromOffset(170, 46), UDim2.new(0, 14, 0.5, -23), gui)

local fenetre = Instance.new("Frame")
fenetre.AnchorPoint = Vector2.new(0.5, 0.5)
fenetre.Position = UDim2.fromScale(0.5, 0.5)
fenetre.Size = UDim2.new(0.92, 0, 0.8, 0) -- s'adapte aux téléphones...
fenetre.BackgroundColor3 = Color3.fromRGB(35, 35, 50)
fenetre.Visible = false
fenetre.ZIndex = 5
fenetre.Parent = gui
arrondir(fenetre, UDim.new(0, 16))
local limite = Instance.new("UISizeConstraint")
limite.MaxSize = Vector2.new(480, 440) -- ...sans devenir énorme sur PC
limite.Parent = fenetre

local ongletBalles = creerBouton("🏀 Balles", UDim2.new(0.5, -45, 0, 42), UDim2.fromOffset(10, 10), fenetre)
local ongletFans = creerBouton("🎉 Fans", UDim2.new(0.5, -45, 0, 42), UDim2.new(0.5, -25, 0, 10), fenetre)
local fermer = creerBouton("X", UDim2.fromOffset(42, 42), UDim2.new(1, -52, 0, 10), fenetre)
fermer.BackgroundColor3 = Color3.fromRGB(200, 60, 60)

local liste = Instance.new("ScrollingFrame")
liste.Position = UDim2.fromOffset(10, 62)
liste.Size = UDim2.new(1, -20, 1, -72)
liste.BackgroundTransparency = 1
liste.BorderSizePixel = 0
liste.ScrollBarThickness = 6
liste.CanvasSize = UDim2.new()
liste.AutomaticCanvasSize = Enum.AutomaticSize.Y
liste.Parent = fenetre
local rangement = Instance.new("UIListLayout")
rangement.Padding = UDim.new(0, 8)
rangement.SortOrder = Enum.SortOrder.LayoutOrder
rangement.Parent = liste

local onglet = "balle"
local demandeEnCours = false

-- Le client demande, le serveur vérifie le prix et répond
local function demander(action, id)
	if demandeEnCours then
		return
	end
	demandeEnCours = true
	local ok, reussi, texte = pcall(function()
		return boutique:InvokeServer(action, onglet, id)
	end)
	demandeEnCours = false
	if ok then
		afficher(texte, if reussi then Color3.fromRGB(90, 255, 120) else Color3.fromRGB(255, 120, 90))
	end
end

local function remplirBoutique()
	if not fenetre.Visible then
		return
	end
	for _, enfant in liste:GetChildren() do
		if enfant:IsA("Frame") then
			enfant:Destroy()
		end
	end
	local gris = Color3.fromRGB(90, 90, 110)
	ongletBalles.BackgroundColor3 = if onglet == "balle" then ORANGE else gris
	ongletFans.BackgroundColor3 = if onglet == "fan" then ORANGE else gris

	local argent = moi:GetAttribute("Pieces") or 0
	local possedes = Config.DepuisTexte(moi:GetAttribute(if onglet == "balle" then "Balles" else "Fans"))
	for i, objet in (if onglet == "balle" then Config.Balles else Config.Fans) :: { any } do
		local ligne = Instance.new("Frame")
		ligne.LayoutOrder = i
		ligne.Size = UDim2.new(1, -10, 0, 58)
		ligne.BackgroundColor3 = Color3.fromRGB(55, 55, 75)
		arrondir(ligne, UDim.new(0, 12))

		local pastille = Instance.new("Frame")
		pastille.Size = UDim2.fromOffset(38, 38)
		pastille.Position = UDim2.fromOffset(10, 10)
		pastille.BackgroundColor3 = objet.couleur
		pastille.Parent = ligne
		arrondir(pastille, UDim.new(1, 0))

		local nom = Instance.new("TextLabel")
		nom.Position = UDim2.fromOffset(58, 0)
		nom.Size = UDim2.new(1, -190, 1, 0)
		nom.BackgroundTransparency = 1
		nom.Font = Enum.Font.FredokaOne
		nom.TextSize = 17
		nom.TextWrapped = true
		nom.TextXAlignment = Enum.TextXAlignment.Left
		nom.TextColor3 = BLANC
		nom.Text = if objet.bonus then `{objet.nom}\n+{math.floor(objet.bonus * 100 + 0.5)} % de force` else objet.nom
		nom.Parent = ligne

		local b = creerBouton("", UDim2.fromOffset(115, 38), UDim2.new(1, -125, 0, 10), ligne)
		if possedes[objet.id] then
			if onglet == "fan" then
				b.Text = "Dans ta team"
				b.BackgroundColor3 = gris
			elseif moi:GetAttribute("Balle") == objet.id then
				b.Text = "Équipée"
				b.BackgroundColor3 = gris
			else
				b.Text = "Équiper"
				b.BackgroundColor3 = Color3.fromRGB(60, 140, 230)
				b.Activated:Connect(function()
					demander("equiper", objet.id)
				end)
			end
		else
			b.Text = `🪙 {formater(objet.prix)}`
			b.BackgroundColor3 = if argent >= objet.prix then Color3.fromRGB(50, 170, 90) else gris
			b.Activated:Connect(function()
				demander("acheter", objet.id)
			end)
		end
		ligne.Parent = liste
	end
end

local function basculer()
	fenetre.Visible = not fenetre.Visible
	remplirBoutique()
end
ouvrir.Activated:Connect(basculer)
fermer.Activated:Connect(basculer)
ongletBalles.Activated:Connect(function()
	onglet = "balle"
	remplirBoutique()
end)
ongletFans.Activated:Connect(function()
	onglet = "fan"
	remplirBoutique()
end)
UserInputService.InputBegan:Connect(function(input, dejaTraite)
	if not dejaTraite and input.KeyCode == Enum.KeyCode.B then
		basculer()
	end
end)
for _, nom in { "Pieces", "Balles", "Fans", "Balle" } do
	moi:GetAttributeChangedSignal(nom):Connect(remplirBoutique)
end
