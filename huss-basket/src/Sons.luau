-- LES SONS. Créés pour le jeu par outils/sons.py : aucun droit d'auteur.
-- POUR LES ACTIVER : importe les deux fichiers dans Roblox et colle leurs numéros ici.
local ID_EFFETS = 0 -- huss_effets.ogg
local ID_MUSIQUE = 0 -- huss_musique.ogg
-- Tant qu'un numéro vaut 0, le jeu garde les anciens bruits fournis avec Roblox, sans musique.

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Sons = {}

-- Tous les effets sont dans un seul fichier. { début, durée (secondes), volume }
-- <planche> écrit par outils/sons.py : change les volumes là-bas (VOLUME)
Sons.Planche = {
	rebond = { 0.250, 0.670, 0.32 },
	crissement = { 1.250, 0.200, 0.14 },
	lancer = { 1.750, 0.500, 0.45 },
	fusee = { 2.550, 1.700, 0.45 },
	arceau = { 4.550, 1.300, 0.55 },
	planche = { 6.150, 1.000, 0.6 },
	filet = { 7.450, 0.550, 0.65 },
	panier = { 8.300, 1.600, 0.45 },
	quete = { 10.200, 1.800, 0.5 },
	piece = { 12.300, 0.500, 0.35 },
	achat = { 13.100, 0.700, 0.45 },
	clic = { 14.100, 0.090, 0.3 },
	ouvrir = { 14.500, 0.300, 0.3 },
	tic = { 15.100, 0.050, 0.25 },
	stop = { 15.450, 0.400, 0.5 },
	rate = { 16.150, 1.000, 0.22 },
	explosion = { 17.450, 1.600, 0.65 },
	charge = { 19.350, 2.400, 0.5 },
	legendaire = { 22.050, 3.500, 0.7 },
	foule_joie = { 25.850, 3.400, 0.5 },
	foule_rate = { 29.550, 2.200, 0.42 },
	zone_Jardin = { 32.050, 7.000, 0.25 },
	zone_Toits = { 39.350, 7.000, 0.3 },
	zone_Montagne = { 46.650, 7.000, 0.35 },
	zone_Nuages = { 53.950, 7.000, 0.32 },
	zone_Lune = { 61.250, 7.000, 0.4 },
	montee = { 68.550, 4.000, 0.4 },
	gain_Commun = { 72.850, 2.408, 0.42 },
	gain_Rare = { 75.600, 2.976, 0.48 },
	gain_Epique = { 78.900, 3.544, 0.56 },
	gain_Legendaire = { 82.750, 4.112, 0.66 },
	gain_Secret = { 87.200, 5.580, 0.72 },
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
	gain_Commun = { "victory.wav", 1.25, 0.3 },
	gain_Rare = { "victory.wav", 1.15, 0.33 },
	gain_Epique = { "victory.wav", 1, 0.4 },
	gain_Legendaire = { "victory.wav", 0.8, 0.45 },
	gain_Secret = { "victory.wav", 0.7, 0.5 },
	piece = { "electronicpingshort.wav", 1.7, 0.22 },
	quete = { "electronicpingshort.wav", 1.7, 0.22 },
	achat = { "electronicpingshort.wav", 1.7, 0.22 },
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
	son.Volume = p[3]
	son.SoundGroup = groupeEffets
	son.PlaybackRegionsEnabled = true
	son.PlaybackRegion = NumberRange.new(p[1], p[1] + p[2])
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
	son:Play()
	-- on n'attend pas « Ended » : la durée de l'extrait suffit
	local duree = if pret then Sons.Planche[nom][2] / son.PlaybackSpeed else 5
	task.delay(duree + 0.05, function()
		son:Destroy()
	end)
	return son
end

-- la vitesse à donner pour qu'un son dure exactement ce temps (dans une limite qui sonne bien)
function Sons.Vitesse(nom: string, duree: number): number
	return math.clamp(Sons.Planche[nom][2] / duree, 0.6, 2)
end

-- ===== LE DÉCOR SONORE : une nappe par zone pendant le vol de la balle =====
local nappe: Sound? = nil
function Sons.Zone(zone: string?)
	local avant = nappe
	if avant and avant.Parent then
		TweenService:Create(avant, TweenInfo.new(0.6), { Volume = 0 }):Play()
	end
	nappe = if zone then Sons.Jouer("zone_" .. zone) else nil
end

-- ===== LA MUSIQUE =====
local VOLUME_MUSIQUE = 0.22
local musique: Sound? = nil
if ID_MUSIQUE ~= 0 then
	local m = Instance.new("Sound")
	m.Name = "Musique"
	m.SoundId = "rbxassetid://" .. ID_MUSIQUE
	m.Looped = true
	m.Volume = 0
	m.SoundGroup = groupeMusique
	m.Parent = SoundService
	m:Play()
	musique = m
end
local niveauVoulu = -1
-- elle s'efface pendant un tir, pour laisser la place au suspense. part : de 0 à 1
function Sons.Musique(part: number)
	if musique and part ~= niveauVoulu then
		niveauVoulu = part
		TweenService:Create(musique, TweenInfo.new(if part < 0.5 then 0.35 else 1.5), { Volume = VOLUME_MUSIQUE * part }):Play()
	end
end

-- Le bouton du joueur : tout, puis sans musique, puis silence
Sons.Mode = 1
function Sons.ChangerMode(): number
	Sons.Mode = Sons.Mode % 3 + 1
	groupeMusique.Volume = if Sons.Mode == 1 then 1 else 0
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
