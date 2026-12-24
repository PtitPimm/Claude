-- Les bonshommes à gagner : 8 par environnement, inventés pour le jeu.
-- Pour en ajouter un : copie une ligne et change le nom, les couleurs et l'accessoire.
local Bonshommes = {}

local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end

-- base = probabilité de départ, multipliée par la chance du tir. max = plafond, pour que ça reste rare
Bonshommes.Raretes = {
	Commun = { titre = "COMMUN", rang = 1, couleur = rgb(220, 225, 235), revenu = 1 },
	Rare = { titre = "RARE", rang = 2, base = 1 / 100, max = 0.3, couleur = rgb(80, 170, 255), revenu = 5 },
	Epique = { titre = "ÉPIQUE", rang = 3, base = 1 / 2500, max = 0.12, couleur = rgb(200, 90, 255), revenu = 30 },
	Legendaire = { titre = "LÉGENDAIRE", rang = 4, base = 1 / 100000, max = 0.03, couleur = rgb(255, 190, 40), revenu = 200 },
	Secret = { titre = "SECRET", rang = 5, base = 1 / 1000000, max = 0.005, couleur = rgb(255, 60, 90), revenu = 1500 },
}

-- accessoires : pointu, casquette, couronne, antenne, cornes, aureole, feuilles, lunettes, oreilles, petales, helice
Bonshommes.Liste = {
	{ nom = "Chou Grincheux", zone = "Jardin", rarete = "Commun", corps = rgb(90, 180, 80), tete = rgb(140, 215, 110), accessoire = "feuilles", modele = "ChouGrincheux" },
	{ nom = "Taupe Pressée", zone = "Jardin", rarete = "Commun", corps = rgb(95, 70, 60), tete = rgb(130, 100, 85), accessoire = "lunettes", modele = "TaupePressee" },
	{ nom = "Escargot Sprinteur", zone = "Jardin", rarete = "Commun", corps = rgb(200, 150, 90), tete = rgb(235, 205, 150), accessoire = "antenne", modele = "EscargotSprinteur" },
	{ nom = "Gnome Turbo", zone = "Jardin", rarete = "Rare", corps = rgb(50, 90, 200), tete = rgb(255, 210, 170), accessoire = "pointu", modele = "GnomeTurbo" },
	{ nom = "Tournesol Bavard", zone = "Jardin", rarete = "Rare", corps = rgb(70, 150, 60), tete = rgb(255, 205, 50), accessoire = "petales", modele = "TournesolBavard" },
	{ nom = "Abeille Coach", zone = "Jardin", rarete = "Epique", corps = rgb(255, 205, 40), tete = rgb(255, 220, 90), accessoire = "helice", modele = "AbeilleCoach" },
	{ nom = "Carotte Ninja", zone = "Jardin", rarete = "Legendaire", corps = rgb(40, 40, 50), tete = rgb(255, 130, 30), accessoire = "feuilles", modele = "CarotteNinja" },
	{ nom = "Roi Tondeuse", zone = "Jardin", rarete = "Secret", corps = rgb(200, 30, 40), tete = rgb(255, 215, 180), accessoire = "couronne", modele = "RoiTondeuse" },
	{ nom = "Pigeon Patron", zone = "Toits", rarete = "Commun", corps = rgb(120, 125, 145), tete = rgb(150, 155, 175), accessoire = "casquette", modele = "PigeonPatron" },
	{ nom = "Chat de Gouttière", zone = "Toits", rarete = "Commun", corps = rgb(70, 70, 80), tete = rgb(105, 105, 120), accessoire = "oreilles", modele = "ChatDeGouttiere" },
	{ nom = "Pizza Oubliée", zone = "Toits", rarete = "Commun", corps = rgb(230, 180, 90), tete = rgb(255, 210, 110), accessoire = "casquette", modele = "PizzaOubliee" },
	{ nom = "Antenne Folle", zone = "Toits", rarete = "Rare", corps = rgb(210, 70, 70), tete = rgb(200, 200, 210), accessoire = "antenne", modele = "AntenneFolle" },
	{ nom = "Laveur de Vitres", zone = "Toits", rarete = "Rare", corps = rgb(60, 140, 220), tete = rgb(255, 215, 180), accessoire = "helice", modele = "LaveurDeVitres" },
	{ nom = "Hibou Vigile", zone = "Toits", rarete = "Epique", corps = rgb(110, 80, 55), tete = rgb(170, 130, 90), accessoire = "oreilles", modele = "HibouVigile" },
	{ nom = "Roi des Gouttières", zone = "Toits", rarete = "Legendaire", corps = rgb(110, 50, 160), tete = rgb(255, 215, 180), accessoire = "couronne", modele = "RoiDesGouttieres" },
	{ nom = "Néon Fantôme", zone = "Toits", rarete = "Secret", corps = rgb(255, 50, 150), tete = rgb(90, 240, 255), accessoire = "lunettes", modele = "NeonFantome" },
	{ nom = "Caillou Grognon", zone = "Montagne", rarete = "Commun", corps = rgb(110, 110, 115), tete = rgb(140, 140, 145), accessoire = "casquette", modele = "CaillouGrognon" },
	{ nom = "Pingouin Perdu", zone = "Montagne", rarete = "Commun", corps = rgb(35, 40, 55), tete = rgb(240, 245, 250), accessoire = "helice", modele = "PingouinPerdu" },
	{ nom = "Flocon Timide", zone = "Montagne", rarete = "Commun", corps = rgb(200, 230, 255), tete = rgb(235, 248, 255), accessoire = "petales", modele = "FloconTimide" },
	{ nom = "Bouquetin DJ", zone = "Montagne", rarete = "Rare", corps = rgb(150, 105, 65), tete = rgb(190, 145, 95), accessoire = "cornes", modele = "BouquetinDJ" },
	{ nom = "Moufle Géante", zone = "Montagne", rarete = "Rare", corps = rgb(210, 50, 60), tete = rgb(235, 90, 95), accessoire = "pointu", modele = "MoufleGeante" },
	{ nom = "Loup Surgelé", zone = "Montagne", rarete = "Epique", corps = rgb(120, 150, 190), tete = rgb(170, 200, 235), accessoire = "oreilles", modele = "LoupSurgele" },
	{ nom = "Yéti Frisquet", zone = "Montagne", rarete = "Legendaire", corps = rgb(235, 245, 255), tete = rgb(150, 200, 240), accessoire = "cornes", modele = "Yeti" },
	{ nom = "Dragon Glaçon", zone = "Montagne", rarete = "Secret", corps = rgb(70, 190, 235), tete = rgb(150, 235, 255), accessoire = "couronne", modele = "DragonGlacon" },
	{ nom = "Nuage Ronchon", zone = "Nuages", rarete = "Commun", corps = rgb(245, 245, 255), tete = rgb(225, 230, 245), accessoire = "antenne", modele = "NuageRonchon" },
	{ nom = "Goutte Pressée", zone = "Nuages", rarete = "Commun", corps = rgb(80, 150, 240), tete = rgb(130, 190, 255), accessoire = "pointu", modele = "GouttePressee" },
	{ nom = "Cerf-volant Égaré", zone = "Nuages", rarete = "Commun", corps = rgb(240, 90, 130), tete = rgb(255, 180, 70), accessoire = "petales", modele = "CerfVolantEgare" },
	{ nom = "Facteur Volant", zone = "Nuages", rarete = "Rare", corps = rgb(250, 200, 50), tete = rgb(255, 215, 180), accessoire = "casquette", modele = "FacteurVolant" },
	{ nom = "Montgolfière Bébé", zone = "Nuages", rarete = "Rare", corps = rgb(230, 80, 70), tete = rgb(255, 150, 80), accessoire = "helice", modele = "MontgolfiereBebe" },
	{ nom = "Orage de Poche", zone = "Nuages", rarete = "Epique", corps = rgb(70, 70, 110), tete = rgb(120, 120, 170), accessoire = "cornes", modele = "OrageDePoche" },
	{ nom = "Ange Dunkeur", zone = "Nuages", rarete = "Legendaire", corps = rgb(255, 255, 255), tete = rgb(255, 220, 185), accessoire = "aureole", modele = "AngeDunkeur" },
	{ nom = "Licorne en Retard", zone = "Nuages", rarete = "Secret", corps = rgb(255, 170, 225), tete = rgb(250, 240, 255), accessoire = "cornes", modele = "LicorneEnRetard" },
	{ nom = "Martien Timide", zone = "Lune", rarete = "Commun", corps = rgb(80, 200, 120), tete = rgb(120, 235, 150), accessoire = "antenne", modele = "MartienTimide" },
	{ nom = "Caillou Orbital", zone = "Lune", rarete = "Commun", corps = rgb(130, 125, 150), tete = rgb(170, 165, 190), accessoire = "aureole", modele = "CaillouOrbital" },
	{ nom = "Chaussette Spatiale", zone = "Lune", rarete = "Commun", corps = rgb(240, 240, 245), tete = rgb(255, 120, 150), accessoire = "lunettes", modele = "ChaussetteSpatiale" },
	{ nom = "Fromage Lunaire", zone = "Lune", rarete = "Rare", corps = rgb(255, 215, 80), tete = rgb(255, 230, 130), accessoire = "pointu", modele = "FromageLunaire" },
	{ nom = "Robot Rouillé", zone = "Lune", rarete = "Rare", corps = rgb(170, 100, 60), tete = rgb(200, 205, 215), accessoire = "antenne", modele = "RobotRouille" },
	{ nom = "Pieuvre Cosmique", zone = "Lune", rarete = "Epique", corps = rgb(130, 60, 200), tete = rgb(190, 110, 255), accessoire = "petales", modele = "PieuvreCosmique" },
	{ nom = "Empereur Comète", zone = "Lune", rarete = "Legendaire", corps = rgb(60, 30, 120), tete = rgb(255, 120, 60), accessoire = "couronne", modele = "EmpereurComete" },
	{ nom = "Trou Noir Affamé", zone = "Lune", rarete = "Secret", corps = rgb(10, 8, 20), tete = rgb(45, 20, 80), accessoire = "aureole", modele = "TrouNoirAffame" },
}

