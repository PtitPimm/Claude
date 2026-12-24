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
local Effets = require(script.Parent:FindFirstChild("Effets") or ReplicatedStorage:WaitForChild("Effets"))
local Galerie = require(script.Parent:FindFirstChild("Galerie") or ReplicatedStorage:WaitForChild("Galerie"))
local Kit = require(script.Parent:FindFirstChild("Kit") or ReplicatedStorage:WaitForChild("Kit"))
local moi = Players.LocalPlayer
Effets.Preparer()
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
	local maintenant = os.clock()
	if d.special and not d.debutGeste then
		-- charge du tir spécial : il gonfle la poitrine, puis ramène la balle très bas et se ramasse en tremblant.
		-- juste avant de partir, il descend encore d'un cran et ne bouge plus
		local s = maintenant - d.special
		local inspire = adoucir(s / 0.4) - adoucir((s - 0.4) / 0.55)
		local k = adoucir((s - 0.35) / 1.05)
		local fige = adoucir((s - Config.TempsSpecial * 0.82) / 0.3)
		local tremble = k * (1 - fige) * math.sin(s * 44)
		return {
			epaule = 34 + 16 * inspire - 26 * k + 1.2 * tremble, coude = 58 + 8 * inspire + 12 * k + 4 * fige,
			ecart = 30 - 22 * k, taille = 9 * inspire - 34 * k - 4 * fige, torsion = -10 * k,
			poignet = 10 * k + 1.5 * tremble, tete = 5 * inspire + 26 * k + 4 * fige, regard = 10 * k,
		}
	end
	if d.debutGeste then
		local sec = maintenant - d.debutGeste
		local t = sec / Config.TempsGeste -- 1 = la balle part
		local apres = sec - Config.TempsGeste -- secondes depuis le lâcher
		if apres > 1.35 then
			return nil -- les bras sont redescendus : il reprend sa pose normale et regarde la balle filer
		end
		-- on arme : flexion, balle remontée devant le visage, poignet cassé en arrière
		local arme = adoucir(t / 0.45)
		-- puis tout se déplie dans l'ordre : l'épaule, le coude, et le poignet qui fouette au lâcher
		local leve = adoucir((t - 0.42) / 0.5)
		local tend = adoucir((t - 0.48) / 0.5)
		local fouet = adoucir((t - 0.95) / 0.2)
		-- la main gauche ne fait que guider : elle s'écarte de la balle, le bras droit reste tendu, puis tout redescend
		local detache = adoucir(apres / 0.22)
		local baisse = adoucir((apres - 0.6) / 0.7)
		local baisseG = adoucir((apres - 0.35) / 0.7)
		local elan = math.sin(math.clamp(apres / 0.3, 0, 1) * math.pi) -- le bras dépasse un peu, puis revient
		local epaule, coude = 34 + 30 * arme + 100 * leve + 5 * elan, 58 + 47 * arme - 92 * tend - 5 * elan
		local epauleG, coudeG = epaule - 26 * detache, coude + 24 * detache
		local poignet, poignetG = 25 * arme - 88 * fouet, 25 * arme - 38 * fouet
		return {
			epaule = epaule + (12 - epaule) * baisse, coude = coude + (20 - coude) * baisse,
			epauleG = epauleG + (12 - epauleG) * baisseG, coudeG = coudeG + (20 - coudeG) * baisseG,
			poignet = poignet * (1 - baisse), poignetG = poignetG * (1 - baisseG),
			ecart = 30 - 14 * leve - 10 * baisse, taille = (-24 * arme + 34 * leve) * (1 - baisse),
			torsion = 9 * fouet * (1 - baisse), -- l'épaule qui tire passe devant
			tete = 14 * arme + 6 * detache - 8 * baisse,
		}
	elseif joueur:GetAttribute("Entraine") or d.tapes then
		-- une main pousse, casse le poignet et se relâche ; l'autre attend en bas, puis remonte avec la balle
		local phase = etatDribble(d)
		local main = 0.5 + 0.5 * math.cos(phase * math.pi * 2) -- 1 = en haut, 0 = en bas, sans à-coup
		local garde = 0.16 -- la main libre reste un peu levée, prête
		local pousse = if phase < 0.5 then main else garde * adoucir(phase * 2 - 1)
		local recoit = if phase < 0.5 then garde * (1 - adoucir(phase * 2)) else main
		local fouet = 14 - 52 * adoucir(phase / 0.34) + 43 * adoucir((phase - 0.42) / 0.5)
		local accueil = 5 + 9 * adoucir((phase - 0.3) / 0.6)
		local d1 = d.partDeDroite
		local droite, gauche = if d1 then pousse else recoit, if d1 then recoit else pousse
		local cote = math.cos(phase * math.pi) * (if d1 then 1 else -1) -- 1 = balle à droite, -1 = à gauche
		return {
			epaule = 14 + 22 * droite,
			coude = 30 + 50 * droite,
			epauleG = 14 + 22 * gauche,
			coudeG = 30 + 50 * gauche,
			ecart = -6,
			taille = -18 + 6 * main,
			penche = cote * -8,
			torsion = cote * -11,
			poignet = if d1 then fouet else accueil,
			poignetG = if d1 then accueil else fouet,
			tete = -14 + 5 * main, -- il suit la balle des yeux
			regard = cote * -16,
		}
	elseif not d.enVol then
		local souffle = math.sin(maintenant * 2.2)
		if joueur == moi and monTir then -- il vise : balle remontée contre lui, yeux sur le panier, il respire fort
			souffle = math.sin(maintenant * 4)
			local balance = math.sin(maintenant * 1.3)
			return {
				epaule = 40 + 2.5 * souffle, coude = 72 + 2 * souffle, ecart = 28, poignet = 8,
				taille = -9 + 2 * souffle, torsion = 3 * balance, tete = 9 - 1.5 * souffle, regard = -3 * balance,
			}
		end
		return { epaule = 34 + 1.2 * souffle, coude = 58 + 1.5 * souffle, ecart = 30, taille = 0.8 * souffle }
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

