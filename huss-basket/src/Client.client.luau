local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Debris = game:GetService("Debris")

local Config = require(script.Parent:FindFirstChild("Config") or ReplicatedStorage:WaitForChild("Config"))
local tirer = ReplicatedStorage:WaitForChild("Tirer")
local volBalle = ReplicatedStorage:WaitForChild("VolBalle")
local Clips = require(script.Parent:FindFirstChild("Clips") or ReplicatedStorage:WaitForChild("Clips"))
local Bonshommes = require(script.Parent:FindFirstChild("Bonshommes") or ReplicatedStorage:WaitForChild("Bonshommes"))
local Paysage = require(script.Parent:FindFirstChild("Paysage") or ReplicatedStorage:WaitForChild("Paysage"))
local Balles = require(script.Parent:FindFirstChild("Balles") or ReplicatedStorage:WaitForChild("Balles"))
local Styles = require(script.Parent:FindFirstChild("Styles") or ReplicatedStorage:WaitForChild("Styles"))
local Sons = require(script.Parent:FindFirstChild("Sons") or ReplicatedStorage:WaitForChild("Sons"))
local Menus = require(script.Parent:FindFirstChild("Menus") or ReplicatedStorage:WaitForChild("Menus"))
local Telephone = require(script.Parent:FindFirstChild("Telephone") or ReplicatedStorage:WaitForChild("Telephone"))
local Guide = require(script.Parent:FindFirstChild("Guide") or ReplicatedStorage:WaitForChild("Guide"))
local Galerie = require(script.Parent:FindFirstChild("Galerie") or ReplicatedStorage:WaitForChild("Galerie"))
local Kit = require(script.Parent:FindFirstChild("Kit") or ReplicatedStorage:WaitForChild("Kit"))
local moi = Players.LocalPlayer
local ORANGE = Color3.fromRGB(255, 125, 30)

local formater = Config.Formater

-- la place du joueur : sa ligne de tir, sa salle et son banc
local bases = {}
local function baseDe(joueur)
	local place = joueur:GetAttribute("Place")
	if place and not bases[place] then
		bases[place] = Config.Base(place)
	end
	return place and bases[place]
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
	t.FontFace = Kit.Police
	t.TextSize = tailleTexte
	t.TextColor3 = Color3.new(1, 1, 1)
	Kit.Creer("UIStroke", { Color = Kit.Encre, Thickness = if tailleTexte < 30 then 2 else 4, LineJoinMode = Enum.LineJoinMode.Round }, t)
	t.Text = ""
	t.Parent = gui
	return t
end

local texteChance = creerTexte(UDim2.fromScale(0.5, 0.1), UDim2.fromOffset(800, 100), 44)
local message = creerTexte(UDim2.fromScale(0.5, 0.3), UDim2.fromOffset(600, 60), 42)

-- Le chiffre de chance : il grossit quand il monte et prend l'écriture de la zone traversée
local zoneTexte = nil
local glacons = {} -- petites stalactites sous le texte dans la zone de glace
for i = 1, 11 do
	local g = Instance.new("Frame")
	g.AnchorPoint = Vector2.new(0.5, 0)
	g.BorderSizePixel = 0
	g.BackgroundColor3 = Color3.new(1, 1, 1)
	g.Visible = false
	g.Parent = gui
	local d = Instance.new("UIGradient")
	d.Rotation = 90
	d.Color = ColorSequence.new(Color3.fromRGB(235, 250, 255), Color3.fromRGB(90, 185, 255))
	d.Transparency = NumberSequence.new(0, 0.35)
	d.Parent = g
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(1, 0)
	c.Parent = g
	glacons[i] = g
