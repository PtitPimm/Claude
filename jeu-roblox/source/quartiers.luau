--!strict
-- QUARTIERS : chaque fonction construit un quartier et son repère.

local roblox = require("@lune/roblox")
local Config = require("./config")
local Grille = require("./grille")
local Pieces = require("./pieces")
local Nature = require("./nature")
local V3, CF, bloc, angle = Pieces.V3, Pieces.CF, Pieces.bloc, Pieces.angle

local Q = {}

-- ÉLÉMENTS PARTAGÉS ----------------------------------------------------------

-- Lanterne : guide de lumière + couleur du quartier (« mini-repère » répété)
function Q.lanterne(parent, x: number, y: number, z: number, couleur: string, eclaire: boolean?)
	local m = Pieces.modele(parent, "Lanterne")
	local cf = CF.new(x, y, z)
	bloc(m, "Socle", V3(1.8, 0.8, 1.8), cf * CF.new(0, 0.4, 0), "PierreSombre", { motif = "Weld", solide = true })
	bloc(m, "Mat", V3(0.8, 6.6, 0.8), cf * CF.new(0, 4, 0), "BoisSombre", { motif = "Weld", solide = true, ombre = false })
	bloc(m, "Fanion", V3(0.2, 2, 1.4), cf * CF.new(0, 5, 1), couleur, { motif = "Lisse", solide = false })
	bloc(m, "Plateau", V3(2, 0.4, 2), cf * CF.new(0, 7.4, 0), couleur, { motif = "Weld", solide = false })
	local feu = bloc(m, "Feu", V3(1.3, 1.5, 1.3), cf * CF.new(0, 8.3, 0), "Lumiere", { neon = true, solide = false })
	bloc(m, "Toit", V3(2.2, 0.5, 2.2), cf * CF.new(0, 9.2, 0), couleur, { motif = "Weld", solide = false })
	bloc(m, "Pointe", V3(1, 0.5, 1), cf * CF.new(0, 9.65, 0), couleur, { motif = "Lisse", solide = false })
	if eclaire then Pieces.lumiere(feu, "Lumiere", 22, 1) end
	return m
end

-- Barrière de ranch entre deux points
function Q.barriere(parent, ax, az, bx, bz, y: number, c1: string, c2: string, sansBouts: boolean?)
	local a, b = V3(ax, y, az), V3(bx, y, bz)
	local lg = (b - a).Magnitude
	if lg < 0.5 then return end
	local n = math.max(1, math.round(lg / 6))
	local cf = CF.lookAt(a, b)
	for i = (if sansBouts then 1 else 0), (if sansBouts then n - 1 else n) do
		bloc(parent, "Poteau", V3(1, 3.4 + (i % 2) * 0.2, 1), cf * CF.new(0, 1.7, -i * lg / n), c1, { motif = "Weld", solide = true })
	end
	bloc(parent, "LisseHaute", V3(0.6, 0.6, lg), cf * CF.new(0, 2.7, -lg / 2), c2, { motif = "Weld", solide = true, ombre = false })
	bloc(parent, "LisseBasse", V3(0.5, 0.6, lg), cf * CF.new(0, 1.4, -lg / 2), c2, { motif = "Weld", solide = true, ombre = false })
end

function Q.caisse(parent, cf, s: number, c: string)
	local m = Pieces.modele(parent, "Caisse")
	bloc(m, "Corps", V3(s, s, s), cf * CF.new(0, s / 2, 0), c, { motif = "Weld", solide = true })
	for _, y in { 0.3, s - 0.3 } do
		bloc(m, "Cadre", V3(s + 0.2, 0.5, s + 0.2), cf * CF.new(0, y, 0), "BoisSombre", { motif = "Lisse", solide = false, ombre = false })
	end
end

function Q.tonneau(parent, cf)
	local m = Pieces.modele(parent, "Tonneau")
	bloc(m, "Corps", V3(2.2, 3, 2.2), cf * CF.new(0, 1.5, 0), "Bois", { motif = "Weld", solide = true })
	bloc(m, "Ventre", V3(2.6, 1.6, 2.6), cf * CF.new(0, 1.5, 0), "BoisClair", { motif = "Weld", solide = true })
	bloc(m, "Couvercle", V3(1.8, 0.3, 1.8), cf * CF.new(0, 3.1, 0), "BoisSombre", { motif = "Lisse", solide = false, ombre = false })
end

function Q.banc(parent, cf)
	local m = Pieces.modele(parent, "Banc")
	bloc(m, "Assise", V3(6, 0.5, 2), cf * CF.new(0, 1.5, 0), "BoisClair", { motif = "Weld", solide = true })
	bloc(m, "Dossier", V3(6, 1.6, 0.4), cf * CF.new(0, 2.9, 1), "BoisClair", { motif = "Weld", solide = true, ombre = false })
	for _, x in { -2.3, 2.3 } do
		bloc(m, "Pied", V3(0.8, 1.3, 1.8), cf * CF.new(x, 0.65, 0), "PierreSombre", { motif = "Weld", solide = true, ombre = false })
		bloc(m, "Montant", V3(0.6, 2, 0.4), cf * CF.new(x, 2.4, 1.25), "BoisSombre", { motif = "Lisse", solide = false, ombre = false })
	end
end

