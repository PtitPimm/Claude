-- L'INTERFACE : infos en bas à gauche, boutons, banc, shop et index
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local function module(nom)
	return require(script.Parent:FindFirstChild(nom) or ReplicatedStorage:WaitForChild(nom)) :: any
end
local Config, Bonshommes, Balles, Sons = module("Config"), module("Bonshommes"), module("Balles"), module("Sons")
local Kit = module("Kit")
local moi = Players.LocalPlayer
local rgb = Color3.fromRGB
local BLANC = Color3.new(1, 1, 1)
local formater = Config.Formater

local UI = {}
UI.VERT, UI.BLEU, UI.ROUGE, UI.GRIS, UI.ORANGE, UI.VIOLET = "citron", "bleu", "rouge", "gris", "orange", "violet"
UI.TEINTES_RARETE = { Commun = "blanc", Rare = "bleu", Epique = "violet", Legendaire = "jaune", Secret = "rouge" }

-- ===== BRIQUES : tout vient du Kit =====
Kit.Clic = function()
	Sons.Jouer("clic")
end
UI.Kit = Kit
UI.arrondi, UI.contour, UI.cadre, UI.texte = Kit.arrondi, Kit.contour, Kit.cadre, Kit.texte
UI.bouton, UI.maj = Kit.bouton, Kit.majBouton
local panneaux = {}
function UI.panneau(titre, icone, largeur, hauteur)
	local p = Kit.panneau(UI.gui, titre, icone, largeur or 820, hauteur or 570, Kit.CouleursMenu[icone])
	p.solde = Kit.pastille(p.entete, "argent", UDim2.new(1, -222, 0, 9), UDim2.fromOffset(160, 38), 21)
	p.solde.TextColor3 = Kit.Gain
	local function maj()
		p.solde.Text = formater(moi:GetAttribute("Argent") or 0)
	end
	moi:GetAttributeChangedSignal("Argent"):Connect(maj)
	maj()
	table.insert(panneaux, p)
	return p
end
function UI.ouvrir(panneau, ouvert)
	if ouvert then
		Sons.Jouer("ouvrir")
	end
	for _, p in panneaux do
		p.montrer(p == panneau and ouvert)
	end
end
function UI.unPanneauOuvert(): boolean
	for _, p in panneaux do
		if p.estOuvert() then
			return true
		end
	end
	return false
end
function UI.liste(parent, position, taille)
	local l = Instance.new("ScrollingFrame")
	l.Position = position
	l.Size = taille
	l.BackgroundTransparency = 1
	l.BorderSizePixel = 0
	l.ScrollBarThickness = 7
	l.CanvasSize = UDim2.new()
	l.AutomaticCanvasSize = Enum.AutomaticSize.Y
	l.ZIndex = 2
	l.ScrollBarImageColor3 = Kit.Teintes.gris
	l.Parent = parent
	local marge = Instance.new("UIPadding")
	marge.PaddingTop = UDim.new(0, 4)
	marge.PaddingLeft = UDim.new(0, 4)
	marge.PaddingRight = UDim.new(0, 10)
	marge.PaddingBottom = UDim.new(0, 6)
	marge.Parent = l
	return l
end
function UI.colonne(liste, ecart)
	local r = Instance.new("UIListLayout")
	r.Padding = UDim.new(0, ecart)
	r.SortOrder = Enum.SortOrder.LayoutOrder
	r.Parent = liste
end
function UI.grille(liste, largeur, hauteur)
	local g = Instance.new("UIGridLayout")
	g.CellSize = UDim2.fromOffset(largeur, hauteur)
	g.CellPadding = UDim2.fromOffset(9, 9)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.HorizontalAlignment = Enum.HorizontalAlignment.Left
	g.Parent = liste
end
function UI.vider(liste)
	for _, e in liste:GetChildren() do
		if e:IsA("GuiObject") then
			e:Destroy()
		end
	end