-- TAILLES : 200 % = deux fois plus grand et deux fois plus de revenu
Bonshommes.Tailles = {
	{ titre = "", lettre = "N", echelle = 1 },
	{ titre = "GRAND ", lettre = "G", echelle = 2, base = 1 / 25, max = 0.3 },
	{ titre = "XL ", lettre = "XL", echelle = 3, base = 1 / 200, max = 0.1 },
	{ titre = "XXL ", lettre = "XXL", echelle = 5, base = 1 / 20000, max = 0.01 }, -- la taille secrète
}

-- VERSIONS CACHÉES : chaque personnage peut sortir dans une matière précieuse
Bonshommes.Versions = {
	{ titre = "", revenu = 1 },
	{ titre = "ARGENT", revenu = 2, base = 1 / 100, max = 0.15, couleur = rgb(205, 212, 225), matiere = Enum.Material.Metal, reflet = 0.25 },
	{ titre = "OR", revenu = 4, base = 1 / 500, max = 0.08, couleur = rgb(255, 200, 50), matiere = Enum.Material.Foil, reflet = 0.2 },
	{ titre = "PLATINE", revenu = 8, base = 1 / 2500, max = 0.04, couleur = rgb(170, 235, 240), matiere = Enum.Material.Metal, reflet = 0.45 },
	{ titre = "ÉMERAUDE", revenu = 15, base = 1 / 10000, max = 0.02, couleur = rgb(30, 210, 110), matiere = Enum.Material.Glass, reflet = 0.2 },
	{ titre = "RUBIS", revenu = 30, base = 1 / 50000, max = 0.01, couleur = rgb(235, 25, 70), matiere = Enum.Material.Glass, reflet = 0.2 },
	{ titre = "GALAXIE", revenu = 100, base = 1 / 500000, max = 0.002, couleur = rgb(120, 60, 255), matiere = Enum.Material.Neon, reflet = 0 },
}

