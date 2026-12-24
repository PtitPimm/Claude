-- LE TÉLÉPHONE : des mini-jeux pendant l'entraînement, et des bonus à acheter avec les points
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local function module(nom)
	return require(script.Parent:FindFirstChild(nom) or ReplicatedStorage:WaitForChild(nom)) :: any
end
local Config, Sons = module("Config"), module("Sons")
local moi = Players.LocalPlayer
local rgb = Color3.fromRGB
local Telephone = {}

function Telephone.Creer(UI, enScene)
	local action = ReplicatedStorage:WaitForChild("Action") :: RemoteEvent
	local coque = UI.cadre(UI.gui, UDim2.new(1, -16, 1, -16), UDim2.fromOffset(262, 430), UI.Kit.Creux, 32)
	UI.adapter(coque, 1.05)
	coque.AnchorPoint = Vector2.new(1, 1)
	coque.Visible = false
	coque.Active = true
	coque.ZIndex = 15
	UI.contour(coque, rgb(92, 84, 150), 4)
	local ecran = UI.cadre(coque, UDim2.fromOffset(10, 34), UDim2.new(1, -20, 1, -46), UI.Kit.Nuit, 20)
	ecran.ClipsDescendants = true
	local points = UI.texte(coque, "", UDim2.fromOffset(46, 6), UDim2.new(1, -96, 0, 26), 17, rgb(255, 225, 110), Enum.TextXAlignment.Left)
	local fermer = UI.bouton(coque, "X", UDim2.new(1, -42, 0, 5), UDim2.fromOffset(28, 26), UI.ROUGE, 14)

	UI.Kit.icone(coque, "ticket", UDim2.fromOffset(18, 8), 22)
	local partie = 0 -- change à chaque écran : arrête le jeu précédent
	local accueil
	local function page(titre)
		partie += 1
		ecran:ClearAllChildren()
		UI.arrondi(ecran, 20)
		UI.texte(ecran, titre, UDim2.fromOffset(0, 8), UDim2.new(1, 0, 0, 26), 21)
		return partie
	end
	local function finir(gagnes)
		gagnes = math.min(gagnes, Config.PointsMax)
		page("PARTIE FINIE")
		UI.texte(ecran, `+{gagnes}`, UDim2.fromOffset(0, 90), UDim2.new(1, 0, 0, 70), 60, rgb(255, 225, 110))
		UI.texte(ecran, "points", UDim2.fromOffset(0, 158), UDim2.new(1, 0, 0, 26), 20)
		UI.bouton(ecran, "Accueil", UDim2.new(0.5, -70, 1, -70), UDim2.fromOffset(140, 44), UI.BLEU, 18).Activated:Connect(function()
			accueil()
		end)
		Sons.Jouer("panier", 1.3, 0.6)
		if gagnes > 0 then
			action:FireServer("points", gagnes)
		end
	end

	-- JEU 1 : touche les ballons, évite les bombes
	local function reflexe()
		local moiPartie = page("ATTRAPE !")
		local debut, score = os.clock(), 0
		local compteur = UI.texte(ecran, "0", UDim2.fromOffset(0, 34), UDim2.new(1, 0, 0, 24), 18, rgb(255, 225, 110))
		while os.clock() - debut < 14 and partie == moiPartie do
			local bombe = math.random() < 0.25
			local b = UI.bouton(ecran, "", UDim2.new(math.random() * 0.7, 4, 0.2 + math.random() * 0.6, 0), UDim2.fromOffset(64, 66), if bombe then "rouge" else "bleu", 29, if bombe then "bombe" else "balle")
			b.Activated:Connect(function()
				score = math.max(score + (if bombe then -3 else 1), 0)
				compteur.Text = tostring(score)
				Sons.Jouer(if bombe then "rate" else "piece", 1, 0.7)
				b:Destroy()
			end)
			task.delay(1.15, function()
				b:Destroy()
			end)
			task.wait(math.max(0.62 - (os.clock() - debut) * 0.018, 0.36))
		end
		if partie == moiPartie then
			finir(score)
		end
	end

	-- JEU 2 : lancer franc, arrête le curseur dans le vert
	local function lancerFranc()
		local moiPartie = page("LANCER FRANC")
		local debut, score, tirs = os.clock(), 0, 0
		local info = UI.texte(ecran, "", UDim2.fromOffset(0, 40), UDim2.new(1, 0, 0, 24), 18, rgb(255, 225, 110))
		UI.contour(UI.cadre(ecran, UDim2.new(0.5, -34, 0, 70), UDim2.fromOffset(68, 44), rgb(240, 242, 255), 6), UI.Kit.Teintes.nuit, 3)
		UI.contour(UI.cadre(ecran, UDim2.new(0.5, -13, 0, 86), UDim2.fromOffset(26, 18), rgb(240, 242, 255), 2), UI.Kit.Teintes.rouge, 2)
		UI.cadre(ecran, UDim2.new(0.5, -22, 0, 112), UDim2.fromOffset(44, 6), UI.Kit.Teintes.orange, 3).ZIndex = 2
		local balle = UI.Kit.icone(ecran, "balle", UDim2.new(0.5, -20, 0, 195), 40)
		local barre = UI.cadre(ecran, UDim2.new(0, 16, 0, 262), UDim2.new(1, -32, 0, 24), UI.Kit.Creux, 8)
		local vert = UI.cadre(barre, UDim2.fromScale(0.4, 0), UDim2.fromScale(0.2, 1), rgb(70, 220, 100), 6)
		local curseur = UI.cadre(barre, UDim2.new(), UDim2.new(0, 6, 1, 10), Color3.new(1, 1, 1), 3)
		curseur.AnchorPoint = Vector2.new(0.5, 0)
		curseur.Position = UDim2.fromOffset(0, -5)
		local lancer = UI.bouton(ecran, "LANCER", UDim2.new(0.5, -75, 1, -66), UDim2.fromOffset(150, 48), UI.ORANGE, 21)
		vert.ZIndex, curseur.ZIndex = 2, 3
		local largeur, centre, x, occupe = 0.24, 0.5, 0, false
		local function place()
			vert.Size = UDim2.fromScale(largeur, 1)
			vert.Position = UDim2.fromScale(centre - largeur / 2, 0)
			info.Text = `Tir {math.min(tirs + 1, 8)}/8   •   {score} points`
		end
		place()
		lancer.Activated:Connect(function()
			if occupe or partie ~= moiPartie or tirs >= 8 then
				return
			end
			occupe = true
			tirs += 1
			local bon = math.abs(x - centre) <= largeur / 2
			score += if bon then 3 else 0
			Sons.Jouer("lancer")
			for i = 1, 14 do
				balle.Position = UDim2.new(0.5, -20 + (if bon then 0 else i * 4), 0, 195 - i * 7)
				task.wait(0.02)
			end
			Sons.Jouer(if bon then "filet" else "arceau")
			largeur = math.max(largeur - 0.02, 0.09)
			centre = 0.2 + math.random() * 0.6
			task.wait(0.35)
			balle.Position = UDim2.new(0.5, -20, 0, 195)
			occupe = false
			if partie == moiPartie then
				place()
			end
		end)
		while partie == moiPartie and tirs < 8 or occupe do
			local t = (os.clock() - debut) * (0.8 + tirs * 0.09) % 2
			x = if t < 1 then t else 2 - t
			curseur.Position = UDim2.new(x, 0, 0, -5)
			RunService.Heartbeat:Wait()
		end
		if partie == moiPartie then
			finir(score)
		end
	end

	-- JEU 3 : refais le dribble, de plus en plus long
	local function memoire()
		local moiPartie = page("REFAIS LE DRIBBLE")
		local suite, attendu, ecoute = {}, 1, false
		local info = UI.texte(ecran, "Regarde bien...", UDim2.fromOffset(0, 40), UDim2.new(1, 0, 0, 24), 18, rgb(255, 225, 110))
		local cases = {}
		local couleurs = { "rouge", "bleu", "vert", "jaune" }
		local perdu = false
		local function allumer(i, temps)
			UI.maj(cases[i], nil, "blanc")
			Sons.Jouer("piece", 0.6 + i * 0.2, 0.7)
			task.wait(temps)
			UI.maj(cases[i], nil, couleurs[i])
		end
		for i, c in couleurs do
			cases[i] = UI.bouton(ecran, "", UDim2.new(((i - 1) % 2) * 0.48 + 0.04, 0, 0, 84 + math.floor((i - 1) / 2) * 112), UDim2.new(0.44, 0, 0, 102), c, 20)
			cases[i].Activated:Connect(function()
				if not ecoute or partie ~= moiPartie then
					return
				end
				task.spawn(allumer, i, 0.12)
				if suite[attendu] == i then
					attendu += 1
				else
					perdu = true
				end
			end)
		end
		while partie == moiPartie and not perdu and #suite < 9 do
			table.insert(suite, math.random(4))
			info.Text = `Regarde bien...  ({#suite})`
			task.wait(0.5)
			for _, i in suite do
				if partie ~= moiPartie then
					return
				end
				allumer(i, math.max(0.42 - #suite * 0.025, 0.2))
				task.wait(0.1)
			end
			info.Text = "À toi !"
			attendu, ecoute = 1, true
			local limite = os.clock() + 4 + #suite
			while partie == moiPartie and not perdu and attendu <= #suite do
				if os.clock() > limite then
					perdu = true
				end
				task.wait()
			end
			ecoute = false
		end
		if partie == moiPartie then
			finir((#suite - (if perdu then 1 else 0)) * 3)
		end
	end

	local function boutiqueBonus()
		local moiPage = page("BONUS")
		local textes = {}
		for i, b in Config.Bonus do
			local c = UI.Kit.bloc(ecran, UDim2.new(0, 10, 0, 42 + (i - 1) * 92), UDim2.new(1, -20, 0, 84), nil, 14)
			UI.Kit.icone(c, b.icone, UDim2.fromOffset(10, 10), 34)
			UI.texte(c, b.nom, UDim2.fromOffset(54, 6), UDim2.new(1, -60, 0, 22), 17, nil, Enum.TextXAlignment.Left)
			textes[b.id] = UI.texte(c, b.detail, UDim2.fromOffset(54, 28), UDim2.new(1, -58, 0, 18), 12, rgb(205, 212, 245), Enum.TextXAlignment.Left)
			UI.bouton(c, tostring(b.prix), UDim2.new(1, -92, 1, -38), UDim2.fromOffset(84, 32), UI.VERT, 16, "ticket").Activated:Connect(function()
				if (moi:GetAttribute("Points") or 0) >= b.prix then
					Sons.Jouer("piece")
					action:FireServer("bonus", b.id)
				else
					UI.toast("Pas assez de points : joue aux mini-jeux !", UI.ROUGE)
				end
			end)
		end
		UI.bouton(ecran, "Retour", UDim2.new(0.5, -60, 1, -46), UDim2.fromOffset(120, 36), UI.GRIS, 16).Activated:Connect(function()
			accueil()
		end)
		while partie == moiPage do
			for _, b in Config.Bonus do
				local reste = (moi:GetAttribute("Bonus_" .. b.id) or 0) - workspace:GetServerTimeNow()
				textes[b.id].Text = if reste > 0 then string.format("ACTIF  %d:%02d", reste // 60, reste % 60) else b.detail
				textes[b.id].TextColor3 = if reste > 0 then rgb(120, 255, 140) else rgb(205, 212, 245)
			end
			task.wait(0.5)
		end
	end

	function accueil()
		page("MINI-JEUX")
		for i, j in { { "balle", "Attrape !", reflexe, UI.GRIS }, { "cible", "Lancer franc", lancerFranc, UI.GRIS }, { "memoire", "Refais le dribble", memoire, UI.GRIS }, { "cadeau", "Acheter des bonus", boutiqueBonus, UI.VIOLET } } do
			UI.bouton(ecran, j[2], UDim2.new(0, 14, 0, 50 + (i - 1) * 74), UDim2.new(1, -28, 0, 62), j[4], 17, j[1]).Activated:Connect(function()
				task.spawn(j[3])
			end)
		end
	end

	local function majPoints()
		points.Text = `{moi:GetAttribute("Points") or 0} points`
	end
	moi:GetAttributeChangedSignal("Points"):Connect(majPoints)
	majPoints()
	accueil()

	local bouton = UI.boutonMenu("jeux", "Jeux", 9)
	bouton.Activated:Connect(function()
		coque.Visible = not coque.Visible
	end)
	fermer.Activated:Connect(function()
		coque.Visible = false
		accueil()
	end)
	RunService.Heartbeat:Connect(function()
		local dispo = moi:GetAttribute("Entraine") == true
		bouton.Visible = dispo
		if (not dispo or enScene()) and coque.Visible then
			coque.Visible = false
			accueil()
		end
	end)
	Telephone.Coque = coque
end

return Telephone
