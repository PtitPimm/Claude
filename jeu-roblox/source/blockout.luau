--!strict
-- BLOCKOUT : la même map en volumes simples, une couleur par quartier.
-- Sert à juger les distances, les hauteurs et la circulation avant de décorer.

local Config = require("./config")
local Grille = require("./grille")
local Pieces = require("./pieces")
local V3, CF, bloc, angle = Pieces.V3, Pieces.CF, Pieces.bloc, Pieces.angle

local Blockout = {}

local TEINTES = {
	Sable = "Sable", FondEau = "Eau", Chemin = "Chemin", CheminB = "Chemin", PavesRuines = "Chemin",
	Place = "Place", PlaceB = "Place", Quai = "Bleu", QuaiB = "Bleu",
	HerbeForet = "HerbeForet", HerbeForetB = "HerbeForet", HerbeRuines = "Cristal", HerbeRuinesB = "Cristal",
}

local function zone(ix: number, iz: number): string?
	local c = Grille.cases[ix][iz]
	if not c or c.genre == "Ecume" then return nil end
	local t = TEINTES[c.genre]
	if not t then
		local x, z = Grille.centre(ix), Grille.centre(iz)
		if c.h == Config.Niveaux.Plateau then t = "Rouge"
		elseif z > 108 and math.abs(x) < 64 and c.h > 8 then t = "Orange"
		else t = "Herbe" end
	end
	return `{t}|{c.h}`
end

function Blockout.construire(parent)
	local racine = Pieces.dossier(parent, "Blockout")
	local sol = Pieces.dossier(racine, "BLOCKOUT_Sol")
	for _, r in Grille.fusionner(zone, 64) do
		local t, h = table.unpack(string.split(r.cle, "|"))
		local y = tonumber(h) :: number
		bloc(sol, "BLOCKOUT_Sol_" .. t, V3(r.x2 - r.x1, y + 6, r.z2 - r.z1), CF.new((r.x1 + r.x2) / 2, (y - 6) / 2, (r.z1 + r.z2) / 2), t, { ombre = true })
	end
	bloc(racine, "BLOCKOUT_Mer", V3(2048, 4, 2048), CF.new(0, -2.4, 0), "Mer", { ombre = false })

	local function boite(nom: string, x, y, z, l, h, p, c, a: number?)
		bloc(racine, "BLOCKOUT_" .. nom, V3(l, h, p), CF.new(x, y + h / 2, z) * angle(a or 0), c, {})
	end
	for _, e in Config.Escaliers do
		local d = Grille.SENS[e.sens]
		local cf = CF.lookAt(V3(e.x, 0, e.z), V3(e.x + d[1], 0, e.z + d[2]))
		local n = e.haut - e.bas
		for i = 1, n - 1 do
			local prof = (n - i) * 2
			bloc(racine, "BLOCKOUT_Escalier_" .. e.nom, V3(e.largeur, 1, prof), cf * CF.new(0, e.bas + i - 0.5, prof / 2), "Blanc", {})
		end
	end
	for _, x in { 62, 132 } do boite("Pont", x, 7.9, -78, 12, 0.8, 16, "Blanc") end
	for i, c in Config.Parcelles.centres do boite("Parcelle_" .. i, c[1], 8, c[2], Config.Parcelles.taille, 0.5, Config.Parcelles.taille, "Jaune") end
	for _, a in { 30, 60, -30, -60 } do
		local p = (CF.new(0, 8, 0) * angle(a) * CF.new(0, 0, 36)).Position
		boite("Boutique", p.X, 8, p.Z, 14, 10, 11, "Rose", a)
	end
	boite("Fontaine", 0, 8, 0, 22, 5, 22, "Pierre")
	boite("Portique_Gauche", -14, 16, 132, 4, 22, 4, "Pierre")
	boite("Portique_Droite", 14, 16, 132, 4, 22, 4, "Pierre")
	boite("Portique_Linteau", 0, 38, 132, 35, 4, 4, "Pierre")
	boite("Phare", 0, 28, -184, 22, 57, 22, "Blanc")
	boite("Phare_Lanterne", 0, 85, -184, 12, 18, 12, "Rouge")
	boite("Maison_Gardien", -40, 28, -196, 14, 15, 18, "Turquoise")
	boite("Moulin", -212, 8, 0, 16, 34, 16, "Orange")
	boite("Halle", 122, 4, -34, 26, 20, 26, "Blanc")
	boite("Jetee_Nord", 189, 3, -12, 34, 1, 12, "Bois")
	boite("Jetee_Sud", 202, 3, 52, 60, 1, 12, "Bois")
	boite("Voilier", 214, -1, 18, 15, 7, 44, "Bois")
	boite("Voilier_Mat", 214, 6, 15, 20, 38, 2, "Blanc")
	boite("Pin_Geant", -164, 12, -124, 24, 52, 24, "HerbeForetB")
	boite("Grande_Arche", 160, 12, -132, 8, 34, 30, "Pierre")
	boite("Coffre_Crique", -150, 2, 150, 4, 3, 3, "Jaune", 45)
	boite("Pont_A_Venir", 166, 11, 128, 24, 1, 10, "Bois")
	-- silhouettes de 5 studs : toujours juger une taille à côté d'un personnage
	for _, p in { { 5, 16.5, 160 }, { 8, 8, 24 }, { -94, 8.5, 14 }, { 130, 4, 0 }, { 6, 28, -150 }, { -62, 8, -70 }, { 70, 8, -108 }, { -140, 2, 140 } } do
		boite("Echelle_Joueur", p[1], p[2], p[3], 2, 5, 1, "Encre")
	end
	local sp = bloc(racine, "SpawnLocation", V3(10, 0.4, 10), CF.new(Config.Spawn.x, Config.Spawn.sol + 0.2, Config.Spawn.z), "Turquoise", { classe = "SpawnLocation" })
	sp.Neutral = true
	sp.Duration = 0
	sp.CanTouch = true
end

return Blockout