-- Identifiant : « nom », « nom|taille » ou « nom|taille|version »
function Bonshommes.Id(nom: string, taille: number, version: number?): string
	version = version or 1
	return if version ~= 1 then `{nom}|{taille}|{version}` elseif taille ~= 1 then `{nom}|{taille}` else nom
end

local parNom = {}
for _, b in Bonshommes.Liste do
	parNom[b.nom] = b
end
local cache = {}
function Bonshommes.Trouver(id): any
	if type(id) ~= "string" then
		return nil
	end
	if cache[id] == nil then
		local morceaux = string.split(id, "|")
		local b, t, v = parNom[morceaux[1]], tonumber(morceaux[2] or 1), tonumber(morceaux[3] or 1)
		if not b or not Bonshommes.Tailles[t] or not Bonshommes.Versions[v] then
			return nil
		end
		local copie = table.clone(b)
		copie.id, copie.taille, copie.version = id, t, v
		copie.echelle = Bonshommes.Tailles[t].echelle
		copie.affiche = Bonshommes.Tailles[t].titre .. b.nom .. (if v > 1 then " " .. Bonshommes.Versions[v].titre else "")
		cache[id] = copie
	end
	return cache[id]
end

-- Argent par seconde sur le banc : même personnage, même taille, même version = même revenu
local ZONE = { Jardin = 1, Toits = 3, Montagne = 8, Nuages = 20, Lune = 60 }
function Bonshommes.Revenu(b): number
	return Bonshommes.Raretes[b.rarete].revenu * ZONE[b.zone] * Bonshommes.Tailles[b.taille or 1].echelle * Bonshommes.Versions[b.version or 1].revenu