-- Les jambes générées ne touchent pas toujours le sol : on descend et on recule le bassin
-- juste ce qu'il faut pour que les pieds restent plantés sous lui. force : 1 = au sol, 0 = en l'air
local function planterPieds(perso, pose, force)
	local humanoide = perso:FindFirstChildOfClass("Humanoid")
	local jambe = if humanoide then humanoide.HipHeight else 2
	local segment, bassin = Vector3.new(0, -jambe / 2, 0), pose.Root.Rotation
	local function pied(hanche, genou)
		local cuisse = bassin * hanche.Rotation
		return cuisse * segment + cuisse * genou.Rotation * segment
	end
	local d, g = pied(pose.RightHip, pose.RightKnee), pied(pose.LeftHip, pose.LeftKnee)
	local milieu = (d + g) / 2
	local plante = Vector3.new(-milieu.X, -jambe - math.min(d.Y, g.Y), -milieu.Z)
	pose.Root = bassin + pose.Root.Position:Lerp(plante, force)
end

-- Où en est le saut du tir. Renvoie le moment à lire dans l'animation générée, et si les pieds sont au sol (0 à 1).
-- La poussée des jambes tombe pile sur le départ du saut, et la réception attend que le perso retouche vraiment le sol
local function momentTir(d, perso)
	local maintenant = os.clock()
	local t, appel = maintenant - d.debutGeste, Config.TempsGeste * 0.45
	if d.gesteSuivi ~= d.debutGeste then
		d.gesteSuivi, d.decolle, d.tombe, d.reception = d.debutGeste, false, false, nil
	end
	if t < appel then
		return 0.2 + 0.4 * math.sin(t / appel * math.pi / 2), 1 -- il descend en freinant
	end
	local s = t - appel
	if not d.reception then
		local racine = perso:FindFirstChild("HumanoidRootPart")
		local vy = if racine then racine.AssemblyLinearVelocity.Y else 0
		d.decolle = d.decolle or vy > 8
		d.tombe = d.tombe or (d.decolle and vy < -8)
		if (d.tombe and vy > -3) or s > 1.5 or (not d.decolle and s > 0.3) then
			d.reception = maintenant
		end
	end
	if d.reception then
		local r = maintenant - d.reception
		return 0.89 + r, adoucir(r / 0.06)
	end
	return 0.6 + 0.24 * adoucir(s / 0.13) + 0.05 * adoucir((s - 0.13) / 0.4), 1 - adoucir(s / 0.12)
