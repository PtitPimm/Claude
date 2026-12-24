-- LES SONS. Créés pour le jeu par outils/sons.py avec de vrais instruments libres de droits (licences : sons/cues.md).
-- POUR LES ACTIVER : importe les trois fichiers dans Roblox et colle leurs numéros ici.
local ID_EFFETS = 0 -- huss_effets.ogg : bruitages, jingles, ambiances
local ID_MUSIQUE = 0 -- huss_musique.ogg : le thème principal
local ID_ZONES = 0 -- huss_zones.ogg : la musique des 5 zones et le suspense
-- Tant qu'un numéro vaut 0, le jeu s'en passe : bruits fournis avec Roblox pour les effets, silence pour la musique.

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Sons = {}

-- Tous les effets sont dans un seul fichier. { volume, { début, durée (secondes) }, autres variantes... }
-- <planche> écrit par outils/sons.py : change les niveaux là-bas (CIBLE)
Sons.Planche = {
	rebond = { volume = 0.325, { 0.250, 0.740 }, { 1.300, 0.740 }, { 2.350, 0.740 }, { 3.400, 0.740 }, { 4.450, 0.740 }, { 5.500, 0.740 } },
	crissement = { volume = 0.122, { 6.550, 0.500 }, { 7.350, 0.450 }, { 8.100, 0.560 }, { 9.000, 0.470 } },
	lancer = { volume = 0.401, { 9.800, 0.550 }, { 10.650, 0.550 }, { 11.500, 0.550 } },
	fusee = { volume = 0.403, { 12.350, 1.800 } },
	arceau = { volume = 0.569, { 14.450, 1.900 }, { 16.650, 1.900 }, { 18.850, 1.900 } },
	planche = { volume = 0.512, { 21.050, 1.100 }, { 22.500, 1.100 }, { 23.950, 1.100 } },
	filet = { volume = 0.491, { 25.400, 0.950 }, { 26.650, 0.950 }, { 27.900, 0.950 } },
	panier = { volume = 0.491, { 29.150, 1.800 } },
	quete = { volume = 0.619, { 31.250, 2.400 } },
	piece = { volume = 0.320, { 33.950, 0.800 }, { 35.050, 0.800 } },
	achat = { volume = 0.287, { 36.150, 1.100 } },
	clic = { volume = 0.242, { 37.550, 0.090 }, { 37.950, 0.090 }, { 38.350, 0.090 } },
	ouvrir = { volume = 0.190, { 38.750, 0.570 } },
	tic = { volume = 0.166, { 39.650, 0.050 } },
	stop = { volume = 0.340, { 40.000, 0.720 } },
	rate = { volume = 0.533, { 41.050, 1.550 } },
	explosion = { volume = 0.695, { 42.900, 1.900 }, { 45.100, 1.900 } },
	charge = { volume = 0.416, { 47.300, 2.400 } },
	legendaire = { volume = 0.828, { 50.000, 4.200 } },
	gain_Legendaire = { volume = 0.828, { 50.000, 4.200 } },
	montee = { volume = 0.394, { 54.500, 2.040 }, { 56.850, 2.720 }, { 59.900, 3.400 }, { 63.600, 4.420 }, { 68.350, 5.440 } },
	gain_Commun = { volume = 0.469, { 74.100, 1.600 } },
	gain_Rare = { volume = 0.538, { 76.000, 2.100 } },
	gain_Epique = { volume = 0.635, { 78.400, 2.800 } },
	gain_Secret = { volume = 0.810, { 81.500, 5.200 } },
	foule_joie = { volume = 0.397, { 87.000, 3.600 }, { 90.900, 3.600 } },
	foule_rate = { volume = 0.358, { 94.800, 2.500 }, { 97.600, 2.500 } },
	zone_Jardin = { volume = 0.108, { 100.400, 7.000 } },
	zone_Toits = { volume = 0.164, { 107.700, 7.000 } },
	zone_Montagne = { volume = 0.150, { 115.000, 7.000 } },
	zone_Nuages = { volume = 0.147, { 122.300, 7.000 } },
	zone_Lune = { volume = 0.180, { 129.600, 7.000 } },
}
-- les boucles du fichier des zones. { début, durée (secondes) }
Sons.Boucles = {
	Jardin = { 0.500, 16.000 },
	Toits = { 18.000, 16.000 },
	Montagne = { 35.500, 16.000 },
	Nuages = { 53.000, 16.000 },
	Lune = { 70.500, 16.000 },
	suspense = { 88.000, 8.000 },
}
-- </planche>