end

function Bonshommes.PrixVente(b): number
	return Bonshommes.Revenu(b) * 30
end

-- Du plus rare au plus courant : on tente chaque palier, sinon on descend
local function palier(liste, chance: number, hasard: () -> number, mini: number?): number
	for i = #liste, 2, -1 do
		local e = liste[i]
		if hasard() < math.min(e.base * chance, e.max) or i == mini then
			return i
		end
	end
	return 1
end

local ORDRE = { "Commun", "Rare", "Epique", "Legendaire", "Secret" }
local paliers = {}
for i, nom in ORDRE do
	paliers[i] = Bonshommes.Raretes[nom]
end
Bonshommes.Ordre = ORDRE

-- Tire un personnage. mini = rareté minimum (3 = Épique, pour le tir spécial)
function Bonshommes.Tirer(zone: string, chance: number, hasard: () -> number, mini: number?): string
	local rarete = ORDRE[palier(paliers, chance, hasard, mini)]
	local possibles = {}
	for _, b in Bonshommes.Liste do
		if b.zone == zone and b.rarete == rarete then
			table.insert(possibles, b)
		end
	end
	local b = possibles[math.min(math.floor(hasard() * #possibles) + 1, #possibles)]
	-- la chance aide aussi pour la taille et la version, mais moins
	local douce = math.sqrt(math.max(chance, 1))
	return Bonshommes.Id(b.nom, palier(Bonshommes.Tailles, douce, hasard), palier(Bonshommes.Versions, douce, hasard))
end

-- Probabilité de base affichée dans l'index
function Bonshommes.Probabilite(b): number
	local n = 0
	for _, autre in Bonshommes.Liste do
		if autre.zone == b.zone and autre.rarete == b.rarete then
			n += 1
		end
	end
	local r = Bonshommes.Raretes[b.rarete]
	local base = r.base
	if not base then
		base = 1
		for _, autre in Bonshommes.Raretes do
			base -= autre.base or 0
		end
	end
	return base / n
end
function Bonshommes.TexteProba(p: number): string
	local pour = p * 100
	local texte = string.format(if pour >= 1 then "%.1f" elseif pour >= 0.01 then "%.3f" else "%.5f", pour)
	texte = texte:gsub("0+$", ""):gsub("%.$", "")
	return (texte:gsub("%.", ",")) .. " %"
end

local ImagesEffets = require(script.Parent:WaitForChild("Effets"))
-- étincelles des versions précieuses
local function eclats(couleur, parent)
	local eclat = Instance.new("ParticleEmitter")
	ImagesEffets.Habiller(eclat, "etoile")
	eclat.Color = ColorSequence.new(couleur, Color3.new(1, 1, 1))
	eclat.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.25, 0.8), NumberSequenceKeypoint.new(1, 0) }) -- elles scintillent
	eclat.Lifetime = NumberRange.new(0.5, 1)
	eclat.Speed = NumberRange.new(1, 2)
	eclat.SpreadAngle = Vector2.new(180, 180)
	eclat.LightEmission = 0.6
	eclat.Brightness = 1.8
	eclat.Rate = 7
	eclat.Parent = parent