-- Étal à auvent rayé : le vocabulaire universel de la « boutique » sur Roblox
function Q.etal(parent, cf, nom: string, couleur: string)
	local m = Pieces.modele(parent, "Etal_" .. nom, true)
	bloc(m, "Estrade", V3(14, 0.5, 11), cf * CF.new(0, 0.25, 0), "PierreClaire", { motif = "Studs", solide = true })
	bloc(m, "Comptoir", V3(11, 2.6, 2), cf * CF.new(0, 1.8, -3), "Bois", { motif = "Weld", solide = true })
	bloc(m, "Plateau", V3(11.8, 0.5, 2.8), cf * CF.new(0, 3.35, -3), "BoisClair", { motif = "Studs", solide = true })
	bloc(m, "Panneau", V3(3, 1.6, 0.3), cf * CF.new(-3.4, 1.9, -4.1), "BoisClair", { motif = "Lisse", solide = false, ombre = false })
	bloc(m, "Panneau", V3(3, 1.6, 0.3), cf * CF.new(3.4, 1.9, -4.1), "BoisClair", { motif = "Lisse", solide = false, ombre = false })
	for _, x in { -5.8, 5.8 } do
		bloc(m, "PoteauAvant", V3(0.9, 8, 0.9), cf * CF.new(x, 4.5, -4), "BoisSombre", { motif = "Weld", solide = true })
		bloc(m, "PoteauArriere", V3(0.9, 9.6, 0.9), cf * CF.new(x, 5.3, 4), "BoisSombre", { motif = "Weld", solide = true })
	end
	bloc(m, "Fond", V3(10.7, 6, 0.6), cf * CF.new(0, 3.5, 4), Pieces.teinte(couleur, -0.12), { motif = "Universal", solide = true })
	for i, y in { 3.4, 5.4 } do
		bloc(m, "Etagere", V3(9.6, 0.4, 1.8), cf * CF.new(0, y, 2.9), "BoisClair", { motif = "Lisse", solide = false, ombre = false })
		for k = 0, 3 do
			bloc(m, "Marchandise", V3(1.2, 1 + (k + i) % 2 * 0.4, 1.1), cf * CF.new(-3.6 + k * 2.4, y + 0.75 + (k + i) % 2 * 0.2, 2.9), ({ couleur, "Jaune", "Blanc", "Turquoise" })[(k + i) % 4 + 1], { motif = "Lisse", solide = false, ombre = false })
		end
	end
	-- auvent en 6 lés inclinés, alternés, avec tombant
	for i = 0, 6 do
		local x = -6 + i * 2
		local c = if i % 2 == 0 then couleur else "Blanc"
		bloc(m, "Auvent", V3(2, 0.5, 11), cf * CF.new(x, 9.35 + (i % 2) * 0.03, -0.3) * CF.Angles(math.rad(-15), 0, 0), c, { motif = "Studs", solide = false, ombre = i % 2 == 0 })
		bloc(m, "Tombant", V3(1.9, 1.3 + (i % 2) * 0.3, 0.4), cf * CF.new(x, 7.3, -5.8), c, { motif = "Lisse", solide = false, ombre = false })
	end
	bloc(m, "CadreEnseigne", V3(8.8, 3.2, 0.5), cf * CF.new(0, 12.2, -2.8), "Blanc", { motif = "Lisse", solide = false })
	for _, a in { 0, 180 } do -- lisible des deux côtés : l'arrivée voit le dos des étals
		local e = bloc(m, "Enseigne", V3(8, 2.4, 0.3), cf * CF.new(0, 12.2, -2.8) * angle(a) * CF.new(0, 0, -0.35), couleur, { motif = "Weld", solide = false })
		Pieces.texte(e, nom, "Blanc")
	end
	for _, x in { -3, 3 } do
		bloc(m, "Tige", V3(0.5, 2.4, 0.5), cf * CF.new(x, 9.9, -2.7), "BoisSombre", { motif = "Lisse", solide = false, ombre = false })
	end
end

-- Tronçon carré à coins coupés : lecture « ronde » avec 2 pièces
local function octogone(m, nom, cf, l: number, h: number, c, motif: string?)
	bloc(m, nom, V3(l, h, l * 0.66), cf, c, { motif = motif or "Universal", solide = true })
	bloc(m, nom, V3(l * 0.66, h - 0.02, l), cf, c, { motif = motif or "Universal", solide = true })
end

-- ARRIVÉE --------------------------------------------------------------------

function Q.Arrivee(parent)
	local s = Config.Spawn
	local socle = Pieces.modele(parent, "Apparition")
	octogone(socle, "Socle", CF.new(s.x, s.sol + 0.25, s.z), 20, 0.5, "PierreClaire", "Studs")
	local sp = bloc(socle, "SpawnLocation", V3(10, 0.4, 10), CF.new(s.x, s.sol + 0.7, s.z), "Turquoise", { classe = "SpawnLocation", motif = "Studs", solide = true })
	sp.Neutral = true
	sp.Duration = 0
	sp.CanTouch = true

	-- Portique : il cadre le phare dès la première seconde
	local m = Pieces.modele(parent, "Portique", true)
	local p = Config.Reperes.Portique
	local cf = CF.new(p.x, p.sol, p.z)
	-- H : dessous du linteau. À 22 studs, un joueur debout sur le point d'apparition voit
	-- le phare en entier ; à 16, le linteau en coupait le sommet (vérifié par outils/controler.py).
	local H = 22
	for _, c in { -1, 1 } do
		local x = c * 14
		bloc(m, "Base", V3(5.4, 2.4, 5.4), cf * CF.new(x, 1.2, 0), "PierreSombre", { motif = "Weld" })
		bloc(m, "Pilier", V3(3.8, H - 2.4, 3.8), cf * CF.new(x, (H + 2.4) / 2, 0), "Pierre", { motif = "Universal" })
		for _, y in { 5.2, 14, 20 } do
			bloc(m, "Bague", V3(4.4, 0.8, 4.4), cf * CF.new(x, y, 0), "PierreClaire", { motif = "Studs", solide = false })
		end
		bloc(m, "Banniere", V3(2.6, 7.4, 0.3), cf * CF.new(x, 9.6, 2.05), "Rouge", { motif = "Lisse", solide = false })
		bloc(m, "Galon", V3(2.8, 0.7, 0.4), cf * CF.new(x, 6.6, 2.1), "Jaune", { motif = "Lisse", solide = false })
		bloc(m, "Corbeau", V3(2.6, 1.6, 3), cf * CF.new(c * 10.9, H - 0.75, 0), "PierreSombre", { motif = "Weld" })
	end
	bloc(m, "Linteau", V3(35, 2.8, 4.8), cf * CF.new(0, H + 1.4, 0), "PierreClaire", { motif = "Weld" })
	bloc(m, "Fronton1", V3(25, 1.6, 4), cf * CF.new(0, H + 3.55, 0), "Pierre", { motif = "Studs" })
	bloc(m, "Fronton2", V3(13, 1.4, 3.4), cf * CF.new(0, H + 5, 0), "PierreClaire", { motif = "Studs" })
	local titre = bloc(m, "Titre", V3(20, 2, 0.4), cf * CF.new(0, H + 1.4, 2.5) * angle(180), "Encre", { motif = "Lisse", solide = false })
	Pieces.texte(titre, "ÎLES DU PHARE", "Blanc")

	local d = Pieces.modele(parent, "Belvedere", true)
	local allee = Pieces.modele(parent, "AlleeArrivee", true)
	Q.banc(d, CF.new(-20, 16, 160) * angle(-90))
	Q.banc(d, CF.new(20, 16, 160) * angle(90))
	for _, x in { -11, 11 } do
		Q.lanterne(d, x, 16, 146, "Rouge", true)
		Q.lanterne(allee, x, 8, 108, "Rouge", true)
		Q.lanterne(allee, x, 8, 84, "Rouge")
		Q.lanterne(allee, x, 8, 60, "Rouge", true)
	end
	Q.barriere(d, -18, 174, 18, 174, 16, "BoisSombre", "BoisClair")
end

-- PLACE CENTRALE -------------------------------------------------------------

