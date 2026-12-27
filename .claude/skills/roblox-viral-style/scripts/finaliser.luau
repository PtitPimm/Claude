-- Verifie les places .rbxlx produites par build.py et les convertit en .rbxl (binaire, bien plus leger).
-- Usage : lune run finaliser.luau <dossier des .rbxlx> <dossier de sortie .rbxl> <dossier assets/luau>
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local entree, sortie, dossierLuau = process.args[1], process.args[2], process.args[3]

local function compterPieces(place): number
	local n = 0
	for _, i in place:GetDescendants() do
		if i.ClassName == "Part" then
			n += 1
			assert(i.Anchored, "piece non ancree : " .. i.Name)
			assert(i.Size.X > 0 and i.Size.Y > 0 and i.Size.Z > 0, "taille nulle : " .. i.Name)
		end
	end
	return n
end

-- execute un script de barre de commande sur la place chargee en memoire
local function charger(place, source: string)
	local faux = {
		GetService = function(_, nom: string)
			if nom == "ChangeHistoryService" then
				return { SetWaypoint = function() end }
			end
			return place:GetService(nom)
		end,
	}
	local env = { game = faux, workspace = place:GetService("Workspace"), Instance = roblox.Instance, Enum = roblox.Enum, Vector3 = roblox.Vector3 }
	for nom, valeur in { print = print, assert = assert, table = table, string = string, math = math, tostring = tostring } do
		env[nom] = valeur
	end
	return luau.load(source, { debugName = "InstallerTenons", environment = env })
end

local tenons = fs.readFile(dossierLuau .. "/InstallerTenons.luau")
for _, fichier in fs.readDir(entree) do
	local nom = fichier:match("^(.+)%.rbxlx$")
	if nom then
		local xml = fs.readFile(entree .. "/" .. fichier)
		local place = roblox.deserializePlace(xml)
		local pieces, objets = compterPieces(place), #place:GetDescendants()
		fs.writeFile(sortie .. "/" .. nom .. ".rbxl", roblox.serializePlace(place))
		local relue = roblox.deserializePlace(fs.readFile(sortie .. "/" .. nom .. ".rbxl"))
		assert(#relue:GetDescendants() == objets, "le .rbxl relu n'a pas le meme nombre d'objets")

		-- essai du script de tenons sur une copie, avec de faux identifiants
		local essai = roblox.deserializePlace(xml)
		assert(not pcall(charger(essai, tenons)), "InstallerTenons devrait refuser des identifiants vides")
		charger(essai, (tenons:gsub("COULEUR = 0", "COULEUR = 111"):gsub("RELIEF = 0", "RELIEF = 222")))()
		for _, i in essai:GetDescendants() do
			if i.ClassName == "Part" and i.Material == roblox.Enum.Material.Plastic then
				assert(i.MaterialVariant ~= "", "piece oubliee par InstallerTenons : " .. i.Name)
			end
		end
		print(("%s : %d pieces, %d objets, OK"):format(nom, pieces, objets))
	end
end
luau.compile(fs.readFile(dossierLuau .. "/PlacerMobs.luau"))
print("PlacerMobs.luau compile")