-- bruits de secours : { fichier, vitesse, volume }
local SECOURS = {
	lancer = { "swoosh.wav", 1.1, 0.4 },
	fusee = { "Rocket shot.wav", 1.2, 0.25 },
	arceau = { "electronicpingshort.wav", 0.75, 0.3 },
	planche = { "collide.wav", 0.8, 0.35 },
	filet = { "swoosh.wav", 1.9, 0.35 },
	panier = { "victory.wav", 1.25, 0.3 },
	rate = { "swoosh.wav", 0.6, 0.25 },
	tic = { "clickfast.wav", 1.4, 0.17 },
	clic = { "button.wav", 1.2, 0.2 },
	stop = { "snap.mp3", 1, 0.3 },
	explosion = { "collide.wav", 0.5, 0.45 },
	legendaire = { "victory.wav", 0.8, 0.45 },
	charge = { "Rocket whoosh 01.wav", 0.6, 0.35 },
	montee = { "Rocket whoosh 01.wav", 0.6, 0.25 },
	gain_Commun = { "victory.wav", 1.25, 0.3 },
	gain_Rare = { "victory.wav", 1.15, 0.33 },
	gain_Epique = { "victory.wav", 1, 0.4 },
	gain_Legendaire = { "victory.wav", 0.8, 0.45 },
	gain_Secret = { "victory.wav", 0.7, 0.5 },
	piece = { "electronicpingshort.wav", 1.7, 0.22 },
	quete = { "electronicpingshort.wav", 1.7, 0.22 },
	achat = { "electronicpingshort.wav", 1.7, 0.22 },
}

-- la musique se baisse pendant ces sons. Le nombre : la part de musique qui reste
local BAISSE = {
	panier = 0.4,
	quete = 0.35,
	rate = 0.4,
	legendaire = 0.2,
	montee = 0.15, -- elle a sa propre musique
	gain_Commun = 0.4,
	gain_Rare = 0.35,
	gain_Epique = 0.25,
	gain_Legendaire = 0.2,
	gain_Secret = 0.1,
}

local function groupe(nom)
	local g = Instance.new("SoundGroup")
	g.Name = nom
	g.Parent = SoundService
	return g
end
local groupeEffets, groupeMusique = groupe("Effets"), groupe("Musique")

local modeles, secours = {}, {}
for nom, p in Sons.Planche do
	local son = Instance.new("Sound")
	son.Name = "Son_" .. nom
	son.Volume = p.volume
	son.SoundGroup = groupeEffets
	son.PlaybackRegionsEnabled = true
	son.RollOffMinDistance, son.RollOffMaxDistance = 12, 90
	if ID_EFFETS ~= 0 then
		son.SoundId = "rbxassetid://" .. ID_EFFETS
	end
	son.Parent = SoundService
	modeles[nom] = son
end
for nom, s in SECOURS do
	local son = Instance.new("Sound")
	son.Name = "Secours_" .. nom
	son.SoundId = "rbxasset://sounds/" .. s[1]
	son.PlaybackSpeed, son.Volume = s[2], s[3]
	son.SoundGroup = groupeEffets
	son.Parent = SoundService
	secours[nom] = son
end

-- ===== LA MUSIQUE SE BAISSE PENDANT UN JINGLE =====
Sons.Mode = 1
local baisses = {} -- les jingles en cours
local function reglerGroupe(duree: number)
	local part = if Sons.Mode == 1 then 1 else 0
	for _, reste in baisses do
		part = math.min(part, reste)
	end
	TweenService:Create(groupeMusique, TweenInfo.new(duree), { Volume = part }):Play()
end
local function baisser(reste: number, duree: number)
	local cle = {}
	baisses[cle] = reste
	reglerGroupe(0.12)
	task.delay(duree, function()
		baisses[cle] = nil
		reglerGroupe(0.8)
	end)
end

-- ===== LES EFFETS =====
local derniere, imposee = {}, {}
-- une variante au hasard, jamais deux fois la même de suite
local function choisir(nom: string, combien: number): number
	local i = imposee[nom]
	imposee[nom] = nil
	if not i then
		local avant = derniere[nom]
		if combien == 1 or not avant then
			i = math.random(combien)
		else
			i = math.random(combien - 1)
			if i >= avant then
				i += 1
			end
		end
	end
	derniere[nom] = i
	return i
end