end

-- ===== PERSONNAGES EN VRAI 3D (faits dans Blender, avec un squelette) =====
-- Mets « modele = "Nom" » dans la liste, puis importe le fichier 3D du même nom dans Studio.
-- Tant que le modèle n'est pas importé, le jeu garde la version en blocs : rien ne casse.
local HAUTEUR = 4.9
local squelettes = setmetatable({}, { __mode = "k" }) -- [modèle] = os et repères

-- position de repos d'un os par rapport à la pièce, sans compter l'animation
local function repos(os: Bone): CFrame
	local p = os.Parent
	return if p and p:IsA("Bone") then repos(p) * os.CFrame else os.CFrame
end

local function construireMaille(info): Model?
	local dossier = info.modele and game:GetService("ReplicatedStorage"):FindFirstChild("Modeles")
	local source = dossier and dossier:FindFirstChild(info.modele)
	if not source then
		return nil
	end
	local maille = source:FindFirstChildWhichIsA("MeshPart", true)
	if not maille then
		return nil
	end
	local corps = maille:Clone()
	local os = {}
	for _, o in corps:GetDescendants() do
		if o:IsA("Bone") then
			os[o.Name] = o
		elseif not o:IsA("SurfaceAppearance") then
			o:Destroy()
		end
	end
	if not (os.Tete and os.Tronc and os.Queue and os.JambeG and os.JambeD) then
		warn(`[Modèles] le squelette de « {info.modele} » est incomplet : réimporte le fichier FBX`)
		return nil
	end
	-- On retrouve le haut et l'avant grâce aux os : l'import peut avoir tourné le modèle
	local tete, tronc, queue = repos(os.Tete).Position, repos(os.Tronc).Position, repos(os.Queue).Position
	local haut = (tete - tronc).Unit
	local arriere = queue - tronc
	arriere = (arriere - haut * arriere:Dot(haut)).Unit
	local axes = CFrame.fromMatrix(Vector3.zero, haut:Cross(arriere), haut, arriere)
	local t = corps.Size
	local demi = (math.abs(haut.X) * t.X + math.abs(haut.Y) * t.Y + math.abs(haut.Z) * t.Z) / 2
	local milieu = (repos(os.JambeG).Position + repos(os.JambeD).Position) / 2
	local pied = milieu - haut * (milieu:Dot(haut) + demi)

	local m = Instance.new("Model")
	m.Name = info.nom
	local socle = Instance.new("Part")
	socle.Size = Vector3.one * 0.2
	socle.Transparency = 1
	socle.CFrame = CFrame.new()
	corps.Name = "Tronc"
	corps.CFrame = (axes + pied):Inverse()
	for _, p in { socle, corps } do
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		p.Parent = m
	end
	m.PrimaryPart = socle
	m:ScaleTo(HAUTEUR / (demi * 2))
	-- on recrée le modèle à l'échelle 1 pour que les tailles G, XL et XXL se calculent comme les autres
	local net = Instance.new("Model")
	net.Name = m.Name
	socle.Parent, corps.Parent = net, net
	net.PrimaryPart = socle
	m:Destroy()
	local reperes = {}
	for nom, o in os do
		local r = repos(o).Rotation
		reperes[nom] = { os = o, avant = r:Inverse() * axes, apres = axes:Inverse() * r }
	end
	squelettes[net] = reperes
	return net
end