end
local function montrerChance(chance, bonusTaille, zone)
	if zone and zone ~= zoneTexte then
		zoneTexte = zone
		Styles.Ecrire(texteChance, zone)
	end
	texteChance.Text = if chance < 10 then string.format("CHANCE x%.1f", chance) elseif chance < 1000 then string.format("CHANCE x%d", chance) else `CHANCE x{formater(chance)}`
	local force = math.clamp(math.log10(math.max(chance, 1)) / 4, 0, 1)
	texteChance.TextSize = 46 + 40 * force + (bonusTaille or 0)
	local gele = zoneTexte ~= nil and Styles.Zones[zoneTexte].glacons == true
	local bornes, milieu = texteChance.TextBounds, texteChance.AbsolutePosition + texteChance.AbsoluteSize / 2 + game:GetService("GuiService"):GetGuiInset()
	for i, g in glacons do
		g.Visible = gele and bornes.X > 10
		if g.Visible then
			g.Position = UDim2.fromOffset(milieu.X + bornes.X * ((i - 0.5) / #glacons - 0.5), milieu.Y + bornes.Y * 0.3)
			g.Size = UDim2.fromOffset(7 + i % 3 * 2, 12 + (i * 7 % 5) * 6)
		end
	end
end
local function cacherChance()
	texteChance.Text = ""
	for _, g in glacons do
		g.Visible = false
	end
end

-- Quel environnement à cette distance ?
local function zoneA(distance: number): string
	for i, zone in Config.Zones do
		local _, a = Config.LimitesZone(i)
		if distance < a then
			return zone.nom
		end
	end
	return Config.Zones[#Config.Zones].nom
end

-- La barre de tir, à droite du perso, visible seulement pendant la visée
local jauge = Instance.new("Frame")
jauge.AnchorPoint = Vector2.new(0.5, 0.5)
jauge.Position = UDim2.fromScale(0.73, 0.5)
jauge.Size = UDim2.new(0.38, 0, 0, 38)
jauge.BackgroundColor3 = Kit.Nuit
jauge.Name = "BarreTir"
Kit.arrondi(jauge, 19)
-- une zone verte à atteindre (18 à 20), avec le 20 parfait en doré
local limiteVerte = Config.ScoreReussite / Config.ScoreMax
Kit.cadre(jauge, UDim2.fromScale(limiteVerte - 0.1, 0), UDim2.fromScale(0.1, 1), Color3.fromRGB(255, 170, 60)).BackgroundTransparency = 0.65
Kit.cadre(jauge, UDim2.fromScale(limiteVerte, 0), UDim2.fromScale(1 - limiteVerte, 1), Kit.Teintes.vert, 19)
Kit.cadre(jauge, UDim2.fromScale(limiteVerte, 0), UDim2.fromScale((1 - limiteVerte) / 2, 1), Kit.Teintes.vert)
jauge.BorderSizePixel = 0
jauge.Visible = false
jauge.Parent = gui
local contour = Instance.new("UIStroke")
contour.Thickness = 5
contour.Color = Kit.Encre
contour.Parent = jauge
local curseur = Instance.new("Frame")
curseur.AnchorPoint = Vector2.new(0.5, 0.5)
curseur.Size = UDim2.new(0, 10, 1, 22)
Kit.arrondi(curseur, 5)
curseur.BackgroundColor3 = Color3.new(1, 1, 1)
local contourCurseur = Instance.new("UIStroke")
contourCurseur.Thickness = 3
contourCurseur.Color = Kit.Encre
contourCurseur.Parent = curseur
curseur.BorderSizePixel = 0
curseur.ZIndex = 3
curseur.Parent = jauge
local chiffre = creerTexte(UDim2.new(0.5, 0, 0, -120), UDim2.fromOffset(200, 90), 80)
chiffre.Parent = jauge
for _, n in { 0, 10, 18, 20 } do
	local repere = creerTexte(UDim2.new(n / Config.ScoreMax, 0, 1, 12), UDim2.fromOffset(40, 24), 20)
	repere.Text = tostring(n)
	repere.TextColor3 = if n >= Config.ScoreReussite then Color3.fromRGB(90, 255, 120) else Color3.new(1, 1, 1)
	repere.Parent = jauge
end

-- Bandes noires façon cinéma
local bandes = {}
for i = 0, 1 do
	local b = Instance.new("Frame")
	b.AnchorPoint = Vector2.new(0, i)
	b.Position = UDim2.fromScale(0, i)
	b.Size = UDim2.fromScale(1, 0)
	b.BackgroundColor3 = Color3.new(0, 0, 0)
	b.BorderSizePixel = 0
	b.ZIndex = 0
	b.Parent = gui
	table.insert(bandes, b)
end
gui.IgnoreGuiInset = true
local couleurs = Instance.new("ColorCorrectionEffect")
couleurs.Parent = game:GetService("Lighting")
local function modeCinema(actif)
	local info = TweenInfo.new(0.5, Enum.EasingStyle.Quad)
	for _, b in bandes do
		TweenService:Create(b, info, { Size = UDim2.fromScale(1, if actif then 0.11 else 0) }):Play()
	end
	TweenService:Create(couleurs, info, {
		Contrast = if actif then 0.18 else 0,
		Saturation = if actif then -0.25 else 0,
		Brightness = if actif then -0.06 else 0,
	}):Play()
end

-- « (E) » n'a pas de sens sur un écran tactile
local function avecTouche(texte, touche)
	return if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then texte else `{texte} ({touche})`
end
local bouton = Kit.bouton(gui, avecTouche("TIRER", "E"), UDim2.new(0.5, 0, 1, -25), UDim2.fromOffset(220, 64), "orange", 28)
bouton.AnchorPoint = Vector2.new(0.5, 1)

local function infoBalle(joueur)
	local nom = joueur:GetAttribute("Balle")
	return Balles.Trouver(nom) or Balles.Liste[1]
end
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

-- ===== « HUSS ! » : l'écriture surgit autour du perso =====
local secousse = 0

local function direHuss(joueur)
	if joueur == moi then
		Sons.Huss()
	end
	local perso = joueur.Character
	local racine = perso and perso:FindFirstChild("HumanoidRootPart")
	if not racine then
		return
	end
	local puissance = math.log10((joueur:GetAttribute("Force") or 0) + 1) -- 0 au début, environ 6 à la fin
	local cote = if math.random() < 0.5 then -1 else 1

	local bulle = Instance.new("BillboardGui")
	bulle.Size = UDim2.fromOffset(460, 180)
	bulle.StudsOffset = Vector3.new(cote * (2.5 + math.random() * 2), -1 + math.random() * 4, 0)
	bulle.AlwaysOnTop = true
	bulle.MaxDistance = 200
	bulle.Adornee = racine
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.FontFace = Kit.Police
	t.Text = if puissance >= 4 then "HUSS !!!" elseif puissance >= 2 then "HUSS !" else "huss"
	t.Rotation = math.random(-22, 22)
	t.TextSize = 8
	t.TextColor3 = Color3.fromRGB(255, 240, 200):Lerp(Color3.fromRGB(255, 60, 30), math.clamp(puissance / 6, 0, 1))
	t.TextStrokeTransparency = 0
	t.Parent = bulle
	bulle.Parent = racine
	TweenService:Create(t, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { TextSize = 40 + math.min(puissance, 6) * 10 }):Play()
	TweenService:Create(bulle, TweenInfo.new(1), { StudsOffset = bulle.StudsOffset + Vector3.new(cote * 0.8, 1.5, 0) }):Play()
	TweenService:Create(t, TweenInfo.new(0.5, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, 0, false, 0.5), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
	Debris:AddItem(bulle, 1.1)

end

-- ===== BALLE QUI REBONDIT À CÔTÉ DE CHAQUE JOUEUR =====
local function creerBalle(taille)
	local b = Instance.new("Part")
	b.Shape = Enum.PartType.Ball
	b.Size = Vector3.one * taille
	b.Color = ORANGE
	b.Material = Enum.Material.SmoothPlastic
	b.Anchored = true
	b.CanCollide = false
	b.CanQuery = false
	b.CanTouch = false
	b.Parent = workspace
	return b
end

local function habillerBalle(balle, joueur)
	local info = infoBalle(joueur)
	balle.Color = info.couleur
	balle.Material = info.matiere
end

local dribbles = {} -- [joueur] = { balle, dernierUs, enVol }
local function suivre(joueur)
	local d = { balle = creerBalle(1.6), dernierUs = os.clock(), enVol = false }
	dribbles[joueur] = d
	habillerBalle(d.balle, joueur)
	joueur:GetAttributeChangedSignal("Balle"):Connect(function()
		habillerBalle(d.balle, joueur)
	end)
	joueur:GetAttributeChangedSignal("Force"):Connect(function()
		if joueur:GetAttribute("Entraine") and not d.tapes then
			d.dernierUs = os.clock()
			d.duree = Config.TempsHuss(joueur:GetAttribute("Force"))
			d.touche = false
			d.partDeDroite = not d.partDeDroite -- la balle change de main à chaque « huss »
			direHuss(joueur)
		end
	end)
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
end)

local monTir = false -- vrai pendant toute la scène de tir

-- ===== ANIMATIONS DU PERSO (calculées, sans fichier d'animation) =====
local function articulation(perso, nom)
	local j = perso:FindFirstChild(nom, true)
	return if j and (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) then j else nil
end

local function chercherCorps(perso)
	return {
		perso = perso,
		corps = {
			Root = articulation(perso, "Root"),
			Waist = articulation(perso, "Waist"),
			Neck = articulation(perso, "Neck"),
			RightHip = articulation(perso, "RightHip"),
			RightKnee = articulation(perso, "RightKnee"),
			RightAnkle = articulation(perso, "RightAnkle"),
			LeftHip = articulation(perso, "LeftHip"),
			LeftKnee = articulation(perso, "LeftKnee"),
			LeftAnkle = articulation(perso, "LeftAnkle"),
		},
		epauleD = articulation(perso, "RightShoulder"),
		epauleG = articulation(perso, "LeftShoulder"),
		coudeD = articulation(perso, "RightElbow"),
		coudeG = articulation(perso, "LeftElbow"),
		taille = articulation(perso, "Waist"),
		cou = articulation(perso, "Neck"),
		poignetD = articulation(perso, "RightWrist"),
		poignetG = articulation(perso, "LeftWrist"),
		mainD = perso:FindFirstChild("RightHand") or perso:FindFirstChild("Right Arm"),
		mainG = perso:FindFirstChild("LeftHand") or perso:FindFirstChild("Left Arm"),
	}
end

-- Le perso se charge petit à petit, et Roblox peut remplacer ses membres : tant qu'il en manque un, on cherche encore
local function corpsIncomplet(c, perso): boolean
	if not c or c.perso ~= perso then
		return true
	end
	for _, cle in { "epauleD", "epauleG", "mainD", "mainG" } do
		if not c[cle] or not c[cle]:IsDescendantOf(perso) then
			return true
		end
	end
	return perso:FindFirstChild("RightHand") ~= nil and not (c.coudeD and c.coudeG and c.corps.RightKnee and c.corps.LeftKnee)
end

local function angle(x, z)
	return CFrame.Angles(math.rad(x), 0, math.rad(z or 0))
end

local function adoucir(t)
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

-- DRIBBLE CROISÉ : au « us », une main pousse la balle vers le sol, elle rebondit
-- entre les pieds et remonte dans l'autre main. Au « us » suivant, on repart dans l'autre sens.
-- phase : 0 = quitte une main, 0.5 = touche le sol, 1 = arrive dans l'autre main
-- hauteur : 1 = dans la main, 0 = au sol
local function etatDribble(d)
	local phase = math.min((os.clock() - d.dernierUs) / (d.duree or Config.TempsHussLent), 1)
	local ecart = if phase < 0.5 then phase * 2 else (1 - phase) * 2
	return phase, 1 - ecart * ecart
end

local function poseVoulue(joueur, d)
	if d.special and not d.debutGeste then -- charge du tir spécial : balle ramenée très bas, tout le corps se ramasse
		local k = adoucir((os.clock() - d.special) / 1.2)
		return { epaule = 34 - 26 * k, coude = 58 + 12 * k, ecart = 30 - 22 * k, taille = -34 * k, poignet = 10 * k, tete = 26 * k }
	end
	if d.debutGeste then
		local t = (os.clock() - d.debutGeste) / Config.TempsGeste
		if t < 0.45 then -- on arme : flexion, balle contre la poitrine
			local k = adoucir(t / 0.45)
			return { epaule = 34 + 30 * k, coude = 58 + 47 * k, ecart = 30, taille = -24 * k, poignet = 25 * k, tete = 14 * k }
		end -- on déplie les bras vers le panier et on les laisse en l'air
		local k = adoucir((t - 0.45) / 0.55)
		-- le poignet casse vers l'avant après le lâcher, et le bras accompagne
		local casse = adoucir((t - 0.95) / 0.3)
		return { epaule = 64 + 100 * k, coude = 105 - 92 * k, ecart = 30 - 14 * k, taille = -24 + 34 * k, poignet = 25 - 85 * casse, tete = 14 }
	elseif joueur:GetAttribute("Entraine") or d.tapes then
		-- la main qui pousse descend, puis l'autre remonte avec la balle
		local phase, h = etatDribble(d)
		local pousse = if phase < 0.5 then h else 0
		local recoit = if phase >= 0.5 then h else 0
		local droite = if d.partDeDroite then pousse else recoit
		local gauche = if d.partDeDroite then recoit else pousse
		return {
			epaule = 14 + 22 * droite,
			coude = 30 + 50 * droite,
			epauleG = 14 + 22 * gauche,
			coudeG = 30 + 50 * gauche,
			ecart = -6,
			taille = -18 + 6 * h,
			penche = (droite - gauche) * -8,
			torsion = (droite - gauche) * -11,
			poignet = if droite > 0 then 14 * droite - 38 * (1 - droite) else 5,
			poignetG = if gauche > 0 then 14 * gauche - 38 * (1 - gauche) else 5,
			tete = -14 + 5 * h, -- il suit la balle des yeux
			regard = (droite - gauche) * -16,
		}
	elseif not d.enVol then
		return { epaule = 34, coude = 58, ecart = 30, taille = 0 }
	end
	return nil
end

-- Position de basketteur : pieds plantés au sol, genoux fléchis.
-- Hanche +a, genou -2a, cheville +a : le pied reste exactement au même endroit,
-- et on descend le bassin de la hauteur perdue par la jambe pliée.
local function positionBasket(perso, flexion, appui)
	local humanoide = perso:FindFirstChildOfClass("Humanoid")
	local jambe = if humanoide then humanoide.HipHeight else 2
	local a = math.rad(flexion)
	local ecart = math.rad(9)
	-- appui : le bassin glisse vers la jambe du côté de la balle, les pieds restent en place
	local bascule = math.asin(math.clamp((appui or 0) / jambe, -0.3, 0.3))
	return {
		Root = CFrame.new(appui or 0, -jambe * (1 - math.cos(a) * math.cos(ecart)), 0),
		RightHip = CFrame.Angles(0, 0, ecart - bascule) * CFrame.Angles(a, 0, 0),
		LeftHip = CFrame.Angles(0, 0, -ecart - bascule) * CFrame.Angles(a, 0, 0),
		RightKnee = CFrame.Angles(-2 * a, 0, 0),
		LeftKnee = CFrame.Angles(-2 * a, 0, 0),
		RightAnkle = CFrame.Angles(a, 0, 0) * CFrame.Angles(0, 0, -ecart + bascule),
		LeftAnkle = CFrame.Angles(a, 0, 0) * CFrame.Angles(0, 0, ecart + bascule),
	}
end

-- Pose des jambes et du buste, et avec quelle force l'appliquer
local function corpsVoulu(joueur, d, perso)
	if d.special and not d.debutGeste then
		local k = adoucir((os.clock() - d.special) / 1.2)
		return positionBasket(perso, 18 + 27 * k + math.random() * 1.2 * k), 1
	end
	if d.debutGeste then
		local t = os.clock() - d.debutGeste
		-- tir : animation générée. Flexion à 0,40 s, la balle part à 0,80 s
		local moment = if t < Config.TempsGeste then 0.4 + 0.4 * t / Config.TempsGeste else 0.8 + (t - Config.TempsGeste)
		local pose = {}
		for _, nom in { "Root", "Waist", "Neck", "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle" } do
			pose[nom] = Clips.Pose(Clips.TirSaute, nom, moment, false)
		end
		return pose, math.clamp((1.35 - moment) * 5, 0, 1)
	elseif joueur:GetAttribute("Entraine") or d.tapes then
		-- il s'abaisse quand la balle descend et se redresse un peu quand elle remonte
		-- et son poids passe d'une jambe à l'autre, juste avant la balle (les hanches mènent)
		local phase, h = etatDribble(d)
		local cote = math.cos(math.clamp(phase * 1.15, 0, 1) * math.pi) * (if d.partDeDroite then 1 else -1)
		return positionBasket(perso, 32 - 11 * h, 0.28 * cote), 1
	elseif joueur == moi and monTir and not d.enVol then
		return positionBasket(perso, 22 + 2.5 * math.sin(os.clock() * 4)), 1 -- il attend en respirant
	end
	return nil, 0
end

-- Stepped passe juste après les animations normales de Roblox : on ajoute notre pose par-dessus
RunService.Stepped:Connect(function(_, dt)
	for joueur, d in dribbles do
		local perso = joueur.Character
		if not perso then
			continue
		end
		if corpsIncomplet(d.corps, perso) then
			d.corps = chercherCorps(perso)
		end
		local c = d.corps
		-- jambes et buste, coupés quand le perso marche pour garder sa marche normale
		local racine = perso:FindFirstChild("HumanoidRootPart")
		local corps, force = corpsVoulu(joueur, d, perso)
		if racine and not d.debutGeste then
			local v = racine.AssemblyLinearVelocity
			force *= 1 - math.clamp((Vector2.new(v.X, v.Z).Magnitude - 1) / 5, 0, 1)
		end
		d.forceCorps = (d.forceCorps or 0) + (force - (d.forceCorps or 0)) * (1 - math.exp(-14 * dt))
		d.poseCorps = d.poseCorps or {}
		if corps then
			for nom, cf in corps do
				local avant = d.poseCorps[nom] or cf
				d.poseCorps[nom] = avant:Lerp(cf, 1 - math.exp(-30 * dt))
			end
			for nom in d.poseCorps do
				if not corps[nom] then
					d.poseCorps[nom] = nil
				end
			end
		end
		if d.forceCorps > 0.02 then
			for nom, cf in d.poseCorps do
				local j = c.corps[nom]
				if j then
					j.Transform = j.Transform:Lerp(cf, d.forceCorps)
				end
			end
		end
		local voulue = poseVoulue(joueur, d)
		d.poids = math.clamp((d.poids or 0) + (if voulue then dt else -dt) * 7, 0, 1)
		if voulue then
			-- transition douce d'une pose à l'autre
			voulue.epauleG = voulue.epauleG or voulue.epaule
			voulue.coudeG = voulue.coudeG or voulue.coude
			voulue.penche = voulue.penche or 0
			voulue.torsion = voulue.torsion or 0
			voulue.poignet = voulue.poignet or 0
			voulue.poignetG = voulue.poignetG or voulue.poignet
			voulue.tete = voulue.tete or 0
			voulue.regard = voulue.regard or 0
			local p = d.pose or table.clone(voulue)
			local vitesse = 1 - math.exp(-(if d.debutGeste then 40 else 28) * dt)
			-- chaque partie suit la précédente avec un peu de retard : buste, bras, tête, poignets
			local retards = {
				taille = 0.75, penche = 0.6, torsion = 0.55,
				epaule = 1, epauleG = 1, ecart = 1, coude = 0.85, coudeG = 0.85,
				tete = 0.4, regard = 0.35, poignet = 0.7, poignetG = 0.7,
			}
			for cle, part in retards do
				p[cle] += (voulue[cle] - p[cle]) * (1 - (1 - vitesse) ^ part)
			end
			d.pose = p
		end
		local p = d.pose
		if p and d.poids > 0 then
			local function appliquer(j, cf)
				if j then
					j.Transform = j.Transform:Lerp(cf, d.poids)
				end
			end
			appliquer(c.epauleD, angle(p.epaule, -p.ecart))
			appliquer(c.coudeD, angle(p.coude))
			appliquer(c.epauleG, angle(p.epauleG, p.ecart))
			appliquer(c.coudeG, angle(p.coudeG))
			appliquer(c.poignetD, angle(p.poignet))
			appliquer(c.poignetG, angle(p.poignetG))
			appliquer(c.cou, CFrame.Angles(math.rad(p.tete), math.rad(p.regard), 0))
			if c.taille then -- on ajoute l'inclinaison au mouvement du buste
				c.taille.Transform *= CFrame.identity:Lerp((angle(p.taille * (if d.debutGeste then 0.5 else 1), p.penche) * CFrame.Angles(0, math.rad(p.torsion), 0)), d.poids)
			end
		end
	end
end)

local visee = nil -- { debut, racine, camDepart, fige }

-- La balle frappe le sol : onde de choc et poussière, plus fortes avec la force
-- ===== EFFETS VISUELS =====
-- Seulement des images déjà fournies avec Roblox : rien à importer.
local VFX = {}
do
	local IMAGES = "rbxasset://textures/particles/"
	local COEUR, ONDE, LUEUR = IMAGES .. "explosion01_core_main.dds", IMAGES .. "explosion01_shockwave_main.dds", IMAGES .. "forcefield_glow_main.dds"
	local TOURBILLON, FEU = IMAGES .. "forcefield_vortex_main.dds", IMAGES .. "fire_main.dds"
	local ETINCELLE, FUMEE = IMAGES .. "sparkles_main.dds", IMAGES .. "smoke_main.dds"
	local BLANC = Color3.new(1, 1, 1)

	-- courbe({ 0, 1 }, { 1, 0 }) : une valeur qui change pendant la vie d'une particule
	local function courbe(...)
		local points = {}
		for i, p in { ... } do
			points[i] = NumberSequenceKeypoint.new(p[1], p[2])
		end
		return NumberSequence.new(points)
	end
	local function emetteur(parent, reglages)
		local e = Instance.new("ParticleEmitter")
		e.Enabled = false
		e.LightInfluence = 0
		for nom, valeur in reglages do
			(e :: any)[nom] = valeur
		end
		e.Parent = parent
		return e
	end
	local function point(cadre: CFrame, duree: number)
		local a = Instance.new("Attachment")
		a.Parent = workspace.Terrain
		a.WorldCFrame = cadre
		Debris:AddItem(a, duree)
		return a
	end

	-- un anneau plat qui grandit (ou se referme). axe = la direction qu'il traverse
	function VFX.onde(pos: Vector3, axe: Vector3, debut: number, fin: number, couleur: Color3, duree: number)
		local cote = if math.abs(axe.Unit.Y) > 0.95 then Vector3.xAxis else Vector3.yAxis
		local a = point(CFrame.lookAt(pos, pos + axe, cote) * CFrame.Angles(-math.pi / 2, 0, 0), duree + 0.3)
		local function taille(k)
			return debut + (fin - debut) * k
		end
		emetteur(a, {
			Texture = ONDE,
			Color = ColorSequence.new(BLANC, couleur),
			Size = courbe({ 0, taille(0) }, { 0.2, taille(0.5) }, { 0.5, taille(0.85) }, { 1, taille(1) }),
			Transparency = courbe({ 0, 0.15 }, { 0.5, 0.4 }, { 1, 1 }),
			Lifetime = NumberRange.new(duree),
			Speed = NumberRange.new(0.01), -- presque zéro : il faut une direction pour orienter l'anneau
			Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
			LightEmission = 0.8,
			Brightness = 1.4,
		}):Emit(1)
	end

	-- une lumière qui s'éteint : c'est elle qui « pose » l'effet dans le décor
	function VFX.lumiere(pos: Vector3, couleur: Color3, portee: number, force: number, duree: number)
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness = couleur, math.min(portee, 60), force
		l.Parent = point(CFrame.new(pos), duree + 0.1)
		TweenService:Create(l, TweenInfo.new(duree, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0 }):Play()
	end

	-- le cœur d'une explosion : un éclat blanc très bref, puis un halo de couleur
	function VFX.eclat(pos: Vector3, couleur: Color3, taille: number)
		local a = point(CFrame.new(pos), 1)
		emetteur(a, {
			Texture = LUEUR, Color = ColorSequence.new(BLANC, couleur), Size = courbe({ 0, taille * 0.4 }, { 0.15, taille * 1.3 }, { 1, taille * 1.6 }),
			Transparency = courbe({ 0, 0.1 }, { 0.3, 0.5 }, { 1, 1 }), Lifetime = NumberRange.new(0.45), Speed = NumberRange.new(0), LightEmission = 0.8, Brightness = 1.2, ZOffset = 1,
		}):Emit(1)
		emetteur(a, {
			Texture = COEUR, Color = ColorSequence.new(BLANC, couleur), Size = courbe({ 0, taille * 0.3 }, { 0.3, taille }, { 1, taille * 1.2 }), Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-60, 60), Transparency = courbe({ 0, 0.2 }, { 0.4, 0.55 }, { 1, 1 }), Lifetime = NumberRange.new(0.25, 0.4), Speed = NumberRange.new(0.5), SpreadAngle = Vector2.new(180, 180),
			LightEmission = 0.7, Brightness = 1.2, ZOffset = 1.5,
		}):Emit(3)
	end

	-- des traits de lumière qui jaillissent et retombent
	function VFX.etincelles(pos: Vector3, couleur: Color3, nombre: number, force: number, ouverture: number?)
		local o = ouverture or 180
		emetteur(point(CFrame.new(pos), 1.6), {
			Texture = LUEUR, Color = ColorSequence.new(BLANC, couleur), Size = courbe({ 0, 0.05 * force }, { 1, 0 }), Squash = NumberSequence.new(1.6, 0.4),
			Lifetime = NumberRange.new(0.4, 0.95), Speed = NumberRange.new(1.2 * force, 3.2 * force), Drag = 2.5, SpreadAngle = Vector2.new(o, o),
			Acceleration = Vector3.new(0, -2.2 * force, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, LightEmission = 1, Brightness = 3,
		}):Emit(nombre)
	end

	-- la poussière soulevée au ras du sol
	function VFX.poussiere(pos: Vector3, taille: number, nombre: number)
		emetteur(point(CFrame.new(pos), 1.8), {
			Texture = FUMEE, Color = ColorSequence.new(Color3.fromRGB(240, 228, 208)), Size = courbe({ 0, taille * 0.3 }, { 0.3, taille * 0.8 }, { 1, taille * 1.3 }),
			Transparency = courbe({ 0, 0.55 }, { 0.4, 0.75 }, { 1, 1 }), Lifetime = NumberRange.new(0.5, 1.1), Speed = NumberRange.new(taille * 3, taille * 6), Drag = 5,
			SpreadAngle = Vector2.new(85, 85), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-50, 50), LightInfluence = 1,
		}):Emit(nombre)
	end

	-- de vrais confettis en papier : ils jaillissent, freinent, puis tombent en voltigeant
	local papiers, PAPIERS_MAX = {}, 130
	local FETE = { Color3.fromRGB(255, 92, 92), Color3.fromRGB(255, 205, 60), Color3.fromRGB(80, 215, 110), Color3.fromRGB(70, 170, 255), Color3.fromRGB(190, 110, 255), Color3.fromRGB(255, 130, 200) }
	RunService.RenderStepped:Connect(function(dt)
		for i = #papiers, 1, -1 do
			local p = papiers[i]
			p.age += dt
			if p.age >= p.vie then
				p.piece:Destroy()
				papiers[i] = papiers[#papiers]
				papiers[#papiers] = nil
			else
				local v = p.vitesse * math.exp(-3 * dt)
				p.vitesse = Vector3.new(v.X, math.max(v.Y - 22 * p.echelle * dt, -5 * p.echelle), v.Z)
				p.pos += (p.vitesse + Vector3.new(math.sin(p.age * 5 + p.phase), 0, math.cos(p.age * 4 + p.phase)) * p.echelle) * dt
				p.piece.CFrame = CFrame.new(p.pos) * CFrame.Angles(p.phase + p.age * p.tour, p.phase * 2, p.age * p.tour * 0.6)
				p.piece.Size = p.taille * math.min((p.vie - p.age) * 3, 1) -- ils rapetissent à la fin
			end
		end
	end)
	function VFX.confettis(pos: Vector3, echelle: number, nombre: number?)
		for _ = 1, math.min(nombre or 34, PAPIERS_MAX - #papiers) do
			local piece = Instance.new("Part")
			piece.Anchored, piece.CanCollide, piece.CanQuery, piece.CanTouch, piece.CastShadow = true, false, false, false, false
			piece.Material = Enum.Material.SmoothPlastic
			piece.Color = FETE[math.random(#FETE)]
			local a, monte = math.random() * math.pi * 2, 8 + math.random() * 22
			local large = 5 + math.random() * 17
			local taille = Vector3.new(0.34, 0.03, 0.2) * echelle * (0.8 + math.random() * 0.6)
			piece.Size = taille
			piece.Position = pos
			piece.Parent = workspace
			table.insert(papiers, { piece = piece, pos = pos, vitesse = Vector3.new(math.cos(a) * large, monte, math.sin(a) * large) * echelle, age = 0, vie = 1.5 + math.random() * 1.3, phase = math.random() * 6, tour = 5 + math.random() * 9, taille = taille, echelle = echelle })
		end
	end

	-- un éclair brisé entre deux points
	function VFX.eclair(de: Vector3, a: Vector3, couleur: Color3, large: number)
		local avant
		for i = 0, 5 do
			local ecart = if i == 0 or i == 5 then 0 else (a - de).Magnitude * 0.13
			local ici = point(CFrame.new(de:Lerp(a, i / 5) + Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 2 * ecart), 0.2)
			if avant then
				local b = Instance.new("Beam")
				b.Attachment0, b.Attachment1 = avant, ici
				b.Width0, b.Width1 = large, large
				b.FaceCamera, b.Segments = true, 1
				b.Color = ColorSequence.new(couleur:Lerp(BLANC, 0.6))
				b.LightEmission, b.LightInfluence, b.Brightness = 1, 0, 3
				b.Transparency = NumberSequence.new(0)
				b.Parent = ici
				TweenService:Create(b, TweenInfo.new(0.16), { Width0 = 0, Width1 = 0 }):Play()
			end
			avant = ici
		end
	end

	-- l'énergie aspirée vers un point, avec un tourbillon au sol. Renvoie de quoi le régler et l'arrêter
	function VFX.aspirer(sol: Vector3, rayon: number, couleur: Color3, couleur2: Color3)
		local boule = Instance.new("Part")
		boule.Shape = Enum.PartType.Ball
		boule.Anchored, boule.CanCollide, boule.CanQuery, boule.CanTouch, boule.CastShadow = true, false, false, false, false
		boule.Transparency = 1
		boule.Size = Vector3.one * rayon * 2
		boule.Position = sol + Vector3.new(0, rayon * 0.35, 0)
		boule.Parent = workspace
		local filets = emetteur(boule, {
			Texture = LUEUR, Color = ColorSequence.new(couleur, couleur2), Size = courbe({ 0, 0 }, { 0.4, rayon * 0.07 }, { 1, 0.05 }), Squash = NumberSequence.new(1.8),
			Lifetime = NumberRange.new(0.45), Speed = NumberRange.new(rayon * 2), Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
			ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, Orientation = Enum.ParticleOrientation.VelocityParallel, LightEmission = 1, Brightness = 2, Rate = 70,
		})
		local a = point(CFrame.new(sol + Vector3.new(0, 0.1, 0)), 30)
		local spirale = emetteur(a, {
			Texture = TOURBILLON, Color = ColorSequence.new(couleur, couleur2), Size = courbe({ 0, rayon * 2 }, { 1, rayon * 0.4 }), Transparency = courbe({ 0, 1 }, { 0.35, 0.68 }, { 1, 1 }),
			Lifetime = NumberRange.new(0.8), Speed = NumberRange.new(0.01), RotSpeed = NumberRange.new(260), Rotation = NumberRange.new(0, 360),
			Orientation = Enum.ParticleOrientation.VelocityPerpendicular, LightEmission = 0.8, Rate = 6,
		})
		filets.Enabled, spirale.Enabled = true, true
		return function() -- arrêter
			filets.Enabled, spirale.Enabled = false, false
			Debris:AddItem(boule, 1)
			Debris:AddItem(a, 1)
		end
	end

	-- la comète derrière la balle : flammes et étincelles aux couleurs de la traînée choisie
	function VFX.comete(balle: BasePart, couleurs: ColorSequence, special: boolean)
		local flammes = emetteur(balle, {
			Texture = FEU, Color = couleurs, Transparency = courbe({ 0, 0.45 }, { 0.5, 0.65 }, { 1, 1 }), Lifetime = NumberRange.new(0.25, 0.5), Speed = NumberRange.new(0, 1),
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-150, 150), LightEmission = 0.7, Rate = if special then 90 else 45, ZOffset = -1,
		})
		local poudre = emetteur(balle, {
			Texture = ETINCELLE, Color = couleurs, Transparency = courbe({ 0, 0 }, { 1, 1 }), Lifetime = NumberRange.new(0.6, 1.2), Speed = NumberRange.new(1, 4),
			SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -5, 0), LightEmission = 1, Brightness = 2, Rate = if special then 60 else 24,
		})
		local halo = emetteur(balle, {
			Texture = LUEUR, Color = couleurs, Transparency = NumberSequence.new(if special then 0.45 else 0.7), Lifetime = NumberRange.new(0.12), Speed = NumberRange.new(0),
			LightEmission = 1, Rate = 16, LockedToPart = true, ZOffset = -2,
		})
		local comete = {}
		function comete.regler(taille: number) -- la balle grossit en route : ses effets aussi
			flammes.Size = courbe({ 0, taille * 1.1 }, { 1, taille * 0.2 })
			poudre.Size = courbe({ 0, taille * 0.28 }, { 1, 0 })
			halo.Size = NumberSequence.new(taille * (if special then 4 else 2.6))
		end
		function comete.arreter()
			flammes.Enabled, poudre.Enabled, halo.Enabled = false, false, false
		end
		comete.regler(balle.Size.X)
		flammes.Enabled, poudre.Enabled, halo.Enabled = true, true, true
		return comete
	end

	-- un soleil de rayons derrière le personnage gagné
	function VFX.rayons(centre: Vector3, couleur: Color3, nombre: number, long: number)
		local milieu = point(CFrame.new(centre), 600)
		local liste = {}
		for i = 1, nombre do
			local bout = point(CFrame.new(centre), 600)
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1 = milieu, bout
			b.Width0, b.Width1 = 0.1, long * 3.4 / nombre
			b.FaceCamera, b.Segments = true, 4
			b.Color = ColorSequence.new(couleur:Lerp(BLANC, 0.5), couleur)
			b.LightEmission, b.LightInfluence, b.Brightness = 0.8, 0, 1.5
			b.Transparency = courbe({ 0, 0.35 }, { 0.5, if i % 2 == 0 then 0.6 else 0.75 }, { 1, 1 })
			b.Parent = bout
			liste[i] = bout
		end
		local rayons = {}
		-- vers = de la caméra vers le personnage ; ouvre va de 0 à 1
		function rayons.placer(vers: Vector3, tour: number, ouvre: number)
			local plan = CFrame.lookAt(centre, centre + vers)
			for i, bout in liste do
				local a = tour + i / nombre * math.pi * 2
				bout.WorldPosition = (plan * CFrame.new(math.cos(a) * long * ouvre, math.sin(a) * long * ouvre, 0)).Position
			end
		end
		function rayons.enlever()
			milieu:Destroy()
			for _, bout in liste do
				bout:Destroy()
			end
		end
		return rayons
	end
end

local function impactSol(joueur, pos)
	local p = Config.Puissance(joueur:GetAttribute("Force") or 0)
	if joueur == moi and visee then
		p = math.max(p, 0.5) -- toujours intense pendant la scène de tir
	end
	local sol = pos - Vector3.new(0, 0.66, 0)
	local couleur = Color3.fromRGB(255, 240, 200):Lerp(Color3.fromRGB(255, 90, 30), p)
	VFX.onde(sol, Vector3.yAxis, 1.2, 3.5 + 8 * p, couleur, 0.4)
	VFX.poussiere(sol, 0.7 + 1.1 * p, math.floor(3 + 5 * p))
	if p > 0.35 then -- le sol crache des étincelles quand on devient fort
		VFX.etincelles(sol, couleur, math.floor(12 * p), 4 + 4 * p, 70)
	end
	if joueur == moi and p > 0.3 then
		secousse = math.max(secousse, 0.35 * p)
	end
end

-- Où est la balle quand le perso la tient ou dribble
local function positionBalle(joueur, d, racine)
	local c = d.corps
	local humanoide = racine.Parent:FindFirstChildOfClass("Humanoid")
	if not c or not c.mainD or not c.mainG or not humanoide then
		return racine.CFrame * Vector3.new(1.8, 0, -1.5)
	end
	if (joueur:GetAttribute("Entraine") or d.tapes) and not d.debutGeste then
		local sol = racine.Position.Y - racine.Size.Y / 2 - humanoide.HipHeight + 0.8
		local phase, h = etatDribble(d)
		local de = if d.partDeDroite then c.mainD.Position else c.mainG.Position
		local vers = if d.partDeDroite then c.mainG.Position else c.mainD.Position
		local entre = de:Lerp(vers, phase) + racine.CFrame.LookVector * 0.6
		return Vector3.new(entre.X, sol + math.max(entre.Y - 0.9 - sol, 0.5) * h, entre.Z)
	end
	return (c.mainD.Position + c.mainG.Position) / 2 + racine.CFrame.LookVector * 0.4 + Vector3.new(0, 0.3, 0)
end

-- ===== CAMÉRA ET BARRE PENDANT LA VISÉE =====

local function majVisee()
	local v = visee
	if not v or not v.racine.Parent then
		return
	end
	local temps = os.clock() - v.debut
	local score = Config.ScoreBarre(v.fige or temps)
	local bon = score >= Config.ScoreReussite
	curseur.Position = UDim2.fromScale(score / Config.ScoreMax, 0.5)
	chiffre.Text = tostring(math.floor(score))
	local v01 = score / Config.ScoreMax
	chiffre.TextColor3 = if bon
		then Color3.fromRGB(70, 240, 110)
		elseif v01 < 0.45 then Color3.fromRGB(235, 60, 55):Lerp(Color3.fromRGB(255, 135, 40), v01 / 0.45)
		else Color3.fromRGB(255, 135, 40):Lerp(Color3.fromRGB(255, 230, 70), (v01 - 0.45) / 0.45)

	-- gros plan de face, le perso à gauche de l'écran, et la tension qui monte
	local cam = workspace.CurrentCamera
	local tension = math.clamp(temps / 5, 0, 1)
	local recul = 9.5 - 2.5 * tension
	local base = v.racine.CFrame
	local cible = CFrame.lookAt(base * Vector3.new(2.5, 0.2, -recul), base * Vector3.new(-recul * 0.42, 0.6, 0))
	local coeur = math.max(math.sin(temps * (5 + 5 * tension)), 0) ^ 6 -- battement de cœur
	local tremble = 0.02 + 0.07 * tension
	local bruit = CFrame.Angles(math.noise(temps * 6, 1) * tremble, math.noise(temps * 6, 7) * tremble, math.noise(temps * 4, 3) * tremble * 1.5)
	local melange = math.clamp(temps / 0.7, 0, 1)
	melange = 1 - (1 - melange) ^ 3
	cam.CFrame = v.camDepart:Lerp(cible, melange) * bruit
	cam.FieldOfView = 70 - 12 * melange - 6 * tension - 3 * coeur
	contour.Thickness = 4 + 4 * coeur
end

RunService:BindToRenderStep("UsBasket", Enum.RenderPriority.Camera.Value + 1, function(dt)
	majVisee()

	for joueur, d in dribbles do
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		d.balle.Transparency = if racine and not d.enVol then 0 else 1
		if racine then
			local cible = positionBalle(joueur, d, racine)
			-- petit lissage quand on passe du dribble à la balle tenue
			local entraine = joueur:GetAttribute("Entraine") == true or d.tapes == true
			if entraine ~= d.etaitEntraine then
				d.etaitEntraine = entraine
				d.transition = 1
			end
			d.transition = math.max((d.transition or 0) - dt * 5, 0)
			d.rotation = (d.rotation or 0) + (if entraine then dt * 6 else 0)
			local pos = cible:Lerp(d.balle.Position, d.transition * 0.8)
			if entraine and not d.touche and not d.debutGeste and d.transition <= 0 and etatDribble(d) >= 0.5 then
				d.touche = true
				impactSol(joueur, pos)
				-- le rebond vient de la balle : celui des voisins s'entend de loin, moins fort
				local volume = if joueur == moi then 0.8 else 0.6
				Sons.Jouer("rebond", 0.94 + math.random() * 0.12, volume, d.balle)
				if math.random() < 0.14 then -- de temps en temps, une semelle qui crisse
					Sons.Jouer("crissement", 0.9 + math.random() * 0.25, volume, d.balle)
				end
			end
			d.balle.CFrame = CFrame.new(pos) * racine.CFrame.Rotation * CFrame.Angles(-d.rotation, 0, 0)
		end
	end

	if secousse > 0.01 then
		local cam = workspace.CurrentCamera
		cam.CFrame *= CFrame.new((math.random() - 0.5) * secousse, (math.random() - 0.5) * secousse, 0)
		secousse *= math.exp(-8 * dt)
	end
end)

-- ===== TIR =====
local boucleTir = false -- vrai : on se remet à viser après chaque tir
local GuiService = game:GetService("GuiService")
local boutonQuitter = Kit.bouton(gui, avecTouche("QUITTER", "X"), UDim2.new(1, -20, 1, -25), UDim2.fromOffset(160, 50), "rouge", 19)
boutonQuitter.AnchorPoint = Vector2.new(1, 1)
boutonQuitter.Visible = false
boutonQuitter.Parent = gui

local function dansMaZone(): boolean
	local racine = moi.Character and moi.Character:FindFirstChild("HumanoidRootPart")
	local base = baseDe(moi)
	return racine ~= nil and base ~= nil and Config.DansZone(racine.Position, Vector3.new(base.tirX, 0, 0), Config.TailleTir, 0.5)
end

local function finirVisee()
	visee = nil
	jauge.Visible = false
	modeCinema(false)
end

-- Le joueur arrête la barre : le perso finit ses deux tapes puis tire
local function arreterBarre()
	local v = visee
	if not v or v.fige then
		return
	end
	v.fige = os.clock() - v.debut -- le moment de l'arrêt : le serveur en calcule le score
	chiffre.TextSize = 130
	Sons.Jouer("stop")
	TweenService:Create(chiffre, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { TextSize = 80 }):Play()
	secousse = 0.5
end

local function commencerVisee()
	local perso = moi.Character
	local racine = perso and perso:FindFirstChild("HumanoidRootPart")
	local d = dribbles[moi]
	if monTir or not racine or not d or not dansMaZone() then
		return
	end
	monTir = true
	racine.AssemblyLinearVelocity = Vector3.zero
	racine.CFrame = CFrame.new(baseDe(moi).tirX, racine.Position.Y, 0) -- au centre, face au terrain
	racine.Anchored = true
	workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
	boucleTir = true
	local v = { debut = os.clock(), racine = racine, camDepart = workspace.CurrentCamera.CFrame, fige = nil, annule = false }
	visee = v
	tirer:FireServer("viser")
	jauge.Visible = true
	modeCinema(true)

	-- transition, puis deux tapes sur le sol
	task.wait(0.45)
	d.partDeDroite = false
	for _ = 1, 2 do
		if v.annule then
			return
		end
		d.tapes = true
		d.partDeDroite = not d.partDeDroite
		d.dernierUs = os.clock()
		d.duree = Config.TempsTape
		d.touche = false
		direHuss(moi)
		task.wait(Config.TempsTape)
	end
	d.tapes = nil

	-- il attend, la tension monte...
	while not v.fige and not v.annule do
		RunService.Heartbeat:Wait()
	end
	if v.annule then
		return
	end
	task.wait(0.4)
	racine.Anchored = false
	tirer:FireServer(v.fige)
	-- sécurité : si le serveur ne répond pas, on rend la main au joueur
	task.delay(3, function()
		if visee == v then
			finirVisee()
			workspace.CurrentCamera.FieldOfView = 70
			workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
			monTir = false
			boucleTir = false
		end
	end)
end

-- Sortir de la boucle de tir. Le perso reste dans la zone, libre de bouger
local function quitterTir()
	boucleTir = false
	local v = visee
	if v and not v.fige then
		v.annule = true
		dribbles[moi].tapes = nil
		finirVisee()
		if v.racine.Parent then
			v.racine.Anchored = false
		end
		workspace.CurrentCamera.FieldOfView = 70
		workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
		monTir = false
	end
end
boutonQuitter.Activated:Connect(quitterTir)
GuiService.MenuOpened:Connect(quitterTir) -- Échap ouvre le menu Roblox et arrête aussi la boucle

local function actionTir()
	if visee then
		arreterBarre()
	else
		commencerVisee()
	end
end
bouton.Activated:Connect(actionTir)
UserInputService.InputBegan:Connect(function(input, dejaTraite)
	if dejaTraite then
		return
	end
	if input.KeyCode == Enum.KeyCode.E then
		actionTir()
	elseif input.KeyCode == Enum.KeyCode.X then
		quitterTir()
	elseif visee and (input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch) then
		arreterBarre()
	end
end)

local etaitDedans, vise = true, false
RunService.Heartbeat:Connect(function()
	local dedans = dansMaZone()
	if dedans and not etaitDedans then
		task.spawn(commencerVisee) -- entrer dans la zone lance la scène
	end
	etaitDedans = dedans

	bouton.Visible = dedans and (not monTir or visee ~= nil)
	if vise ~= (visee ~= nil) then -- seulement quand ça change
		vise = visee ~= nil
		Kit.majBouton(bouton, avecTouche(if vise then "STOP !" else "TIRER", "E"), if vise then "vert" else "orange")
	end
	boutonQuitter.Visible = boucleTir
	-- on cache les panneaux de près : ils passaient devant le texte de la force
	local commun, terrain = workspace:FindFirstChild("MondeCommun"), workspace:FindFirstChild("Base_" .. moi.Name)
	if terrain and commun then
		local zoneTir = commun:FindFirstChild("ZoneTir")
		local ici = zoneTir and zoneTir:FindFirstChild("PanneauZone")
		local entrainement = terrain:FindFirstChild("Entrainement")
		local autre = entrainement and entrainement:FindFirstChild("PanneauZone")
		if ici then
			ici.Enabled = not dedans and not monTir
		end
		if autre then
			autre.Enabled = moi:GetAttribute("Entraine") ~= true and not monTir
		end
	end
end)

local function ajouterTrainee(balle, joueur, special)
	local r = balle.Size.X / 2
	local haut, bas = Instance.new("Attachment"), Instance.new("Attachment")
	haut.Position = Vector3.new(r * 0.8, 0, 0)
	bas.Position = Vector3.new(-r * 0.8, 0, 0)
	haut.Parent = balle
	bas.Parent = balle
	local trainee = Instance.new("Trail")
	trainee.Attachment0 = haut
	trainee.Attachment1 = bas
	trainee.Lifetime = 0.45
	trainee.LightEmission = 0.6
	trainee.Color = (Balles.Trainee(joueur:GetAttribute("Trainee")) or Balles.Trainees[1]).couleur
	trainee.Transparency = NumberSequence.new(0.2, 1)
	trainee.WidthScale = NumberSequence.new(1, 0)
	trainee.Parent = balle
	local coeur = trainee:Clone() -- un cœur blanc, plus fin et plus court
	coeur.Color = ColorSequence.new(Color3.new(1, 1, 1))
	coeur.WidthScale = NumberSequence.new(0.45, 0)
	coeur.Lifetime = 0.22
	coeur.LightEmission = 1
	coeur.Parent = balle
	return VFX.comete(balle, trainee.Color, special)
end

-- Appelle action(t) à chaque image, avec t de 0 à 1
local function animer(duree, action)
	local t0 = os.clock()
	while true do
		local t = math.min((os.clock() - t0) / duree, 1)
		action(t)
		if t >= 1 then
			return
		end
		RunService.RenderStepped:Wait()
	end
end

-- ===== EFFETS DE VITESSE =====
-- traits de vitesse qui filent vers les bords de l'écran
local traits = {}
for i = 1, 34 do
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.BorderSizePixel = 0
	f.BackgroundColor3 = Color3.new(1, 1, 1)
	f.Visible = false
	f.ZIndex = 0
	f.Parent = gui
	traits[i] = f
end
local function montrerVitesse(force) -- 0 = rien, 1 = maximum
	local ecran = gui.AbsoluteSize
	for _, f in traits do
		f.Visible = force > 0.03 and math.random() < 0.35 + 0.6 * force
		if f.Visible then
			local a = math.random() * math.pi * 2
			local rayon = 0.42 + math.random() * 0.3
			f.Position = UDim2.fromScale(0.5 + math.cos(a) * rayon, 0.5 + math.sin(a) * rayon)
			f.Size = UDim2.fromOffset(ecran.X * (0.08 + 0.22 * force * math.random()), 2 + 3 * force * math.random())
			f.Rotation = math.deg(math.atan2(math.sin(a) * ecran.Y, math.cos(a) * ecran.X))
			f.BackgroundTransparency = 1 - 0.65 * force * math.random()
		end
	end
end

local ecranBlanc = Instance.new("Frame")
ecranBlanc.Size = UDim2.fromScale(1, 1)
ecranBlanc.BackgroundColor3 = Color3.new(1, 1, 1)
ecranBlanc.BackgroundTransparency = 1
ecranBlanc.BorderSizePixel = 0
ecranBlanc.ZIndex = 9
ecranBlanc.Parent = gui
local function flash(couleur, opacite, duree)
	ecranBlanc.BackgroundColor3 = couleur
	ecranBlanc.BackgroundTransparency = 1 - math.min(opacite, 0.6) -- jamais tout blanc : c'est désagréable pour les yeux
	TweenService:Create(ecranBlanc, TweenInfo.new(duree), { BackgroundTransparency = 1 }):Play()
end

local function trembler(cf)
	return cf * CFrame.new((math.random() - 0.5) * secousse, (math.random() - 0.5) * secousse, 0) * CFrame.Angles(0, 0, (math.random() - 0.5) * secousse * 0.05)
end

-- ===== APPARITION DU BONHOMME GAGNÉ =====
local gainRecu = nil
ReplicatedStorage:WaitForChild("GainBonhomme").OnClientEvent:Connect(function(id, nouveau, nombre, chance)
	gainRecu = { nom = id, nouveau = nouveau, nombre = nombre, chance = chance }
end)

local texteNom = creerTexte(UDim2.fromScale(0.5, 0.62), UDim2.fromOffset(900, 60), 48)
local texteRarete = creerTexte(UDim2.fromScale(0.5, 0.715), UDim2.fromOffset(900, 40), 28)
local texteNouveau = creerTexte(UDim2.fromScale(0.5, 0.54), UDim2.fromOffset(700, 50), 36)
local texteBonus = creerTexte(UDim2.fromScale(0.5, 0.775), UDim2.fromOffset(900, 34), 24)
local boutonContinuer = Kit.bouton(gui, "CONTINUER", UDim2.new(0.5, 0, 1, -25), UDim2.fromOffset(240, 62), "vert", 26)
boutonContinuer.Name = "Continuer"
boutonContinuer.AnchorPoint = Vector2.new(0.5, 1)
boutonContinuer.Visible = false
boutonContinuer.ZIndex = 20
boutonContinuer.Parent = gui

-- Temps → part de la progression. Les plats sont de FAUX ARRÊTS : on croit que c'est fini, puis ça repart
local FAUX_ARRETS = {
	Commun = { { 0, 0 }, { 0.45, 0.6 }, { 0.62, 0.64 }, { 1, 1 } },
	Rare = { { 0, 0 }, { 0.34, 0.4 }, { 0.5, 0.43 }, { 1, 1 } },
	Epique = { { 0, 0 }, { 0.26, 0.3 }, { 0.4, 0.33 }, { 0.6, 0.66 }, { 0.76, 0.69 }, { 1, 1 } },
	Legendaire = { { 0, 0 }, { 0.2, 0.22 }, { 0.32, 0.24 }, { 0.48, 0.5 }, { 0.62, 0.53 }, { 0.74, 0.76 }, { 0.87, 0.78 }, { 1, 1 } },
	Secret = { { 0, 0 }, { 0.16, 0.18 }, { 0.27, 0.2 }, { 0.4, 0.42 }, { 0.53, 0.45 }, { 0.65, 0.68 }, { 0.84, 0.71 }, { 1, 1 } },
}
local function progression(rarete: string, t: number): number
	local points = FAUX_ARRETS[rarete]
	t = math.clamp(t, 0, 1)
	for i = 2, #points do
		local a, b = points[i - 1], points[i]
		if t <= b[1] then
			local u = (t - a[1]) / (b[1] - a[1])
			return a[2] + (b[2] - a[2]) * (1 - (1 - u) ^ 2) -- part vite, finit doucement
		end
	end
	return 1
end

local function apparition(balle, arrivee, direction, chanceDepart)
	local limite = os.clock() + 3
	while not gainRecu and os.clock() < limite do
		RunService.Heartbeat:Wait()
	end
	local g = gainRecu
	gainRecu = nil
	local info = g and Bonshommes.Trouver(g.nom)
	if not info then
		return
	end
	local cam = workspace.CurrentCamera
	local rarete = Bonshommes.Raretes[info.rarete]
	local version = Bonshommes.Versions[info.version]
	local couleur = rarete.couleur
	local rang = rarete.rang
	local enorme = rang >= 3
	local dureeCharge = Config.TempsApparition[info.rarete] * 0.68
	local e = 1.3
	local base = Vector3.new(arrivee.X, 1, arrivee.Z) - direction * 8
	local posDebut, tailleDebut = balle.Position, balle.Size.X
	local couleurBalle = balle.Color
	local chanceFin = math.max(g.chance or chanceDepart, chanceDepart)
	local camDebut, champ = cam.CFrame, cam.FieldOfView
	local vueCharge = CFrame.lookAt(base - direction * 13 * e + Vector3.new(0, 4.5 * e, 0), base + Vector3.new(0, 2.6 * e, 0))
	if enorme then -- le monde s'assombrit : quelque chose d'énorme arrive
		TweenService:Create(couleurs, TweenInfo.new(dureeCharge * 0.6), { Brightness = -0.28, Contrast = 0.35, Saturation = -0.3 }):Play()
	end

	-- 1. la balle se charge ; le chiffre monte, semble s'arrêter... et repart
	local avant, prochainTic, prochaineOnde = 0, 0, 0.3
	local arreterAspiration = VFX.aspirer(base, (4 + rang) * e, Color3.new(1, 1, 1), Color3.fromRGB(150, 205, 255)) -- blanc-bleu pour toutes : la rareté reste une surprise
	local montee = Sons.Jouer("montee", Sons.Vitesse("montee", dureeCharge)) -- calée pour finir pile sur l'explosion
	animer(dureeCharge, function(t)
		local k = progression(info.rarete, t)
		local elan = math.clamp((k - avant) * 60, 0, 1.5) -- fort quand ça file, nul pendant un faux arrêt
		avant = k
		local pose = adoucir(t / 0.25)
		local taille = tailleDebut + (2.6 * e - tailleDebut) * pose + k * e * (0.5 + 0.35 * rang)
		local tremble = elan * (0.12 + 0.07 * rang) * e
		local but = base + Vector3.new(0, taille / 2 + math.abs(math.sin(k * 16)) * 0.6 * e, 0)
		balle.Size = Vector3.one * taille
		balle.CFrame = CFrame.new(posDebut:Lerp(but, pose) + Vector3.new((math.random() - 0.5) * tremble, 0, (math.random() - 0.5) * tremble)) * CFrame.Angles(0, k * 20, 0)
		balle.Color = couleurBalle:Lerp(Color3.new(1, 1, 1), k * 0.75) -- blanche : la rareté reste une surprise
		if k > 0.3 then
			balle.Material = Enum.Material.Neon
		end
		if k >= prochainTic then
			prochainTic = k + 0.035
			Sons.Jouer("tic", 0.8 + k * 1.1)
		end
		if enorme and t > prochaineOnde then
			prochaineOnde += 0.16
			VFX.onde(base + Vector3.new(0, 0.15, 0), Vector3.yAxis, 14 * e, 1, Color3.new(1, 1, 1), 0.35) -- l'énergie est aspirée
		end
		secousse = math.max(secousse, elan * 0.09 * rang)
		montrerChance(chanceDepart * (chanceFin / chanceDepart) ^ k, 16 * elan)
		cam.CFrame = trembler(camDebut:Lerp(vueCharge, adoucir(t / 0.35)))
		cam.FieldOfView = champ + (60 - champ) * adoucir(t / 0.35) - k * (5 + 3 * rang)
	end)
	montrerChance(chanceFin, 14)

	-- 2. explosion
	balle.Transparency = 1
	arreterAspiration()
	if montee and montee.Parent then
		montee:Stop()
	end
	Sons.Jouer("explosion", 1, 0.5 + 0.12 * rang)
	Sons.Jouer("gain_" .. info.rarete)
	local coeur = base + Vector3.new(0, 2.2 * e, 0)
	VFX.eclat(coeur, couleur, (4 + 1.2 * rang) * e)
	VFX.etincelles(coeur, couleur, 20 + 14 * rang, (7 + 1.6 * rang) * e)
	VFX.poussiere(base + Vector3.new(0, 0.2, 0), (1.6 + 0.5 * rang) * e, 10 + 3 * rang)
	VFX.lumiere(coeur, couleur, 20 + 8 * rang, 3 + 1.5 * rang, 0.9)
	if rang >= 4 then -- légendaire et secret : la foudre tombe tout autour
		for i = 1, 3 * (rang - 2) do
			task.delay(i * 0.09, function()
				local a = i * 2.4
				local pied = base + Vector3.new(math.cos(a), 0, math.sin(a)) * 6 * e
				VFX.eclair(pied + Vector3.new(0, 22 * e, 0), pied, couleur, 0.5 * e)
				VFX.etincelles(pied, couleur, 8, 7, 70)
			end)
		end
	end
	flash(couleur:Lerp(Color3.new(1, 1, 1), 0.6), if enorme then 0.9 else 0.6, if enorme then 0.8 else 0.4)
	TweenService:Create(couleurs, TweenInfo.new(0.35), { Brightness = 0, Contrast = 0, Saturation = 0 }):Play()
	secousse = 0.5 + 0.4 * rang
	for i = 1, rang + 1 do
		task.delay((i - 1) * 0.12, VFX.onde, base + Vector3.new(0, 0.15, 0), Vector3.yAxis, 1, (9 + 6 * i) * e, couleur, 0.6)
	end
	for i = 1, math.min(rang, 4) do
		task.delay((i - 1) * 0.25, VFX.confettis, base + Vector3.new(0, 2 * e, 0), e)
	end
	-- 3. le personnage jaillit en tournant, retombe et prend la pose, jusqu'à ce qu'on appuie sur « Continuer »
	local modele = Bonshommes.Construire(info)
	modele.Parent = workspace
	texteNom.Text = info.affiche
	texteNom.TextColor3 = version.couleur or (if enorme then couleur else Color3.new(1, 1, 1))
	texteRarete.Text = `{rarete.titre}  •  +{formater(Bonshommes.Revenu(info))} $/s`
	texteRarete.TextColor3 = couleur
	-- la taille exacte ne s'affiche jamais : le joueur la découvre à l'œil
	texteBonus.Text = if info.version > 1 then `Version {version.titre} !` else ""
	texteBonus.TextColor3 = version.couleur or Color3.fromRGB(215, 222, 245)
	texteNouveau.Text = if g.nouveau then "NOUVEAU !" else `x{g.nombre}`
	texteNouveau.TextColor3 = if g.nouveau then Color3.fromRGB(90, 255, 120) else Color3.new(1, 1, 1)
	texteNom.TextSize = 10
	TweenService:Create(texteNom, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { TextSize = if enorme then 62 else 48 }):Play()
	local ec = e * info.echelle ^ 0.95 -- la caméra recule pour les grands
	local soleil = VFX.rayons(base + direction * 3 * ec + Vector3.new(0, 2 * ec, 0), couleur, 6 + 2 * rang, (4 + rang) * ec)
	local atterri = false
	local dureeSaut = if enorme then 0.95 else 0.6
	local debut, continuer = os.clock(), false
	local clic = boutonContinuer.Activated:Connect(function()
		continuer = true
	end)
	local touche = UserInputService.InputBegan:Connect(function(input)
		if boutonContinuer.Visible and (input.KeyCode == Enum.KeyCode.E or input.KeyCode == Enum.KeyCode.Return) then
			continuer = true
		end
	end)
	repeat
		local s = os.clock() - debut
		local saut = math.clamp(s / dureeSaut, 0, 1)
		local taille = 0.15 + 0.85 * (1 - (1 - math.min(saut * 1.6, 1)) ^ 3)
		local y = 4 * saut * (1 - saut) * (if enorme then 8 else 5) * e
		if saut >= 1 then
			if not atterri then
				atterri = true
				secousse = 0.4 * rang * math.min(info.echelle, 2)
				Sons.Jouer("explosion", 0.8, 0.6)
				VFX.onde(base + Vector3.new(0, 0.15, 0), Vector3.yAxis, 1, 9 * ec, Color3.new(1, 1, 1), 0.4)
				VFX.poussiere(base + Vector3.new(0, 0.2, 0), 1.6 * ec, 12)
				if enorme then
					VFX.confettis(base + Vector3.new(0, 1, 0), e)
				end
			end
			y = math.abs(math.sin((s - dureeSaut) * 5)) * 0.5 * e
		end
		modele:ScaleTo(math.max(taille, 0.15) * e * info.echelle)
		if saut >= 1 then
			if Bonshommes.Animer(modele, "joie", s - dureeSaut) then
				y = 0 -- il saute déjà tout seul
			end
		else
			Bonshommes.Animer(modele, "repos", s)
		end
		modele:PivotTo((CFrame.lookAt(base, base - direction) + Vector3.new(0, y, 0)) * CFrame.Angles(0, (1 - adoucir(saut)) * math.pi * (if enorme then 8 else 4), 0))
		local tour = math.sin(s * 0.5) * 0.35 -- la caméra se balance doucement autour de lui
		local recul = (CFrame.Angles(0, tour, 0) * -direction) * 10.5 * ec
		local vue = CFrame.lookAt(base + recul + Vector3.new(0, 2.2 * ec, 0), base + Vector3.new(0, 2 * ec, 0))
		cam.CFrame = trembler(vueCharge:Lerp(vue, adoucir(s / 0.8)))
		soleil.placer(vue.LookVector, s * 0.35, adoucir(s / 0.5) * (1 + 0.04 * math.sin(s * 3)))
		cam.FieldOfView = 56
		montrerChance(chanceFin, 14 * (1 - math.clamp(s * 3, 0, 1)))
		boutonContinuer.Visible = s > dureeSaut + 0.5
		RunService.RenderStepped:Wait()
	until continuer
	clic:Disconnect()
	touche:Disconnect()
	boutonContinuer.Visible = false
	Sons.Jouer("clic")
	ReplicatedStorage.Action:FireServer("continuer")
	modele:Destroy()
	soleil.enlever()
	texteNom.Text, texteRarete.Text, texteNouveau.Text, texteBonus.Text = "", "", "", ""
end

-- ===== TIR SPÉCIAL, style animé : tout s'arrête, l'énergie se charge, silence... et ça part =====
local function chargeSpeciale(joueur, d, racine)
	local cestMoi = joueur == moi
	local cam = workspace.CurrentCamera
	local or1, violet = Color3.fromRGB(255, 205, 70), Color3.fromRGB(170, 80, 255)
	d.special = os.clock()
	local aura = Instance.new("Part")
	aura.Shape = Enum.PartType.Ball
	aura.Material = Enum.Material.ForceField
	aura.Color = or1
	aura.Anchored = true
	aura.CanCollide = false
	aura.CanQuery = false
	aura.CastShadow = false
	aura.Parent = workspace
	local arreterAspiration = VFX.aspirer(racine and racine.Position - Vector3.new(0, 2.7, 0) or Vector3.zero, 11, or1, violet)
	if cestMoi then
		cam.CameraType = Enum.CameraType.Scriptable
		modeCinema(true)
		TweenService:Create(couleurs, TweenInfo.new(0.4), { Brightness = -0.35, Contrast = 0.55, Saturation = -0.6 }):Play()
		Sons.Jouer("charge")
	end
	local prochaine, silence = 0, false
	animer(Config.TempsSpecial, function(t)
		if not racine or not racine.Parent then
			return
		end
		local base = racine.CFrame
		local charge = math.clamp((t - 0.2) / 0.55, 0, 1)
		aura.Size = Vector3.one * (3 + 9 * charge) * (1 + 0.06 * math.sin(t * 90))
		aura.Position = base.Position
		aura.Color = or1:Lerp(violet, math.abs(math.sin(t * 14)))
		if t < 0.82 then
			if t > prochaine then -- l'énergie est aspirée depuis le sol
				prochaine = t + 0.07 - 0.03 * charge
				VFX.onde(base.Position - Vector3.new(0, 2.6, 0), Vector3.yAxis, 24, 2, if math.random() < 0.5 then or1 else violet, 0.4)
				local a, pied = math.random() * math.pi * 2, base.Position - Vector3.new(0, 2.7, 0) -- des éclairs partent du corps vers le sol
				VFX.eclair(base.Position, pied + Vector3.new(math.cos(a), 0, math.sin(a)) * (4 + 5 * charge), if math.random() < 0.5 then or1 else violet, 0.14 + 0.2 * charge)
			end
		elseif not silence then -- le grand silence juste avant
			silence = true
			arreterAspiration()
			aura.Transparency = 1
			if cestMoi then
				montrerVitesse(0)
				flash(Color3.new(0, 0, 0), 0.75, 0.35)
			end
		end
		if cestMoi then
			local tremble = if silence then 0 else charge
			secousse = math.max(secousse, tremble * 0.45)
			if not silence then
				montrerVitesse(charge * 0.9)
			end
			local cible
			if t < 0.2 then -- gros plan sur le regard
				cible = CFrame.lookAt(base * Vector3.new(1.2, 1.7, -4.2), base * Vector3.new(0, 1.5, 0))
				cam.FieldOfView = 34
			elseif t < 0.82 then -- contre-plongée qui tourne
				local a = -0.9 + 1.9 * charge
				cible = CFrame.lookAt(base * Vector3.new(math.sin(a) * 9, -1.9, -math.cos(a) * 9), base * Vector3.new(0, 0.9, 0)) * CFrame.Angles(0, 0, 0.14)
				cam.FieldOfView = 62 + 14 * charge
			else -- silence : profil, tout est figé
				cible = CFrame.lookAt(base * Vector3.new(7, 0.2, -1), base * Vector3.new(0, 0.2, 0))
				cam.FieldOfView = 46
			end
			cam.CFrame = trembler(cible)
		end
	end)
	arreterAspiration()
	aura:Destroy()
	d.special = nil
	if cestMoi then
		modeCinema(false)
		TweenService:Create(couleurs, TweenInfo.new(0.15), { Brightness = 0.1, Contrast = 0.2, Saturation = 0.3 }):Play()
		task.delay(1, function()
			TweenService:Create(couleurs, TweenInfo.new(0.6), { Brightness = 0, Contrast = 0, Saturation = 0 }):Play()
		end)
	end
end

-- ===== SPECTATEURS au bord de la piste =====
local CRIS_BIEN = { "Waouh, incroyable !", "Quel tir !", "HUSS !!!", "Trop fort !", "Encore un !" }
local CRIS_RATE = { "Oh, dommage !", "Presque !", "La prochaine !", "Aïe...", "Courage !" }
local spectateurs = {}
local function creerSpectateur(pos: Vector3, h: Random)
	local m = Instance.new("Model")
	m.Name = "Spectateur"
	local cf = CFrame.lookAt(pos, Vector3.new(0, pos.Y, pos.Z + 0.01))
	local maillot = ({ Color3.fromRGB(230, 60, 60), Color3.fromRGB(60, 120, 240), Color3.fromRGB(255, 200, 50), Color3.fromRGB(80, 200, 120), Color3.fromRGB(160, 80, 220) })[h:NextInteger(1, 5)]
	local peau = ({ Color3.fromRGB(255, 215, 180), Color3.fromRGB(210, 160, 115), Color3.fromRGB(140, 95, 65), Color3.fromRGB(95, 65, 45) })[h:NextInteger(1, 4)]
	local function bout(taille, ou, couleur, forme)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Size, p.CFrame, p.Color, p.Material = taille, cf * ou, couleur, Enum.Material.SmoothPlastic
		if forme then
			p.Shape = forme
		end
		p.Parent = m
		return p
	end
	m.PrimaryPart = bout(Vector3.new(1.8, 2, 1.1), CFrame.new(0, 2.4, 0), maillot)
	bout(Vector3.new(1.6, 1.5, 1), CFrame.new(0, 0.75, 0), Color3.fromRGB(45, 50, 75))
	bout(Vector3.one * 1.7, CFrame.new(0, 4.1, 0), peau, Enum.PartType.Ball)
	for _, c in { -1, 1 } do
		bout(Vector3.new(0.5, 2, 0.5), CFrame.new(c * 1.25, 3.4, 0) * CFrame.Angles(0, 0, -c * 0.4), peau)
	end
	m.Parent = workspace
	local s = { modele = m, cf = m:GetPivot(), phase = h:NextNumber(0, 6), excite = 0 }
	table.insert(spectateurs, s)
	return s
end
task.spawn(function()
	local h = Random.new(21)
	for i in Config.Zones do
		local de, a = Config.LimitesZone(i)
		local pas = math.max((a - de) / 7, 24)
		for dist = de + pas * 0.5, a, pas do
			for _, c in { -1, 1 } do
				if h:NextNumber() < 0.75 then
					creerSpectateur(Vector3.new(c * h:NextNumber(24.5, 26.5), 1, -dist + h:NextNumber(-5, 5)), h)
				end
			end
		end
		task.wait()
	end
end)
local function bulle(modele, contenu, couleur, hauteur)
	local g = Instance.new("BillboardGui")
	g.Size = UDim2.fromOffset(230, 46)
	g.StudsOffsetWorldSpace = Vector3.new(0, hauteur, 0)
	g.AlwaysOnTop = true
	g.Adornee = modele.PrimaryPart
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.FontFace = Kit.Police
	t.TextSize = 24
	t.TextColor3 = couleur
	t.TextStrokeTransparency = 0
	t.Text = contenu
	t.Parent = g
	g.Parent = modele
	Debris:AddItem(g, 1.8)
end
local function reagir(centre: Vector3, reussi: boolean)
	Sons.Jouer(if reussi then "foule_joie" else "foule_rate", 0.97 + math.random() * 0.06)
	-- toujours quelques personnes près du panier
	local h = Random.new()
	local venus = {}
	for i = 1, 3 do
		local c = if i % 2 == 0 then -1 else 1
		table.insert(venus, creerSpectateur(Vector3.new(c * h:NextNumber(12, 17), 1, centre.Z + h:NextNumber(-3, 9)), h))
	end
	for i, s in venus do
		s.excite = if reussi then 1 else 0
		task.delay(i * 0.18, function()
			local cris = if reussi then CRIS_BIEN else CRIS_RATE
			bulle(s.modele, cris[math.random(#cris)], if reussi then Color3.fromRGB(255, 235, 110) else Color3.fromRGB(215, 225, 245), 4.5)
		end)
		task.delay(6, function()
			local k = table.find(spectateurs, s)
			if k then
				table.remove(spectateurs, k)
			end
			s.modele:Destroy()
		end)
	end
end
RunService.Heartbeat:Connect(function()
	local cam = workspace.CurrentCamera.CFrame.Position
	local temps = os.clock()
	for _, s in spectateurs do
		if math.abs(s.cf.Position.Z - cam.Z) < 320 then
			s.modele:PivotTo(s.cf + Vector3.new(0, math.abs(math.sin(temps * (5 + 5 * s.excite) + s.phase)) * (0.5 + 1.2 * s.excite), 0))
		end
	end
end)

volBalle.OnClientEvent:Connect(function(joueur, depart, arrivee, entree, duree, distancePanier, centre, special)
	local d = dribbles[joueur]
	if not d then
		return
	end
	local cestMoi = joueur == moi
	local cam = workspace.CurrentCamera
	local perso = joueur.Character
	local racine = perso and perso:FindFirstChild("HumanoidRootPart")
	local humanoide = perso and perso:FindFirstChildOfClass("Humanoid")

	-- 1. LE GESTE : le perso se tourne vers le panier, fléchit, saute et lance
	if cestMoi then
		gainRecu = nil
	end
	if special then
		if cestMoi then
			finirVisee()
		end
		if racine then
			racine.CFrame = CFrame.lookAt(racine.Position, Vector3.new(arrivee.X, racine.Position.Y, arrivee.Z))
		end
		chargeSpeciale(joueur, d, racine)
	end
	d.debutGeste = os.clock()
	if cestMoi and racine and humanoide then
		local vise = Vector3.new(arrivee.X, racine.Position.Y, arrivee.Z)
		racine.CFrame = CFrame.lookAt(racine.Position, vise)
		task.delay(Config.TempsGeste * 0.45, function()
			humanoide.Jump = true
		end)
	end
	if cestMoi and racine then
		-- la caméra passe d'un coup derrière lui pendant qu'il lance
		finirVisee()
		cam.CameraType = Enum.CameraType.Scriptable
		local avant, champ = cam.CFrame, cam.FieldOfView
		animer(Config.TempsGeste, function(t)
			local base = racine.CFrame
			local k = 1 - (1 - t) ^ 3
			-- elle tourne autour du perso au lieu de le traverser
			local depuis = base:PointToObjectSpace(avant.Position)
			local a1, a2 = math.atan2(depuis.X, depuis.Z), math.rad(20)
			local r = Vector2.new(depuis.X, depuis.Z).Magnitude
			local angleCam, rayon = a1 + (a2 - a1) * k, r + (12 - r) * k
			local place = base * Vector3.new(math.sin(angleCam) * rayon, depuis.Y + (1 - depuis.Y) * k, math.cos(angleCam) * rayon)
			local regard = (base * Vector3.new(0, 0.6, 0)):Lerp(base * Vector3.new(0, 5, -14), k * k)
			cam.CFrame = CFrame.lookAt(place, regard)
			cam.FieldOfView = champ + (78 - champ) * k
		end)
	else
		task.wait(Config.TempsGeste)
	end

	-- 2. LE VOL : la balle part vraiment des mains
	if racine and racine.Parent then
		depart = positionBalle(joueur, d, racine)
	end
	d.enVol = true
	if cestMoi then
		Sons.Jouer("lancer")
		Sons.Jouer("fusee", if special then 0.8 else 1)
		Sons.Zone(Config.Zones[1].nom)
	end
	local trajet = arrivee - depart
	local distance = trajet.Magnitude
	local direction = Vector3.new(trajet.X, 0, trajet.Z).Unit
	local balle = creerBalle(1.6)
	balle.Position = depart
	habillerBalle(balle, joueur)
	local comete = ajouterTrainee(balle, joueur, special)
	local tailleFin = Config.TailleBalle(distancePanier)
	-- même très loin, la balle reste basse : on vole DANS les niveaux, pas au-dessus
	local hauteurArc = 12 + 72 * (1 - math.exp(-distance / 350))
	-- parabole normale de près ; de loin, la courbe se bombe pour que la balle PLONGE toujours dans le panier (environ 45°)
	local bombe = math.clamp(distance * 0.9 / (2 * hauteurArc), 2, 8)
	local camDepart = cam.CFrame
	if cestMoi then
		cam.CameraType = Enum.CameraType.Scriptable
	end
	-- elle part comme une fusée puis ralentit près du panier
	local function avancement(t)
		return 1 - (1 - t) ^ 1.7
	end
	local function positionVol(k)
		return depart:Lerp(arrivee, k) + Vector3.new(0, hauteurArc * (1 - math.abs(2 * k - 1) ^ bombe), 0)
	end
	-- LE DÉPART : onde de choc, flash, secousse et recul de la caméra
	local versLeHaut = (positionVol(0.05) - depart).Unit
	local feu = Color3.fromRGB(255, 190, 80)
	VFX.onde(depart, versLeHaut, 1, 16, Color3.new(1, 1, 1), 0.45)
	VFX.onde(Vector3.new(depart.X, 1.2, depart.Z), Vector3.yAxis, 2, 26, feu, 0.55)
	VFX.eclat(depart, feu, if special then 9 else 5)
	VFX.etincelles(depart, feu, if special then 60 else 28, 11)
	VFX.poussiere(Vector3.new(depart.X, 0.6, depart.Z), if special then 4 else 2.6, 14)
	VFX.lumiere(depart, feu, 28, if special then 8 else 4, 0.5)
	if cestMoi then
		flash(Color3.new(1, 1, 1), 0.55, 0.3)
		secousse = if special then 3 else 1.6
	end
	local prochainAnneau = 0.06
	-- la balle traverse les environnements : le nom s'affiche, et la nuit tombe vers la Lune
	local lumiere = game:GetService("Lighting")
	local heure = lumiere.ClockTime
	local zoneActuelle = Config.Zones[1].nom
	if special then -- la balle devient un soleil
		balle.Material = Enum.Material.Neon
		balle.Color = Color3.fromRGB(255, 215, 90)
		for i = 1, 4 do
			task.delay(i * 0.09, VFX.onde, depart, versLeHaut, 2, 30 + i * 12, if i % 2 == 0 then Color3.fromRGB(170, 80, 255) else feu, 0.6)
		end
	end
	local debutLune = Config.LimitesZone(#Config.Zones)
	animer(duree, function(t)
		local k = avancement(t)
		local pos = positionVol(k)
		local avance = (positionVol(math.min(k + 0.01, 1)) - positionVol(math.max(k - 0.01, 0))).Unit
		local vitesse = (1 - t) ^ 0.7 -- 1 au départ, 0 à l'arrivée
		balle.Size = Vector3.one * (1.6 + (tailleFin - 1.6) * k)
		balle.CFrame = CFrame.new(pos) * CFrame.Angles(k * duree * 16, 0, 0)
		-- elle perce des anneaux d'air
		if k >= prochainAnneau and k < 0.75 then
			prochainAnneau += 0.11
			comete.regler(balle.Size.X)
			VFX.onde(pos, avance, balle.Size.X, balle.Size.X * 5 + distance * 0.02, Color3.new(1, 1, 1), 0.5)
		end
		if cestMoi then
			-- d'abord la caméra reste au sol et regarde la balle filer, puis elle la rattrape
			local sec = t * duree
			local auSol = CFrame.lookAt(camDepart.Position, pos)
			local recul = (10 + distance * 0.035 * vitesse) * (0.55 + 0.9 * vitesse) + 6
			local derriere = CFrame.lookAt(pos - avance * recul * 0.8 - direction * recul * 0.35 + Vector3.new(math.min(recul * 0.22, 11), recul * 0.32, 0), pos + avance * recul * 0.5)
			local rattrape = adoucir((sec - 0.3) / 0.55)
			secousse = math.max(secousse, 0.28 * vitesse)
			cam.CFrame = trembler(auSol:Lerp(derriere, rattrape))
			cam.FieldOfView = 70 + 38 * vitesse * adoucir(sec / 0.18) - 8 * adoucir((t - 0.8) / 0.2)
			montrerVitesse(vitesse * math.clamp(sec / 0.15, 0, 1))
		end
		if cestMoi then
			local zone = zoneA(-pos.Z)
			if zone ~= zoneActuelle then
				zoneActuelle = zone
				Paysage.Ambiance(zone, 0.7)
				Sons.Zone(zone)
				flash(Styles.Zones[zone].contour:Lerp(Color3.new(1, 1, 1), 0.5), 0.3, 0.4)
				VFX.onde(pos, avance, balle.Size.X * 2, balle.Size.X * 12, Styles.Zones[zone].contour, 0.7)
				VFX.etincelles(pos, Styles.Zones[zone].contour, 26, 8 + balle.Size.X * 2)
			end
			-- la chance grimpe avec la distance parcourue
			montrerChance(Config.ChanceDistance(math.min(-pos.Z, distancePanier)) * (if special then 1 + (Config.BonusSpecial - 1) * k else 1), 14 * vitesse, zoneActuelle)
			lumiere.ClockTime = heure + (23.9 - heure) * adoucir((-pos.Z - debutLune * 0.8) / (debutLune * 0.4))
		end
	end)
	comete.arreter()
	d.debutGeste = nil
	if cestMoi then
		montrerVitesse(0)
		texteNouveau.Text = ""
		message.TextSize = 42
	end

	-- 3. L'ARRIVÉE
	local reussi = Config.Entrees[entree].rentre
	local rayon = tailleFin / 2
	local vers = Vector3.new(0, 0, -1) -- du tireur vers la planche
	local camArrivee, champArrivee, debutArrivee = cam.CFrame, cam.FieldOfView, os.clock()
	local function filmer(pos, recul)
		if cestMoi then
			local vue = CFrame.lookAt(centre - vers * recul + Vector3.new(7, 7 + recul * 0.12, 0), centre:Lerp(pos, 0.45))
			local m = adoucir((os.clock() - debutArrivee) / 0.45)
			cam.CFrame = trembler(camArrivee:Lerp(vue, m))
			cam.FieldOfView = champArrivee + (62 - champArrivee) * m
		end
	end
	-- un bond en cloche d'un point à un autre
	local function bond(de, a, hauteur, temps, recul)
		animer(temps, function(t)
			local pos = de:Lerp(a, t) + Vector3.new(0, hauteur * 4 * t * (1 - t), 0)
			balle.CFrame = CFrame.new(pos) * CFrame.Angles(-t * 7, 0, 0)
			filmer(pos, recul or 17)
		end)
	end
	local function choc(pos, couleur, force)
		VFX.onde(pos, Vector3.yAxis, 1, 9 * force, couleur, 0.35)
		VFX.etincelles(pos, couleur, math.floor(16 * force), 8)
		if cestMoi then
			Sons.Jouer(if couleur == Color3.new(1, 1, 1) then "planche" else "arceau", 0.9 + math.random() * 0.2)
			secousse = 0.7 * force
		end
	end
	local orange = Color3.fromRGB(255, 150, 60)
	local dessus = centre + Vector3.new(0, rayon * 0.6, 0) -- juste au-dessus du trou

	if entree == "arceau" then
		local derriere = centre + vers * 2.6 + Vector3.new(0, rayon + 0.2, 0)
		choc(arrivee, orange, 1)
		bond(arrivee, derriere, 4.5, 0.5)
		choc(derriere, orange, 0.7)
		bond(derriere, dessus, 2.2, 0.4)
	elseif entree == "planche" then
		VFX.onde(arrivee + vers * rayon, vers, 1, 9, Color3.new(1, 1, 1), 0.4)
		choc(arrivee, Color3.new(1, 1, 1), 1)
		bond(arrivee, dessus, 0.9, 0.4)
	elseif entree == "tours" then
		choc(arrivee, orange, 0.6)
		animer(1.5, function(t) -- de plus en plus serré, de plus en plus bas
			local a = (1 - (1 - t) ^ 1.3) * math.pi * 2 * 3
			local large = 2.7 - 2.2 * t ^ 3
			local pos = centre + Vector3.new(math.cos(a) * large, (rayon + 0.2) * (1 - t ^ 3) + rayon * 0.6 * t ^ 3, math.sin(a) * large)
			balle.CFrame = CFrame.new(pos) * CFrame.Angles(0, -a, 0)
			filmer(pos, 15)
		end)
	elseif entree == "rebond" then
		if cestMoi then
			afficher("RATÉ... ?", Color3.fromRGB(255, 120, 90))
		end
		choc(arrivee, Color3.new(1, 1, 1), 1.5)
		bond(arrivee, dessus, 11, 0.95, math.min(distancePanier * 0.4, 30) + 12)
	end

	if reussi then
		VFX.confettis(centre, 1)
		VFX.eclat(centre, orange, 5)
		VFX.onde(centre, Vector3.yAxis, 2, 13, orange, 0.5)
		VFX.etincelles(centre, Color3.fromRGB(255, 220, 90), 30, 10)
		VFX.lumiere(centre, orange, 26, 4, 0.6)
		if cestMoi then
			Sons.Jouer("filet")
			reagir(centre, true)
			afficher(if entree == "rebond" then "REBOND CHANCEUX !!!" else "PANIER !", Color3.fromRGB(90, 255, 120))
			secousse = 0.4
			message.TextSize = 80
			TweenService:Create(message, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { TextSize = 42 }):Play()
		end
		local haut = balle.Position
		animer(0.45, function(t) -- la balle traverse le filet et tombe
			local pos = haut:Lerp(Vector3.new(centre.X, haut.Y, centre.Z), math.min(t * 3, 1)) - Vector3.new(0, 3 * t + 7 * t * t, 0)
			balle.CFrame = CFrame.new(pos)
			filmer(pos, 17)
		end)
		if cestMoi then
			message.Text = ""
			apparition(balle, centre, vers, Config.ChanceDistance(distancePanier) * (if special then Config.BonusSpecial else 1))
		end
	else
		if cestMoi then
			reagir(arrivee, false)
			Sons.Jouer("rate")
		end
		if entree == "sorti" then -- si près... elle tape l'arceau et ressort
			choc(arrivee, orange, 1)
			local cote = if math.random() < 0.5 then -1 else 1
			local sol = Vector3.new(centre.X + cote * 8, 1 + rayon, centre.Z + 7)
			bond(arrivee, sol, 5, 0.75)
			if cestMoi then
				afficher("SI PRÈS !", Color3.fromRGB(255, 190, 80))
				cacherChance()
			end
			if cestMoi then
				Sons.Jouer("rebond", 1, 1.4)
			end
			bond(sol, sol + Vector3.new(cote * 6, 0, 3), 3, 0.4)
		else
			if cestMoi then
				afficher("RATÉ !", Color3.fromRGB(255, 120, 90))
				cacherChance()
			end
			choc(arrivee, Color3.new(1, 1, 1), 1)
			local rebonds = 0
			animer(0.9, function(t) -- trois rebonds de plus en plus petits
				local n = math.min(math.floor(t * 3), 2)
				if cestMoi and n > rebonds then
					rebonds = n
					Sons.Jouer("rebond", 1, 1.4 / n)
				end
				local u = t * 3 - n
				local pos = arrivee + direction * (12 * t) + Vector3.new(0, 4 * u * (1 - u) * 6 / (n * 1.8 + 1), 0)
				balle.CFrame = CFrame.new(pos) * CFrame.Angles(-t * 14, 0, 0)
				if cestMoi then
					local vue = CFrame.lookAt(pos - direction * 24 + Vector3.new(6, 11, 0), pos + direction * 6)
					cam.CFrame = trembler(camArrivee:Lerp(vue, adoucir(t / 0.5)))
				end
			end)
		end
	end
	balle:Destroy()
	if cestMoi then
		cacherChance()
	end

	-- 4. RETOUR en douceur derrière le perso
	d.enVol = false
	if cestMoi then
		lumiere.ClockTime = heure
		Sons.Zone(nil)
		if zoneActuelle ~= Config.Zones[1].nom then
			Paysage.Ambiance(Config.Zones[1].nom, 0.3)
		end
		local debutRetour, champRetour = cam.CFrame, cam.FieldOfView
		animer(0.3, function(t)
			if racine and racine.Parent then
				local cible = CFrame.lookAt(racine.Position - direction * 14 + Vector3.new(0, 6, 0), racine.Position + Vector3.new(0, 1.5, 0))
				cam.CFrame = debutRetour:Lerp(cible, adoucir(t))
				cam.FieldOfView = champRetour + (70 - champRetour) * t
			end
		end)
		cam.FieldOfView = 70
		cam.CameraType = Enum.CameraType.Custom
		monTir = false
		if boucleTir and dansMaZone() then
			task.spawn(commencerVisee) -- on se remet directement à viser
		else
			boucleTir = false
		end
	end
end)

-- ===== BONSHOMMES : le dernier gagné suit le joueur =====
local suiveurs = {} -- [joueur] = { nom, modele, position }

RunService.Heartbeat:Connect(function(dt)
	for _, joueur in Players:GetPlayers() do
		local nom = joueur:GetAttribute("Bonhomme")
		local s = suiveurs[joueur]
		if not nom and s then
			s.modele:Destroy()
			suiveurs[joueur] = nil
			s = nil
		end
		if nom and (not s or s.nom ~= nom) then
			local info = Bonshommes.Trouver(nom)
			if info then
				if s then
					s.modele:Destroy()
				end
				s = { nom = nom, modele = Bonshommes.Construire(info), position = s and s.position, recul = 2.6 + info.echelle * 1.6, echelle = info.echelle }
				s.modele.Parent = workspace
				suiveurs[joueur] = s
			end
		end
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		local humanoide = racine and joueur.Character:FindFirstChildOfClass("Humanoid")
		if s and humanoide then
			local sol = racine.Position.Y - racine.Size.Y / 2 - humanoide.HipHeight
			local cible = racine.CFrame * Vector3.new(-s.recul, 0, 1.5 + s.recul * 0.4)
			cible = Vector3.new(cible.X, sol, cible.Z)
			local avant = s.position or cible
			s.position = avant:Lerp(cible, 1 - math.exp(-5 * dt))
			local vitesse = (s.position - avant).Magnitude / math.max(dt, 0.001)
			local saut = math.abs(math.sin(os.clock() * 9)) * math.clamp(vitesse / 8, 0.12, 1) * 0.9
			-- les pas suivent la vitesse : il ne patine plus, et les géants font de grands pas lents
			s.pas = (s.pas or 0) + dt * (if vitesse > 1.5 then math.clamp(vitesse / 15, 0.6, 1.5) / math.sqrt(s.echelle) else 1)
			if Bonshommes.Animer(s.modele, if vitesse > 1.5 then "marche" else "repos", s.pas) then
				saut = 0
			end
			local regard = racine.CFrame.LookVector
			s.modele:PivotTo(CFrame.lookAt(s.position + Vector3.new(0, saut, 0), s.position + Vector3.new(0, saut, 0) + Vector3.new(regard.X, 0, regard.Z)))
		end
	end
end)
Players.PlayerRemoving:Connect(function(joueur)
	if suiveurs[joueur] then
		suiveurs[joueur].modele:Destroy()
		suiveurs[joueur] = nil
	end
end)

-- ===== LE BANC : les supporters encouragent =====
local CRIS = { "ALLEZ !", "HUSS !", "OUAIS !", "DEFENSE !", "ENCORE !", "GO GO GO !" }
local bancs = {} -- [joueur] = { texte, assis = { modele... } }

local function viderBanc(joueur)
	if bancs[joueur] then
		for _, m in bancs[joueur].assis do
			m:Destroy()
		end
		bancs[joueur] = nil
	end
end

local function crier(modele)
	local g = Instance.new("BillboardGui")
	g.Size = UDim2.fromOffset(160, 40)
	g.StudsOffsetWorldSpace = Vector3.new(0, 6, 0)
	g.MaxDistance = 90
	g.Adornee = modele.PrimaryPart
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.FontFace = Kit.Police
	t.TextSize = 22
	t.TextColor3 = Color3.fromRGB(255, 240, 120)
	t.TextStrokeTransparency = 0
	t.Text = CRIS[math.random(#CRIS)]
	t.Parent = g
	g.Parent = modele
	Debris:AddItem(g, 1.2)
end

RunService.Heartbeat:Connect(function(dt)
	for _, joueur in Players:GetPlayers() do
		local base, texte = baseDe(joueur), joueur:GetAttribute("Etat")
		if base and texte and (not bancs[joueur] or bancs[joueur].texte ~= texte) then
			viderBanc(joueur)
			local b = { texte = texte, assis = {} }
			for _, nom in Menus.lireEtat(joueur).banc do
				local info = Bonshommes.Trouver(nom)
				if info then
					-- sur le banc, les géants se tassent un peu pour laisser de la place aux autres
					local assis = table.clone(info)
					assis.echelle = 1 + (info.echelle - 1) * 0.3
					local m = Bonshommes.Construire(assis)
					m.Parent = workspace
					table.insert(b.assis, m)
				end
			end
			bancs[joueur] = b
		end
		local b = bancs[joueur]
		if b then
			local d = dribbles[joueur]
			local places = Config.Places(joueur:GetAttribute("Stade") or 0)
			local excite = d ~= nil and (d.enVol or d.debutGeste ~= nil)
			for i, m in b.assis do
				local z = (i - (places + 1) / 2) * 2.4
				local saut = math.abs(math.sin(os.clock() * (if excite then 11 else 4) + i * 1.3)) * (if excite then 1.6 else 0.35)
				if Bonshommes.Animer(m, if excite then "joie" else "danse", os.clock() + i * 0.37) then
					saut = 0
				end
				m:PivotTo(base.banc * CFrame.new(-1.8, 2.2 + saut, z) * CFrame.Angles(0, -math.pi / 2, 0))
				if math.random() < dt * (if excite then 1.2 else 0.12) then
					crier(m)
				end
			end
		end
	end
end)
Players.PlayerRemoving:Connect(viderBanc)

-- ===== INTERFACE, TÉLÉPHONE ET GUIDE =====
local function enScene(): boolean
	return monTir
end
RunService.Heartbeat:Connect(function()
	Sons.Musique(if monTir then 0.2 else 1) -- presque rien pendant un tir : place au suspense
end)
local ui = Menus.Creer(gui, enScene, function()
	return visee ~= nil
end)
Telephone.Creer(ui, enScene)
task.spawn(Guide.Creer, ui, enScene, Telephone)

-- ===== ENTRAÎNEMENT : on se place tout seul au centre et on ne bouge plus =====
local place, libre = false, false -- libre : le joueur a voulu sortir, on ne le replace pas avant qu'il quitte la salle
local toucheRelachee, arrivee = false, 0
local aide = creerTexte(UDim2.new(0.5, 0, 1, -64), UDim2.fromOffset(500, 30), 20)
RunService.Heartbeat:Connect(function()
	local base = baseDe(moi)
	local perso = moi.Character
	local racine = perso and perso:FindFirstChild("HumanoidRootPart")
	local humanoide = perso and perso:FindFirstChildOfClass("Humanoid")
	if not base or not racine or not humanoide or monTir then
		place = false
		aide.Text = ""
		return
	end
	local dedans = Config.DansZone(racine.Position, base.salle, Config.TailleEntrainement, 0)
	if not dedans then
		place, libre = false, false
	elseif not place and not libre and Config.DansZone(racine.Position, base.salle, Config.TailleEntrainement - 6, 0) and humanoide.FloorMaterial ~= Enum.Material.Air then
		place, toucheRelachee, arrivee = true, false, os.clock()
		racine.AssemblyLinearVelocity = Vector3.zero
		racine.CFrame = CFrame.new(base.salle.X, racine.Position.Y, base.salle.Z)
		racine.Anchored = true
	elseif place then
		local bouge = humanoide.MoveDirection.Magnitude > 0.1 or humanoide.Jump
		if not bouge then
			toucheRelachee = true
		elseif toucheRelachee and os.clock() - arrivee > 0.5 then
			racine.Anchored = false
			place, libre = false, true
		end
	end
	aide.Text = if place and not ui.unPanneauOuvert() then "Bouge pour sortir de la salle" else ""
end)

-- ===== LA BOUTIQUE derrière le terrain ouvre le shop des balles =====
task.spawn(function()
	workspace:WaitForChild("MondeCommun")
	Paysage.Construire(0)
end)
-- elle s'ouvre toute seule quand on arrive devant, et se referme quand on repart
task.spawn(function()
	local devant = false
	while task.wait(0.15) do
		local racine = moi.Character and moi.Character:FindFirstChild("HumanoidRootPart")
		if racine and not monTir then
			local e = racine.Position - Config.Stand
			local marge = if devant then 4 else 0
			local ici = math.abs(e.X) < 13 + marge and e.Z > -13 - marge and e.Z < 6 + marge
			if ici ~= devant then
				devant = ici
				if ici then
					ui.ouvrirBoutique()
				else
					ui.fermerBoutique()
				end
			end
		end
	end
end)

-- ===== L'ALLÉE DES PERSONNAGES =====
task.spawn(Galerie.Creer)
