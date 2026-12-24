-- LE KIT D'INTERFACE. Une seule identité : bleu nuit, texte blanc, orange basket.
-- La couleur a toujours un sens : vert = achat possible, rouge = danger, bordure = rareté.
local TweenService = game:GetService("TweenService")
local rgb = Color3.fromRGB
local BLANC = Color3.new(1, 1, 1)

local Kit = {}
Kit.Clic = function() end -- à remplacer par le son de clic du jeu

Kit.Nuit = rgb(27, 24, 54) -- fond des panneaux
Kit.Carte = rgb(44, 40, 82) -- cartes posées dessus
Kit.Creux = rgb(19, 17, 40) -- barres vides, vignettes
Kit.Doux = rgb(176, 172, 214) -- textes secondaires
Kit.Teintes = {
	citron = rgb(66, 190, 104), -- boutons positifs
	vert = rgb(66, 190, 104),
	bleu = rgb(70, 146, 255),
	violet = rgb(158, 104, 255),
	rose = rgb(240, 96, 168),
	orange = rgb(255, 132, 44),
	jaune = rgb(255, 196, 60),
	rouge = rgb(236, 78, 88),
	gris = rgb(84, 80, 126),
	blanc = rgb(196, 200, 224),
	nuit = rgb(62, 57, 104),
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

local function couleurDe(teinte): Color3
	return if type(teinte) == "string" then Kit.Teintes[teinte] else teinte
end
Kit.couleurDe = couleurDe

function Kit.arrondi(objet, rayon)
	return creer("UICorner", { CornerRadius = UDim.new(0, rayon) }, objet)
end
function Kit.contour(objet, couleur, epaisseur)
	return creer("UIStroke", { ApplyStrokeMode = Enum.ApplyStrokeMode.Border, Color = couleur or Kit.Creux, Thickness = epaisseur or 2, LineJoinMode = Enum.LineJoinMode.Round }, objet)
end
-- Le dégradé MULTIPLIE la couleur de l'objet : l'objet doit donc rester blanc
function Kit.degrade(objet, haut, bas)
	objet.BackgroundColor3 = BLANC
	local g = objet:FindFirstChildOfClass("UIGradient") or creer("UIGradient", { Rotation = 90 }, objet)
	g.Color = ColorSequence.new(haut, bas)
	return g
end

function Kit.cadre(parent, position, taille, couleur, rayon)
	local f = creer("Frame", { Position = position, Size = taille, BackgroundColor3 = couleur or BLANC, BorderSizePixel = 0 }, parent)
	if rayon then
		Kit.arrondi(f, rayon)
	end
	return f
end

-- TEXTE. Sans contour dans les panneaux ; mets une couleur de contour pour un texte posé sur le décor
function Kit.texte(parent, contenu, position, taille, pixels, couleur, alignement, contour)
	local t = creer("TextLabel", {
		BackgroundTransparency = 1, Font = Enum.Font.FredokaOne, TextSize = pixels, Text = contenu,
		TextXAlignment = alignement or Enum.TextXAlignment.Center, TextTruncate = Enum.TextTruncate.AtEnd,
		Position = position, Size = taille, TextColor3 = couleur or BLANC, ZIndex = 3,
	}, parent)
	if contour then
		creer("UIStroke", { Color = contour, Thickness = math.clamp(pixels / 11, 1.5, 4), LineJoinMode = Enum.LineJoinMode.Round }, t)
	end
	return t
end

-- ===== ICÔNES dessinées avec des formes : rien à importer, nettes à toutes les tailles =====
-- f(x, y, largeur, hauteur, couleur, arrondi 0-1, rotation) : position du centre, de 0 à 1
local OR, SOMBRE = rgb(255, 196, 60), rgb(38, 30, 70)
local ORANGE, VERT, BLEU, ROUGE, VIOLET = Kit.Teintes.orange, Kit.Teintes.vert, Kit.Teintes.bleu, Kit.Teintes.rouge, Kit.Teintes.violet
local METAL = rgb(208, 214, 236)
local Icones = {}
Kit.Icones = Icones
function Icones.balle(f, _, anneau)
	f(0.5, 0.5, 0.92, 0.92, ORANGE, 1)
	f(0.36, 0.32, 0.26, 0.16, rgb(255, 176, 104), 1, -35)
	f(0.5, 0.5, 0.055, 0.9, SOMBRE)
	f(0.5, 0.5, 0.9, 0.055, SOMBRE)
	anneau(0.5, 0.5, 0.44, 0.86, SOMBRE, 0.055)
end
function Icones.argent(f, texte)
	f(0.5, 0.54, 0.9, 0.9, rgb(206, 134, 26), 1)
	f(0.5, 0.48, 0.9, 0.9, OR, 1)
	f(0.5, 0.48, 0.68, 0.68, rgb(255, 222, 122), 1)
	texte("$", 0.5, 0.48, 0.66, rgb(176, 104, 16))
end
function Icones.force(f)
	f(0.5, 0.5, 0.7, 0.12, METAL, 0, -28)
	for _, s in { -1, 1 } do
		local c, d = math.cos(math.rad(-28)), math.sin(math.rad(-28))
		f(0.5 + s * 0.24 * c, 0.5 + s * 0.24 * d, 0.16, 0.62, BLEU, 0.35, -28)
		f(0.5 + s * 0.38 * c, 0.5 + s * 0.38 * d, 0.13, 0.42, rgb(126, 184, 255), 0.35, -28)
	end
end
function Icones.niveau(f)
	for i = 0, 1 do
		for _, s in { -1, 1 } do
			f(0.5 + s * 0.17, 0.36 + i * 0.3, 0.52, 0.17, if i == 0 then OR else ORANGE, 0.4, s * 42)
		end
	end
end
function Icones.banc(f)
	for _, e in { { 0.2, 0.42, 0.8, BLEU }, { 0.8, 0.42, 0.8, VERT }, { 0.5, 0.34, 1, ORANGE } } do
		f(e[1], e[2] + 0.36 * e[3], 0.42 * e[3], 0.4 * e[3], e[4], 0.4)
		f(e[1], e[2], 0.3 * e[3], 0.3 * e[3], rgb(255, 220, 186), 1)
	end
	f(0.5, 0.93, 1, 0.14, rgb(176, 112, 70), 0.4)
end
function Icones.boutique(f, _, anneau)
	anneau(0.5, 0.3, 0.36, 0.44, METAL, 0.075)
	f(0.5, 0.62, 0.84, 0.64, ORANGE, 0.16)
	f(0.5, 0.42, 0.84, 0.2, rgb(255, 170, 96), 0.3)
	f(0.32, 0.45, 0.09, 0.09, SOMBRE, 1)
	f(0.68, 0.45, 0.09, 0.09, SOMBRE, 1)
end
function Icones.index(f, texte)
	f(0.52, 0.5, 0.76, 0.92, rgb(104, 62, 196), 0.12)
	f(0.56, 0.5, 0.68, 0.84, rgb(250, 244, 230), 0.08)
	f(0.5, 0.47, 0.72, 0.9, VIOLET, 0.12)
	f(0.2, 0.47, 0.09, 0.9, rgb(116, 70, 214), 0.2)
	texte("★", 0.55, 0.45, 0.5, OR)
end
function Icones.jeux(f)
	f(0.5, 0.5, 0.58, 0.98, METAL, 0.2)
	f(0.5, 0.47, 0.48, 0.76, rgb(48, 42, 104), 0.1)
	f(0.5, 0.92, 0.12, 0.06, SOMBRE, 1)
	f(0.5, 0.36, 0.26, 0.26, ORANGE, 1)
	f(0.5, 0.68, 0.32, 0.1, VERT, 1)
end
function Icones.trefle(f)
	f(0.6, 0.78, 0.09, 0.42, rgb(40, 138, 74), 1, -24)
	for _, e in { { 0.34, 0.26 }, { 0.66, 0.26 }, { 0.34, 0.56 }, { 0.66, 0.56 } } do
		f(e[1], e[2], 0.38, 0.38, VERT, 1)
	end
	f(0.5, 0.41, 0.24, 0.24, rgb(112, 224, 144), 0.5)
end
function Icones.stade(f)
	for _, x in { 0.12, 0.88 } do -- projecteurs
		f(x, 0.32, 0.05, 0.5, METAL)
		f(x, 0.12, 0.24, 0.14, rgb(255, 240, 190), 0.3)
	end
	f(0.5, 0.66, 1, 0.62, rgb(104, 62, 196), 1) -- gradins en anneaux autour du terrain
	f(0.5, 0.6, 1, 0.58, VIOLET, 1)
	f(0.5, 0.6, 0.8, 0.42, BLEU, 1)
	f(0.5, 0.61, 0.58, 0.26, ORANGE, 1)
	f(0.5, 0.61, 0.04, 0.24, BLANC)
end
function Icones.cadenas(f, _, anneau)
	anneau(0.5, 0.36, 0.38, 0.5, METAL, 0.1)
	f(0.5, 0.66, 0.68, 0.52, OR, 0.2)
	f(0.5, 0.66, 0.12, 0.22, rgb(146, 86, 16), 1)
end
function Icones.ticket(f, texte)
	f(0.5, 0.5, 0.98, 0.6, OR, 0.2, -14)
	f(0.5, 0.5, 0.74, 0.42, rgb(255, 222, 122), 0.15, -14)
	texte("★", 0.5, 0.5, 0.42, rgb(196, 118, 20))
end
function Icones.robot(f)
	f(0.5, 0.14, 0.06, 0.2, METAL)
	f(0.5, 0.08, 0.15, 0.15, ROUGE, 1)
	f(0.5, 0.56, 0.84, 0.68, METAL, 0.22)
	f(0.5, 0.5, 0.64, 0.3, SOMBRE, 0.35)
	f(0.36, 0.5, 0.14, 0.14, rgb(110, 236, 255), 1)
	f(0.64, 0.5, 0.14, 0.14, rgb(110, 236, 255), 1)
	f(0.5, 0.78, 0.32, 0.07, SOMBRE, 1)
end
function Icones.cadeau(f)
	f(0.5, 0.62, 0.8, 0.62, ROUGE, 0.12)
	f(0.5, 0.36, 0.92, 0.22, rgb(255, 118, 124), 0.2)
	f(0.5, 0.58, 0.16, 0.7, OR)
	f(0.37, 0.16, 0.32, 0.17, OR, 1, 28)
	f(0.63, 0.16, 0.32, 0.17, OR, 1, -28)
end
function Icones.memoire(f)
	for i, c in { ROUGE, BLEU, VERT, OR } do
		f(0.27 + (i - 1) % 2 * 0.46, 0.27 + (i - 1) // 2 * 0.46, 0.4, 0.4, c, 0.25)
	end
end
function Icones.cible(f)
	for i, d in { 0.96, 0.72, 0.48, 0.22 } do
		f(0.5, 0.5, d, d, if i % 2 == 1 then ROUGE else BLANC, 1)
	end
end
function Icones.bombe(f)
	f(0.68, 0.2, 0.1, 0.32, rgb(176, 130, 90), 0.5, 32)
	f(0.78, 0.08, 0.2, 0.2, OR, 1)
	f(0.46, 0.58, 0.78, 0.78, rgb(22, 20, 36), 1)
	f(0.34, 0.44, 0.2, 0.13, rgb(120, 116, 160), 1, -35)
end
function Icones.trainee(f)
	f(0.36, 0.64, 0.66, 0.14, rgb(255, 214, 120), 1, -38)
	f(0.28, 0.46, 0.4, 0.08, ORANGE, 1, -38)
	f(0.54, 0.76, 0.4, 0.08, ORANGE, 1, -38)
	f(0.7, 0.32, 0.46, 0.46, ORANGE, 1)
end
function Icones.alerte(f, texte)
	f(0.5, 0.5, 0.94, 0.94, ROUGE, 1)
	texte("!", 0.5, 0.5, 0.74, BLANC)
end
function Icones.ok(f, texte)
	f(0.5, 0.5, 0.94, 0.94, VERT, 1)
	texte("✓", 0.5, 0.5, 0.66, BLANC)
end

-- les trois états du son : musique, effets seuls, silence
function Icones.musique(f)
	f(0.3, 0.76, 0.32, 0.24, ORANGE, 1, -18)
	f(0.76, 0.68, 0.32, 0.24, ORANGE, 1, -18)
	f(0.42, 0.47, 0.08, 0.58, ORANGE)
	f(0.88, 0.39, 0.08, 0.58, ORANGE)
	f(0.65, 0.17, 0.54, 0.16, ORANGE, 0.1, -10)
end
function Icones.son(f)
	f(0.2, 0.5, 0.26, 0.34, METAL, 0.2)
	f(0.36, 0.5, 0.2, 0.56, METAL, 0.2)
	f(0.46, 0.5, 0.14, 0.78, METAL, 0.3)
	f(0.68, 0.5, 0.09, 0.34, ORANGE, 1)
	f(0.86, 0.5, 0.09, 0.6, ORANGE, 1)
end
function Icones.muet(f)
	f(0.28, 0.5, 0.26, 0.34, METAL, 0.2)
	f(0.44, 0.5, 0.2, 0.56, METAL, 0.2)
	f(0.54, 0.5, 0.14, 0.78, METAL, 0.3)
	f(0.5, 0.5, 0.12, 1.05, ROUGE, 1, 45)
end

-- Pose une icône carrée. cote = pixels
function Kit.icone(parent, nom: string, position: UDim2, cote: number)
	local zone = creer("Frame", { Name = "Icone", Position = position, Size = UDim2.fromOffset(cote, cote), BackgroundTransparency = 1, ZIndex = 4 }, parent)
	local rang = 0
	local function forme(x, y, w, h, couleur, rayon, rotation)
		rang += 1
		local p = creer("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x, y), Size = UDim2.fromScale(w, h), BackgroundColor3 = couleur, BorderSizePixel = 0, Rotation = rotation or 0, ZIndex = rang }, zone)
		if rayon and rayon > 0 then
			creer("UICorner", { CornerRadius = UDim.new(math.min(rayon, 1) / 2 * (if rayon >= 1 then 2 else 1), 0) }, p)
		end
		return p
	end
	local function texte(contenu, x, y, taille, couleur)
		rang += 1
		creer("TextLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x, y), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Font = Enum.Font.FredokaOne, Text = contenu, TextSize = math.floor(cote * taille), TextColor3 = couleur, ZIndex = rang }, zone)
	end
	local function anneau(x, y, w, h, couleur, epaisseur)
		local p = forme(x, y, w, h, couleur, 1)
		p.BackgroundTransparency = 1
		Kit.contour(p, couleur, math.max(epaisseur * cote, 1))
	end
	Icones[nom](forme, texte, anneau)
	return zone
end

-- BLOC : une carte bleu nuit bordée d'une couleur (rareté, type de message...)
function Kit.bloc(parent, position, taille, teinte, rayon, epaisseur)
	local f = Kit.cadre(parent, position, taille, Kit.Carte, rayon or 14)
	Kit.contour(f, if teinte then couleurDe(teinte) else Kit.Teintes.nuit, epaisseur or 2)
	return f
end

-- BOUTON : une face de couleur sur un socle plus foncé, qui s'enfonce quand on appuie
local function peindre(b, teinte)
	local c = couleurDe(teinte)
	b.BackgroundColor3 = c:Lerp(Color3.new(), 0.38)
	b.Face.BackgroundColor3 = c
end
function Kit.bouton(parent, contenu, position, taille, teinte, pixels, icone)
	pixels = pixels or 20
	local b = creer("TextButton", { Position = position, Size = taille, BorderSizePixel = 0, Text = "", AutoButtonColor = false }, parent)
	Kit.arrondi(b, 12)
	local face = Kit.cadre(b, UDim2.new(), UDim2.new(1, 0, 1, -5), BLANC, 12)
	face.Name = "Face"
	peindre(b, teinte)
	local marge = 4
	if icone then
		local cote = math.floor(pixels * 1.45)
		local i = Kit.icone(face, icone, if contenu == "" then UDim2.fromScale(0.5, 0.5) else UDim2.new(0, 10, 0.5, 0), cote)
		i.AnchorPoint = Vector2.new(if contenu == "" then 0.5 else 0, 0.5)
		marge = cote + 14
	end
	Kit.texte(face, contenu, UDim2.fromOffset(marge, 0), UDim2.new(1, -marge - 4, 1, 0), pixels).Name = "Texte"
	local function aller(clair, y)
		TweenService:Create(face, TweenInfo.new(0.08), { Position = UDim2.fromOffset(0, y), BackgroundTransparency = clair }):Play()
	end
	b.MouseEnter:Connect(function() aller(0.12, 0) end)
	b.MouseLeave:Connect(function() aller(0, 0) end)
	b.MouseButton1Down:Connect(function() aller(0, 4) end)
	b.MouseButton1Up:Connect(function() aller(0, 0) end)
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
			peindre(b, teinte)
		end
	end
end

-- PASTILLE : icône + valeur dans une gélule sombre
function Kit.pastille(parent, icone, position, taille, pixels)
	local f = Kit.cadre(parent, position, taille, Kit.Creux, 40)
	local h = taille.Y.Offset
	Kit.icone(f, icone, UDim2.new(0, 6, 0.5, -(h - 12) / 2), h - 12)
	return Kit.texte(f, "", UDim2.fromOffset(h + 2, 0), UDim2.new(1, -h - 12, 1, 0), pixels or 18, nil, Enum.TextXAlignment.Left), f
end

-- VIGNETTE : un creux sombre avec une icône, ou vide (on y pose alors un modèle 3D)
function Kit.vignette(parent, icone, position, cote)
	local f = Kit.cadre(parent, position, UDim2.fromOffset(cote, cote), Kit.Creux, math.floor(cote * 0.2))
	if icone then
		Kit.icone(f, icone, UDim2.fromScale(0.17, 0.17), math.floor(cote * 0.66))
	end
	return f
end

-- BARRE de progression. Renvoie une fonction (part de 0 à 1, texte facultatif)
function Kit.barre(parent, position, taille, pixels, teinte)
	local fond = Kit.cadre(parent, position, taille, Kit.Creux, 12)
	local plein = Kit.cadre(fond, UDim2.new(), UDim2.fromScale(0, 1), couleurDe(teinte or "orange"), 12)
	local t = Kit.texte(fond, "", UDim2.new(), UDim2.fromScale(1, 1), pixels or 14)
	return function(part, contenu)
		part = math.clamp(part, 0, 1)
		plein.Visible = part > 0.01
		TweenService:Create(plein, TweenInfo.new(0.25), { Size = UDim2.fromScale(math.max(part, 0.04), 1) }):Play()
		t.Text = contenu or ""
	end
end

-- PANNEAU. Renvoie { racine, contenu, titre, entete, montrer(ouvert), estOuvert() }
function Kit.panneau(gui, titre, icone, largeur, hauteur)
	local ENTETE = 74
	local voile = creer("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = rgb(12, 9, 28), BackgroundTransparency = 1, BorderSizePixel = 0, Visible = false, Active = true, ZIndex = 20 }, gui)
	local racine = Kit.cadre(voile, UDim2.fromScale(0.5, 0.5), UDim2.fromOffset(largeur, hauteur), Kit.Nuit, 26)
	racine.AnchorPoint = Vector2.new(0.5, 0.5)
	Kit.contour(racine, rgb(92, 84, 150), 3)
	local echelle = creer("UIScale", {}, racine)
	local function taille(): number -- tient sur tous les écrans, du téléphone au grand moniteur
		local e = gui.AbsoluteSize
		return math.clamp(math.min(e.X * 0.94 / largeur, e.Y * 0.9 / hauteur), 0.3, 1.25)
	end
	local entete = Kit.cadre(racine, UDim2.new(), UDim2.new(1, 0, 0, ENTETE), BLANC)
	entete.BackgroundTransparency = 1
	entete.ZIndex = 3
	Kit.icone(entete, icone, UDim2.fromOffset(22, 16), 44)
	local t = Kit.texte(entete, titre, UDim2.fromOffset(80, 14), UDim2.new(1, -340, 0, 48), 34, BLANC, Enum.TextXAlignment.Left)
	local croix = Kit.bouton(entete, "X", UDim2.new(1, -66, 0, 14), UDim2.fromOffset(48, 48), "rouge", 24)
	local contenu = Kit.cadre(racine, UDim2.fromOffset(16, ENTETE), UDim2.new(1, -32, 1, -ENTETE - 16), BLANC)
	contenu.BackgroundTransparency = 1
	contenu.ZIndex = 2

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
			echelle.Scale = taille() * 0.85
			TweenService:Create(echelle, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = taille() }):Play()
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

-- TUILE du menu de gauche : icône et nom, à poser dans une grille
function Kit.tuile(parent, icone, nom)
	local b = creer("TextButton", { Size = UDim2.fromOffset(84, 84), BackgroundColor3 = Kit.Nuit, BackgroundTransparency = 0.12, BorderSizePixel = 0, Text = "", AutoButtonColor = false }, parent)
	Kit.arrondi(b, 20)
	local bord = Kit.contour(b, rgb(92, 84, 150), 2)
	Kit.icone(b, icone, UDim2.new(0.5, -22, 0, 9), 44)
	Kit.texte(b, nom, UDim2.new(0, 0, 1, -28), UDim2.new(1, 0, 0, 22), 17)
	local function survol(couleur)
		TweenService:Create(bord, TweenInfo.new(0.12), { Color = couleur }):Play()
	end
	b.MouseEnter:Connect(function() survol(ORANGE) end)
	b.MouseLeave:Connect(function() survol(rgb(92, 84, 150)) end)
	b.Activated:Connect(function() Kit.Clic() end)
	return b
end

return Kit