local Animations = require(script.Parent:WaitForChild("Animations"))
local FONDU = 0.22 -- secondes pour passer d'un mouvement à l'autre
local enCours = setmetatable({}, { __mode = "k" }) -- [modèle] = { nom, depuis }
-- Joue une animation (« repos », « marche », « danse », « joie ») à l'instant t, dans le style du personnage.
-- Renvoie faux si le personnage est en blocs
function Bonshommes.Animer(modele: Model, nom: string, t: number): boolean
	local reperes = squelettes[modele]
	if not reperes then
		return false
	end
	local pose = Animations.Pose(Animations.Profils[modele.Name] or Animations.Defaut, nom, t)
	local e, maintenant = enCours[modele], os.clock()
	if not e then
		e = { nom = nom, depuis = 0 }
		enCours[modele] = e
	elseif e.nom ~= nom then
		e.nom, e.depuis = nom, maintenant
	end
	local fondu = math.min((maintenant - e.depuis) / FONDU, 1)
	local echelle = modele:GetScale()
	for nomOs, r in reperes do
		local a = pose[nomOs]
		if a then
			local angle = CFrame.Angles(math.rad(a[1]), 0, 0) * CFrame.Angles(0, math.rad(a[2]), 0) * CFrame.Angles(0, 0, math.rad(a[3]))
			if nomOs == "Racine" then
				angle += Vector3.new(0, pose.haut, -pose.avant) * echelle
			elseif nomOs == "Tronc" then
				angle += Vector3.new(0, pose.tasse * echelle, 0)
			end
			local but = r.avant * angle * r.apres
			r.os.Transform = if fondu < 1 then r.os.Transform:Lerp(but, fondu) else but
		end
	end
	return true
end

-- ===== EFFETS : une petite signature visuelle, avec les images du module Effets =====
local ETINCELLE, FUMEE, FEU = "etoile", "fumee", "fumee"
-- { image, couleur, taille, montée (négatif = tombe), par seconde, brillance }
Bonshommes.Effets = {
	["Abeille Coach"] = { ETINCELLE, rgb(255, 215, 70), 0.3, 1, 5, 0.6 },
	["Carotte Ninja"] = { FUMEE, rgb(70, 70, 85), 1.1, 0.6, 5, 0 },
	["Roi Tondeuse"] = { ETINCELLE, rgb(120, 230, 90), 0.4, 2.5, 9, 0.3 },
	["Hibou Vigile"] = { ETINCELLE, rgb(255, 225, 140), 0.25, 0.5, 4, 0.8 },
	["Roi des Gouttières"] = { ETINCELLE, rgb(255, 205, 70), 0.4, 1.5, 7, 0.7 },
	["Néon Fantôme"] = { FUMEE, rgb(255, 80, 200), 1.3, 1.2, 8, 0.9 },
	["Flocon Timide"] = { ETINCELLE, rgb(235, 248, 255), 0.25, -1, 4, 0.4 },
	["Loup Surgelé"] = { FUMEE, rgb(190, 225, 255), 1, -0.6, 5, 0.3 },
	["Yéti Frisquet"] = { ETINCELLE, rgb(235, 248, 255), 0.35, -1.5, 8, 0.4 },
	["Dragon Glaçon"] = { FUMEE, rgb(120, 225, 255), 1.4, 1, 9, 0.6 },
	["Goutte Pressée"] = { ETINCELLE, rgb(110, 180, 255), 0.25, -2.5, 5, 0.2 },
	["Orage de Poche"] = { ETINCELLE, rgb(255, 240, 90), 0.5, -3, 8, 1 },
	["Ange Dunkeur"] = { ETINCELLE, rgb(255, 245, 200), 0.45, -0.8, 8, 0.9 },
	["Licorne en Retard"] = { ETINCELLE, rgb(255, 140, 225), 0.5, 1.5, 11, 0.8 },
	["Pieuvre Cosmique"] = { ETINCELLE, rgb(190, 120, 255), 0.35, 1, 6, 0.8 },
	["Empereur Comète"] = { FEU, rgb(255, 140, 60), 1.2, 3, 10, 0.9 },
	["Trou Noir Affamé"] = { FUMEE, rgb(130, 50, 255), 1.5, 0.3, 11, 0.8 },
}
local function habiller(info, corps)
	local e = Bonshommes.Effets[info.nom]
	if e then
		local f = Instance.new("ParticleEmitter")
		ImagesEffets.Habiller(f, e[1])
		f.Color = ColorSequence.new(e[2])
		f.Size = NumberSequence.new(e[3], 0)
		f.Transparency = NumberSequence.new(if e[1] == ETINCELLE then 0.1 else 0.55, 1)
		f.Lifetime = NumberRange.new(0.8, 1.6)
		f.Speed = NumberRange.new(0.2, 0.5)
		f.Acceleration = Vector3.new(0, e[4], 0)
		f.SpreadAngle = Vector2.new(180, 180)
		f.Rotation = NumberRange.new(0, 360)
		f.RotSpeed = NumberRange.new(-60, 60)
		f.Rate = e[5]
		f.LightEmission = e[6]
		f.Parent = corps
	end
	-- les légendaires et les secrets éclairent autour d'eux
	local rang = Bonshommes.Raretes[info.rarete].rang
	if rang >= 4 then
		local l = Instance.new("PointLight")
		l.Color = if e then e[2] else Bonshommes.Raretes[info.rarete].couleur
		l.Range = if rang == 5 then 14 else 10
		l.Brightness = if rang == 5 then 1.4 else 0.8
		l.Parent = corps
	end