end

-- Pose des jambes et du buste, et avec quelle force l'appliquer
local function corpsVoulu(joueur, d, perso)
	if d.special and not d.debutGeste then
		local s = os.clock() - d.special
		local inspire = adoucir(s / 0.4) - adoucir((s - 0.4) / 0.55)
		local k = adoucir((s - 0.35) / 1.05)
		local fige = adoucir((s - Config.TempsSpecial * 0.82) / 0.3)
		return positionBasket(perso, 18 - 9 * inspire + 27 * k + 4 * fige + math.sin(s * 44 + 0.8) * 0.8 * k * (1 - fige)), 1
	end
	if d.debutGeste then
		local moment, sol = momentTir(d, perso)
		local pose = {}
		for _, nom in { "Root", "Waist", "Neck", "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle" } do
			pose[nom] = Clips.Pose(Clips.TirSaute, nom, moment, false)
		end
		planterPieds(perso, pose, sol)
		return pose, 1 - adoucir((moment - 1.1) / 0.28)
	elseif joueur:GetAttribute("Entraine") or d.tapes then
		-- il s'abaisse quand la balle descend et se redresse un peu quand elle remonte
		-- et son poids passe d'une jambe à l'autre, juste avant la balle (les hanches mènent)
		local phase = etatDribble(d)
		local haut = 0.5 + 0.5 * math.cos(phase * math.pi * 2)
		local cote = math.cos(math.clamp(phase * 1.15, 0, 1) * math.pi) * (if d.partDeDroite then 1 else -1)
		return positionBasket(perso, 32 - 11 * haut, 0.28 * cote), 1
	elseif joueur == moi and monTir and not d.enVol then
		-- il attend en respirant, et passe doucement d'un pied sur l'autre
		return positionBasket(perso, 22 + 2.5 * math.sin(os.clock() * 4), 0.09 * math.sin(os.clock() * 1.3)), 1
	end
	return nil, 0
end

-- chaque partie suit la précédente avec un peu de retard : buste, bras, tête, poignets
local RETARDS = {
	taille = 0.75, penche = 0.6, torsion = 0.55,
	epaule = 1, epauleG = 1, ecart = 1, coude = 0.85, coudeG = 0.85,
	tete = 0.4, regard = 0.35, poignet = 0.7, poignetG = 0.7,
}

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
		-- au changement de geste, on part doucement : la nouvelle pose prend le relais sans claquer
		local etat = if d.debutGeste then "tir" elseif d.special then "charge" elseif d.tapes or joueur:GetAttribute("Entraine") then "dribble" else "tenue"
		if etat ~= d.etat then
			d.etat, d.depuisEtat = etat, 0
		end
		d.depuisEtat += dt
		local relais = 0.25 + 0.75 * adoucir(d.depuisEtat / 0.18)
		if racine and not d.debutGeste then
			local v = racine.AssemblyLinearVelocity
			force *= 1 - math.clamp((Vector2.new(v.X, v.Z).Magnitude - 1) / 5, 0, 1)
		end
		d.forceCorps = (d.forceCorps or 0) + (force - (d.forceCorps or 0)) * (1 - math.exp(-14 * relais * dt))
		d.poseCorps = d.poseCorps or {}
		if corps then
			for nom, cf in corps do
				local avant = d.poseCorps[nom] or cf
				d.poseCorps[nom] = avant:Lerp(cf, 1 - math.exp(-30 * relais * dt))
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
			local vitesse = 1 - math.exp(-(if d.debutGeste then 40 else 28) * relais * dt)
			for cle, part in RETARDS do
				p[cle] += (voulue[cle] - p[cle]) * (1 - (1 - vitesse) ^ part)
			end
			d.pose = p
		end
		local p = d.pose
		if p and d.poids > 0 then
			local poids = adoucir(d.poids)
			local function appliquer(j, cf)
				if j then
					j.Transform = j.Transform:Lerp(cf, poids)
				end
			end
			appliquer(c.epauleD, angle(p.epaule, -p.ecart))
			appliquer(c.coudeD, angle(p.coude))
			appliquer(c.epauleG, angle(p.epauleG, p.ecart))
			appliquer(c.coudeG, angle(p.coudeG))
			appliquer(c.poignetD, angle(p.poignet))
			appliquer(c.poignetG, angle(p.poignetG))
			appliquer(c.cou, CFrame.Angles(math.rad(p.tete), math.rad(p.regard), 0))
			-- pendant le tir, l'animation générée penche déjà le buste : on n'ajoute que la moitié
			local part = if d.debutGeste then 0.5 else 1
			d.partTaille = (d.partTaille or part) + (part - (d.partTaille or part)) * (1 - math.exp(-14 * dt))
			if c.taille then -- on ajoute l'inclinaison au mouvement du buste
				c.taille.Transform *= CFrame.identity:Lerp((angle(p.taille * d.partTaille, p.penche) * CFrame.Angles(0, math.rad(p.torsion), 0)), poids)
			end
		end
	end
