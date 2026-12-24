local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DataStoreService = game:GetService("DataStoreService")
local Config = require(script.Parent:FindFirstChild("Config") or ReplicatedStorage:WaitForChild("Config"))
local Bonshommes = require(script.Parent:FindFirstChild("Bonshommes") or ReplicatedStorage:WaitForChild("Bonshommes"))
local Balles = require(script.Parent:FindFirstChild("Balles") or ReplicatedStorage:WaitForChild("Balles"))
local HttpService = game:GetService("HttpService")
local Styles = require(script.Parent:FindFirstChild("Styles") or ReplicatedStorage:WaitForChild("Styles"))
local Quetes = require(script.Parent:FindFirstChild("Quetes") or ReplicatedStorage:WaitForChild("Quetes"))
local Monde = require(script.Parent:WaitForChild("Monde"))
local Sauvegarde = require(script.Parent:WaitForChild("Sauvegarde"))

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
local gain = Instance.new("RemoteEvent")
gain.Name = "GainBonhomme"
gain.Parent = ReplicatedStorage
local action = Instance.new("RemoteEvent")
action.Name = "Action"
action.Parent = ReplicatedStorage

local annonce = Instance.new("RemoteEvent") -- petits messages : quête réussie, tireur automatique...
annonce.Name = "Annonce"
annonce.Parent = ReplicatedStorage

if Players.MaxPlayers > Config.JoueursMax then
	warn(`[Places] ce serveur accepte {Players.MaxPlayers} joueurs, mais il n'y a que {Config.JoueursMax} lignes de tir : règle le maximum à {Config.JoueursMax}.`)
end

-- le terrain au milieu, le même pour tout le monde
Monde.Construire(Balles.Liste)

-- Les personnages 3D importés dans Studio (Fichier > Importer) sont rangés ici : le jeu les copie quand il en a besoin
local rangement = game:GetService("ReplicatedStorage")
local modeles = rangement:FindFirstChild("Modeles") or Instance.new("Folder")
modeles.Name = "Modeles"
local manquants = {}
for _, b in Bonshommes.Liste do
	if b.modele and not modeles:FindFirstChild(b.modele) then
		local importe = workspace:FindFirstChild(b.modele) or rangement:FindFirstChild(b.modele)
		if importe then
			importe.Parent = modeles
		else
			table.insert(manquants, b.modele)
		end
	end
end
for _, objet in workspace:GetChildren() do -- importé deux fois : on retire le double
	if objet:IsA("Model") and modeles:FindFirstChild(objet.Name) then
		objet:Destroy()
	end
end
modeles.Parent = rangement
if #manquants > 0 then
	print(`[Modèles] {#Bonshommes.Liste - #manquants}/{#Bonshommes.Liste} personnages 3D importés. Il manque : {table.concat(manquants, ", ")}`)
end

local donnees = {} -- [joueur] = { place, base, panier, enTir, charge, ... }
local placesPrises = {}

-- ===== PANIER : il prend le style de la zone où il apparaît =====
local function centrePanier(d, distance)
	return Vector3.new(d.base.tirX, 1 + Config.HauteurPanier, -distance)
end

local function cacherPanier(d)
	if d.panier then
		d.panier:Destroy()
		d.panier = nil
	end
end

local function montrerPanier(joueur, d, distance)
	cacherPanier(d)
	local m = Styles.Panier(Config.Zone(Config.NiveauPour(distance)).nom)
	m.Name = "Panier_" .. joueur.Name
	m:PivotTo(CFrame.new(centrePanier(d, distance)))
	m.Parent = workspace
	d.panier = m
end

-- ===== SUPPORTERS, ARGENT ET BALLES =====
-- Combien d'exemplaires possédés ne sont pas assis sur le banc
local function nombreLibre(d, nom)
	local n = d.collection[nom] or 0
	for _, assis in d.banc do
		if assis == nom then
			n -= 1
		end
	end
	return n
end

