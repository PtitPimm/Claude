--!strict
-- NATURE : une seule recette d'arbre par quartier, des variations de taille et de teinte.
-- `cf` = point au sol, au centre de l'objet.

local Pieces = require("./pieces")
local V3, CF, bloc, angle = Pieces.V3, Pieces.CF, Pieces.bloc, Pieces.angle

local Nature = {}

-- Arbre rond : tronc empilé + 7 assises de feuillage (profil arrondi) + bosses
function Nature.arbre(parent, cf, h, feuille, feuille2, echelle: number?)
	local m = Pieces.modele(parent, "Arbre")
	local e = echelle or h.reel(0.85, 1.15)
	local ht = math.round(7 * e * 10) / 10
	local y = 0
	for i = 1, 4 do
		local seg = ht / 4
		bloc(m, "Tronc", V3(2.6 - i * 0.21, seg + 0.2, 2.6 - i * 0.21), cf * CF.new(h.arrondi(-0.2, 0.2), y + seg / 2, h.arrondi(-0.2, 0.2)),
			if i % 2 == 0 then "TroncB" else "Tronc", { motif = "Weld" })
		y += seg
	end
	for i = 0, 2 do -- racines : elles partent du tronc et plongent vers le sol
		bloc(m, "Racine", V3(1, 0.9, 2.6), cf * angle(i * 120 + 15) * CF.new(0, 0.7, -1.7) * CF.Angles(math.rad(-30), 0, 0), "TroncB", { motif = "Lisse", solide = false, ombre = false })
	end
	local profil = { 0.55, 0.82, 1, 0.98, 0.86, 0.64, 0.36 }
	local large, assise = 11 * e, 1.5 * e
	for i, k in profil do
		local l = math.round(large * k * 10) / 10 + i * 0.013 -- jamais deux faces dans le même plan
		bloc(m, "Feuillage", V3(l, assise + 0.1, l - 0.4 + (i % 2) * 0.8), cf * CF.new(h.arrondi(-0.5, 0.5), y + (i - 0.5) * assise - 0.4, h.arrondi(-0.5, 0.5)),
			feuille, { motif = "Universal", solide = i <= 4, ombre = i >= 2 and i <= 5 })
	end
	for i = 1, 5 do
		local a, s = math.rad(i * 72 + h.reel(0, 40)), h.arrondi(2, 3)
		local r = large * 0.47
		bloc(m, "Bosse", V3(s, s, s), cf * CF.new(math.cos(a) * r, y + assise * h.reel(1.4, 4.4), math.sin(a) * r), if i % 2 == 0 then feuille2 else feuille, { solide = false, ombre = false })
	end
	return m
end

-- Sapin étagé : lecture nette de loin, 8 pièces
function Nature.sapin(parent, cf, h, feuille, echelle: number?)
	local m = Pieces.modele(parent, "Sapin")
	local e = echelle or h.reel(0.85, 1.25)
	bloc(m, "Tronc", V3(2 * e, 5 * e, 2 * e), cf * CF.new(0, 2.5 * e, 0), "BoisSombre", { motif = "Weld" })
	local larges = { 10, 8, 8.6, 6.4, 6.8, 4.4, 2.4 }
	for i, l in larges do
		bloc(m, "Etage", V3(l * e, 2.1 * e, l * e), cf * CF.new(0, (4.2 + (i - 0.5) * 2) * e, 0) * angle((i % 2) * 15), if i % 2 == 0 then Pieces.teinte(feuille, -0.08) else feuille,
			{ motif = "Universal", solide = i <= 2, ombre = i % 2 == 1 })
	end
	return m
end

function Nature.palmier(parent, cf, h)
	local m = Pieces.modele(parent, "Palmier")
	local pente = cf * angle(h.entier(0, 11) * 30)
	local p = pente * CF.new(0, 0, 0)
	for i = 1, 5 do -- chaque segment part du bout du précédent et penche de 5° de plus
		p *= CF.new(0, 1.2, 0)
		bloc(m, "Tronc", V3(1.7 - i * 0.12, 2.7, 1.7 - i * 0.12), p, if i % 2 == 0 then "BoisClair" else "Bois", { motif = "Weld" })
		p *= CF.new(0, 1.2, 0) * CF.Angles(math.rad(-5), 0, 0)
	end
	for i = 0, 5 do
		local f = p * angle(i * 60)
		bloc(m, "Palme", V3(1.8, 0.4, 4.4), f * CF.new(0, 0.3 + i * 0.02, -2) * CF.Angles(math.rad(15), 0, 0), "Herbe", { motif = "Studs", solide = false, ombre = false })
		bloc(m, "Palme", V3(1.4, 0.35, 3.4), f * CF.new(0, 0.1 + i * 0.02, -5.2) * CF.Angles(math.rad(-30), 0, 0), "HerbeB", { motif = "Studs", solide = false, ombre = false })
	end
	bloc(m, "Coco", V3(1, 1, 1), p * CF.new(0.8, -0.6, 0.5), "BoisSombre", { motif = "Lisse", solide = false })
	bloc(m, "Coco", V3(1, 1, 1), p * CF.new(-0.6, -0.7, 0.7), "BoisSombre", { motif = "Lisse", solide = false })
	return m
