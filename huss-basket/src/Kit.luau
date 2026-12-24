-- LE KIT D'INTERFACE : panneaux penchés, gros texte à contour, dégradés vifs, boutons bombés
local TweenService = game:GetService("TweenService")
local rgb = Color3.fromRGB
local BLANC = Color3.new(1, 1, 1)
local NUIT = rgb(26, 20, 52) -- le contour sombre commun à tout

local Kit = {}
Kit.Clic = function() end -- à remplacer par le son de clic du jeu

-- Dégradés haut > bas. Un élément = une teinte : c'est ce qui rend l'écran lisible et joyeux
Kit.Teintes = {
	vert = { rgb(176, 243, 118), rgb(58, 160, 48) },
	citron = { rgb(238, 255, 150), rgb(100, 168, 18) }, -- boutons positifs, barres
	cyan = { rgb(160, 240, 255), rgb(32, 128, 175) },
	bleu = { rgb(150, 218, 255), rgb(42, 105, 215) },
	violet = { rgb(206, 166, 255), rgb(104, 52, 215) },
	rose = { rgb(255, 162, 216), rgb(188, 38, 122) },
	orange = { rgb(255, 200, 150), rgb(214, 90, 24) },
	jaune = { rgb(255, 230, 120), rgb(228, 138, 20) },
	rouge = { rgb(255, 150, 160), rgb(170, 28, 42) },
	gris = { rgb(190, 197, 212), rgb(62, 66, 90) },
	blanc = { rgb(251, 249, 255), rgb(140, 146, 172) },
	nuit = { rgb(104, 88, 128), rgb(28, 16, 40) },
}
-- Thèmes de panneau : cadre haut, cadre bas, contour, fond haut, fond bas, motif
Kit.Themes = {
	violet = { rgb(217, 178, 255), rgb(92, 38, 192), rgb(35, 8, 82), rgb(62, 42, 122), rgb(26, 16, 54), "losanges" },
	orange = { rgb(255, 230, 172), rgb(208, 92, 20), rgb(62, 24, 4), rgb(94, 56, 26), rgb(42, 24, 6), "damier" },
	vert = { rgb(210, 253, 171), rgb(56, 146, 68), rgb(8, 52, 18), rgb(32, 88, 56), rgb(12, 32, 24), "rayures" },
	jaune = { rgb(255, 236, 122), rgb(206, 112, 14), rgb(62, 24, 4), rgb(98, 32, 30), rgb(40, 14, 16), "rayures" },
	bleu = { rgb(126, 207, 255), rgb(28, 88, 178), rgb(4, 36, 84), rgb(38, 84, 114), rgb(15, 32, 48), "points" },
	rose = { rgb(255, 194, 231), rgb(162, 30, 98), rgb(66, 2, 38), rgb(92, 36, 76), rgb(44, 16, 36), "points" },
	menthe = { rgb(163, 255, 240), rgb(16, 128, 124), rgb(4, 48, 54), rgb(18, 80, 90), rgb(3, 42, 48), "tirets" },
}

local function creer(classe, proprietes, parent): any
	local o = Instance.new(classe)
	for cle, valeur in proprietes do
		o[cle] = valeur
	end
	o.Parent = parent
	return o
end
Kit.Creer = creer

function Kit.arrondi(objet, rayon)
	return creer("UICorner", { CornerRadius = UDim.new(0, rayon) }, objet)
end
function Kit.contour(objet, couleur, epaisseur)
	return creer("UIStroke", { ApplyStrokeMode = Enum.ApplyStrokeMode.Border, Color = couleur or NUIT, Thickness = epaisseur or 3, LineJoinMode = Enum.LineJoinMode.Round }, objet)
end
-- Le dégradé MULTIPLIE la couleur de l'objet : l'objet doit donc rester blanc
function Kit.degrade(objet, haut, bas)
	objet.BackgroundColor3 = BLANC
	local g = objet:FindFirstChildOfClass("UIGradient") or creer("UIGradient", { Rotation = 90 }, objet)
	g.Color = ColorSequence.new(haut, bas)
	return g
end
function Kit.teinter(objet, teinte)
	local t = if type(teinte) == "string" then Kit.Teintes[teinte] else { teinte:Lerp(BLANC, 0.35), teinte:Lerp(Color3.new(), 0.3) }
	return Kit.degrade(objet, t[1], t[2])
end