end)

local visee = nil -- { debut, racine, camDepart, fige }

-- La balle frappe le sol : onde de choc et poussière, plus fortes avec la force
local function impactSol(joueur, pos)
	local p = Config.Puissance(joueur:GetAttribute("Force") or 0)
	if joueur == moi and visee then
		p = math.max(p, 0.5) -- toujours intense pendant la scène de tir
	end
	Effets.Jouer("dribble", pos - Vector3.new(0, 0.7, 0), {
		force = p,
		echelle = 0.7 + 0.8 * p,
		teinte = Color3.fromRGB(255, 225, 160):Lerp(Color3.fromRGB(255, 110, 35), p),
	})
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
	Sons.Suspense(true)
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

local function ajouterTrainee(balle, joueur, tailleFin, duree)
	return Effets.Trainee(balle, Balles.Trainee(joueur:GetAttribute("Trainee")) or Balles.Trainees[1], tailleFin, duree)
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
	ecranBlanc.BackgroundTransparency = 1 - opacite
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
	local charge = Effets.Lancer("chargeBalle", posDebut, { echelle = e })
	Sons.Jouer("montee", Sons.Vitesse("montee", dureeCharge)) -- calée pour finir pile sur l'explosion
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
		charge.Placer(CFrame.new(balle.Position))
		charge.Regler(0.2 + k * 0.8)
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
			Effets.Jouer("aspiration", base + Vector3.new(0, 0.15, 0), { echelle = e }) -- l'énergie est aspirée
		end
		secousse = math.max(secousse, elan * 0.09 * rang)
		montrerChance(chanceDepart * (chanceFin / chanceDepart) ^ k, 16 * elan)
		cam.CFrame = trembler(camDebut:Lerp(vueCharge, adoucir(t / 0.35)))
		cam.FieldOfView = champ + (60 - champ) * adoucir(t / 0.35) - k * (5 + 3 * rang)
	end)
	montrerChance(chanceFin, 14)

	-- 2. explosion
	charge.Arreter()
	balle.Transparency = 1
	Sons.Jouer("explosion", 1, 0.5 + 0.12 * rang)
	Sons.Jouer("gain_" .. info.rarete) -- plus il est rare, plus la récompense est grande
	flash(couleur:Lerp(Color3.new(1, 1, 1), 0.6), if enorme then 0.6 else 0.4, 0.3) -- court : l'explosion doit se voir
	TweenService:Create(couleurs, TweenInfo.new(0.35), { Brightness = 0, Contrast = 0, Saturation = 0 }):Play()
	secousse = 0.5 + 0.4 * rang
	Effets.Jouer("explosion", base + Vector3.new(0, 0.15, 0), { force = rang, echelle = e * (0.75 + 0.1 * rang), teinte = couleur })
	local rayons = Effets.Lancer("rayons", CFrame.new(base), { force = rang, echelle = e * math.max(info.echelle ^ 0.95, 1), teinte = couleur })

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
				Effets.Jouer("atterrissage", base + Vector3.new(0, 0.15, 0), { force = rang, echelle = ec, teinte = couleur })
			end
			y = math.abs(math.sin((s - dureeSaut) * 5)) * 0.5 * e
		end
		rayons.Placer(CFrame.new(base) * CFrame.Angles(0, s * 1.6, 0))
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
	rayons.Arreter()
	texteNom.Text, texteRarete.Text, texteNouveau.Text, texteBonus.Text = "", "", "", ""