end
-- petite fenêtre 3D avec un modèle dedans
function UI.vue(parent, modele, position, taille, camera)
	local v = Instance.new("ViewportFrame")
	v.Position = position
	v.Size = taille
	v.BackgroundTransparency = 1
	v.Ambient = rgb(195, 195, 205)
	v.LightColor = BLANC
	v.ZIndex = 4
	v.Parent = parent
	modele.Parent = v
	local c = Instance.new("Camera")
	c.FieldOfView = 38
	c.CFrame = camera
	c.Parent = v
	v.CurrentCamera = c
	return v
end
function UI.portrait(parent, info, position, taille, silhouette)
	local copie = table.clone(info)
	copie.echelle = 1
	local m = Bonshommes.Construire(copie)
	if silhouette then
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				p.Color = Color3.new()
				p.Material = Enum.Material.SmoothPlastic
				if p:IsA("MeshPart") then
					p.TextureID = ""
					local peau = p:FindFirstChildOfClass("SurfaceAppearance")
					if peau then
						peau:Destroy()
					end
				end
			end
		end
	end
	return UI.vue(parent, m, position, taille, CFrame.lookAt(Vector3.new(2, 3.2, -8.4), Vector3.new(0, 2.5, 0)))
end

function UI.lireEtat(joueur)
	local ok, etat = pcall(function()
		return HttpService:JSONDecode(joueur:GetAttribute("Etat") or "")
	end)
	etat = if ok and type(etat) == "table" then etat else {}
	for _, cle in { "collection", "banc", "balles", "trainees", "index", "quetes" } do
		etat[cle] = etat[cle] or {}
	end
	return etat
end

-- petit message qui descend du haut de l'écran
local numeroToast = 0
function UI.toast(contenu, couleur)
	if UI.enScene() and not UI.enVisee() then -- jamais par-dessus un tir : le message attend la fin
		task.spawn(function()
			repeat
				task.wait(0.3)
			until not UI.enScene() or UI.enVisee()
			UI.toast(contenu, couleur)
		end)
		return
	end
	numeroToast += 1
	local rang = numeroToast % 3
	local f = Kit.bloc(UI.gui, UDim2.new(0.5, 0, 0, -70), UDim2.fromOffset(470, 46), couleur, 16, 3)
	f.AnchorPoint = Vector2.new(0.5, 0)
	f.ZIndex = 40
	local k = UI.echelle()
	Kit.Creer("UIScale", { Scale = k }, f)
	UI.texte(f, contenu, UDim2.fromOffset(12, 0), UDim2.new(1, -24, 1, 0), 20)
	TweenService:Create(f, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Position = UDim2.new(0.5, 0, 0, (74 + rang * 54) * k) }):Play()
	task.delay(3.2, function()
		TweenService:Create(f, TweenInfo.new(0.3), { Position = UDim2.new(0.5, 0, 0, -70) }):Play()
		task.wait(0.35)
		f:Destroy()
	end)
end

