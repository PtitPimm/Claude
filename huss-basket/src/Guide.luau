-- LE GUIDE : quêtes à droite de l'écran, et tutoriel avec une traînée de poussière dorée
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local function module(nom)
	return require(script.Parent:FindFirstChild(nom) or ReplicatedStorage:WaitForChild(nom)) :: any
end
local Config, Quetes, Sons = module("Config"), module("Quetes"), module("Sons")
local moi = Players.LocalPlayer
local rgb = Color3.fromRGB
local Guide = {}

function Guide.Creer(UI, enScene, telephone)
	local action = ReplicatedStorage:WaitForChild("Action") :: RemoteEvent

	-- ===== QUÊTES =====
	local Kit = UI.Kit
	local cadre = Kit.cadre(UI.gui, UDim2.new(1, -20, 0.46, 0), UDim2.fromOffset(256, 44 + #Quetes.Chaines * 52), Kit.Nuit, 20)
	cadre.AnchorPoint = Vector2.new(1, 0.5)
	cadre.BackgroundTransparency = 0.12
	cadre.ZIndex = 5
	Kit.contour(cadre, rgb(92, 84, 150), 2)
	UI.adapter(cadre, 1)
	UI.texte(cadre, "Quêtes", UDim2.fromOffset(16, 8), UDim2.new(1, -32, 0, 28), 20, nil, Enum.TextXAlignment.Left)
	local lignes = {}
	for i, c in Quetes.Chaines do
		local y = 40 + (i - 1) * 52
		Kit.icone(cadre, c.icone, UDim2.fromOffset(14, y + 4), 30)
		lignes[i] = {
			t = UI.texte(cadre, "", UDim2.fromOffset(54, y), UDim2.new(1, -68, 0, 20), 15, nil, Enum.TextXAlignment.Left),
			prix = UI.texte(cadre, "", UDim2.fromOffset(54, y + 18), UDim2.new(1, -68, 0, 18), 13, Kit.Teintes.jaune, Enum.TextXAlignment.Right),
			etat = UI.texte(cadre, "", UDim2.fromOffset(54, y + 18), UDim2.new(1, -68, 0, 18), 13, Kit.Doux, Enum.TextXAlignment.Left),
			barre = Kit.barre(cadre, UDim2.fromOffset(54, y + 37), UDim2.new(1, -68, 0, 7)),
		}
	end
	local function majQuetes()
		local paliers = UI.lireEtat(moi).quetes
		for i, c in Quetes.Chaines do
			local palier = paliers[c.id] or 1
			local l = lignes[i]
			if c.fin and palier > c.fin then
				l.t.Text = "Terminé, bravo !"
				l.barre(1)
				l.etat.Text, l.prix.Text = "", ""
			else
				local but, valeur = c.but(palier), c.valeur(moi)
				l.t.Text = c.texte(but)
				l.barre(valeur / but)
				l.etat.Text = `{math.min(valeur, but)}/{but}`
				l.prix.Text = `+{Config.Formater(c.prix(palier))} $`
			end
		end
	end
	for _, nom in { "Etat", "Paniers", "Niveau", "Salle", "Decouverts" } do
		moi:GetAttributeChangedSignal(nom):Connect(majQuetes)
	end
	majQuetes()

	-- ===== TUTORIEL =====
	local place = moi:GetAttribute("Place")
	while not place do
		moi:GetAttributeChangedSignal("Place"):Wait()
		place = moi:GetAttribute("Place")
	end
	local base = Config.Base(place)
	local function ma_position(): Vector3?
		local r = moi.Character and moi.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		return if r then r.Position else nil
	end
	local function pres(cible: Vector3, rayon: number): boolean
		local p = ma_position()
		return p ~= nil and (Vector3.new(p.X, 0, p.Z) - Vector3.new(cible.X, 0, cible.Z)).Magnitude < rayon
	end
	local tir = Vector3.new(base.tirX, 0, 0)
	local etapes = {
		{ texte = "Bienvenue ! Reste dans ta salle : chaque HUSS te rend plus fort.", cible = base.salle, fini = function() return (moi:GetAttribute("Force") or 0) >= 12 end },
		{ texte = "Suis la poussière dorée jusqu'au terrain !", cible = tir, fini = function() return pres(tir, 7) end },
		{ texte = "Appuie quand la barre est dans le VERT (18 à 20) !", cible = tir, fini = function() return (moi:GetAttribute("Paniers") or 0) >= 1 and not enScene() end },
		{ texte = "Bravo ! Quitte le tir (X) et va voir la boutique de balles.", cible = Config.Stand - Vector3.new(0, 0, 10), fini = function() return pres(Config.Stand, 17) end },
		{ texte = "Marche sur la dalle bleue pour améliorer ta salle !", cible = (CFrame.lookAt(base.salle + Vector3.new(-13.5 * base.cote, 0, -3), base.salle + Vector3.new(-14.5 * base.cote, 0, -2.75)) * CFrame.new(0, 0, -5)).Position, fini = function() return (moi:GetAttribute("Salle") or 0) >= 1 end },
		{ texte = "Tes personnages t'encouragent ici et rapportent de l'argent !", cible = (base.banc * CFrame.new(6, 0, 0)).Position, fini = function() return pres(base.banc.Position, 13) end },
	}
	local bulle = Kit.bloc(UI.gui, UDim2.new(0.5, 0, 0, 14), UDim2.fromOffset(660, 50), "jaune", 18, 3)
	bulle.AnchorPoint = Vector2.new(0.5, 0)
	bulle.ZIndex = 6
	UI.adapter(bulle, 1)
	local texte = UI.texte(bulle, "", UDim2.fromOffset(14, 0), UDim2.new(1, -28, 1, 0), 20)
	-- la traînée : des grains dorés qui filent vers le but
	local grains = {}
	for i = 1, 22 do
		local g = Instance.new("Part")
		g.Name = "Poussiere"
		g.Shape = Enum.PartType.Ball
		g.Material = Enum.Material.Neon
		g.Color = if i % 3 == 0 then rgb(255, 245, 190) else rgb(255, 200, 60)
		g.Size = Vector3.one * (0.35 + (i % 4) * 0.13)
		g.Anchored = true
		g.CanCollide = false
		g.CanQuery = false
		g.CanTouch = false
		g.CastShadow = false
		g.Parent = workspace
		grains[i] = g
	end
	local fleche = Instance.new("BillboardGui")
	fleche.Size = UDim2.fromOffset(70, 70)
	fleche.AlwaysOnTop = true
	local pointe = Instance.new("TextLabel")
	pointe.Size = UDim2.fromScale(1, 1)
	pointe.BackgroundTransparency = 1
	pointe.Text = "⬇"
	pointe.TextScaled = true
	pointe.Font = Enum.Font.FredokaOne
	pointe.TextColor3 = rgb(255, 205, 60)
	pointe.TextStrokeTransparency = 0
	pointe.Parent = fleche
	local ancre = Instance.new("Part")
	ancre.Transparency = 1
	ancre.Anchored = true
	ancre.CanCollide = false
	ancre.CanQuery = false
	ancre.Size = Vector3.one
	ancre.Parent = workspace
	fleche.Adornee = ancre
	fleche.Parent = ancre

	local demande = -1
	RunService.Heartbeat:Connect(function()
		local scene = enScene()
		cadre.Visible = not scene and not telephone.Coque.Visible and not UI.unPanneauOuvert()
		local n = (moi:GetAttribute("Tuto") or 0) + 1
		local e = if moi:GetAttribute("Sauvegarde") then etapes[n] else nil
		bulle.Visible = e ~= nil and not UI.unPanneauOuvert() and (not scene or UI.enVisee())
		local p = ma_position()
		local montrer = e ~= nil and p ~= nil and not scene and not pres(e.cible, 5)
		fleche.Enabled = montrer
		if e then
			texte.Text = e.texte
			if e.fini() and demande ~= n then
				demande = n
				Sons.Jouer("piece")
				action:FireServer("tuto", n)
			end
		end
		if montrer and e and p then
			local de, vers = Vector3.new(p.X, 1.6, p.Z), e.cible + Vector3.new(0, 1.6, 0)
			local temps = os.clock()
			ancre.Position = vers + Vector3.new(0, 7 + math.sin(temps * 5), 0)
			for i, g in grains do
				local k = (i / #grains + temps * 0.45) % 1
				local onde = temps * 3 + i * 1.7
				g.Position = de:Lerp(vers, k) + Vector3.new(math.sin(onde) * 0.8, math.sin(onde * 1.3) * 0.6 + 0.4, math.cos(onde) * 0.8)
				g.Transparency = 0.1 + math.abs(k - 0.5) * 1.2
			end
		else
			for _, g in grains do
				g.Position = Vector3.new(0, -400, 0)
			end
		end
	end)
end

return Guide