function Q.Place(parent)
	local f = Pieces.modele(parent, "Fontaine", true)
	local cf = CF.new(0, 8, 0)
	octogone(f, "Bassin", cf * CF.new(0, 0.6, 0), 24, 1.2, "Pierre", "Weld")
	octogone(f, "Margelle", cf * CF.new(0, 1.5, 0), 22.6, 0.7, "PierreClaire", "Studs")
	octogone(f, "EauBassin", cf * CF.new(0, 1.7, 0), 20, 0.5, "Eau", "Lisse")
	octogone(f, "Pied", cf * CF.new(0, 2.8, 0), 7, 2.4, "PierreSombre", "Weld")
	octogone(f, "Vasque", cf * CF.new(0, 4.5, 0), 11, 1.2, "PierreClaire", "Studs")
	octogone(f, "EauVasque", cf * CF.new(0, 5.2, 0), 9.4, 0.4, "Eau", "Lisse")
	bloc(f, "Colonne", V3(2.4, 3, 2.4), cf * CF.new(0, 6.8, 0), "Pierre", { motif = "Weld" })
	-- la fontaine porte un petit phare : rappel du but à atteindre
	bloc(f, "MiniPhare", V3(1.8, 1.4, 1.8), cf * CF.new(0, 9, 0), "Rouge", { motif = "Weld" })
	bloc(f, "MiniPhare", V3(1.6, 1.2, 1.6), cf * CF.new(0, 10.3, 0), "Blanc", { motif = "Weld" })
	bloc(f, "MiniFeu", V3(1.2, 1, 1.2), cf * CF.new(0, 11.4, 0), "Lumiere", { neon = true })
	bloc(f, "MiniToit", V3(2, 0.6, 2), cf * CF.new(0, 12.2, 0), "Rouge", { motif = "Weld" })
	for i = 0, 3 do
		bloc(f, "Jet", V3(1.4, 3.2, 0.5), cf * angle(i * 90) * CF.new(0, 3.6, -5.7), "Eau", { transparence = 0.25, solide = false, motif = "Lisse" })
	end

	local boutiques = Pieces.dossier(parent, "Boutiques")
	local liste = {
		{ 30, "Outils", "Bleu" }, { 60, "Graines", "Turquoise" }, { -30, "Cadeaux", "Rose" }, { -60, "Potions", "Orange" },
	}
	for _, b in liste do
		-- angle mesuré depuis le sud ; chaque étal regarde la fontaine
		local cfB = CF.new(0, 8, 0) * angle(b[1]) * CF.new(0, 0, 36)
		Q.etal(boutiques, cfB, b[2], b[3])
	end

	-- Nord : balustrade basse et bancs, vue libre sur la cascade et le phare
	local n = Pieces.modele(parent, "TerrasseNord", true)
	for _, x in { -14, 14 } do
		Q.banc(n, CF.new(x, 8, -42) * angle(0))
		Q.lanterne(n, x + math.sign(x) * 6, 8, -40, "Jaune", true)
	end
	Q.barriere(n, -22, -62, 22, -62, 8, "PierreSombre", "PierreClaire")

	-- Panneau d'orientation : une flèche par quartier, à la couleur du quartier
	local g = Pieces.modele(parent, "Orientation", true)
	for _, d in {
		{ -29, 9, "PARCELLES", "Jaune", 90 }, { 29, 9, "PORT", "Bleu", -90 },
		{ -23, -31, "FORÊT", "HerbeForet", 45 }, { 23, -31, "RUINES", "Cristal", -45 },
	} do
		local x, z, nom, c, a = d[1], d[2], d[3], d[4], d[5]
		local base = CF.new(x, 8, z)
		bloc(g, "Poteau", V3(0.9, 7, 0.9), base * CF.new(0, 3.5, 0), "BoisSombre", { motif = "Weld", solide = true })
		-- `a` : direction indiquée (0 = nord, 90 = ouest) ; le texte se lit depuis la fontaine
		local pl = base * angle(a) * CF.new(0, 6.2, 0.6) * angle(180)
		local t = bloc(g, "Planche", V3(7, 1.9, 0.4), pl, c, { motif = "Weld", solide = false })
		Pieces.texte(t, nom, "Blanc")
		bloc(g, "Pointe", V3(1.3, 1.3, 0.36), pl * CF.new(0, 1.2, 0) * CF.Angles(0, 0, math.rad(45)), c, { motif = "Lisse", solide = false })
	end
end

-- PARCELLES ------------------------------------------------------------------

function Q.Parcelles(parent)
	local t = Config.Parcelles.taille
	local demi = t / 2
	for i, c in Config.Parcelles.centres do
		local m = Pieces.modele(parent, "Parcelle_" .. i, true)
		local x, z = c[1], c[2]
		local vers = if z > 0 then -1 else 1 -- côté allée
		local y = 8
		bloc(m, "Emprise", V3(t - 2, 0.3, t - 2), CF.new(x, y + 0.15, z), "Sable", { motif = "StudsNoGrid", solide = true })
		bloc(m, "Coeur", V3(t - 10, 0.3, t - 10), CF.new(x, y + 0.3, z), "Chemin", { motif = "Studs", solide = true, ombre = false })
		local zA, zF = z + vers * demi, z - vers * demi
		Q.barriere(m, x - demi, zF, x + demi, zF, y, "Bois", "BoisClair")
		Q.barriere(m, x - demi, zF, x - demi, zA, y, "Bois", "BoisClair", true)
		Q.barriere(m, x + demi, zF, x + demi, zA, y, "Bois", "BoisClair", true)
		Q.barriere(m, x - demi, zA, x - 6, zA, y, "Bois", "BoisClair")
		Q.barriere(m, x + 6, zA, x + demi, zA, y, "Bois", "BoisClair")
		for _, s in { -1, 1 } do
			bloc(m, "Portail", V3(1.6, 9, 1.6), CF.new(x + s * 6.6, y + 4.5, zA + vers * 0.2), "BoisSombre", { motif = "Weld", solide = true })
		end
		local e = bloc(m, "Enseigne", V3(15, 2.6, 0.8), CF.new(x, y + 9, zA + vers * 0.3) * angle(if vers == -1 then 0 else 180), "Jaune", { motif = "Weld", solide = true })
		Pieces.texte(e, "PARCELLE " .. i, "Encre")
		m:SetAttribute("Numero", i)
	end
	local l = Pieces.modele(parent, "LanternesAllee", true)
	local l2 = Pieces.modele(parent, "LanternesAlleeOuest", true)
	for i, x in { -72, -116, -160, -200 } do
		Q.lanterne(if i <= 2 then l else l2, x, 8, 10, "Jaune", i % 2 == 0)
		Q.lanterne(if i <= 2 then l else l2, x, 8, -10, "Jaune", i % 2 == 1)
	end
	Q.moulin(parent)
end

