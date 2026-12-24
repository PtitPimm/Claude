-- LES SONS. Ils sont fournis avec Roblox (rbxasset) : rien à importer.
-- Pour mettre tes propres sons plus tard, remplace l'adresse par « rbxassetid://numero ».
local SoundService = game:GetService("SoundService")
local Sons = {}

local BASE = "rbxasset://sounds/"
Sons.Liste = {
	lancer = { "swoosh.wav", 1.1, 0.8 },
	fusee = { "Rocket shot.wav", 1.2, 0.5 },
	arceau = { "electronicpingshort.wav", 0.75, 0.6 },
	planche = { "collide.wav", 0.8, 0.7 },
	filet = { "swoosh.wav", 1.9, 0.7 },
	panier = { "victory.wav", 1.25, 0.6 },
	rate = { "swoosh.wav", 0.6, 0.5 },
	tic = { "clickfast.wav", 1.4, 0.35 },
	clic = { "button.wav", 1.2, 0.4 },
	stop = { "snap.mp3", 1, 0.6 },
	explosion = { "collide.wav", 0.5, 0.9 },
	legendaire = { "victory.wav", 0.8, 0.9 },
	charge = { "Rocket whoosh 01.wav", 0.6, 0.7 },
	piece = { "electronicpingshort.wav", 1.7, 0.45 },
}

local modeles = {}
for nom, s in Sons.Liste do
	local son = Instance.new("Sound")
	son.Name = "Son_" .. nom
	son.SoundId = BASE .. s[1]
	son.PlaybackSpeed = s[2]
	son.Volume = s[3] * 0.5 -- tout reste discret
	son.Parent = SoundService
	modeles[nom] = son
end

-- vitesse : 1 = normal, plus grand = plus aigu
function Sons.Jouer(nom: string, vitesse: number?, volume: number?)
	local modele = modeles[nom]
	if not modele then
		return
	end
	local son = modele:Clone()
	son.PlaybackSpeed *= vitesse or 1
	son.Volume *= volume or 1
	son.Parent = SoundService
	son.Ended:Connect(function()
		son:Destroy()
	end)
	son:Play()
	task.delay(8, function()
		son:Destroy()
	end)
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
	if #voix > 0 then
		local v = voix[1]
		v.PlaybackSpeed = 0.96 + math.random() * 0.08 -- jamais deux fois exactement pareil
		v.TimePosition = 0
		v:Play()
	end
end

return Sons