-- enScene() : vrai pendant un tir, quand l'interface doit s'effacer ; enVisee() : pendant la barre
function UI.Creer(gui, enScene, enVisee)
	UI.gui, UI.enScene, UI.enVisee = gui, enScene, enVisee
	local actionServeur = ReplicatedStorage:WaitForChild("Action") :: RemoteEvent
	local VERT, BLEU, ROUGE, GRIS = UI.VERT, UI.BLEU, UI.ROUGE, UI.GRIS

	-- ===== INFOS, en bas à gauche =====
	local echelles = {}
	local function adapter(objet, base) -- l'interface garde la même allure sur tous les écrans
		table.insert(echelles, { Kit.Creer("UIScale", {}, objet), base })
	end
	UI.adapter = adapter
	function UI.echelle(): number
		local e = gui.AbsoluteSize
		return math.clamp(math.min(e.X / 1240, e.Y / 765), 0.72, 1.3)
	end
	local function majEchelles()
		for _, x in echelles do
			x[1].Scale = UI.echelle() * x[2]
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(majEchelles)
	task.defer(majEchelles)
	-- posées directement sur le décor, sans cadre : le texte cerclé reste lisible partout
	local infos = Kit.cadre(gui, UDim2.new(0, 20, 1, -18), UDim2.fromOffset(300, 142))
	infos.AnchorPoint = Vector2.new(0, 1)
	infos.BackgroundTransparency = 1
	infos.ZIndex = 5
	adapter(infos, 1)
	local GAUCHE, DROITE = Enum.TextXAlignment.Left, Enum.TextXAlignment.Right
	Kit.icone(infos, "argent", UDim2.fromOffset(0, 2), 46)
	local argent = UI.texte(infos, "", UDim2.fromOffset(56, 0), UDim2.fromOffset(150, 50), 38, Kit.Gain, GAUCHE)
	local gainArgent = UI.texte(infos, "", UDim2.fromOffset(192, 10), UDim2.fromOffset(150, 36), 19, nil, GAUCHE)
	Kit.icone(infos, "force", UDim2.fromOffset(2, 54), 42)
	local force = UI.texte(infos, "", UDim2.fromOffset(56, 52), UDim2.fromOffset(150, 46), 32, rgb(98, 212, 255), GAUCHE)
	local gainForce = UI.texte(infos, "", UDim2.fromOffset(192, 60), UDim2.fromOffset(150, 34), 19, nil, GAUCHE)
	local barreNiveau = Kit.barre(infos, UDim2.fromOffset(2, 108), UDim2.fromOffset(296, 32))
	local niveau = UI.texte(infos, "", UDim2.fromOffset(12, 108), UDim2.fromOffset(276, 32), 19, nil, GAUCHE)
	local record = UI.texte(infos, "", UDim2.fromOffset(12, 108), UDim2.fromOffset(276, 32), 18, nil, DROITE)
	niveau.ZIndex, record.ZIndex = 4, 4
	-- le bouton du son, à droite de la fiche : musique, effets seuls, silence
	local boutonSon = Kit.bouton(infos, "", UDim2.new(1, 12, 1, -46), UDim2.fromOffset(48, 48), "gris", 20)
	local iconeSon
	local function majSon()
		if iconeSon then
			iconeSon:Destroy()
		end
		iconeSon = Kit.icone(boutonSon.Face, ({ "musique", "son", "muet" })[Sons.Mode], UDim2.new(0.5, -13, 0.5, -13), 26)
	end
	boutonSon.Activated:Connect(function()
		Sons.ChangerMode()
		majSon()
	end)
	majSon()
	local function actif(id): boolean
		return (moi:GetAttribute("Bonus_" .. id) or 0) > workspace:GetServerTimeNow()
	end
	UI.bonusActif = actif
	local function majInfos()
		local n = moi:GetAttribute("Niveau") or 1
		local gain = math.ceil(Config.GainParUs(n) * Config.GainSalle(moi:GetAttribute("Salle") or 0)) * (if actif("force") then 2 else 1)
		force.Text = formater(moi:GetAttribute("Force") or 0)
		gainForce.Text = `+{formater(gain)}/huss`
		argent.Text = formater(moi:GetAttribute("Argent") or 0)
		gainArgent.Text = `+{formater(moi:GetAttribute("Revenu") or 0)} $/s`
		niveau.Text = `Niveau {n}`
		-- la barre montre le chemin jusqu'à la distance du niveau suivant
		local r = moi:GetAttribute("Record") or 0
		if n >= Config.NiveauMax then
			record.Text = "Niveau max"
			barreNiveau(1)
		else
			local de, a = if n == 1 then 0 else Config.Distance(n), Config.Distance(n + 1)
			record.Text = `{math.floor(r)}/{math.ceil(a)} m`
			barreNiveau((r - de) / (a - de))
		end
	end
	for _, nom in { "Force", "Niveau", "Salle", "Argent", "Revenu", "Record", "Bonus_force" } do
		moi:GetAttributeChangedSignal(nom):Connect(majInfos)
	end
	majInfos()

	-- ===== LE BANC =====
	local menuBanc = UI.panneau("Mon banc", "banc")
	local listeBanc = UI.liste(menuBanc.contenu, UDim2.fromOffset(0, 60), UDim2.new(1, 0, 1, -60))
	UI.grille(listeBanc, 382, 88)
	local boutonMeilleurs = UI.bouton(menuBanc.contenu, "Placer les meilleurs", UDim2.fromOffset(4, 0), UDim2.new(0.5, -10, 0, 48), VERT, 20)
	local boutonVendre = UI.bouton(menuBanc.contenu, "", UDim2.new(0.5, 6, 0, 0), UDim2.new(0.5, -10, 0, 48), ROUGE, 20)
	local venteAConfirmer, gainVente = false, 0

	local function majBanc()
		local etat = UI.lireEtat(moi)
		local places = Config.Places(moi:GetAttribute("Stade") or 0)
		local surBanc = {}
		for _, id in etat.banc do
			surBanc[id] = (surBanc[id] or 0) + 1
		end
		UI.vider(listeBanc)
		gainVente, venteAConfirmer = 0, false
		menuBanc.titre.Text = `Mon banc  {#etat.banc}/{places}`
		local tous = {}
		for id, nombre in etat.collection do
			local info = Bonshommes.Trouver(id)
			if info then
				local assis = surBanc[id] or 0
				gainVente += (nombre - assis) * Bonshommes.PrixVente(info)
				table.insert(tous, { id = id, info = info, nombre = nombre, assis = assis, revenu = Bonshommes.Revenu(info) })
			end
		end
		table.sort(tous, function(a, b)
			if (a.assis > 0) ~= (b.assis > 0) then
				return a.assis > 0
			end
			return if a.revenu == b.revenu then a.id < b.id else a.revenu > b.revenu
		end)
		for i = 1, math.min(#tous, 60) do
			local s = tous[i]
			local l = Kit.bloc(listeBanc, UDim2.new(), UDim2.new(), UI.TEINTES_RARETE[s.info.rarete], 16)
			l.LayoutOrder = i
			local fond = Kit.vignette(l, nil, UDim2.fromOffset(10, 10), 68, UI.TEINTES_RARETE[s.info.rarete])
			UI.portrait(fond, s.info, UDim2.new(), UDim2.fromScale(1, 1))
			UI.texte(l, s.info.affiche, UDim2.fromOffset(88, 10), UDim2.new(1, -196, 0, 24), 18, nil, Enum.TextXAlignment.Left)
			UI.texte(l, `+{formater(s.revenu)} $/s`, UDim2.fromOffset(88, 34), UDim2.new(1, -196, 0, 20), 17, Kit.Gain, Enum.TextXAlignment.Left)
			UI.texte(l, `{s.assis} assis sur {s.nombre}`, UDim2.fromOffset(88, 56), UDim2.new(1, -196, 0, 20), 15, UI.Kit.Doux, Enum.TextXAlignment.Left)
			if s.assis > 0 then
				Kit.icone(l, "ok", UDim2.fromOffset(60, 4), 24)
			end
			local peut = s.nombre > s.assis and #etat.banc < places
			UI.bouton(l, "+", UDim2.new(1, -54, 0, 22), UDim2.fromOffset(44, 46), if peut then VERT else GRIS, 26).Activated:Connect(function()
				actionServeur:FireServer("asseoir", s.id)
			end)
			UI.bouton(l, "–", UDim2.new(1, -104, 0, 22), UDim2.fromOffset(44, 46), if s.assis > 0 then ROUGE else GRIS, 26).Activated:Connect(function()
				actionServeur:FireServer("lever", s.id)
			end)
		end
		if #tous == 0 then
			local l = Kit.bloc(listeBanc, UDim2.new(), UDim2.new(), "orange", 16)
			Kit.icone(l, "balle", UDim2.fromOffset(16, 20), 48)
			UI.texte(l, "Marque un panier pour gagner ton premier supporter !", UDim2.fromOffset(78, 0), UDim2.new(1, -92, 1, 0), 18, nil, Enum.TextXAlignment.Left).TextWrapped = true
		end
		UI.maj(boutonVendre, `Vendre les autres +{formater(gainVente)} $`, if gainVente > 0 then ROUGE else GRIS)
	end
	boutonMeilleurs.Activated:Connect(function()
		actionServeur:FireServer("meilleurs")
	end)
	boutonVendre.Activated:Connect(function()
		if gainVente <= 0 then
			return
		elseif not venteAConfirmer then -- la vente est définitive : on demande confirmation
			venteAConfirmer = true
			UI.maj(boutonVendre, "Sûr ? Appuie encore")
			task.delay(3, function()
				if venteAConfirmer then
					majBanc()
				end
			end)
		else
			venteAConfirmer = false
			Sons.Jouer("achat")
			actionServeur:FireServer("vendre")
		end
	end)

	-- ===== LE SHOP : trois onglets =====
	local menuShop = UI.panneau("Shop", "boutique")
	local onglets, pages, pageShop = {}, {}, "ameliorer"
	local boutonsPrix = {} -- [bouton] = prix, pour les recolorer quand l'argent change
	for i, o in { { "ameliorer", "Améliorer", "niveau" }, { "balles", "Balles", "balle" }, { "trainees", "Traînées", "trainee" } } do
		onglets[o[1]] = UI.bouton(menuShop.contenu, o[2], UDim2.new((i - 1) / 3, 4, 0, 0), UDim2.new(1 / 3, -8, 0, 48), GRIS, 20, o[3])
		local page = UI.liste(menuShop.contenu, UDim2.fromOffset(0, 60), UDim2.new(1, 0, 1, -60))
		if o[1] == "ameliorer" then
			UI.colonne(page, 14)
		else
			UI.grille(page, 147, 190)
		end
		pages[o[1]] = page
	end

	local function boutonAchat(parent, position, taille, prix, action)
		local b = UI.bouton(parent, `{formater(prix)} $`, position, taille, if (moi:GetAttribute("Argent") or 0) >= prix then VERT else GRIS, 20)
		boutonsPrix[b] = prix
		b.Activated:Connect(function()
			if (moi:GetAttribute("Argent") or 0) >= prix then
				Sons.Jouer("achat")
			end
			action()
		end)
		return b
	end

	local function majShop()
		local etat = UI.lireEtat(moi)
		table.clear(boutonsPrix)
		for nom, page in pages do
			page.Visible = nom == pageShop
			UI.maj(onglets[nom], nil, if nom == pageShop then UI.ORANGE else GRIS)
			UI.vider(page)
		end
		if pageShop == "ameliorer" then
			local salle, stade, trefle = moi:GetAttribute("Salle") or 0, moi:GetAttribute("Stade") or 0, moi:GetAttribute("Trefle") or 0
			for i, a in {
				{ "salle", "force", `Salle d'entraînement  {salle}/{Config.SalleMax}`, `Force {Config.TexteGain(salle)}   ›   {Config.TexteGain(salle + 1)}`, Config.PrixSalle(salle), salle >= Config.SalleMax },
				{ "stade", "stade", `Stade  {stade}/{Config.StadeMax}`, `{Config.Places(stade)}   ›   {Config.Places(stade + 1)} places sur le banc`, Config.PrixStade(stade), stade >= Config.StadeMax },
				{ "trefle", "trefle", `Trèfle porte-bonheur  {trefle}`, string.format("Chance x%.1f   ›   x%.1f", Config.ChanceTrefle(trefle), Config.ChanceTrefle(trefle + 1)), Config.PrixTrefle(trefle), false },
			} do
				local l = Kit.bloc(pages.ameliorer, UDim2.new(), UDim2.new(1, 0, 0, 108), nil, 18)
				l.LayoutOrder = i
				Kit.vignette(l, a[2], UDim2.fromOffset(12, 12), 84)
				UI.texte(l, a[3], UDim2.fromOffset(112, 20), UDim2.new(1, -282, 0, 34), 25, nil, Enum.TextXAlignment.Left)
				UI.texte(l, if a[6] then "Niveau maximum" else a[4], UDim2.fromOffset(112, 56), UDim2.new(1, -282, 0, 28), 19, Kit.Doux, Enum.TextXAlignment.Left)
				if a[6] then
					UI.bouton(l, "MAX", UDim2.new(1, -164, 0, 26), UDim2.fromOffset(148, 56), GRIS, 20)
				else
					boutonAchat(l, UDim2.new(1, -164, 0, 26), UDim2.fromOffset(148, 56), a[5], function()
						actionServeur:FireServer(a[1])
					end)
				end
			end
		else
			local balles = pageShop == "balles"
			for i, b in if balles then Balles.Liste else Balles.Trainees do
				local possede = (if balles then etat.balles else etat.trainees)[b.nom] == true
				local equipe = moi:GetAttribute(if balles then "Balle" else "Trainee") == b.nom
				local bloquee = balles and not possede and i > 1 and etat.balles[Balles.Liste[i - 1].nom] ~= true
				local c = Kit.carteClaire(pages[pageShop], equipe, bloquee)
				c.LayoutOrder = i
				local v = Kit.cadre(c, UDim2.new(0.5, -42, 0, 30), UDim2.fromOffset(84, 84))
				v.BackgroundTransparency = 1
				if bloquee then
					Kit.icone(v, "cadenas", UDim2.fromOffset(16, 14), 52)
				elseif balles then
					local p = Instance.new("Part")
					p.Shape = Enum.PartType.Ball
					p.Size = Vector3.one * 2
					p.Color = b.couleur
					p.Material = b.matiere
					p.Anchored = true
					UI.vue(v, p, UDim2.new(), UDim2.fromScale(1, 1), CFrame.lookAt(Vector3.new(1.4, 1.2, -3.2), Vector3.zero))
				else
					local bande = UI.cadre(v, UDim2.new(0, 8, 0.5, -12), UDim2.new(1, -16, 0, 24), BLANC, 12)
					bande.ZIndex = 4
					Kit.contour(bande, Kit.Encre, 2.5)
					Kit.Creer("UIGradient", { Color = b.couleur, Transparency = NumberSequence.new(0, 0.85) }, bande)
				end
				UI.texte(c, if bloquee then "???" else b.nom, UDim2.fromOffset(4, 6), UDim2.new(1, -8, 0, 22), 18, if bloquee then Kit.Doux else nil)
				UI.texte(c, if balles then `Chance x{b.chance}` else "Décoratif", UDim2.fromOffset(4, 116), UDim2.new(1, -8, 0, 20), 16, if balles and not bloquee then Kit.Gain else Kit.Doux)
				local pos, taille = UDim2.fromOffset(10, 140), UDim2.new(1, -20, 0, 40)
				local function choisir()
					actionServeur:FireServer(if balles then "balle" else "trainee", b.nom)
				end
				if equipe then
					UI.bouton(c, "Équipée", pos, taille, "jaune", 17)
				elseif possede then
					UI.bouton(c, "Équiper", pos, taille, BLEU, 16).Activated:Connect(choisir)
				elseif bloquee then
					UI.bouton(c, "Bloquée", pos, taille, GRIS, 16).Activated:Connect(function()
						UI.toast(`Achète d'abord « {Balles.Liste[i - 1].nom} »`, UI.ROUGE)
					end)
				else
					boutonAchat(c, pos, taille, b.prix, choisir)
				end
			end
		end
	end
	for nom, b in onglets do
		b.Activated:Connect(function()
			pageShop = nom
			majShop()
		end)
	end
	function UI.ouvrirBoutique()
		pageShop = "balles"
		UI.ouvrir(menuShop, true)
		majShop()
	end
	function UI.fermerBoutique()
		menuShop.montrer(false)
	end
	moi:GetAttributeChangedSignal("Argent"):Connect(function()
		local a = moi:GetAttribute("Argent") or 0
		for bouton, prix in boutonsPrix do
			UI.maj(bouton, nil, if a >= prix then VERT else GRIS)
		end
	end)

	-- ===== L'INDEX, rangé par zone =====
	local menuIndex = UI.panneau("Index", "index")
	local zoneIndex = Config.Zones[1].nom
	local ongletsZone = {}
	local grilleIndex = UI.liste(menuIndex.contenu, UDim2.fromOffset(0, 60), UDim2.new(1, 0, 1, -60))
	UI.grille(grilleIndex, 147, 208)

	local function majIndex()
		local index = UI.lireEtat(moi).index
		UI.vider(grilleIndex)
		local trouves = 0
		for ordre, b in Bonshommes.Liste do
			local connu, tailles, versions = false, {}, {}
			for t = 1, #Bonshommes.Tailles do
				for v = 1, #Bonshommes.Versions do
					if index[Bonshommes.Id(b.nom, t, v)] then
						connu, tailles[t], versions[v] = true, true, true
					end
				end
			end
			if connu then
				trouves += 1
			end
			if b.zone == zoneIndex then
				local rarete = Bonshommes.Raretes[b.rarete]
				local c = Kit.bloc(grilleIndex, UDim2.new(), UDim2.new(), if connu then UI.TEINTES_RARETE[b.rarete] else nil, 16)
				c.LayoutOrder = ordre
				local v = Kit.vignette(c, nil, UDim2.new(0.5, -40, 0, 32), 80, if connu then UI.TEINTES_RARETE[b.rarete] else "gris")
				UI.portrait(v, b, UDim2.new(), UDim2.fromScale(1, 1), not connu)
				UI.texte(c, if connu then b.nom else "???", UDim2.fromOffset(4, 6), UDim2.new(1, -8, 0, 22), 15, if connu then nil else Kit.Doux)
				UI.texte(c, rarete.titre, UDim2.fromOffset(4, 115), UDim2.new(1, -8, 0, 18), 14, rarete.couleur)
				UI.texte(c, Bonshommes.TexteProba(Bonshommes.Probabilite(b)), UDim2.fromOffset(4, 133), UDim2.new(1, -8, 0, 20), 16)
				for t, taille in Bonshommes.Tailles do -- tailles obtenues ; la XXL reste secrète
					local lettre = if t == 4 and not tailles[t] then "?" else taille.lettre
					UI.texte(c, lettre, UDim2.new((t - 1) / 4, 3, 0, 158), UDim2.new(0.25, -4, 0, 20), 14, if tailles[t] then Kit.Gain else Kit.Teintes.gris)
				end
				for w = 2, #Bonshommes.Versions do -- versions cachées obtenues
					UI.cadre(c, UDim2.new((w - 2) / 6, 8 - (w - 2), 0, 185), UDim2.new(1 / 6, -8, 0, 10), if versions[w] then Bonshommes.Versions[w].couleur else Kit.Creux, 5)
				end
			end
		end
		menuIndex.titre.Text = `Index  {trouves}/{#Bonshommes.Liste}`
		for nom, o in ongletsZone do
			UI.maj(o, nil, if nom == zoneIndex then UI.ORANGE else GRIS)
		end
	end
	for i, zone in Config.Zones do
		local o = UI.bouton(menuIndex.contenu, zone.nom, UDim2.new((i - 1) / 5, 4, 0, 0), UDim2.new(0.2, -8, 0, 48), GRIS, 18)
		ongletsZone[zone.nom] = o
		o.Activated:Connect(function()
			zoneIndex = zone.nom
			majIndex()
		end)
	end

	-- ===== BOUTONS À GAUCHE =====
	local menus = {
		{ "banc", "Banc", menuBanc, majBanc },
		{ "boutique", "Shop", menuShop, majShop },
		{ "index", "Index", menuIndex, majIndex },
	}
	local colonne = UI.cadre(gui, UDim2.new(0, 20, 0.46, 0), UDim2.fromOffset(190, 300))
	colonne.AnchorPoint = Vector2.new(0, 0.5)
	colonne.BackgroundTransparency = 1
	adapter(colonne, 1)
	Kit.Creer("UIGridLayout", { CellSize = UDim2.fromOffset(84, 84), CellPadding = UDim2.fromOffset(12, 12), SortOrder = Enum.SortOrder.LayoutOrder, VerticalAlignment = Enum.VerticalAlignment.Center }, colonne)
	function UI.boutonMenu(icone, nom, ordre)
		local b = Kit.tuile(colonne, icone, nom)
		b.LayoutOrder = ordre
		return b
	end
	for i, m in menus do
		UI.boutonMenu(m[1], m[2], i).Activated:Connect(function()
			local ouvrir = not m[3].estOuvert()
			UI.ouvrir(m[3], ouvrir)
			if ouvrir then
				m[4]()
			end
		end)
	end
	local function toutMaj()
		for _, m in menus do
			if m[3].estOuvert() then
				m[4]()
			end
		end
	end
	for _, nom in { "Etat", "Balle", "Trainee", "Trefle", "Salle", "Stade" } do
		moi:GetAttributeChangedSignal(nom):Connect(toutMaj)
	end

	RunService.Heartbeat:Connect(function()
		local scene = enScene()
		colonne.Visible = not scene
		infos.Visible = not scene or enVisee()
		if scene then
			UI.ouvrir(nil, false)
		end
	end)

	-- ===== ALERTE DE SAUVEGARDE : reste affichée tant que le problème dure =====
	local alerte = Kit.bloc(gui, UDim2.new(0.5, 0, 1, -100), UDim2.fromOffset(640, 44), "rouge", 16, 3)
	alerte.AnchorPoint = Vector2.new(0.5, 1)
	alerte.ZIndex = 45
	adapter(alerte, 1)
	local texteAlerte = UI.texte(alerte, "", UDim2.fromOffset(44, 0), UDim2.new(1, -54, 1, 0), 18)
	Kit.icone(alerte, "alerte", UDim2.fromOffset(9, 8), 28)
	local function majAlerte()
		local sans = moi:GetAttribute("SansSauvegarde") == true
		alerte.Visible = sans or moi:GetAttribute("Sauvegarde") == "erreur"
		texteAlerte.Text = if sans
			then "Sauvegarde indisponible : rien ne sera gardé. Reviens plus tard !"
			else "La sauvegarde a échoué. Nouvel essai dans une minute..."
	end
	moi:GetAttributeChangedSignal("SansSauvegarde"):Connect(majAlerte)
	moi:GetAttributeChangedSignal("Sauvegarde"):Connect(majAlerte)
	majAlerte()

	local annonce = ReplicatedStorage:WaitForChild("Annonce") :: RemoteEvent
	annonce.OnClientEvent:Connect(function(type_, a, b)
		if type_ == "quete" then
			Sons.Jouer("quete")
			UI.toast(`Quête réussie : {a}  •  +{formater(b)} $`, UI.VERT)
		elseif type_ == "tireur" then
			local info = Bonshommes.Trouver(a)
			if info then
				UI.toast(`Tireur auto : {info.affiche}{if b then "  •  NOUVEAU !" else ""}`, UI.TEINTES_RARETE[info.rarete])
			end
		end
	end)
	return UI
end

return UI