local function revenuBanc(d)
	local total = 0
	for _, nom in d.banc do
		total += Bonshommes.Revenu(Bonshommes.Trouver(nom))
	end
	return total
end

local function maintenant(): number
	return workspace:GetServerTimeNow()
end
local function bonusActif(joueur, id): boolean
	return (joueur:GetAttribute("Bonus_" .. id) or 0) > maintenant()
end

-- Envoie l'état au client (banc, collection, balles, quêtes)
local function publier(joueur, d)
	local porte = joueur:GetAttribute("Bonhomme")
	if porte and nombreLibre(d, porte) <= 0 then
		joueur:SetAttribute("Bonhomme", nil)
	end
	local noms, decouverts = {}, 0
	for id in d.index do
		local b = Bonshommes.Trouver(id)
		if b and not noms[b.nom] then
			noms[b.nom] = true
			decouverts += 1
		end
	end
	joueur:SetAttribute("Decouverts", decouverts)
	joueur:SetAttribute("Revenu", revenuBanc(d))
	joueur:SetAttribute("Etat", HttpService:JSONEncode({ collection = d.collection, banc = d.banc, balles = d.balles, trainees = d.trainees, index = d.index, quetes = d.quetes }))
end

local actions = {}

local function payer(joueur, prix)
	local argent = joueur:GetAttribute("Argent")
	if argent < prix then
		return false
	end
	joueur:SetAttribute("Argent", argent - prix)
	return true
end

-- Textes affichés sur les deux bornes d'amélioration
local function majBornes(joueur, d)
	local salle = joueur:GetAttribute("Salle")
	local b = d.borneSalle
	if b then
		local max = salle >= Config.SalleMax
		b.textes[1].Text = `SALLE  NIV. {salle}`
		b.textes[2].Text = if max then `Force {Config.TexteGain(salle)}` else `Force {Config.TexteGain(salle)} > {Config.TexteGain(salle + 1)}`
		b.textes[3].Text = if max then "MAX" else `{Config.Formater(Config.PrixSalle(salle))} $`
	end
	b = d.borneStade
	if b then
		local max = d.stade >= Config.StadeMax
		b.textes[1].Text = Monde.NomsStade[d.stade]
		b.textes[2].Text = if max then `{Config.Places(d.stade)} places` else `{Config.Places(d.stade)} > {Config.Places(d.stade + 1)} places`
		b.textes[3].Text = if max then "MAX" else `{Config.Formater(Config.PrixStade(d.stade))} $`
	end
end

function actions.asseoir(_, d, nom)
	if type(nom) == "string" and Bonshommes.Trouver(nom) and #d.banc < Config.Places(d.stade) and nombreLibre(d, nom) > 0 then
		table.insert(d.banc, nom)
	end
end

function actions.lever(_, d, nom)
	local i = table.find(d.banc, nom)
	if i then
		table.remove(d.banc, i)
	end
end