function Kit.cadre(parent, position, taille, couleur, rayon)
	local f = creer("Frame", { Position = position, Size = taille, BackgroundColor3 = couleur or BLANC, BorderSizePixel = 0 }, parent)
	if rayon then
		Kit.arrondi(f, rayon)
	end
	return f
end

-- TEXTE : blanc, contour épais, et une copie sombre 3 pixels plus bas qui donne le relief.
-- Renvoie le texte ; écris dedans avec Kit.ecrire (ou .Text : l'ombre suit toute seule)
function Kit.texte(parent, contenu, position, taille, pixels, couleur, alignement, contour)
	local epaisseur = math.clamp(pixels / 11, 1.3, 4.5)
	local base = {
		BackgroundTransparency = 1, Font = Enum.Font.FredokaOne, TextSize = pixels, Text = contenu,
		TextXAlignment = alignement or Enum.TextXAlignment.Center, TextTruncate = Enum.TextTruncate.AtEnd,
	}
	local t = creer("TextLabel", base, nil)
	t.Position, t.Size, t.TextColor3 = position, taille, couleur or BLANC
	creer("UIStroke", { Color = contour or NUIT, Thickness = epaisseur, LineJoinMode = Enum.LineJoinMode.Round }, t)
	t.ZIndex = 3
	local ombre = creer("TextLabel", base, nil)
	ombre.Name, ombre.ZIndex = "Ombre", 2
	ombre.TextColor3 = contour or NUIT
	creer("UIStroke", { Color = contour or NUIT, Thickness = epaisseur, LineJoinMode = Enum.LineJoinMode.Round }, ombre)
	local decalage = math.clamp(pixels / 11, 1.5, 4)
	local function suivre()
		ombre.Position = t.Position + UDim2.fromOffset(0, decalage)
		ombre.Size, ombre.Text, ombre.Visible, ombre.TextSize, ombre.RichText = t.Size, t.Text, t.Visible, t.TextSize, t.RichText
	end
	for _, p in { "Position", "Size", "Text", "Visible", "TextSize", "RichText" } do
		t:GetPropertyChangedSignal(p):Connect(suivre)
	end
	suivre()
	ombre.Parent = parent
	t.Parent = parent
	t.Destroying:Connect(function()
		ombre:Destroy()
	end)
	return t
end

-- Bloc coloré avec contour sombre et ombre portée
function Kit.bloc(parent, position, taille, teinte, rayon, epaisseur)
	local f = Kit.cadre(parent, position, taille, BLANC, rayon or 16)
	Kit.teinter(f, teinte)
	Kit.contour(f, NUIT, epaisseur or 3)
	return f
end

-- BOUTON bombé : socle sombre, dégradé, reflet clair au bord, et il s'enfonce quand on appuie
function Kit.bouton(parent, contenu, position, taille, teinte, pixels)
	local b = creer("TextButton", { Position = position, Size = taille, BackgroundColor3 = NUIT, BorderSizePixel = 0, Text = "", AutoButtonColor = false }, parent)
	Kit.arrondi(b, 13)
	Kit.contour(b, NUIT, 3)
	local face = Kit.cadre(b, UDim2.new(), UDim2.new(1, 0, 1, -4), BLANC, 12)
	face.Name = "Face"
	Kit.teinter(face, teinte)
	local reflet = Kit.cadre(face, UDim2.fromOffset(2, 2), UDim2.new(1, -4, 1, -4), BLANC, 10)
	reflet.BackgroundTransparency = 1
	Kit.contour(reflet, BLANC, 1.5).Transparency = 0.55
	local t = Kit.texte(face, contenu, UDim2.fromOffset(4, 0), UDim2.new(1, -8, 1, 0), pixels or 20)
	t.Name = "Texte"
	local echelle = creer("UIScale", {}, b)
	local function aller(e, y)
		TweenService:Create(echelle, TweenInfo.new(0.12, Enum.EasingStyle.Back), { Scale = e }):Play()
		TweenService:Create(face, TweenInfo.new(0.07), { Position = UDim2.fromOffset(0, y) }):Play()
	end
	b.MouseEnter:Connect(function() aller(1.05, 0) end)
	b.MouseLeave:Connect(function() aller(1, 0) end)
	b.MouseButton1Down:Connect(function() aller(0.96, 4) end)
	b.MouseButton1Up:Connect(function() aller(1.05, 0) end)
	b.Activated:Connect(function() Kit.Clic() end)
	return b
end
-- change le texte et la couleur d'un bouton déjà créé
function Kit.majBouton(b, contenu, teinte)
	local face = b:FindFirstChild("Face")
	if face then
		if contenu then
			face.Texte.Text = contenu
		end
		if teinte then
			Kit.teinter(face, teinte)
		end
	end
end

-- PASTILLE : petite étiquette ovale (« 3/8 », « Secret », solde...)
function Kit.pastille(parent, contenu, position, taille, teinte, pixels)
	local f = Kit.cadre(parent, position, taille, NUIT, 40)
	Kit.contour(f, NUIT, 3)
	local face = Kit.cadre(f, UDim2.new(), UDim2.new(1, 0, 1, -3), BLANC, 40)
	Kit.teinter(face, teinte or "violet")
	local reflet = Kit.cadre(face, UDim2.fromOffset(2, 2), UDim2.new(1, -4, 1, -4), BLANC, 40)
	reflet.BackgroundTransparency = 1
	Kit.contour(reflet, BLANC, 1.5).Transparency = 0.5
	return Kit.texte(face, contenu, UDim2.fromOffset(6, 0), UDim2.new(1, -12, 1, 0), pixels or 16), f
end

-- RUBAN penché « NOUVEAU ! »
function Kit.ruban(parent, contenu, position, taille, teinte)
	local f = Kit.bloc(parent, position, taille, teinte or "rouge", 8, 3)
	f.Rotation = 8
	f.ZIndex = 8
	Kit.texte(f, contenu, UDim2.new(), UDim2.fromScale(1, 1), 15)
	return f
end

-- rayons de soleil derrière une icône. À poser dans un cadre NON penché, sinon ça déborde
function Kit.rayons(parent, transparence)
	local zone = Kit.cadre(parent, UDim2.fromOffset(3, 3), UDim2.new(1, -6, 1, -6), BLANC)
	zone.BackgroundTransparency = 1
	zone.ClipsDescendants = true
	for i = 0, 6 do
		local r = Kit.cadre(zone, UDim2.fromScale(0.5, 0.5), UDim2.new(3, 0, 0.11, 0), BLANC)
		r.AnchorPoint = Vector2.new(0.5, 0.5)
		r.Rotation = i * 180 / 7
		r.BackgroundTransparency = transparence or 0.86
	end
	return zone
end

-- VIGNETTE d'icône : emoji, image (« rbxassetid://... ») ou rien (on y pose alors un modèle 3D)
function Kit.vignette(parent, icone, position, cote, teinte)
	local f = Kit.cadre(parent, position, UDim2.fromOffset(cote, cote), BLANC, math.floor(cote * 0.18))
	if teinte then
		Kit.teinter(f, teinte)
	else
		f.BackgroundColor3 = Color3.new()
		f.BackgroundTransparency = 0.68
	end
	Kit.contour(f, NUIT, 2.5)
	Kit.rayons(f, 0.88)
	if type(icone) == "string" and icone:sub(1, 5) == "rbxas" then
		creer("ImageLabel", { Image = icone, BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.88, 0.88), ZIndex = 4 }, f)
	elseif icone then
		creer("TextLabel", { Text = icone, BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), TextSize = math.floor(cote * 0.62), Font = Enum.Font.FredokaOne, TextColor3 = BLANC, ZIndex = 4 }, f)
	end
	return f