end

-- Construit le petit personnage. Son pivot est au niveau des pieds, il regarde vers -Z
function Bonshommes.Construire(info): Model
	local net = construireMaille(info)
	if net then
		habiller(info, net:FindFirstChild("Tronc"))
		local v = Bonshommes.Versions[info.version or 1]
		if v.couleur then -- version précieuse : un voile brillant par-dessus la texture
			local voile = Instance.new("Highlight")
			voile.FillColor, voile.OutlineColor = v.couleur, v.couleur
			voile.FillTransparency, voile.OutlineTransparency = 0.7, 0.1
			voile.DepthMode = Enum.HighlightDepthMode.Occluded
			voile.Parent = net
			eclats(v.couleur, net:FindFirstChild("Tronc"))
		end
		if (info.echelle or 1) ~= 1 then
			net:ScaleTo(info.echelle)
		end
		return net
	end
	local m = Instance.new("Model")
	m.Name = info.nom
	local function part(taille, cf, couleur, forme, neon)
		local p = Instance.new("Part")
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.Size = taille
		p.CFrame = cf
		p.Color = couleur
		p.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
		if forme then
			p.Shape = forme
		end
		p.Parent = m
		return p
	end
	local BOULE, CYLINDRE = Enum.PartType.Ball, Enum.PartType.Cylinder
	local DEBOUT = CFrame.Angles(0, 0, math.pi / 2)
	local noir, blanc, dore = rgb(20, 20, 25), rgb(255, 255, 255), rgb(255, 205, 50)
	local pieds = part(Vector3.new(0.2, 0.2, 0.2), CFrame.new(), noir)
	pieds.Transparency = 1
	m.PrimaryPart = pieds
	for _, c in { -1, 1 } do
		part(Vector3.new(0.5, 0.7, 0.6), CFrame.new(0.4 * c, 0.35, 0), noir) -- jambes
		part(Vector3.new(0.35, 1, 0.4), CFrame.new(1.0 * c, 1.35, 0) * CFrame.Angles(0, 0, 0.3 * c), info.tete) -- bras
		part(Vector3.one * 0.55, CFrame.new(0.4 * c, 2.95, -0.85), blanc, BOULE) -- yeux
		part(Vector3.one * 0.28, CFrame.new(0.4 * c, 2.95, -1.08), noir, BOULE)
	end
	part(Vector3.new(1.6, 1.3, 1.1), CFrame.new(0, 1.3, 0), info.corps).Name = "Tronc"
	part(Vector3.one * 2.1, CFrame.new(0, 2.8, 0), info.tete, BOULE)
	part(Vector3.new(0.6, 0.12, 0.2), CFrame.new(0, 2.4, -0.98), noir)

	local a = info.accessoire
	if a == "pointu" then
		for i = 0, 3 do
			local d = 1.7 - i * 0.42
			part(Vector3.new(0.45, d, d), CFrame.new(0, 3.75 + i * 0.42, 0) * DEBOUT, rgb(220, 50, 50), CYLINDRE)
		end
	elseif a == "casquette" then
		part(Vector3.new(0.6, 1.8, 1.8), CFrame.new(0, 3.75, 0) * DEBOUT, rgb(230, 60, 60), CYLINDRE)
		part(Vector3.new(1.3, 0.15, 1), CFrame.new(0, 3.5, -1.2), rgb(230, 60, 60))
	elseif a == "couronne" then
		part(Vector3.new(0.45, 1.5, 1.5), CFrame.new(0, 3.85, 0) * DEBOUT, dore, CYLINDRE)
		for i = 1, 5 do
			local t = i / 5 * math.pi * 2
			part(Vector3.new(0.25, 0.5, 0.25), CFrame.new(math.sin(t) * 0.6, 4.25, math.cos(t) * 0.6), dore)
		end
	elseif a == "antenne" then
		part(Vector3.new(0.12, 1.1, 0.12), CFrame.new(0, 4.3, 0), noir)
		part(Vector3.one * 0.45, CFrame.new(0, 4.95, 0), rgb(255, 80, 80), BOULE, true)
	elseif a == "cornes" then
		for _, c in { -1, 1 } do
			part(Vector3.new(0.35, 1.1, 0.35), CFrame.new(0.75 * c, 3.95, 0) * CFrame.Angles(0, 0, -0.5 * c), rgb(240, 225, 190))
		end
	elseif a == "aureole" then
		for i = 1, 10 do
			local t = i / 10 * math.pi * 2
			part(Vector3.new(0.5, 0.15, 0.15), CFrame.new(0, 4.4, 0) * CFrame.Angles(0, t, 0) * CFrame.new(0, 0, 0.75), dore, nil, true)
		end
	elseif a == "lunettes" then
		for _, c in { -1, 1 } do
			part(Vector3.new(0.75, 0.55, 0.15), CFrame.new(0.42 * c, 2.98, -1.18), noir)
		end
		part(Vector3.new(0.3, 0.12, 0.12), CFrame.new(0, 3.05, -1.2), noir)
	elseif a == "oreilles" then
		for _, c in { -1, 1 } do
			part(Vector3.new(0.7, 0.9, 0.3), CFrame.new(0.65 * c, 3.8, 0) * CFrame.Angles(0, 0, 0.7), info.tete)
		end
	elseif a == "petales" then
		for i = 1, 9 do
			local t = i / 9 * math.pi * 2
			part(Vector3.new(0.7, 0.95, 0.25), CFrame.new(0, 2.8, 0.25) * CFrame.Angles(0, 0, t) * CFrame.new(0, 1.35, 0), info.corps:Lerp(blanc, 0.35))
		end
	elseif a == "helice" then
		part(Vector3.new(0.5, 1.5, 1.5), CFrame.new(0, 3.7, 0) * DEBOUT, info.corps, CYLINDRE)
		part(Vector3.new(0.12, 0.6, 0.12), CFrame.new(0, 4.2, 0), noir)
		for i = 0, 1 do
			part(Vector3.new(2.6, 0.08, 0.35), CFrame.new(0, 4.5, 0) * CFrame.Angles(0, i * math.pi / 2 + 0.4, 0), rgb(255, 80, 80))
		end
	elseif a == "feuilles" then
		for i = 1, 3 do
			part(Vector3.new(0.3, 1.2, 0.2), CFrame.new(0, 4.1, 0) * CFrame.Angles(0, i * 2.1, 0) * CFrame.Angles(0.45, 0, 0), rgb(60, 170, 60))
		end
	end
	-- version précieuse : tout change de matière, sauf les yeux et la bouche
	local v = Bonshommes.Versions[info.version or 1]
	if v.couleur then
		for _, p in m:GetChildren() do
			if p:IsA("BasePart") and p ~= pieds and p.Color ~= noir and p.Color ~= blanc then
				p.Color = v.couleur:Lerp(p.Color, 0.12)
				p.Material = v.matiere
				p.Reflectance = v.reflet
			end
		end
		eclats(v.couleur, m:FindFirstChild("Tronc"))
	end
	if (info.echelle or 1) ~= 1 then
		m:ScaleTo(info.echelle)
	end
	return m
end

return Bonshommes