-- Les plus efficaces : ceux qui rapportent le plus par seconde
function actions.meilleurs(_, d)
	local tous = {}
	for nom, nombre in d.collection do
		for _ = 1, math.min(nombre, Config.Places(d.stade)) do
			table.insert(tous, nom)
		end
	end
	table.sort(tous, function(a, b)
		local ra, rb = Bonshommes.Revenu(Bonshommes.Trouver(a)), Bonshommes.Revenu(Bonshommes.Trouver(b))
		return if ra == rb then a < b else ra > rb
	end)
	d.banc = {}
	for i = 1, math.min(#tous, Config.Places(d.stade)) do
		d.banc[i] = tous[i]
	end
end

-- Vend tous ceux qui ne sont pas sur le banc
function actions.vendre(joueur, d)
	local total, garde = 0, {}
	for nom, nombre in d.collection do
		local libre = nombreLibre(d, nom)
		total += libre * Bonshommes.PrixVente(Bonshommes.Trouver(nom))
		if nombre - libre > 0 then
			garde[nom] = nombre - libre
		end
	end
	d.collection = garde
	joueur:SetAttribute("Argent", joueur:GetAttribute("Argent") + total)
end

-- Les balles s'achètent dans l'ordre : il faut avoir la précédente
function actions.balle(joueur, d, nom)
	local b, i = Balles.Trouver(nom)
	if not b then
		return
	end
	if not d.balles[nom] then
		local avant = Balles.Liste[i - 1]
		if (avant and not d.balles[avant.nom]) or not payer(joueur, b.prix) then
			return
		end
		d.balles[nom] = true
	end
	joueur:SetAttribute("Balle", nom)
end

function actions.trainee(joueur, d, nom)
	local t = Balles.Trainee(nom)
	if not t then
		return
	end
	if not d.trainees[nom] then
		if not payer(joueur, t.prix) then
			return
		end
		d.trainees[nom] = true
	end
	joueur:SetAttribute("Trainee", nom)
end

function actions.trefle(joueur)
	local niveau = joueur:GetAttribute("Trefle")
	if payer(joueur, Config.PrixTrefle(niveau)) then
		joueur:SetAttribute("Trefle", niveau + 1)
	end
end

-- Améliore la salle d'entraînement : plus de force par « huss »
function actions.salle(joueur, d)
	local niveau = joueur:GetAttribute("Salle")
	if niveau < Config.SalleMax and payer(joueur, Config.PrixSalle(niveau)) then
		joueur:SetAttribute("Salle", niveau + 1)
		Monde.Salle(d.base.salle, d.base.cote, niveau + 1, d.monde)
		majBornes(joueur, d)
	end
end

-- Améliore le stade : une place de plus sur le banc, et un stade plus beau
function actions.stade(joueur, d)
	if d.stade < Config.StadeMax and payer(joueur, Config.PrixStade(d.stade)) then
		d.stade += 1
		joueur:SetAttribute("Stade", d.stade)
		Monde.Stade(d.base.banc, d.stade, d.monde, joueur.DisplayName)
		majBornes(joueur, d)
	end
end

-- Le joueur a fini de regarder son nouveau personnage
function actions.continuer(_, d)
	d.continuer = true
end

-- Points des mini-jeux : le serveur limite le nombre gagné par minute
function actions.points(joueur, d, n)
	if type(n) ~= "number" or n ~= n or n <= 0 then
		return
	end
	-- une réserve qui se remplit avec le temps : deux parties courtes de suite comptent toutes les deux
	local t = os.clock()
	d.reservePoints = math.min(d.reservePoints + (t - d.derniersPoints) * Config.PointsMax / Config.TempsPartie, Config.ReservePoints)
	d.derniersPoints = t
	local gagnes = math.floor(math.min(n, Config.PointsMax, d.reservePoints))
	d.reservePoints -= gagnes
	joueur:SetAttribute("Points", joueur:GetAttribute("Points") + gagnes)
end

function actions.bonus(joueur, _, id)
	for _, b in Config.Bonus do
		if b.id == id and joueur:GetAttribute("Points") >= b.prix then
			joueur:SetAttribute("Points", joueur:GetAttribute("Points") - b.prix)
			joueur:SetAttribute("Bonus_" .. id, math.max(joueur:GetAttribute("Bonus_" .. id) or 0, maintenant()) + b.duree)
		end
	end
end

-- Le tutoriel avance d'une étape à la fois
function actions.tuto(joueur, _, etape)
	if etape == joueur:GetAttribute("Tuto") + 1 and etape <= 6 then
		joueur:SetAttribute("Tuto", etape)
	end
end

-- Assoit un supporter tout seul. Banc plein : il remplace le moins rentable s'il rapporte plus
local function asseoirAuto(d, id)
	if not id or nombreLibre(d, id) <= 0 then
		return
	end
	if #d.banc < Config.Places(d.stade) then
		table.insert(d.banc, id)
		return
	end
	local pire, revenuPire = nil, Bonshommes.Revenu(Bonshommes.Trouver(id))
	for i, assis in d.banc do
		local revenu = Bonshommes.Revenu(Bonshommes.Trouver(assis))
		if revenu < revenuPire then
			pire, revenuPire = i, revenu
		end
	end
	if pire then
		d.banc[pire] = id
	end
end

action.OnServerEvent:Connect(function(joueur, nomAction, argument)
	local d = donnees[joueur]
	local f = type(nomAction) == "string" and actions[nomAction]
	if d and f and joueur:GetAttribute("Sauvegarde") then -- pas avant la fin du chargement
		f(joueur, d, argument)
		publier(joueur, d)
	end
end)

-- ===== GAGNER UN PERSONNAGE =====
local function chanceDuTir(joueur, distance, score): number
	return Config.ChanceDistance(distance)
		* Config.ChanceScore(score)
		* Balles.Trouver(joueur:GetAttribute("Balle")).chance
		* Config.ChanceTrefle(joueur:GetAttribute("Trefle"))
		* (if bonusActif(joueur, "chance") then 2 else 1)
end

local function gagner(joueur, d, distance, score, special)
	joueur:SetAttribute("Paniers", joueur:GetAttribute("Paniers") + 1)
	joueur:SetAttribute("Record", math.max(joueur:GetAttribute("Record"), math.floor(distance)))
	joueur:SetAttribute("Niveau", Config.NiveauPour(joueur:GetAttribute("Record")))
	local chance = chanceDuTir(joueur, distance, score) * (if special then Config.BonusSpecial else 1)
	local id = Bonshommes.Tirer(Config.Zone(Config.NiveauPour(distance)).nom, chance, math.random, if special then 3 else nil)
	local nouveau = not d.index[id]
	d.index[id] = true
	d.collection[id] = (d.collection[id] or 0) + 1
	return id, nouveau, chance
end

local function verifierQuetes(joueur, d)
	local change = false
	for _, c in Quetes.Chaines do
		local n = d.quetes[c.id] or 1
		if (not c.fin or n <= c.fin) and c.valeur(joueur) >= c.but(n) then
			local prix = c.prix(n)
			d.quetes[c.id] = n + 1
			joueur:SetAttribute("Argent", joueur:GetAttribute("Argent") + prix)
			joueur:SetAttribute("Points", joueur:GetAttribute("Points") + 5)
			annonce:FireClient(joueur, "quete", c.texte(c.but(n)), prix)
			change = true
		end
	end
	if change then
		publier(joueur, d)
	end
end

-- Chaque seconde : le banc rapporte, les quêtes avancent, le tireur automatique travaille
task.spawn(function()
	while true do
		task.wait(1)
		for joueur, d in donnees do
			if joueur:GetAttribute("Sauvegarde") then
				joueur:SetAttribute("Argent", joueur:GetAttribute("Argent") + revenuBanc(d))
				verifierQuetes(joueur, d)
				if bonusActif(joueur, "tireur") and os.clock() - d.dernierTireur >= Config.TempsTireur then
					d.dernierTireur = os.clock()
					local distance = math.min(Config.Portee(joueur:GetAttribute("Force")), Config.DistanceMax())
					local id, nouveau = gagner(joueur, d, distance, Config.ScoreReussite, false)
					asseoirAuto(d, id)
					publier(joueur, d)
					annonce:FireClient(joueur, "tireur", id, nouveau)
				end
			end
		end
	end
end)

-- ===== SAUVEGARDE =====
local enregistrementsEnCours = 0

local function enregistrer(joueur, d)
	-- si le chargement a échoué, on n'écrit rien pour ne pas abîmer la vraie sauvegarde
	if not d.charge then
		return
	end
	enregistrementsEnCours += 1
	local bonus = {} -- on garde le temps qui reste : il ne s'écoule pas hors du jeu
	for _, b in Config.Bonus do
		local reste = math.floor((joueur:GetAttribute("Bonus_" .. b.id) or 0) - maintenant())
		if reste > 0 then
			bonus[b.id] = reste
		end
	end
	d.version += 1
	local ok = Sauvegarde.Enregistrer(magasin, "joueur_" .. joueur.UserId, {
		Version = d.version,
		Force = joueur:GetAttribute("Force"),
		Record = joueur:GetAttribute("Record"),
		Paniers = joueur:GetAttribute("Paniers"),
		Argent = joueur:GetAttribute("Argent"),
		Balle = joueur:GetAttribute("Balle"),
		Trefle = joueur:GetAttribute("Trefle"),
		Salle = joueur:GetAttribute("Salle"),
		Stade = d.stade,
		Index = table.clone(d.index),
		Bonhomme = joueur:GetAttribute("Bonhomme"),
		Collection = table.clone(d.collection),
		Banc = table.clone(d.banc),
		Balles = table.clone(d.balles),
		Trainees = table.clone(d.trainees),
		Trainee = joueur:GetAttribute("Trainee"),
		Quetes = table.clone(d.quetes),
		Points = joueur:GetAttribute("Points"),
		Tuto = joueur:GetAttribute("Tuto"),
		Bonus = bonus,
	})
	enregistrementsEnCours -= 1
	joueur:SetAttribute("Sauvegarde", if ok then "ok" else "erreur")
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
		local record = tonumber(sauvegarde.Record) or 0
		joueur:SetAttribute("Record", record)
		-- une ancienne sauvegarde garde la distance qu'elle atteignait déjà
		joueur:SetAttribute("Force", math.max(tonumber(sauvegarde.Force) or 0, Config.ForcePour(math.min(record, Config.DistanceMax()))))
		joueur:SetAttribute("Niveau", Config.NiveauPour(joueur:GetAttribute("Record")))
		joueur:SetAttribute("Paniers", tonumber(sauvegarde.Paniers) or 0)
		if type(sauvegarde.Collection) == "table" then
			for nom, nombre in sauvegarde.Collection do
				if Bonshommes.Trouver(nom) then
					d.collection[nom] = nombre
					d.index[nom] = true
				end
			end
		end
		d.version = tonumber(sauvegarde.Version) or 0
		joueur:SetAttribute("Argent", tonumber(sauvegarde.Argent) or 0)
		joueur:SetAttribute("Trefle", tonumber(sauvegarde.Trefle) or 0)
		joueur:SetAttribute("Salle", math.clamp(tonumber(sauvegarde.Salle) or 0, 0, Config.SalleMax))
		d.stade = math.clamp(tonumber(sauvegarde.Stade) or 0, 0, Config.StadeMax)
		joueur:SetAttribute("Stade", d.stade)
		for id in sauvegarde.Index or {} do
			if Bonshommes.Trouver(id) then
				d.index[id] = true
			end
		end
		for _, nom in sauvegarde.Banc or {} do
			if Bonshommes.Trouver(nom) and #d.banc < Config.Places(d.stade) and nombreLibre(d, nom) > 0 then
				table.insert(d.banc, nom)
			end
		end
		for nom in sauvegarde.Balles or {} do
			d.balles[nom] = true
		end
		for nom in sauvegarde.Trainees or {} do
			d.trainees[nom] = true
		end
		if Balles.Trainee(sauvegarde.Trainee) and d.trainees[sauvegarde.Trainee] then
			joueur:SetAttribute("Trainee", sauvegarde.Trainee)
		end
		for id, n in sauvegarde.Quetes or {} do
			d.quetes[id] = tonumber(n) or 1
		end
		joueur:SetAttribute("Points", tonumber(sauvegarde.Points) or 0)
		joueur:SetAttribute("Tuto", tonumber(sauvegarde.Tuto) or 0)
		for _, b in Config.Bonus do
			local reste = type(sauvegarde.Bonus) == "table" and tonumber(sauvegarde.Bonus[b.id]) or 0
			if reste > 0 then
				joueur:SetAttribute("Bonus_" .. b.id, maintenant() + reste)
			end
		end
		if Balles.Trouver(sauvegarde.Balle) and d.balles[sauvegarde.Balle] then
			joueur:SetAttribute("Balle", sauvegarde.Balle)
		end
		if type(sauvegarde.Bonhomme) == "string" and Bonshommes.Trouver(sauvegarde.Bonhomme) then
			joueur:SetAttribute("Bonhomme", sauvegarde.Bonhomme)
		end
	end
	-- la salle et le stade au bon niveau
	if joueur:GetAttribute("Salle") > 0 then
		Monde.Salle(d.base.salle, d.base.cote, joueur:GetAttribute("Salle"), d.monde)
	end
	if d.stade > 0 then
		Monde.Stade(d.base.banc, d.stade, d.monde, joueur.DisplayName)
	end
	majBornes(joueur, d)
	d.charge = ok
	d.enTir = false
	joueur:SetAttribute("SansSauvegarde", not ok) -- le joueur est prévenu à l'écran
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
	local base = Config.Base(place)

	-- sa salle et son banc, en retrait du terrain commun
	local monde = Instance.new("Model")
	monde.Name = "Base_" .. joueur.Name
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "Entrainement"
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Duration = 0
	spawn.TopSurface = Enum.SurfaceType.Smooth
	spawn.Size = Vector3.new(Config.TailleEntrainement, 1, Config.TailleEntrainement)
	spawn.CFrame = CFrame.new(base.salle + Vector3.new(0, 0.5, 0))
	spawn.Color = Color3.fromRGB(35, 38, 55)
	spawn.Parent = monde
	Monde.Panneau(spawn, `SALLE DE {string.upper(joueur.DisplayName)}`, Color3.fromRGB(90, 200, 255), 15, 16)
	Monde.Salle(base.salle, base.cote, 0, monde)
	Monde.Stade(base.banc, 0, monde, joueur.DisplayName)
	-- les boutons d'amélioration, juste à côté de chaque zone, tournés vers le joueur
	local borneSalle = Monde.Borne(base.salle + Vector3.new(-13.5 * base.cote, 0.5, -3), Vector3.new(-base.cote, 0, 0.25), Color3.fromRGB(70, 180, 255), monde)
	local borneStade = Monde.Borne((base.banc * CFrame.new(5.5, 0.5, 0)).Position + Vector3.new(0, 0, -11), Vector3.new(-base.cote, 0, 0.7), Color3.fromRGB(90, 230, 130), monde)
	monde.Parent = workspace
	joueur:SetAttribute("Place", place)
	joueur:SetAttribute("Entraine", false)

	local d = {
		place = place,
		base = base,
		monde = monde,
		borneSalle = borneSalle,
		borneStade = borneStade,
		stade = 0,
		index = {}, -- personnages déjà découverts, même revendus
		panier = nil :: Model?,
		enTir = true, -- pas de tir avant la fin du chargement
		continuer = false,
		charge = false,
		collection = {}, -- [identifiant du bonhomme] = nombre possédé
		banc = {}, -- supporters assis
		balles = { Classique = true },
		trainees = { Feu = true },
		quetes = {}, -- [chaîne] = palier en cours
		reservePoints = Config.PointsMax,
		derniersPoints = os.clock(),
		debutVisee = nil :: number?,
		dernierTireur = 0,
		version = 0,
	}
	donnees[joueur] = d
	for nom, valeur in { Force = 0, Record = 0, Niveau = 1, Paniers = 0, Argent = 0, Trefle = 0, Salle = 0, Stade = 0, Points = 0, Tuto = 0, Decouverts = 0 } do
		joueur:SetAttribute(nom, valeur)
	end
	joueur:SetAttribute("Balle", "Classique")
	joueur:SetAttribute("Trainee", "Feu")
	-- AMÉLIORATIONS SANS BOUTON : on reste un instant sur la dalle et ça s'achète, puis ça s'enchaîne tant qu'on y reste
	for nomAction, borne in { salle = borneSalle, stade = borneStade } do
		task.spawn(function()
			local centre, depuis = borne.dalle.Position, 0
			while donnees[joueur] == d do
				task.wait(0.1)
				local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
				local ecart = racine and (racine.Position - centre) or Vector3.one * 999
				local dessus = Vector2.new(ecart.X, ecart.Z).Magnitude < 3.8 and math.abs(ecart.Y) < 8
				if not dessus then
					depuis = 0
				elseif joueur:GetAttribute("Sauvegarde") then
					local niveau = if nomAction == "salle" then joueur:GetAttribute("Salle") else d.stade
					local max = if nomAction == "salle" then Config.SalleMax else Config.StadeMax
					local prix = if nomAction == "salle" then Config.PrixSalle(niveau) else Config.PrixStade(niveau)
					if niveau < max and joueur:GetAttribute("Argent") >= prix then
						depuis += 0.1
						if depuis >= Config.TempsDalle then
							depuis = Config.TempsDalle * 0.4
							actions[nomAction](joueur, d)
							publier(joueur, d)
						end
					else
						depuis = 0
					end
				end
				local t = math.max(6.2 * math.min(depuis / Config.TempsDalle, 1), 0.2)
				if borne.jauge.Parent and borne.jauge.Size.Y ~= t then
					borne.jauge.Size = Vector3.new(0.16, t, t)
				end
			end
		end)
	end
	majBornes(joueur, d)

	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"
	for _, nom in { "Force", "Argent" } do
		local v = Instance.new("NumberValue")
		v.Name = nom
		v.Value = joueur:GetAttribute(nom)
		joueur:GetAttributeChangedSignal(nom):Connect(function()
			v.Value = joueur:GetAttribute(nom)
		end)
		v.Parent = stats
	end
	stats.Parent = joueur

	joueur.RespawnLocation = spawn

	local function placerPerso(perso)
		perso:WaitForChild("HumanoidRootPart", 10)
		task.wait(0.2)
		if perso.Parent and donnees[joueur] then
			perso:PivotTo(CFrame.new(base.salle + Vector3.new(0, 5, 0)))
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

	-- LA BOUCLE AFK : trois « huss », une petite pause, et on recommence
	local coup = 0
	while joueur.Parent == Players do
		local temps = Config.TempsHuss(joueur:GetAttribute("Force"))
		task.wait(if coup > 0 and coup % Config.HussParSerie == 0 then temps * (1 + Config.PauseHuss) else temps)
		local racine = joueur.Character and joueur.Character:FindFirstChild("HumanoidRootPart")
		local entraine = racine ~= nil and Config.DansZone(racine.Position, base.salle, Config.TailleEntrainement, 0.5)
		joueur:SetAttribute("Entraine", entraine)
		if entraine and joueur.Parent == Players then
			coup += 1
			local gagne = math.ceil(Config.GainParUs(joueur:GetAttribute("Niveau")) * Config.GainSalle(joueur:GetAttribute("Salle")))
			joueur:SetAttribute("Force", joueur:GetAttribute("Force") + gagne * (if bonusActif(joueur, "force") then 2 else 1))
		else
			coup = 0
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
		cacherPanier(d)
		d.monde:Destroy()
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

-- ===== TIR : c'est le serveur qui décide si ça rentre =====
local function choisirEntree(score): string
	if score < Config.ScoreReussite then
		if math.random() < Config.ChanceRebond(score) then
			return "rebond"
		end
		return if score >= 14 then "sorti" else "court"
	end
	local x = math.random() * 100
	for nom, e in Config.Entrees do
		x -= e.poids
		if e.poids > 0 and x <= 0 then
			return nom
		end
	end
	return "net"
end

-- là où la balle touche en premier
local function pointImpact(d, entree, distance, score): Vector3
	local c = centrePanier(d, distance)
	local r = Config.TailleBalle(distance) / 2
	if entree == "arceau" or entree == "sorti" then
		return c + Vector3.new(0, r + 0.2, 2.9)
	elseif entree == "planche" then
		return c + Vector3.new(0, 3.6, -(3.25 - r))
	elseif entree == "tours" then
		return c + Vector3.new(2.7, r + 0.2, 0)
	elseif entree == "rebond" then
		return Vector3.new(d.base.tirX, 1 + r, -distance + math.min(distance * 0.4, 30))
	elseif entree == "court" then
		return Vector3.new(d.base.tirX + math.random(-5, 5), 1 + r, -distance * (0.5 + 0.42 * score / Config.ScoreReussite))
	end
	return c
end

-- Le client annonce « viser » quand la barre démarre, puis envoie le moment où il l'a arrêtée.
-- Il n'envoie jamais de score : le serveur vérifie que ce moment est possible, puis calcule le score.
tirer.OnServerEvent:Connect(function(joueur, moment)
	local d = donnees[joueur]
	if not d then
		return
	elseif moment == "viser" then
		d.debutVisee = os.clock()
		return
	end
	local debutVisee = d.debutVisee
	d.debutVisee = nil -- une visée = un seul tir
	if d.enTir or not debutVisee or type(moment) ~= "number" or moment ~= moment or moment < 0 then
		return
	end
	local ecoule = os.clock() - debutVisee
	if ecoule < Config.TempsViseeMin or moment > ecoule + Config.MargeReseau or moment < ecoule - Config.RetardMax then
		return
	end
	local perso = joueur.Character
	local racine = perso and perso:FindFirstChild("HumanoidRootPart")
	if not racine or not Config.DansZone(racine.Position, Vector3.new(d.base.tirX, 0, 0), Config.TailleTir, 3) then
		return -- on ne tire que depuis sa ligne
	end
	d.enTir = true
	d.continuer = false

	-- la force donne la distance, la barre décide si ça rentre
	local score = Config.ScoreBarre(moment)
	local distance = math.min(Config.Portee(joueur:GetAttribute("Force")), Config.DistanceMax())
	local special = score >= Config.ScoreReussite and math.random() < Config.ChanceSpecial
	local entree = if special then "net" else choisirEntree(score)
	local reussi = Config.Entrees[entree].rentre
	local arrivee = pointImpact(d, entree, distance, score)
	local duree = Config.DureeVol(distance)
	local geste = Config.TempsGeste + (if special then Config.TempsSpecial else 0)

	-- le panier n'apparaît que pendant le vol : on ne sait pas à l'avance jusqu'où ça ira
	task.delay(geste + duree * 0.12, function()
		if donnees[joueur] == d then
			montrerPanier(joueur, d, distance)
		end
	end)
	volBalle:FireAllClients(joueur, racine.Position, arrivee, entree, duree, distance, centrePanier(d, distance), special)

	task.delay(geste + duree, function()
		if donnees[joueur] ~= d then
			return
		end
		local gagne = nil
		if reussi then
			-- gagné tout de suite, même si on quitte pendant l'animation
			local nouveau, chance
			gagne, nouveau, chance = gagner(joueur, d, distance, score, special)
			gain:FireClient(joueur, gagne, nouveau, d.collection[gagne], chance)
		end
		-- on attend la fin de la mise en scène, puis que le joueur appuie sur « Continuer »
		task.wait(Config.Entrees[entree].duree + (if gagne then 1 else 0.2))
		local limite = os.clock() + 120
		while gagne and not d.continuer and donnees[joueur] == d and os.clock() < limite do
			task.wait(0.1)
		end
		if donnees[joueur] ~= d then
			return
		end
		if gagne then
			-- le précédent file sur le banc, le nouveau suit le joueur
			asseoirAuto(d, joueur:GetAttribute("Bonhomme"))
			if nombreLibre(d, gagne) > 0 then
				joueur:SetAttribute("Bonhomme", gagne)
			end
			publier(joueur, d)
		end
		cacherPanier(d)
		d.enTir = false
	end)
end)