end

-- BARRE de progression
function Kit.barre(parent, position, taille, pixels)
	local fond = Kit.cadre(parent, position, taille, rgb(11, 24, 48), 12)
	Kit.contour(fond, NUIT, 2.5)
	local plein = Kit.cadre(fond, UDim2.new(), UDim2.fromScale(0, 1), BLANC, 12)
	Kit.teinter(plein, "citron")
	local t = Kit.texte(fond, "", UDim2.new(), UDim2.fromScale(1, 1), pixels or 14)
	t.ZIndex = 5
	return function(part, contenu)
		part = math.clamp(part, 0, 1)
		plein.Visible = part > 0.01
		TweenService:Create(plein, TweenInfo.new(0.25), { Size = UDim2.fromScale(math.max(part, 0.07), 1) }):Play()
		t.Text = contenu
	end
end

-- Motif clair dans la bordure. Les éléments penchés ne sont PAS coupés par ClipsDescendants :
-- on ne pose donc le motif que là où il tient en entier
local function motif(cadre, genre, l, h, bande, bord)
	local function forme(x, y, w, hh, rotation, rayon)
		local f = Kit.cadre(cadre, UDim2.fromOffset(x, y), UDim2.fromOffset(w, hh), BLANC, rayon)
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Rotation = rotation or 0
		f.BackgroundTransparency = 0.72
	end
	if genre == "damier" then
		local c = 26
		for i = 0, math.floor((l - 40) / c) - 1 do
			for j = 0, math.floor((bande - 8) / c) - 1 do
				if (i + j) % 2 == 0 then
					forme(20 + c * (i + 0.5), 5 + c * (j + 0.5), c, c)
				end
			end
		end
	elseif genre == "rayures" then
		for x = 40, l - 40, 58 do
			forme(x, bande / 2 + 1, 20, bande - 14, 24, 6)
		end
	else
		local pas = if genre == "tirets" then 44 else 50
		for j = 0, 1 do
			for x = 34 + j * pas / 2, l - 30, pas do
				local y = 16 + j * (bande - 34)
				if genre == "losanges" then
					forme(x, y, 15, 15, 45, 2)
				elseif genre == "tirets" then
					forme(x, y, 26, 6, if (x // pas) % 2 == 0 then 28 else -28, 3)
				else
					forme(x, y, 11, 11, 0, 6)
				end
			end
		end
	end
	for y = bande + 30, h - 30, 52 do -- quelques points sur les côtés
		for _, x in { bord / 2, l - bord / 2 } do
			forme(x, y, 9, 9, if genre == "losanges" then 45 else 0, if genre == "losanges" then 1 else 5)
		end
	end
end

-- étoiles discrètes dans le fond sombre
local function poussiere(fond, l, h, couleur)
	local tirage = Random.new(4)
	for x = 22, l - 20, 62 do
		for y = 20, h - 16, 58 do
			local s = tirage:NextInteger(4, 8)
			local p = Kit.cadre(fond, UDim2.fromOffset(x + tirage:NextInteger(-12, 12), y + tirage:NextInteger(-10, 10)), UDim2.fromOffset(s, s), couleur, 4)
			p.BackgroundTransparency = 0.75
		end
	end
end

-- PANNEAU. Le cadre décoratif est penché de -1,3° ; le contenu, lui, reste droit et par-dessus.
-- Renvoie { racine, contenu, titre, entete, montrer(ouvert), estOuvert() }
function Kit.panneau(gui, titre, nomTheme, largeur, hauteur)
	local th = Kit.Themes[nomTheme]
	local bande, bord = 84, 26
	local voile = creer("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = rgb(16, 12, 34), BackgroundTransparency = 1, BorderSizePixel = 0, Visible = false, Active = true, ZIndex = 20 }, gui)
	local racine = creer("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(largeur, hauteur), BackgroundTransparency = 1 }, voile)
	local echelle = creer("UIScale", {}, racine)
	local function taille(): number -- tient sur tous les écrans, du téléphone au grand moniteur
		local e = gui.AbsoluteSize
		return math.clamp(math.min(e.X * 0.94 / largeur, e.Y * 0.9 / hauteur), 0.3, 1.25)
	end
	local cadre = Kit.cadre(racine, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), BLANC, 30)
	cadre.AnchorPoint = Vector2.new(0.5, 0.5)
	cadre.Rotation = -1.3
	Kit.degrade(cadre, th[1], th[2])
	Kit.contour(cadre, th[3], 4)
	motif(cadre, th[6], largeur, hauteur, bande, bord)
	local contenu = Kit.cadre(racine, UDim2.fromOffset(bord, bande), UDim2.new(1, -bord * 2, 1, -bande - bord), BLANC, 22)
	contenu.ZIndex = 2
	Kit.degrade(contenu, th[4], th[5])
	Kit.contour(contenu, th[3], 3)
	poussiere(contenu, largeur - bord * 2, hauteur - bande - bord, th[1])
	local entete = Kit.cadre(racine, UDim2.new(), UDim2.new(1, 0, 0, bande), BLANC)
	entete.BackgroundTransparency = 1
	entete.ZIndex = 3
	local t = Kit.texte(entete, titre, UDim2.fromOffset(bord + 4, 12), UDim2.new(1, -bord - 110, 0, 58), 48, BLANC, Enum.TextXAlignment.Left, th[3])
	local croix = Kit.bouton(entete, "X", UDim2.new(1, -92, 0, 12), UDim2.fromOffset(66, 64), "rouge", 36)
	croix.Rotation = 6

	local ouvert = false
	local p = { racine = racine, contenu = contenu, entete = entete, titre = t }
	function p.estOuvert(): boolean
		return ouvert
	end
	function p.montrer(oui: boolean)
		if oui == ouvert then
			return
		end
		ouvert = oui
		if oui then
			voile.Visible = true
			echelle.Scale = taille() * 0.7
			TweenService:Create(echelle, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = taille() }):Play()
			TweenService:Create(voile, TweenInfo.new(0.2), { BackgroundTransparency = 0.45 }):Play()
		else
			voile.Visible = false
			voile.BackgroundTransparency = 1
		end
	end
	croix.Activated:Connect(function()
		p.montrer(false)
	end)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if ouvert then
			echelle.Scale = taille()
		end
	end)
	return p
end

-- TUILE du menu de gauche : icône sur rayons, nom en bas, à poser dans une grille
function Kit.tuile(parent, icone, nom, teinte)
	local b = creer("TextButton", { Size = UDim2.fromOffset(86, 86), BackgroundColor3 = BLANC, BorderSizePixel = 0, Text = "", AutoButtonColor = false }, parent)
	Kit.arrondi(b, 20)
	Kit.teinter(b, teinte)
	Kit.contour(b, NUIT, 4)
	Kit.rayons(b, 0.84)
	if icone:sub(1, 5) == "rbxas" then
		creer("ImageLabel", { Image = icone, BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.04), Size = UDim2.fromScale(0.66, 0.66), ZIndex = 3 }, b)
	else
		creer("TextLabel", { Text = icone, BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 2), Size = UDim2.new(1, 0, 0, 58), TextSize = 44, Font = Enum.Font.FredokaOne, TextColor3 = BLANC, ZIndex = 3 }, b)
	end
	Kit.texte(b, nom, UDim2.new(0, -6, 1, -31), UDim2.new(1, 12, 0, 26), 21)
	local echelle = creer("UIScale", {}, b)
	b.MouseEnter:Connect(function()
		TweenService:Create(echelle, TweenInfo.new(0.15, Enum.EasingStyle.Back), { Scale = 1.08 }):Play()
	end)
	b.MouseLeave:Connect(function()
		TweenService:Create(echelle, TweenInfo.new(0.12), { Scale = 1 }):Play()
	end)
	b.Activated:Connect(function() Kit.Clic() end)
	local alerte = Kit.bloc(b, UDim2.new(1, -20, 0, -10), UDim2.fromOffset(30, 30), "rouge", 15, 3)
	alerte.ZIndex, alerte.Visible = 6, false
	Kit.texte(alerte, "!", UDim2.new(), UDim2.fromScale(1, 1), 20)
	return b, alerte
