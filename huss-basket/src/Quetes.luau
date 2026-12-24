-- LES QUÊTES affichées à droite de l'écran. Chaque chaîne avance palier par palier (n = 1, 2, 3...)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(script.Parent:FindFirstChild("Config") or ReplicatedStorage:WaitForChild("Config"))
local Quetes = {}

local function palierRond(n: number): number -- 1, 3, 5, 10, 25, 50, 100, 250, 500, 1000...
	local base = { 1, 3, 5, 10, 25, 50 }
	if n <= #base then
		return base[n]
	end
	local i = n - #base - 1
	return ({ 100, 250, 500 })[i % 3 + 1] * 10 ^ math.floor(i / 3)
end

Quetes.Chaines = {
	{ id = "paniers", icone = "balle", texte = function(but) return `Marque {but} panier{if but > 1 then "s" else ""}` end,
		but = palierRond, valeur = function(j) return j:GetAttribute("Paniers") or 0 end, prix = function(n) return math.floor(60 * 2.4 ^ (n - 1)) end },
	{ id = "niveau", icone = "niveau", texte = function(but) return `Atteins le niveau {but}` end, fin = Config.NiveauMax - 1,
		but = function(n) return n + 1 end, valeur = function(j) return j:GetAttribute("Niveau") or 1 end, prix = function(n) return math.floor(100 * 1.9 ^ (n - 1)) end },
	{ id = "salle", icone = "force", texte = function(but) return `Salle niveau {but}` end, fin = 12,
		but = function(n) return n * 5 - 4 end, valeur = function(j) return j:GetAttribute("Salle") or 0 end, prix = function(n) return math.floor(50 * 9 ^ (n - 1)) end },
	{ id = "index", icone = "index", texte = function(but) return `Découvre {but} personnage{if but > 1 then "s" else ""}` end, fin = 14,
		but = function(n) return if n == 1 then 1 else (n - 1) * 3 end, valeur = function(j) return j:GetAttribute("Decouverts") or 0 end, prix = function(n) return math.floor(80 * 3 ^ (n - 1)) end },
}

return Quetes