-- vitesse : 1 = normal, plus grand = plus aigu. ou : une pièce, pour un son qui vient de cet endroit
function Sons.Jouer(nom: string, vitesse: number?, volume: number?, ou: Instance?): Sound?
	-- l'extrait ne part au bon endroit que si le fichier est chargé : sinon, bruit de secours
	local modele = modeles[nom]
	local pret = modele ~= nil and modele.IsLoaded
	if not pret then
		modele = secours[nom]
	end
	if not modele then
		return nil
	end
	local son = modele:Clone()
	son.PlaybackSpeed *= vitesse or 1
	son.Volume *= volume or 1
	son.Parent = ou or SoundService
	local duree = 5
	if pret then
		local variantes = Sons.Planche[nom]
		local extrait = variantes[choisir(nom, #variantes)]
		duree = extrait[2] / son.PlaybackSpeed
		son.PlaybackRegion = NumberRange.new(extrait[1], extrait[1] + extrait[2])
		son:Play()
		if son.TimePosition < extrait[1] then -- au cas où Roblox partirait du début du fichier
			son.TimePosition = extrait[1]
		end
	else
		son:Play()
	end
	if BAISSE[nom] then
		baisser(BAISSE[nom], if pret then duree else 1.5)
	end
	-- on n'attend pas « Ended » : la durée de l'extrait suffit
	task.delay(duree + 0.05, function()
		son:Destroy()
	end)
	return son
end

-- La vitesse à donner à Sons.Jouer pour qu'un son dure exactement ce temps, dans une limite qui sonne bien.
-- S'il a plusieurs variantes, la plus proche de cette durée est retenue pour le prochain Sons.Jouer.
function Sons.Vitesse(nom: string, duree: number): number
	local modele = modeles[nom]
	if modele and modele.IsLoaded then
		local meilleure, ecart = 1, math.huge
		for i, extrait in ipairs(Sons.Planche[nom]) do
			local e = math.abs(extrait[2] - duree)
			if e < ecart then
				meilleure, ecart = i, e
			end
		end
		imposee[nom] = meilleure
		return math.clamp(Sons.Planche[nom][meilleure][2] / duree, 0.6, 2)
	end
	local s = secours[nom]
	if s and s.IsLoaded and s.TimeLength > 0 then
		return math.clamp(s.TimeLength / s.PlaybackSpeed / duree, 0.6, 2)
	end
	return 1
end

-- ===== LA MUSIQUE =====
-- Le thème tourne sans arrêt. Pendant un tir, une autre boucle prend sa place : le suspense, puis la zone survolée.
local VOLUME_MUSIQUE = 0.47
local VOLUMES = { suspense = 0.4 } -- les boucles qui n'ont pas ce volume-là
local MESURE, PHRASE = 2, 16 -- secondes : tout est à 120 à la minute, par phrases de 8 mesures

local function boucle(nom: string, id: number, debut: number?, duree: number?): Sound
	local son = Instance.new("Sound")
	son.Name = "Musique_" .. nom
	son.Looped = true
	son.Volume = 0
	son.SoundGroup = groupeMusique
	if debut and duree then
		son.PlaybackRegionsEnabled = true
		son.LoopRegion = NumberRange.new(debut, debut + duree)
	end
	son.SoundId = "rbxassetid://" .. id
	son.Parent = SoundService
	return son
end
local theme: Sound? = if ID_MUSIQUE ~= 0 then boucle("theme", ID_MUSIQUE) else nil
if theme then
	theme:Play()
end
local boucles = {}
if ID_ZONES ~= 0 then
	for nom, b in Sons.Boucles do
		boucles[nom] = boucle(nom, ID_ZONES, b[1], b[2])
	end
end

local voulu = {} -- le volume vers lequel va chaque boucle
local function fondre(son: Sound, volume: number, duree: number)
	if voulu[son] == volume then
		return
	end
	voulu[son] = volume
	TweenService:Create(son, TweenInfo.new(duree), { Volume = volume }):Play()
	if volume == 0 and son ~= theme then -- inaudible : on l'arrête
		task.delay(duree + 0.1, function()
			if voulu[son] == 0 then
				son:Stop()
			end
		end)
	end
end

local zoneVoulue: string? = nil
local suspense = false
local niveau, niveauPose = 1, -1
local couche: string? = nil -- la boucle qui remplace le thème en ce moment

local function ecoule(nom: string): number
	return math.max(boucles[nom].TimePosition - Sons.Boucles[nom][1], 0)
end

local function reglerMusique()
	local nom = if suspense then "suspense" else zoneVoulue
	if nom and not (boucles[nom] and boucles[nom].IsLoaded) then
		nom = nil -- pas de fichier : le thème reste, en sourdine
	end
	if nom == couche and niveau == niveauPose then
		return
	end
	local avant = couche
	local duree = if niveau < 0.5 then 0.35 else 1.5
	if nom ~= couche then
		couche = nom
		if nom then
			-- on garde la mesure : la mélodie continue d'une zone à l'autre. Au départ de la balle, elle commence au motif
			local ou = 0
			if nom == "suspense" then
				ou = if theme then theme.TimePosition % MESURE else 0
				duree = 0.6
			elseif avant and avant ~= "suspense" then
				ou = ecoule(avant) % PHRASE
				duree = 0.5
			else
				duree = 0.2
			end
			local son, position = boucles[nom], Sons.Boucles[nom][1] + ou
			son.TimePosition = position
			son:Play()
			if math.abs(son.TimePosition - position) > 0.1 then
				son.TimePosition = position
			end
		elseif avant and theme then -- le thème revient sur le même temps, au même endroit de la phrase
			theme.TimePosition = theme.TimePosition // PHRASE * PHRASE + ecoule(avant) % PHRASE
			duree = 1.2
		end
		if avant then
			fondre(boucles[avant], 0, duree)
		end
	end
	niveauPose = niveau
	if couche then
		fondre(boucles[couche], VOLUMES[couche] or VOLUME_MUSIQUE, duree)
	end
	if theme then
		fondre(theme, if couche then 0 else VOLUME_MUSIQUE * niveau, duree)
	end
end

-- le volume du thème, de 0 à 1 : il s'efface pendant un tir. Appelée à chaque image
function Sons.Musique(part: number)
	niveau = part
	if part >= 1 then -- le tir est fini ou annulé
		suspense = false
	end
	reglerMusique()
	if couche then -- si Roblox sort de la boucle, on y revient au même endroit de la musique
		local b, son = Sons.Boucles[couche], boucles[couche]
		local t = son.TimePosition - b[1]
		if t < -0.1 or t > b[2] + 0.1 then
			son.TimePosition = b[1] + t % b[2]
		end
	end
end

-- la tension pendant la visée. Elle s'arrête toute seule quand la balle s'envole (Sons.Zone) ou quand le tir est annulé (Sons.Musique(1))
function Sons.Suspense(actif: boolean)
	suspense = actif
	reglerMusique()
end

-- la zone traversée par la balle : son décor sonore et sa musique. nil : retour au thème
local nappe: Sound? = nil
function Sons.Zone(zone: string?)
	local avant = nappe
	if avant and avant.Parent then
		TweenService:Create(avant, TweenInfo.new(0.6), { Volume = 0 }):Play()
	end
	nappe = if zone then Sons.Jouer("zone_" .. zone) else nil
	zoneVoulue = zone
	suspense = false
	reglerMusique()
end

-- Le bouton du joueur : tout, puis sans musique, puis silence
function Sons.ChangerMode(): number
	Sons.Mode = Sons.Mode % 3 + 1
	reglerGroupe(0.1)
	groupeEffets.Volume = if Sons.Mode == 3 then 0 else 1
	return Sons.Mode
end

-- ===== LA VOIX « HUSS » =====
-- Une voix de synthèse de Roblox : aucun fichier à importer. Elle reste en fond, pas forte.
Sons.VolumeHuss = 0.3
Sons.VoixHuss = { "1", "3" } -- numéros de voix Roblox
local voix = {}
task.spawn(function()
	local sortie = Instance.new("AudioDeviceOutput")
	sortie.Name = "SortieVoix"
	sortie.Parent = SoundService
	for i, numero in Sons.VoixHuss do
		local ok, erreur = pcall(function()
			local v = Instance.new("AudioTextToSpeech")
			v.Name = "VoixHuss" .. i
			v.Text = "Ooss!" -- se prononce « ouss »
			v.VoiceId = numero
			v.Volume = Sons.VolumeHuss
			v.Speed = 1.25
			v.Parent = SoundService
			local fil = Instance.new("Wire")
			fil.SourceInstance = v
			fil.TargetInstance = sortie
			fil.Parent = v
			local etat = v:LoadAsync()
			if etat == Enum.AssetFetchStatus.Success then
				table.insert(voix, v)
			else
				warn("[Voix HUSS] pas chargée : " .. tostring(etat))
			end
		end)
		if not ok then
			warn("[Voix HUSS] indisponible : " .. tostring(erreur))
		end
	end
	Sons.VoixPretes = #voix
end)
function Sons.Huss()
	if #voix > 0 and Sons.Mode ~= 3 then
		local v = voix[1]
		v.PlaybackSpeed = 0.96 + math.random() * 0.08 -- jamais deux fois exactement pareil
		v.TimePosition = 0
		v:Play()
	end
end

return Sons