end

-- ===== TIR SPÉCIAL, style animé : tout s'arrête, l'énergie se charge, silence... et ça part =====
local function chargeSpeciale(joueur, d, racine)
	local cestMoi = joueur == moi
	local cam = workspace.CurrentCamera
	local or1, violet = Color3.fromRGB(255, 205, 70), Color3.fromRGB(170, 80, 255)
	d.special = os.clock()
	local aura = Effets.Lancer("auraSpeciale", racine and racine.Position or Vector3.zero)
	aura.Regler(0.2)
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
		aura.Placer(CFrame.new(base.Position))
		if t < 0.82 then
			if t > prochaine then -- l'énergie est aspirée depuis le sol
				prochaine = t + 0.07 - 0.03 * charge
				aura.Regler(0.2 + 0.8 * charge)
				local teinte = if math.random() < 0.5 then or1 else violet
				local sol = base.Position - Vector3.new(0, 2.6, 0)
				Effets.Jouer("aspirationSol", sol, { teinte = teinte })
				local a = math.random() * math.pi * 2 -- la foudre court du corps vers le sol
				Effets.Eclair(base.Position, sol + Vector3.new(math.cos(a), 0, math.sin(a)) * (4 + 5 * charge), teinte, 0.25 + 0.3 * charge)
			end
		elseif not silence then -- le grand silence juste avant
			silence = true
			aura.Arreter()
			Effets.Jouer("silence", base.Position)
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
	aura.Arreter()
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
	local tailleFin = Config.TailleBalle(distancePanier)
	local trainee = ajouterTrainee(balle, joueur, tailleFin, duree)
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
	Effets.Jouer(if special then "departSpecial" else "depart", Effets.Axe(depart, versLeHaut))
	Effets.Jouer("souffleSol", Vector3.new(depart.X, 1.2, depart.Z), { echelle = if special then 1.5 else 1 })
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
			Effets.Jouer("percee", Effets.Axe(pos, avance), { echelle = balle.Size.X + distance * 0.004 })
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
				Effets.Jouer("passage", Effets.Axe(pos, avance), { echelle = balle.Size.X, teinte = Styles.Zones[zone].degrade.Keypoints[2].Value })
			end
			-- la chance grimpe avec la distance parcourue
			montrerChance(Config.ChanceDistance(math.min(-pos.Z, distancePanier)) * (if special then 1 + (Config.BonusSpecial - 1) * k else 1), 14 * vitesse, zoneActuelle)
			lumiere.ClockTime = heure + (23.9 - heure) * adoucir((-pos.Z - debutLune * 0.8) / (debutLune * 0.4))
		end
	end)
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
		if entree == "planche" then
			Effets.Jouer("planche", Effets.Axe(pos + vers * rayon, -vers), { echelle = force })
		elseif couleur == Color3.new(1, 1, 1) then -- au sol
			Effets.Jouer(if entree == "court" then "rate" else "sol", pos - Vector3.new(0, rayon - 0.1, 0), { echelle = force })
		else
			Effets.Jouer("arceau", pos - Vector3.new(0, rayon, 0), { echelle = force })
		end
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
		Effets.Jouer("panier", centre, { echelle = if entree == "rebond" or special then 1.4 else 1 })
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
		trainee.Arreter()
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
			Effets.Jouer("sol", sol - Vector3.new(0, rayon - 0.1, 0), { echelle = 0.8 })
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
				if n > rebonds then
					rebonds = n
					Effets.Jouer("sol", arrivee + direction * (12 * t) - Vector3.new(0, rayon - 0.1, 0), { echelle = 0.8 / n })
					if cestMoi then
						Sons.Jouer("rebond", 1, 1.4 / n)
					end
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
