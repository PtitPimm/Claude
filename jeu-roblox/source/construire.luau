--!strict
-- Lance avec : lune run construire
-- Produit ../map/IlesDuPhare.rbxl, ../map/IlesDuPhare_Blockout.rbxl et ../map/IlesDuPhare.rbxm

local roblox = require("@lune/roblox")
local fs = require("@lune/fs")
local serde = require("@lune/serde")

local Config = require("./config")
local Pieces = require("./pieces")
local Terrain = require("./terrain")
local Quartiers = require("./quartiers")
local Decor = require("./decor")
local Blockout = require("./blockout")
local Enum, C3 = roblox.Enum, roblox.Color3

local function nouvellePlace()
	local jeu = roblox.Instance.new("DataModel")
	local ws = jeu:GetService("Workspace")
	-- Streaming : réglages recommandés par la doc Roblox
	ws.StreamingEnabled = true
	ws.StreamingMinRadius = 64
	ws.StreamingTargetRadius = 1024
	ws.StreamOutBehavior = Enum.StreamOutBehavior.Opportunistic
	ws.ModelStreamingBehavior = Enum.ModelStreamingBehavior.Improved
	ws.StreamingIntegrityMode = Enum.StreamingIntegrityMode.PauseOutsideLoadedArea
	ws.FallenPartsDestroyHeight = -100

	-- Déplacements : valeurs par défaut écrites noir sur blanc, car la map est calée dessus
	local sp = jeu:GetService("StarterPlayer")
	sp.CharacterWalkSpeed = Config.Joueur.Vitesse
	sp.CharacterUseJumpPower = false
	sp.CharacterJumpHeight = Config.Joueur.Saut

	-- Lumière : style « Soft », fin de matinée, ombres légères
	local l = jeu:GetService("Lighting")
	l.LightingStyle = Enum.LightingStyle.Soft
	l.PrioritizeLightingQuality = false
	l.ClockTime = 14.2
	l.GeographicLatitude = 35
	l.Brightness = 2.4
	l.Ambient = C3.fromRGB(120, 124, 150)
	l.OutdoorAmbient = C3.fromRGB(150, 156, 186)
	l.EnvironmentDiffuseScale = 0.5
	l.EnvironmentSpecularScale = 0
	l.GlobalShadows = true
	local a = roblox.Instance.new("Atmosphere")
	a.Density = 0.26
	a.Offset = 0.1
	a.Color = C3.fromRGB(206, 232, 250)
	a.Decay = C3.fromRGB(150, 190, 230)
	a.Glare = 0
	a.Haze = 1.2
	a.Parent = l
	local cc = roblox.Instance.new("ColorCorrectionEffect")
	cc.Saturation = 0.12
	cc.Contrast = 0.04
	cc.Parent = l
	return jeu, ws
end

local function zones(parent)
	local d = Pieces.dossier(parent, "Zones")
	for _, z in Config.Zones do
		local p = Pieces.bloc(d, z.nom, Pieces.V3(z.x2 - z.x1, 90, z.z2 - z.z1), Pieces.CF.new((z.x1 + z.x2) / 2, 44, (z.z1 + z.z2) / 2), "Blanc",
			{ transparence = 1, solide = false, ombre = false, motif = "Lisse" })
		p:AddTag("Zone")
	end
end

-- 1. Version habillée
local jeu, ws = nouvellePlace()
local racine = Pieces.dossier(ws, Config.Nom)
Terrain.sol(racine)
Terrain.eau(racine)
Terrain.mer(racine)
Terrain.escaliers(racine)
Terrain.ponts(racine)
local quartiers = Pieces.dossier(racine, "Quartiers")
for _, nom in { "Arrivee", "Place", "Parcelles", "Port", "Foret", "Ruines", "Phare", "Crique", "Extension" } do
	(Quartiers :: any)[nom](Pieces.dossier(quartiers, nom))
end
Decor.masquer(quartiers)
Decor.masquer(racine.Escaliers)
Decor.masquer(racine.Ponts)
local compte = Decor.disperser(racine)
Quartiers.Horizon(Pieces.dossier(racine, "Horizon"))
Terrain.limites(racine)
zones(racine)

-- 2. Blockout
local jeuB, wsB = nouvellePlace()
Blockout.construire(wsB)
Terrain.limites(wsB.Blockout)

fs.writeFile("../map/IlesDuPhare.rbxl", roblox.serializePlace(jeu))
fs.writeFile("../map/IlesDuPhare_Blockout.rbxl", roblox.serializePlace(jeuB))
fs.writeFile("../map/IlesDuPhare.rbxm", roblox.serializeModel({ racine }))

print("Semis :", serde.encode("json", compte))
for nom, r in { habillee = racine, blockout = wsB.Blockout } do
	local n = 0
	for _, i in r:GetDescendants() do if i:IsA("BasePart") then n += 1 end end
	print(nom, n, "pièces")
end