end

-- COMPTEUR : gélule avec une grosse pièce qui dépasse à gauche
function Kit.compteur(parent, icone, position, taille, teinte)
	local f = Kit.bloc(parent, position, taille, teinte, 24, 4)
	local rond = Kit.bloc(f, UDim2.new(0, -14, 0.5, 0), UDim2.fromOffset(taille.Y.Offset + 12, taille.Y.Offset + 12), "jaune", 40, 4)
	rond.AnchorPoint = Vector2.new(0, 0.5)
	rond.ZIndex = 3
	creer("TextLabel", { Text = icone, BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), TextSize = 28, Font = Enum.Font.FredokaOne, TextColor3 = BLANC, ZIndex = 4 }, rond)
	return Kit.texte(f, "", UDim2.fromOffset(taille.Y.Offset + 8, 0), UDim2.new(1, -taille.Y.Offset - 18, 1, 0), 27, nil, Enum.TextXAlignment.Left), f
end

-- CHIFFRE seul : emoji + nombre en couleur, sans bande derrière. Le plus discret, à préférer en jeu.
-- Accepte le RichText : « 25K <font size="16">+2 / huss</font> »
function Kit.chiffre(parent, icone, position, largeur, couleur, pixels)
	creer("TextLabel", { Text = icone, BackgroundTransparency = 1, Position = position, Size = UDim2.fromOffset(40, 40), TextSize = 32, Font = Enum.Font.FredokaOne, TextColor3 = BLANC }, parent)
	local t = Kit.texte(parent, "", position + UDim2.fromOffset(46, 0), UDim2.fromOffset(largeur, 40), pixels or 32, couleur, Enum.TextXAlignment.Left)
	t.RichText = true
	return t
end

return Kit
