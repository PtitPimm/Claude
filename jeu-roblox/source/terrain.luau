--!strict
-- TERRAIN : relief en terrasses, falaises, eau, escaliers, ponts, mer.

local Config = require("./config")
local Grille = require("./grille")
local Pieces = require("./pieces")
local V3, CF, bloc = Pieces.V3, Pieces.CF, Pieces.bloc

local Terrain = {}

local SECTEUR = 15 -- cases (60 studs) : chaque modèle reste sous 64 studs
local CHAPE = 1.6 -- épaisseur de la couche visible (herbe, pavés…)
local BAS = -6

local COULEUR = { Sable = "Sable", FondEau = "FondEau", Ecume = "Ecume" }

-- Strates : bornes hautes = hauteur d'un niveau moins l'épaisseur de la chape
local STRATES = {
	{ BAS, 0.4, "TerreBasse" }, { 0.4, 2.4, "TerreBasse" }, { 2.4, 6.4, "TerreMoyenne" },
	{ 6.4, 10.4, "TerreHaute" }, { 10.4, 14.4, "TerreMoyenne" }, { 14.4, 18.4, "TerreHaute" },
	{ 18.4, 22.4, "TerreMoyenne" }, { 22.4, 26.4, "TerreHaute" },
}

local function secteur(ix: number, iz: number): number
	return ((ix - 1) // SECTEUR) * 100 + (iz - 1) // SECTEUR
end

local function dansEscalier(x: number, z: number): boolean
	for _, e in Config.Escaliers do
		local d = Grille.SENS[e.sens]
		local long, lat = (x - e.x) * d[1] + (z - e.z) * d[2], math.abs((x - e.x) * d[2]) + math.abs((z - e.z) * d[1])
		if math.abs(long) < 3 and lat < e.largeur / 2 then return true end
	end
	return false
end

function Terrain.sol(parent)
	local dossier = Pieces.dossier(parent, "Terrain")
	local modeles = {}
	local function modele(s: number)
		if not modeles[s] then
			modeles[s] = Pieces.modele(dossier, string.format("Secteur_%d_%d", s // 100, s % 100), true)
		end
		return modeles[s]
	end
	local cases, C = Grille.cases, Grille.CASE

	-- 1. Chape : la surface sur laquelle on marche
	for _, r in Grille.fusionner(function(ix, iz)
		local c = cases[ix][iz]
		return c and c.genre ~= "Ecume" and `{c.genre}|{c.h}|{secteur(ix, iz)}`
	end, SECTEUR) do
		local genre, h, s = table.unpack(string.split(r.cle, "|"))
		local y = tonumber(h) :: number
		bloc(modele(tonumber(s) :: number), "Sol_" .. genre, V3(r.x2 - r.x1, CHAPE, r.z2 - r.z1),
			CF.new((r.x1 + r.x2) / 2, y - CHAPE / 2, (r.z1 + r.z2) / 2), COULEUR[genre] or genre, { ombre = true })
	end

	-- 2. Strates de terre sous la chape
	for n, st in STRATES do
		for _, r in Grille.fusionner(function(ix, iz)
			local c = cases[ix][iz]
			return c and c.genre ~= "Ecume" and c.h - CHAPE >= st[2] - 0.01 and secteur(ix, iz) + 1
		end, SECTEUR) do
			bloc(modele(r.cle - 1), "Strate" .. n, V3(r.x2 - r.x1, st[2] - st[1], r.z2 - r.z1),
				CF.new((r.x1 + r.x2) / 2, (st[1] + st[2]) / 2, (r.z1 + r.z2) / 2), st[3], { ombre = true })
		end
	end

	-- 3. Lèvres : la chape déborde de 0,6 stud au-dessus du vide
	local function levres(axe: string)
		for i = 1, Grille.N do
			for _, cote in { -1, 1 } do
				local debut, info = nil, nil
				local function fermer(fin: number)
					if not debut or not info then return end
					local a, b = -Grille.DEMI + (debut - 1) * C, -Grille.DEMI + fin * C
					local bord = -Grille.DEMI + (if cote == 1 then i else i - 1) * C + cote * 0.1
					local haut = info.h + (if axe == "x" then 0.06 else 0.1)
					local bas = info.h - (if axe == "x" then 1.1 else 1.2)
					-- on ne prolonge la lèvre qu'aux angles saillants, sinon elle marque le sol
					if axe == "x" then
						local av, ap = cases[debut - 1] and cases[debut - 1][i], cases[fin + 1] and cases[fin + 1][i]
						if not (av and av.h >= info.h) then a -= 0.55 end
						if not (ap and ap.h >= info.h) then b += 0.55 end
					end
					local long = b - a
					local milieu, y = (a + b) / 2, (haut + bas) / 2
					bloc(modele(info.s), "Bord", if axe == "x" then V3(long, haut - bas, 1) else V3(1, haut - bas, long),
						if axe == "x" then CF.new(milieu, y, bord) else CF.new(bord, y, milieu),
						COULEUR[info.genre] or info.genre, { ombre = false })
				end
				for j = 1, Grille.N do
					local ix, iz = if axe == "x" then j else i, if axe == "x" then i else j
					local c = cases[ix][iz]
					local vx, vz = if axe == "x" then ix else ix + cote, if axe == "x" then iz + cote else iz
					local v = cases[vx] and cases[vx][vz]
					local s = secteur(ix, iz)
					local ouvert = c and c.genre ~= "Ecume" and c.genre ~= "FondEau" and c.genre ~= "Sable" and c.h - (v and v.h or 0) >= 1.5
						and not dansEscalier(Grille.centre(ix), Grille.centre(iz))
					if ouvert and info and info.genre == c.genre and info.h == c.h and info.s == s then
						-- la série continue
					else
						fermer(j - 1)
						if ouvert then
							debut, info = j, { genre = c.genre, h = c.h, s = s }
						else
							debut, info = nil, nil
						end
					end
				end
				fermer(Grille.N)
			end
		end
	end
	levres("x")
	levres("z")
end

-- EAU ------------------------------------------------------------------------

local function cascade(parent, nom: string, cf, largeur: number, haut: number, bas: number)
	-- cf : milieu du bord haut, l'eau tombe vers -Z local (LookVector)
	local m = Pieces.modele(parent, nom, true)
	local h = haut - bas
	bloc(m, "Nappe", V3(largeur - 0.4, h + 0.6, 1), cf * CF.new(0, -h / 2 + 0.3, -0.5), "Eau",
		{ transparence = 0.25, solide = false, motif = "Lisse" })
	local n = math.floor(largeur / 2.6)
	for i = 1, n do
		local x = (i - 0.5) / n * largeur - largeur / 2
		local lg = h * (0.55 + 0.4 * ((i * 7) % 5) / 5)
		bloc(m, "Filet", V3(0.7, lg, 0.3), cf * CF.new(x, 0.4 - lg / 2, -1.1), "Blanc", { solide = false, motif = "Lisse", ombre = false })
	end
	for i = 1, n + 2 do
		local x = (i - 0.5) / (n + 2) * (largeur + 2) - (largeur + 2) / 2
		local s = 1.6 + ((i * 5) % 3) * 0.6
		bloc(m, "Ecume", V3(s + 0.8, 0.9 + (i % 2) * 0.35, s), cf * CF.new(x, -h + 0.1, -1.6 - (i % 2) * 1.1) * Pieces.angle((i % 4) * 15),
			"Blanc", { solide = false, motif = "Lisse", ombre = false })
	end
	for _, cote in { -1, 1 } do -- rochers d'encadrement : ils tiennent la nappe
		bloc(m, "Rocher", V3(3, 3.4, 4), cf * CF.new(cote * (largeur / 2 + 1.1), 0.2, 0.4) * Pieces.angle(cote * 15), "Pierre", { motif = "Roche" })
		bloc(m, "Rocher", V3(2.6, 2.2, 3), cf * CF.new(cote * (largeur / 2 + 1.7), -h + 0.6, -1.8) * Pieces.angle(cote * -30), "PierreSombre", { motif = "Roche" })
	end
	return m
end

function Terrain.eau(parent)
	local dossier = Pieces.dossier(parent, "Eau")
	local m = Pieces.modele(dossier, "EauDouce")
	-- Une seule dalle transparente par plan d'eau, noyée dans les berges opaques :
	-- découper l'eau en morceaux laisserait voir leurs faces internes.
	local function nappe(nom: string, x1, z1, x2, z2, fond: number, surf: number)
		bloc(m, nom, V3(x2 - x1, surf - fond, z2 - z1), CF.new((x1 + x2) / 2, (fond + surf) / 2, (z1 + z2) / 2),
			"Eau", { transparence = 0.35, solide = false })
	end
	local src, bas, ru = Config.Eau[1], Config.Eau[2], Config.Eau[3]
	cascade(dossier, "GrandeCascade", CF.new((src.x1 + src.x2) / 2, src.surface, src.z2) * Pieces.angle(180), src.x2 - src.x1, src.surface, 6.5)
	-- embouchure : dernière case d'eau vers l'est
	local xEst = 0
	for ix = 1, Grille.N do
		local c = Grille.case(Grille.centre(ix), (ru.z1 + ru.z2) / 2)
		if c and c.genre == "FondEau" then xEst = Grille.centre(ix) + 2 end
	end
	Terrain.xEmbouchure = xEst
	local seuil = bas.x + bas.rx + 2
	nappe("EauSource", src.x1 - 0.2, src.z1 - 0.2, src.x2 + 0.2, src.z2, src.fond, src.surface)
	nappe("EauBassin", bas.x - bas.rx - 2, bas.z - bas.rz - 2, seuil, bas.z + bas.rz + 2, bas.fond, bas.surface)
	nappe("EauRuisseau", seuil, ru.z1 - 0.2, xEst + 0.15, ru.z2 + 0.2, ru.fond, ru.surface - 0.05)
	-- seuil de pierres : il casse le courant et cache le raccord bassin / ruisseau
	local pierres = Pieces.modele(dossier, "Seuil", true)
	for i = 0, 4 do
		bloc(pierres, "Pierre", V3(2.6 + (i % 2) * 0.7, 3.3 - (i % 2) * 0.4, 2.3), CF.new(seuil + (i % 2) * 0.4, 5.6 - (i % 2) * 0.2, ru.z1 + 1.3 + i * 2.35), if i % 2 == 0 then "Pierre" else "PierreSombre", { motif = "Roche" })
	end
	cascade(dossier, "Embouchure", CF.new(xEst, ru.surface, (ru.z1 + ru.z2) / 2) * Pieces.angle(-90), ru.z2 - ru.z1, ru.surface, -0.2)

	-- vie du lit : galets, algues, courant, nénuphars
	local h = Pieces.hasard(Config.Graine + 11)
	local lit = Pieces.modele(dossier, "Lit")
	for _ = 1, 34 do
		local x = h.arrondi(-22, xEst - 6)
		local z = if x < 26 then h.arrondi(-98, -80) else h.arrondi(-82, -74)
		local c = Grille.case(x, z)
		if c and c.genre == "FondEau" and c.h == 4 then
			local s = h.arrondi(0.8, 2)
			bloc(lit, "Galet", V3(s, 0.5, s * 0.8), CF.new(x, 4.25, z) * Pieces.angle(h.entier(0, 5) * 15), h.choix({ "PierreClaire", "Pierre" }), { motif = "Lisse", solide = false, ombre = false })
			if h.reel(0, 1) < 0.4 then
				bloc(lit, "Algue", V3(0.3, 1.8, 0.4), CF.new(x + 1.4, 4.9, z) * CF.Angles(0, 0, math.rad(15)), "HerbeForet", { motif = "Lisse", solide = false, ombre = false })
			end
		end
	end
	for i = 0, 9 do
		local x = 34 + i * 14
		if x < xEst - 8 then
			bloc(lit, "Courant", V3(4 + i % 3, 0.12, 0.5), CF.new(x, 6.55, -80 + (i * 5) % 7), "Ecume", { motif = "Lisse", solide = false, ombre = false })
		end
	end
	for _, n in { { -16, -84 }, { -19, -92 }, { 14, -82 }, { 18, -94 }, { -8, -78 } } do
		bloc(lit, "Nenuphar", V3(3, 0.2, 2.4), CF.new(n[1], 6.62, n[2]) * Pieces.angle(n[1] * 15 % 90), "HerbeForet", { motif = "Studs", solide = false, ombre = false })
		if n[1] % 2 == 0 then
			bloc(lit, "Fleur", V3(0.9, 0.6, 0.9), CF.new(n[1], 7, n[2]), "Rose", { motif = "Lisse", solide = false })
			bloc(lit, "Coeur", V3(0.4, 0.4, 0.4), CF.new(n[1], 7.4, n[2]), "Jaune", { motif = "Lisse", solide = false })
		end
	end
end

function Terrain.mer(parent)
	local dossier = Pieces.dossier(parent, "Mer")
	-- Une seule dalle opaque : la mer est une barrière lisible, pas un vide
	-- 3 x 3 dalles (2048 = taille maximale d'une pièce) : l'horizon reste plein
	for ix = -1, 1 do
		for iz = -1, 1 do
			bloc(dossier, "Mer", V3(2048, 4, 2048), CF.new(ix * 2048, -2.4, iz * 2048), "Mer", { solide = true, ombre = false, motif = "Universal" })
		end
	end
	for _, r in Grille.fusionner(function(ix, iz)
		local c = Grille.cases[ix][iz]
		return c and c.genre == "Ecume" and 1
	end, 15) do
		bloc(dossier, "Ecume", V3(r.x2 - r.x1, 0.4, r.z2 - r.z1), CF.new((r.x1 + r.x2) / 2, -0.35, (r.z1 + r.z2) / 2), "Ecume", { solide = true, ombre = false, motif = "Lisse" })
	end
end

-- ESCALIERS ------------------------------------------------------------------

function Terrain.escaliers(parent)
	local dossier = Pieces.dossier(parent, "Escaliers")
	for _, e in Config.Escaliers do
		local m = Pieces.modele(dossier, "Escalier_" .. e.nom, true)
		local d = Grille.SENS[e.sens]
		-- repère local : -Z = sens de la montée, origine au pied du bord haut
		local cf = CF.lookAt(V3(e.x, 0, e.z), V3(e.x + d[1], 0, e.z + d[2]))
		local n = e.haut - e.bas
		for i = 1, n - 1 do
			local prof = (n - i) * 2
			bloc(m, "Marche" .. i, V3(e.largeur, 1, prof), cf * CF.new(0, e.bas + i - 0.5, prof / 2),
				if i % 2 == 0 then "PierreClaire" else "Pierre", { motif = "Studs" })
		end
		-- limons et bornes : ils encadrent la montée et se voient de loin
		local long = (n - 1) * 2
		for _, c in { -1, 1 } do
			local x = c * (e.largeur / 2 + 0.7)
			for i = 1, n - 1, 2 do
				local p = math.min(4, long - (i - 1) * 2)
				bloc(m, "Limon", V3(1.6, i + 1.6, p), cf * CF.new(x, e.bas + (i + 1.6) / 2, long - (i - 1) * 2 - p / 2 + 0.15), "PierreSombre", { motif = "Weld" })
			end
			bloc(m, "Borne", V3(2.2, 3.6, 2.2), cf * CF.new(x, e.bas + 1.8, long + 1), "Pierre", { motif = "Weld" })
			bloc(m, "Chapeau", V3(2.8, 0.6, 2.8), cf * CF.new(x, e.bas + 3.9, long + 1), "PierreClaire", { motif = "Studs" })
		end
	end
end

-- PONTS ----------------------------------------------------------------------

function Terrain.ponts(parent)
	local dossier = Pieces.dossier(parent, "Ponts")
	for _, x in { 62, 132 } do
		local m = Pieces.modele(dossier, "Pont_" .. x, true)
		local lg = 12
		-- tablier en 5 travées, légèrement bombé (0,4 stud par travée : on ne saute pas)
		local z0, z1 = -86, -70
		local pas = (z1 - z0) / 5
		for i = 1, 5 do
			local y = 8.4 + ({ 0, 0.4, 0.8, 0.4, 0 })[i]
			bloc(m, "Travee", V3(lg + (i % 2) * 0.1, 0.8, pas + 0.2), CF.new(x, y - 0.4, z0 + (i - 0.5) * pas), if i % 2 == 0 then "BoisClair" else "Bois", { motif = "StudsNoGrid" })
		end
		for _, c in { -1, 1 } do
			for i = 0, 3 do
				local z = z0 + 0.8 + i * ((z1 - z0 - 1.6) / 3)
				bloc(m, "Poteau", V3(1, 4.6, 1), CF.new(x + c * (lg / 2 - 0.4), 10.2, z), "BoisSombre", { motif = "Weld" })
			end
			bloc(m, "MainCourante", V3(0.7, 0.6, z1 - z0), CF.new(x + c * (lg / 2 - 0.4), 12, (z0 + z1) / 2), "BoisClair", { motif = "Weld" })
			bloc(m, "Lisse", V3(0.5, 0.5, z1 - z0 - 0.9), CF.new(x + c * (lg / 2 - 0.4), 10.5, (z0 + z1) / 2), "Bois", { motif = "Weld" })
		end
		for _, z in { z0 + 3.2, z1 - 3.2 } do
			bloc(m, "Pile", V3(lg - 2, 4, 1.4), CF.new(x, 6, z), "PierreSombre", { motif = "Weld" })
		end
	end
end

-- LIMITES --------------------------------------------------------------------
-- Barrière visible : la mer. Ces murs invisibles ne servent que de filet de sécurité.

function Terrain.limites(parent)
	local dossier = Pieces.dossier(parent, "Limites")
	local pts = Config.Contour
	local n = #pts
	local function dehors(i)
		local p = pts[(i - 1) % n + 1]
		local l = math.sqrt(p[1] ^ 2 + p[2] ^ 2)
		local marge = 34
		if p[1] < -90 and p[2] > 110 then marge = 62 end -- la crique avance dans la mer
		if p[1] > 160 and math.abs(p[2]) < 90 then marge = 62 end -- les jetées du port
		return p[1] + p[1] / l * marge, p[2] + p[2] / l * marge
	end
	for i = 1, n do
		local ax, az = dehors(i)
		local bx, bz = dehors(i + 1)
		local a, b = V3(ax, 40, az), V3(bx, 40, bz)
		local w = bloc(dossier, "Mur", V3(1, 120, (b - a).Magnitude + 1), CF.lookAt((a + b) / 2, b), "Mer", { transparence = 1, ombre = false, motif = "Lisse" })
		w.CanQuery = false
	end
end

return Terrain