end

function Nature.rocher(parent, cf, h, tons, echelle: number?)
	local m = Pieces.modele(parent, "Rocher")
	local e = echelle or h.reel(0.7, 1.4)
	local y = 0
	for i = 1, 3 do
		local l, ht = (5.4 - i * 1.2) * e, (1.7 - i * 0.2) * e
		bloc(m, "Dalle", V3(l, ht + 0.1, l * 0.8), cf * CF.new(h.arrondi(-0.4, 0.4), y + ht / 2, h.arrondi(-0.4, 0.4)) * angle(h.entier(0, 11) * 15), h.choix(tons), { motif = "Roche", solide = true })
		y += ht
	end
	return m
end

function Nature.touffe(parent, cf, h, couleur: string)
	local m = Pieces.modele(parent, "Touffe")
	for i = 0, 2 do
		bloc(m, "Brin", V3(0.35, h.arrondi(1.1, 1.9), 0.3), cf * angle(i * 120 + h.entier(0, 3) * 15) * CF.new(0, 0.6, -0.3) * CF.Angles(math.rad(-15), 0, 0), couleur, { motif = "Lisse", solide = false, ombre = false })
	end
end

function Nature.fleur(parent, cf, h, petale: string)
	local m = Pieces.modele(parent, "Fleur")
	local y = h.arrondi(0.9, 1.5)
	bloc(m, "Tige", V3(0.25, y, 0.25), cf * CF.new(0, y / 2, 0), "HerbeForet", { motif = "Lisse", solide = false, ombre = false })
	bloc(m, "PetaleX", V3(1.3, 0.25, 0.45), cf * CF.new(0, y + 0.1, 0), petale, { motif = "Lisse", solide = false, ombre = false })
	bloc(m, "PetaleZ", V3(0.45, 0.28, 1.3), cf * CF.new(0, y + 0.1, 0), petale, { motif = "Lisse", solide = false, ombre = false })
	bloc(m, "Coeur", V3(0.4, 0.4, 0.4), cf * CF.new(0, y + 0.16, 0), "Jaune", { motif = "Lisse", solide = false, ombre = false })
end

function Nature.champignon(parent, cf, h, e: number)
	local m = Pieces.modele(parent, "Champignon")
	bloc(m, "Pied", V3(1.6 * e, 3 * e, 1.6 * e), cf * CF.new(0, 1.5 * e, 0), "Blanc", { motif = "Weld" })
	bloc(m, "Chapeau1", V3(5 * e, 1.2 * e, 5 * e), cf * CF.new(0, 3.4 * e, 0), "Rouge", { motif = "Studs", solide = true })
	bloc(m, "Chapeau2", V3(3.6 * e, 1 * e, 3.6 * e), cf * CF.new(0, 4.4 * e, 0), "Rouge", { motif = "Studs", solide = true })
	for i = 0, 3 do
		bloc(m, "Point", V3(1 * e, 0.8 * e, 0.3 * e), cf * angle(i * 90 + 15) * CF.new(0.8 * e, 3.4 * e, -2.6 * e), "Blanc", { motif = "Lisse", solide = false, ombre = false })
	end
end

function Nature.cristal(parent, cf, h, e: number)
	local m = Pieces.modele(parent, "Cristal")
	bloc(m, "Socle", V3(4 * e, 1 * e, 3.6 * e), cf * CF.new(0, 0.5 * e, 0) * angle(15), "PierreSombre", { motif = "Roche" })
	for i = 0, 2 do
		local ht = (5 - i * 1.3) * e
		bloc(m, "Eclat", V3(1.2 * e, ht, 1.2 * e), cf * angle(i * 120 + 15) * CF.new(0, ht / 2 + 0.6 * e, -0.7 * e) * CF.Angles(math.rad(-15), math.rad(45), 0), "Cristal", { neon = true, solide = false })
	end
	return m
end

return Nature