-- Moulin : repère du bout de l'allée. Il donne une raison d'aller jusqu'au fond.
function Q.moulin(parent)
	local r = Config.Reperes.Moulin
	local m = Pieces.modele(parent, "Moulin", true)
	local cf = CF.new(r.x, r.sol, r.z)
	octogone(m, "Socle", cf * CF.new(0, 1, 0), 18, 2, "PierreSombre", "Weld")
	for i = 0, 4 do
		octogone(m, "Tour", cf * CF.new(0, 2 + (i + 0.5) * 5, 0), 15 - i * 1.4, 5, if i % 2 == 0 then "Blanc" else "PierreClaire")
	end
	for i, l in { 12, 9.4, 6.6, 3.6 } do
		octogone(m, "Toit", cf * CF.new(0, 27 + (i - 0.5) * 1.8, 0), l, 1.8, "Orange", "Studs")
	end
	-- porte encadrée (face est, vers l'allée)
	local f = cf * angle(-90) -- local -Z = est
	bloc(m, "Porte", V3(4, 7, 0.6), f * CF.new(0, 5.4, -7.4), "Bois", { motif = "Weld", solide = true })
	for _, x in { -2.4, 2.4 } do
		bloc(m, "Montant", V3(0.9, 8, 1), f * CF.new(x, 5.9, -7.5), "BoisSombre", { motif = "Weld", solide = true })
	end
	bloc(m, "Linteau", V3(5.8, 1, 1.2), f * CF.new(0, 9.3, -7.5), "BoisSombre", { motif = "Weld", solide = true })
	bloc(m, "Perron", V3(6, 1, 3), f * CF.new(0, 0.5, -10.4), "PierreClaire", { motif = "Studs", solide = true })
	bloc(m, "Fenetre", V3(2.4, 3, 0.6), f * CF.new(0, 15, -6.1), "Bleu", { motif = "Lisse", solide = false })
	bloc(m, "Appui", V3(3.4, 0.5, 1.2), f * CF.new(0, 13.3, -6.2), "BoisSombre", { motif = "Lisse", solide = false })
	-- ailes : modèle séparé, hors SLIM, pour pouvoir les animer plus tard
	local a = Pieces.modele(parent, "Moulin_Ailes")
	local axe = f * CF.new(0, 25, -8)
	bloc(m, "Arbre", V3(1.6, 1.6, 4.5), f * CF.new(0, 25, -5.4), "BoisSombre", { motif = "Weld" })
	bloc(a, "Moyeu", V3(2.6, 2.6, 1.4), axe * CF.new(0, 0, -0.2), "Rouge", { motif = "Weld" })
	for i = 0, 3 do
		local b = axe * CF.Angles(0, 0, math.rad(i * 90 + 15))
		bloc(a, "Bras", V3(0.8, 14, 0.6), b * CF.new(0, 7.4, 0), "BoisSombre", { motif = "Weld", solide = false })
		bloc(a, "Voile", V3(3.4, 10.4, 0.3), b * CF.new(1.9, 8.6, 0.05), if i % 2 == 0 then "Blanc" else "Rouge", { motif = "Studs", solide = false })
	end
end

-- PORT -----------------------------------------------------------------------

function Q.jetee(parent, nom: string, x0: number, x1: number, z: number, l: number)
	local m = Pieces.modele(parent, "Jetee_" .. nom, true)
	local n = math.round((x1 - x0) / 6)
	for i = 1, n do
		local pas = (x1 - x0) / n
		bloc(m, "Planche", V3(pas - 0.02, 0.8, l), CF.new(x0 + (i - 0.5) * pas, 4 - 0.36 + (i % 2) * 0.05, z), if i % 2 == 0 then "Quai" else "QuaiB", { motif = "StudsNoGrid" })
	end
	for i = 0, math.floor((x1 - x0) / 10) do
		for _, s in { -1, 1 } do
			bloc(m, "Pieu", V3(1.4, 9.4, 1.4), CF.new(x0 + 2 + i * 10, 1.2, z + s * (l / 2 + 0.5)), "BoisSombre", { motif = "Weld" })
		end
	end
end

function Q.Port(parent)
	-- Halle : grand volume, trois arches ouvertes sur le quai
	local m = Pieces.modele(parent, "Halle", true)
	local cf = CF.new(122, 4, -34) * angle(180) -- local -Z = sud (vers le quai)
	bloc(m, "Dalle", V3(26, 0.5, 26), cf * CF.new(0, 0.25, 0), "Pierre", { motif = "Studs" })
	bloc(m, "MurFond", V3(26, 12.2, 1), cf * CF.new(0, 6.6, 12.4), "Blanc", {})
	for _, s in { -1, 1 } do
		bloc(m, "MurCote", V3(1, 12, 24), cf * CF.new(s * 12.3, 6.5, 0.1), "Blanc", {})
		for i = 0, 2 do
			local z = -8 + i * 8
			bloc(m, "CadreFenetre", V3(1.6, 4.4, 4.4), cf * CF.new(s * 12.4, 7, z), "BoisSombre", { motif = "Weld", solide = false })
			bloc(m, "Vitre", V3(1.8, 3.2, 3.2), cf * CF.new(s * 12.4, 7, z), "Bleu", { motif = "Lisse", solide = false })
		end
	end
	for i = 0, 3 do
		bloc(m, "Pilier", V3(1.8, 12, 1.8), cf * CF.new(-12 + i * 8, 6.5, -12), "BoisSombre", { motif = "Weld" })
	end
	bloc(m, "Poutre", V3(27.4, 2, 2.2), cf * CF.new(0, 13.4, -12), "BoisSombre", { motif = "Weld" })
	for i = 0, 5 do -- toit à gradins
		bloc(m, "Toit", V3(30 - i * 4.6, 1.5, 30 - i * 0.2), cf * CF.new(0, 14.9 + i * 1.4, 0), if i % 2 == 0 then "Bleu" else Pieces.teinte("Bleu", -0.12), { motif = "Studs" })
	end
	local e = bloc(m, "Enseigne", V3(12, 2.4, 0.6), cf * CF.new(0, 13.5, -13.5), "Jaune", { motif = "Weld", solide = false })
	Pieces.texte(e, "HALLE DU PORT", "Encre")
	for i = 0, 2 do
		Q.caisse(m, cf * CF.new(-8 + i * 3.6, 0.5, 9) * angle((i % 2) * 15), 3, if i == 1 then "BoisClair" else "Bois")
	end
	Q.caisse(m, cf * CF.new(-6.2, 3.7, 9), 2.6, "BoisClair")
	Q.tonneau(m, cf * CF.new(6, 0.5, 9.4))
	Q.tonneau(m, cf * CF.new(9, 0.5, 8.4))

	Q.jetee(parent, "Nord", 172, 206, -12, 12)
	Q.jetee(parent, "Sud", 172, 232, 52, 12)

	-- Voilier : repère du quartier, visible depuis la place
	local r = Config.Reperes.Voilier
	local v = Pieces.modele(parent, "Voilier", true)
	local b = CF.new(r.x, 0, r.z)
	for i, d in { { 12, 32, 0.4 }, { 14, 38, 2.4 }, { 15, 42, 4.4 } } do
		bloc(v, "Coque", V3(d[1], 2, d[2]), b * CF.new(0, d[3], 0), if i == 2 then "Blanc" else "Bois", { motif = "Weld" })
		bloc(v, "Proue", V3(d[1] * 0.6, 2 - 0.02, 5), b * CF.new(0, d[3], -d[2] / 2 - 2.2), if i == 2 then "Blanc" else "Bois", { motif = "Weld" })
	end
	bloc(v, "Pont", V3(13.4, 0.4, 40), b * CF.new(0, 5.5, 0), "BoisClair", { motif = "StudsNoGrid" })
	for _, s in { -1, 1 } do
		bloc(v, "Bastingage", V3(0.8, 2, 41), b * CF.new(s * 7.2, 6.2, 0), "BoisSombre", { motif = "Weld" })
	end
	bloc(v, "Chateau", V3(12, 6, 9), b * CF.new(0, 8.6, 14), "Blanc", {})
	bloc(v, "ToitChateau", V3(13.2, 0.8, 10.2), b * CF.new(0, 11.9, 14), "Rouge", { motif = "Studs" })
	for _, x in { -3.4, 3.4 } do
		bloc(v, "Hublot", V3(2, 2, 0.5), b * CF.new(x, 8.8, 9.4), "Bleu", { motif = "Lisse", solide = false })
	end
	bloc(v, "Mat", V3(1.6, 40, 1.6), b * CF.new(0, 25, -3), "BoisSombre", { motif = "Weld" })
	bloc(v, "Vergue", V3(20, 1, 1), b * CF.new(0, 38, -3.4), "BoisSombre", { motif = "Weld" })
	bloc(v, "Vergue", V3(24, 1, 1), b * CF.new(0, 17, -3.4), "BoisSombre", { motif = "Weld" })
	for i = 0, 4 do
		bloc(v, "Voile", V3(22 - i * 0.8, 4.2, 0.6), b * CF.new(0, 19.6 + i * 4.1, -4.2 - ({ 0, 0.5, 0.8, 0.5, 0 })[i + 1]), if i % 2 == 0 then "Blanc" else "Rouge", { motif = "Studs", solide = false })
	end
	bloc(v, "Pavillon", V3(0.3, 2.6, 6), b * CF.new(0, 43.4, 0.4), "Jaune", { motif = "Lisse", solide = false })
	bloc(v, "Passerelle", V3(4, 0.5, 13), b * CF.new(-1, 5, 25.4) * CF.Angles(math.rad(5), 0, 0), "BoisClair", { motif = "Weld" })

	-- vie du quai
	local d = Pieces.modele(parent, "QuaiDecor", true)
	local dn = Pieces.modele(parent, "QuaiDecorNord", true)
	for _, c in { { 158, 30, 4 }, { 162.6, 31, 3 }, { 159, 35.4, 3 } } do
		Q.caisse(d, CF.new(c[1], 4, c[2]) * angle(c[3] % 2 * 15), c[3], if c[3] == 4 then "Bois" else "BoisClair")
	end
	Q.tonneau(d, CF.new(164, 4, 26))
	Q.tonneau(d, CF.new(167, 4, 27.6))
	for _, z in { -46, -26, 6, 34, 62 } do
		Q.lanterne(if z < 0 then dn else d, 171, 4, z, "Bleu", z ~= 6)
	end
	local d2 = Pieces.modele(parent, "QuaiDecorOuest", true)
	for _, z in { -12, 12 } do
		Q.lanterne(d2, 122, 4, z, "Bleu", true)
		Q.lanterne(d2, 80, 8, z * 0.9, "Bleu", z > 0)
	end
	Q.banc(d2, CF.new(130, 4, 20) * angle(-90))
	Q.etal(parent, CF.new(150, 4, -44) * angle(180), "Poissons", "Bleu")
	local s = Pieces.modele(parent, "Sechoir", true) -- filets qui sèchent, face au large
	for _, x in { -5, 5 } do
		bloc(s, "Poteau", V3(1, 6, 1), CF.new(142 + x, 7, 46), "BoisSombre", { motif = "Weld", solide = true })
	end
	bloc(s, "Barre", V3(11.4, 0.6, 0.6), CF.new(142, 9.5, 46), "Bois", { motif = "Weld", solide = true })
	for i = 0, 3 do
		bloc(s, "Filet", V3(2.2, 4 - (i % 2) * 0.8, 0.2), CF.new(138.4 + i * 2.4, 7.6 + (i % 2) * 0.4, 46), if i % 2 == 0 then "Turquoise" else "Ecume", { motif = "Weld", solide = false })
	end
	for i, c in { { 136, 38 }, { 139.4, 39 }, { 146, 40 } } do
		Q.tonneau(s, CF.new(c[1], 4, c[2]) * angle(i * 15))
	end
	for i, z in { -36, 26, 40 } do -- bittes d'amarrage
		s = Pieces.modele(parent, "Bitte_" .. i, true)
		bloc(s, "Bitte", V3(1.4, 1.8, 1.4), CF.new(170, 4.9, z), "Encre", { motif = "Lisse", solide = true })
		bloc(s, "TeteBitte", V3(2.2, 0.6, 2.2), CF.new(170, 5.9, z), "Encre", { motif = "Lisse", solide = true })
	end
	-- grue de chargement
	local g = Pieces.modele(parent, "Grue", true)
	local gc = CF.new(163, 4, 65)
	bloc(g, "Socle", V3(7, 1.6, 7), gc * CF.new(0, 0.8, 0), "PierreSombre", { motif = "Weld" })
	bloc(g, "Fut", V3(2.4, 18, 2.4), gc * CF.new(0, 10.4, 0), "Bois", { motif = "Weld" })
	bloc(g, "Fleche", V3(20, 1.6, 1.8), gc * CF.new(5, 19, 0), "BoisClair", { motif = "Weld" })
	bloc(g, "Tirant", V3(10, 0.9, 0.9), gc * CF.new(3.6, 15.8, 0) * CF.Angles(0, 0, math.rad(30)), "BoisSombre", { motif = "Weld", solide = false })
	bloc(g, "Corde", V3(0.4, 8, 0.4), gc * CF.new(13.6, 14.4, 0), "Encre", { motif = "Lisse", solide = false })
	Q.caisse(g, gc * CF.new(13.6, 7.4, 0) * angle(15), 3, "Orange")
end

-- FORÊT ----------------------------------------------------------------------

function Q.Foret(parent)
	local r = Config.Reperes.PinGeant
	local m = Pieces.modele(parent, "PinGeant", true)
	local cf = CF.new(r.x, r.sol, r.z)
	octogone(m, "Tronc", cf * CF.new(0, 9, 0), 9, 18, "BoisSombre", "Weld")
	for i = 0, 5 do
		bloc(m, "Racine", V3(2.6, 3.4, 7), cf * angle(i * 60 + 15) * CF.new(0, 1.2, -5.4) * CF.Angles(math.rad(-30), 0, 0), "BoisSombre", { motif = "Weld" })
	end
	-- porte lumineuse : un petit secret au pied de l'arbre
	local f = cf * angle(-90)
	bloc(m, "Porte", V3(3.6, 6, 0.6), f * CF.new(0, 3, -4.5), "Lumiere", { neon = true, solide = true })
	for _, x in { -2.2, 2.2 } do
		bloc(m, "Montant", V3(0.9, 6.8, 1.2), f * CF.new(x, 3.4, -4.6), "BoisClair", { motif = "Weld" })
	end
	bloc(m, "Linteau", V3(5.6, 1, 1.4), f * CF.new(0, 7, -4.6), "BoisClair", { motif = "Weld" })
	for i, l in { 30, 25, 26, 20.6, 21.4, 15.6, 16, 10, 5 } do
		bloc(m, "Etage", V3(l, 4.2, l), cf * CF.new(0, 16 + (i - 0.5) * 4, 0) * angle((i % 2) * 15), if i % 2 == 0 then "HerbeForet" else "HerbeForetB", { ombre = true })
	end

	local c = Pieces.modele(parent, "Campement", true)
	local k = CF.new(-112, 12, -126)
	for i = 0, 5 do
		bloc(c, "Pierre", V3(1.4, 0.9, 1.1), k * angle(i * 60) * CF.new(0, 0.45, -2.6), "Pierre", { motif = "Lisse", solide = false, ombre = false })
	end
	for i = 0, 2 do
		bloc(c, "Buche", V3(0.8, 0.8, 3.6), k * angle(i * 60) * CF.new(0, 0.5 + i * 0.25, 0), "BoisSombre", { motif = "Weld", solide = false, ombre = false })
	end
	local feu = bloc(c, "Flamme", V3(1.4, 2.2, 1.4), k * CF.new(0, 2, 0) * angle(45), "Orange", { neon = true, solide = false })
	bloc(c, "Flamme", V3(0.8, 1.4, 0.8), k * CF.new(0, 3.2, 0), "Jaune", { neon = true, solide = false })
	Pieces.lumiere(feu, "Orange", 24, 1.4)
	for _, a in { 60, 180, 300 } do
		bloc(c, "Rondin", V3(7, 1.6, 1.8), k * angle(a) * CF.new(0, 0.8, -7), "Bois", { motif = "Weld", solide = true })
	end
	for i, p in { { -68, 8, -72 }, { -80, 8, -111 }, { -126, 12, -91 }, { -148, 12, -138 }, { -132, 20, -170 }, { -104, 20, -171 } } do
		local s = Pieces.modele(parent, "Guide_" .. i, true)
		Q.lanterne(s, p[1], p[2], p[3], "HerbeForet", true)
	end
end

-- RUINES ---------------------------------------------------------------------

function Q.Ruines(parent)
	local r = Config.Reperes.Arche
	local m = Pieces.modele(parent, "GrandeArche", true)
	local cf = CF.new(r.x, r.sol, r.z) * angle(90)
	for _, s in { -1, 1 } do
		for i = 0, 4 do
			local l = 7 - i * 0.5
			bloc(m, "Pile", V3(l, 5, l), cf * CF.new(s * 11, (i + 0.5) * 5, 0), if i % 2 == 0 then "Pierre" else "PierreSombre", {})
		end
		bloc(m, "Epaule", V3(5, 3.4, 5.4), cf * CF.new(s * 7.4, 23.6, 0), "PierreSombre", { motif = "Weld" })
	end
	bloc(m, "Cle", V3(30, 4.4, 6.4), cf * CF.new(0, 27, 0), "Pierre", {})
	bloc(m, "Attique", V3(19, 3, 5.4), cf * CF.new(-4.4, 30.6, 0), "PierreClaire", { motif = "Studs" })
	bloc(m, "Attique2", V3(9, 2.6, 4.4), cf * CF.new(-8, 33.3, 0), "Pierre", { motif = "Studs" })
	bloc(m, "Mousse", V3(8, 0.8, 6.8), cf * CF.new(9, 29.3, 0), "HerbeRuines", { motif = "Studs", solide = false })
	-- cristal suspendu : l'accent lumineux du quartier (il flotte volontairement)
	local g = bloc(m, "Cristal", V3(4, 7, 4), cf * CF.new(0, 14, 0) * angle(45), "Cristal", { neon = true, solide = false })
	bloc(m, "CristalHaut", V3(2.4, 2.6, 2.4), cf * CF.new(0, 18.6, 0) * angle(45), "Cristal", { neon = true, solide = false })
	bloc(m, "CristalBas", V3(2.4, 2.6, 2.4), cf * CF.new(0, 9.4, 0) * angle(45), "Cristal", { neon = true, solide = false })
	Pieces.lumiere(g, "Cristal", 40, 1.6)
	octogone(m, "Socle", cf * CF.new(0, 0.5, 0), 12, 1, "PierreClaire", "Studs")

	-- colonnes : hauteurs inégales, jamais de symétrie parfaite
	local col = Pieces.modele(parent, "Colonnade", true)
	for i, c in { { 110, -126, 14 }, { 116, -140, 6 }, { 110, -154, 11 }, { 152, -106, 8 }, { 166, -106, 15 } } do
		local k = CF.new(c[1], 12, c[2])
		bloc(col, "Base", V3(5, 1.2, 5), k * CF.new(0, 0.6, 0), "PierreSombre", { motif = "Weld" })
		bloc(col, "Fut", V3(3.2, c[3], 3.2), k * CF.new(0, 1.2 + c[3] / 2, 0), if i % 2 == 0 then "Pierre" else "PierreClaire", { motif = "Weld" })
		if c[3] > 10 then
			bloc(col, "Chapiteau", V3(4.6, 1.4, 4.6), k * CF.new(0, 1.9 + c[3], 0), "PierreSombre", { motif = "Studs" })
		else
			bloc(col, "Eboulis", V3(3, 2.6, 5), k * CF.new(4.6, 1.3, 3) * angle(30), "Pierre", { motif = "Weld" })
		end
	end
	local mur = Pieces.modele(parent, "MurEffondre", true)
	for i, h in { 10, 8, 9, 5, 3 } do
		bloc(mur, "Pan", V3(5.96, h, 3), CF.new(88 + i * 6, 20 + h / 2, -197 - (i % 2) * 0.4), if i % 2 == 0 then "Pierre" else "PierreSombre", {})
	end
	local h = Pieces.hasard(31)
	for i, p in { { 98, 12, -140, 1 }, { 148, 12, -152, 1.3 }, { 172, 12, -120, 0.9 }, { 146, 20, -176, 1.2 } } do
		Nature.cristal(Pieces.modele(parent, "Cristal_" .. i, true), CF.new(p[1], p[2], p[3]), h, p[4])
	end
	for i, p in { { 70, 8, -66 }, { 72, 8, -100 }, { 126, 12, -98 }, { 145, 12, -146 }, { 126, 20, -172 }, { 100, 20, -174 } } do
		local s = Pieces.modele(parent, "Guide_" .. i, true)
		Q.lanterne(s, p[1], p[2], p[3], "Cristal", true)
	end
end

-- PHARE ----------------------------------------------------------------------

function Q.Phare(parent)
	local r = Config.Reperes.Phare
	local cf = CF.new(r.x, r.sol, r.z)
	local bas = Pieces.modele(parent, "Phare_Base", true)
	octogone(bas, "Socle", cf * CF.new(0, 1, 0), 34, 2, "PierreSombre", "Weld")
	octogone(bas, "Socle2", cf * CF.new(0, 2.6, 0), 29, 1.2, "PierreClaire", "Studs")
	for i = 1, 2 do
		bloc(bas, "Marche", V3(12, i, 1.8), cf * CF.new(0, i / 2, 17 + (3 - i) * 1.8 - 0.9), if i == 1 then "PierreClaire" else "Pierre", { motif = "Studs", solide = true })
	end
	local m = Pieces.modele(parent, "Phare_Tour", true)
	local y = 3.2
	for i = 0, 5 do
		local l = 22 - i * 1.6
		octogone(m, "Tour", cf * CF.new(0, y + 4.5, 0), l, 9, if i % 2 == 0 then "Blanc" else "Rouge")
		octogone(m, "Bague", cf * CF.new(0, y + 9, 0), l + 0.8, 0.8, "PierreClaire", "Weld")
		y += 9
	end
	-- porte sud, encadrée
	local f = cf * angle(180)
	bloc(m, "Porte", V3(5, 7.6, 0.8), f * CF.new(0, 7, -11.1), "Bois", { motif = "Weld" })
	for _, x in { -3, 3 } do
		bloc(m, "Montant", V3(1.2, 8.8, 1.4), f * CF.new(x, 7.6, -11.2), "PierreSombre", { motif = "Weld" })
	end
	bloc(m, "Linteau", V3(7.8, 1.2, 1.6), f * CF.new(0, 11.7, -11.2), "PierreSombre", { motif = "Weld" })
	bloc(m, "Poignee", V3(0.4, 0.9, 0.4), f * CF.new(1.6, 6.6, -11.7), "Jaune", { motif = "Lisse", solide = false })
	for i, yy in { 20, 29, 38, 47 } do
		local dz = -(22 - math.floor((yy - 3.2) / 9) * 1.6) / 2
		bloc(m, "CadreFenetre", V3(3.8, 4.6, 0.8), f * CF.new(0, yy, dz), "PierreSombre", { motif = "Weld", solide = false })
		bloc(m, "Fenetre", V3(2.4, 3.2, 1), f * CF.new(0, yy, dz), if i % 2 == 0 then "Lumiere" else "Bleu", { motif = "Lisse", solide = false })
	end
	-- galerie et lanterne
	m = Pieces.modele(parent, "Phare_Lanterne", true)
	octogone(m, "Galerie", cf * CF.new(0, y + 1.1, 0), 22, 1.4, "PierreSombre", "Studs")
	for i = 0, 3 do
		bloc(m, "Rambarde", V3(14.6, 0.7, 0.7), cf * angle(i * 90) * CF.new(0, y + 5, -10.4), "Blanc", { motif = "Weld", solide = false })
		for _, x in { -7, 0, 7 } do
			bloc(m, "Balustre", V3(0.8, 3.6, 0.8), cf * angle(i * 90) * CF.new(x, y + 3.4, -10.4), "Blanc", { motif = "Weld", solide = false })
		end
	end
	local feu = bloc(m, "Feu", V3(8, 7, 8), cf * CF.new(0, y + 5.3, 0), "Lumiere", { neon = true })
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			bloc(m, "Montant", V3(1.2, 7.6, 1.2), cf * CF.new(sx * 4.6, y + 5.4, sz * 4.6), "Encre", { motif = "Weld" })
		end
	end
	for i, l in { 14, 10.6, 7, 3.4 } do
		octogone(m, "Toit", cf * CF.new(0, y + 8.6 + (i - 0.5) * 2, 0), l, 2, "Rouge", "Studs")
	end
	bloc(m, "Fleche", V3(1, 5, 1), cf * CF.new(0, y + 19, 0), "Jaune", { motif = "Lisse", solide = false })
	Pieces.lumiere(feu, "Lumiere", 60, 2)

	-- maison du gardien : volume en L, elle donne l'échelle humaine au phare
	local g = Pieces.modele(parent, "MaisonGardien", true)
	local k = CF.new(-40, 28, -196) * angle(-90) -- façade vers l'est
	bloc(g, "Dalle", V3(18, 0.8, 14), k * CF.new(0, 0.4, 0), "PierreSombre", { motif = "Studs" })
	bloc(g, "Corps", V3(16, 9, 12), k * CF.new(0, 5.3, 0), "Blanc", {})
	bloc(g, "Aile", V3(7, 7, 7), k * CF.new(4.2, 4.3, -8.6), "Blanc", {})
	bloc(g, "Bandeau", V3(16.6, 0.8, 12.6), k * CF.new(0, 9.4, 0), "BoisSombre", { motif = "Weld", solide = false })
	for i = 0, 4 do
		bloc(g, "Toit", V3(19 - i * 0.2, 1.2, 15 - i * 3), k * CF.new(0, 10.4 + i * 1.15, 0), if i % 2 == 0 then "Turquoise" else Pieces.teinte("Turquoise", -0.12), { motif = "Studs" })
	end
	for i = 0, 2 do
		bloc(g, "ToitAile", V3(9 - i * 2.6, 1.1, 9 - i * 0.2), k * CF.new(4.5, 8.4 + i * 1.05, -8.2), Pieces.teinte("Turquoise", -0.06), { motif = "Studs" })
	end
	bloc(g, "Cheminee", V3(2, 6, 2), k * CF.new(-5, 14.6, 2.4), "Pierre", { motif = "Weld" })
	bloc(g, "Porte", V3(4, 7, 0.6), k * CF.new(-3.4, 4.3, -6.1), "Bois", { motif = "Weld" })
	for _, x in { -5.8, -1 } do
		bloc(g, "Montant", V3(0.9, 7.8, 1), k * CF.new(x, 4.7, -6.2), "BoisSombre", { motif = "Weld" })
	end
	bloc(g, "Linteau", V3(6.2, 0.9, 1.2), k * CF.new(-3.4, 8.3, -6.3), "BoisSombre", { motif = "Weld", solide = false })
	bloc(g, "CadreFenetre", V3(3.8, 3.8, 0.8), k * CF.new(4.5, 4.8, -12.1), "BoisSombre", { motif = "Weld", solide = false })
	bloc(g, "Fenetre", V3(2.6, 2.6, 1), k * CF.new(4.5, 4.8, -12.1), "Lumiere", { motif = "Lisse", solide = false })
	Q.banc(g, k * CF.new(-3.4, 0, -14))

	local d = Pieces.modele(parent, "Esplanade", true)
	for _, x in { -22, 22 } do
		Q.lanterne(d, x, 28, -160, "Rouge", true)
	end
	-- source : l'eau sort d'un chaos de rochers
	local hs = Pieces.hasard(5)
	for _, p in { { -6, -138, 1.5 }, { 0, -139, 2 }, { 6.4, -138, 1.4 } } do
		Nature.rocher(d, CF.new(p[1], 28, p[2]), hs, { "Pierre", "PierreSombre", "PierreClaire" }, p[3])
	end
	bloc(d, "Filet", V3(4, 2.6, 0.6), CF.new(0, 27.4, -135.6), "Ecume", { motif = "Lisse", solide = false })
	-- garde-corps au-dessus de la cascade : point de vue sur toute l'île
	Q.barriere(d, -26, -112, -11, -112, 28, "PierreSombre", "PierreClaire")
	Q.barriere(d, 11, -112, 26, -112, 28, "PierreSombre", "PierreClaire")
	Q.banc(d, CF.new(-18, 28, -118) * angle(180))
	Q.banc(d, CF.new(18, 28, -118) * angle(180))
end

-- CRIQUE CACHÉE --------------------------------------------------------------

function Q.Crique(parent)
	local h = Pieces.hasard(77)
	local m = Pieces.modele(parent, "Crique", true)
	-- coffre : l'emplacement de la récompense
	local k = CF.new(-150, 2, 150) * angle(45)
	bloc(m, "Coffre", V3(4, 2, 2.8), k * CF.new(0, 1, 0), "Bois", { motif = "Weld" })
	bloc(m, "Couvercle", V3(4.2, 1.2, 3), k * CF.new(0, 2.5, 0), "BoisClair", { motif = "Weld" })
	for _, x in { -1.5, 1.5 } do
		bloc(m, "Ferrure", V3(0.4, 3.2, 3.2), k * CF.new(x, 1.62, 0), "Jaune", { motif = "Lisse", solide = false })
	end
	bloc(m, "Serrure", V3(0.8, 0.9, 0.3), k * CF.new(0, 2, -1.6), "Jaune", { neon = true, solide = false })
	-- barque échouée
	local b = CF.new(-128, 2, 164) * angle(30)
	bloc(m, "Coque", V3(4, 1.2, 10), b * CF.new(0, 0.6, 0), "Turquoise", { motif = "Weld" })
	for _, s in { -1, 1 } do
		bloc(m, "Bord", V3(0.6, 1.6, 10.6), b * CF.new(s * 2.1, 1.5, 0), "Blanc", { motif = "Weld" })
	end
	bloc(m, "Nez", V3(3, 2, 1.6), b * CF.new(0, 1.2, -5.6), "Blanc", { motif = "Weld" })
	bloc(m, "Banc", V3(3.8, 0.4, 1.2), b * CF.new(0, 1.7, 1), "BoisClair", { motif = "Lisse" })
	for _, p in { { -166, 144 }, { -158, 162 }, { -140, 172 }, { -118, 150 }, { -170, 130 } } do
		Nature.palmier(m, CF.new(p[1], 2, p[2]), h)
	end
	Q.lanterne(m, -128, 2, 134, "Turquoise", true)
end

-- FUTUR PONT ET HORIZON ------------------------------------------------------
-- Un pont interrompu et trois îlots : la promesse d'un ailleurs, et l'emplacement des extensions.

function Q.Extension(parent)
	local m = Pieces.modele(parent, "PontInterrompu", true)
	local cf = CF.new(154, 12, 128) * angle(-90) -- local -Z = est
	for i = 0, 3 do
		bloc(m, "Tablier", V3(10 + (i % 2) * 0.1, 1, 6.1), cf * CF.new(0, -0.43 + (i % 2) * 0.05, -3 - i * 6), if i % 2 == 0 then "BoisClair" else "Bois", { motif = "StudsNoGrid" })
	end
	for i = 0, 2 do
		for _, s in { -1, 1 } do
			bloc(m, "Pieu", V3(1.6, 22, 1.6), cf * CF.new(s * 5.6, -7, -2 - i * 9), "BoisSombre", { motif = "Weld" })
		end
	end
	for _, s in { -1, 1 } do
		bloc(m, "MainCourante", V3(0.7, 0.7, 24), cf * CF.new(s * 5.6, 3, -11), "Bois", { motif = "Weld" })
	end
	-- barrière de fin : on comprend que c'est fermé sans mur invisible
	for i = 0, 1 do
		bloc(m, "Barrage", V3(12, 1.2, 0.8), cf * CF.new(0, 1.4 + i * 1.8, -20), if i == 0 then "Rouge" else "Blanc", { motif = "Weld" })
	end
	local e = bloc(m, "Panneau", V3(8, 3, 0.6), cf * CF.new(0, 5.2, -19.8) * angle(180), "Jaune", { motif = "Weld", solide = false })
	Pieces.texte(e, "BIENTÔT…", "Encre")
	Q.lanterne(m, 146, 12, 136, "Orange", true)
	Q.lanterne(m, 146, 12, 120, "Orange")
end

local function ilot(parent, nom: string, x: number, z: number, base, tours)
	local m = Pieces.modele(parent, nom, true)
	for _, b in base do
		bloc(m, "Masse", V3(b[1], b[2], b[3]), CF.new(x + b[4], -2 + b[2] / 2, z + b[5]), b[6], { ombre = false })
	end
	for _, t in tours do
		bloc(m, "Relief", V3(t[1], t[2], t[3]), CF.new(x + t[4], t[5], z + t[6]), t[7], { ombre = false, neon = t[8] })
	end
end

function Q.Horizon(parent)
	ilot(parent, "Ilot_Volcan", 390, 170, {
		{ 58, 8, 50, 0, 0, "Sable" }, { 50, 14, 42, 0, 0, "TerreBasse" }, { 40, 26, 34, 0, 0, "TerreMoyenne" }, { 28, 40, 24, 0, 0, "TerreBasse" }, { 18, 52, 16, 0, 0, "TerreMoyenne" },
	}, { { 12, 1.4, 10, 0, 50.2, 0, "Orange", true }, { 4, 20, 1, -4, 39.7, 8.2, "Orange", true }, { 3, 14, 1, 3, 30, 12.2, "Orange", true } })
	ilot(parent, "Ilot_Neige", 330, -270, {
		{ 60, 8, 48, 0, 0, "PierreClaire" }, { 50, 22, 40, 0, 0, "PierreSombre" }, { 36, 42, 30, -4, 0, "Pierre" }, { 22, 54, 20, -6, 0, "PierreSombre" }, { 16, 30, 16, 16, 4, "Pierre" },
	}, { { 24, 3, 22, -6, 52.6, 0, "Blanc" }, { 38, 2.4, 32, -4, 40.6, 0, "Blanc" }, { 18, 2.4, 18, 16, 28.4, 4, "Blanc" }, { 14, 6, 12, -6, 56.6, 0, "Blanc" } })
	ilot(parent, "Ilot_Sakura", -370, 210, {
		{ 58, 8, 52, 0, 0, "Sable" }, { 48, 14, 42, 0, 0, "TerreHaute" }, { 30, 24, 26, 6, 0, "TerreMoyenne" },
	}, {
		{ 49, 2, 43, 0, 12.4, 0, "Rose" }, { 31, 2, 27, 6, 22.6, 0, "RoseB" }, { 5, 18, 5, 6, 32, 0, "Tronc" },
		{ 22, 6, 22, 6, 41, 0, "Rose" }, { 28, 7, 28, 6, 47, 0, "RoseB" }, { 20, 6, 20, 6, 53.2, 0, "Rose" }, { 10, 4, 10, 6, 58, 0, "RoseB" },
		{ 14, 8, 14, -14, 22, 10, "Rose" }, { 3, 6, 3, -14, 16, 10, "Tronc" },
	})
end

return Q
