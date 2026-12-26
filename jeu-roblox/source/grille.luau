--!strict
-- GRILLE DE TERRAIN
-- La map est décrite sur une grille de 4 studs : chaque case a une nature et une hauteur.
-- Les cases identiques sont ensuite fusionnées en grands rectangles (« greedy meshing »),
-- ce qui donne un relief en terrasses avec très peu de pièces.

local Config = require("./config")

local Grille = {}
Grille.CASE = 4
Grille.DEMI = 272 -- la grille couvre [-272, 272] sur X et Z
Grille.N = (Grille.DEMI * 2) // Grille.CASE

export type Case = { genre: string, h: number, eau: number? }

local function dansPolygone(x: number, z: number): boolean
	local dedans, pts = false, Config.Contour
	local j = #pts
	for i = 1, #pts do
		local xi, zi, xj, zj = pts[i][1], pts[i][2], pts[j][1], pts[j][2]
		if (zi > z) ~= (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi) + xi then
			dedans = not dedans
		end
		j = i
	end
	return dedans
end

local function distSegment(x, z, ax, az, bx, bz): number
	local dx, dz = bx - ax, bz - az
	local t = math.clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
	local ex, ez = x - (ax + dx * t), z - (az + dz * t)
	return math.sqrt(ex * ex + ez * ez)
end

local function distContour(x: number, z: number): number
	local d, pts = math.huge, Config.Contour
	for i = 1, #pts do
		local a, b = pts[i], pts[i % #pts + 1]
		d = math.min(d, distSegment(x, z, a[1], a[2], b[1], b[2]))
	end
	return d
end
Grille.distContour = distContour

local function dansForme(f, x, z): boolean
	if f.forme == "rect" then
		return x > f.x1 and x < f.x2 and z > f.z1 and z < f.z2
	end
	local ex, ez = (x - f.x) / f.rx, (z - f.z) / f.rz
	-- légère ondulation : les bords ne sont pas des ovales parfaits
	local a = math.atan2(ez, ex)
	local onde = 1 + 0.05 * math.sin(a * 5 + f.x) + 0.035 * math.sin(a * 9 + f.z)
	return ex * ex + ez * ez < onde * onde
end

-- Rectangles plats en bas et en haut de chaque escalier
local SENS = { N = { 0, -1 }, S = { 0, 1 }, E = { 1, 0 }, O = { -1, 0 } }
Grille.SENS = SENS

local paliers = {}
for _, e in Config.Escaliers do
	local d = SENS[e.sens]
	local longueur = (e.haut - e.bas) * 2
	local demi = e.largeur / 2 + 4
	local function rect(debut, fin, h)
		local xa, za = e.x + d[1] * debut, e.z + d[2] * debut
		local xb, zb = e.x + d[1] * fin, e.z + d[2] * fin
		local px, pz = math.abs(d[2]) * demi, math.abs(d[1]) * demi
		table.insert(paliers, {
			forme = "rect", h = h,
			x1 = math.min(xa, xb) - px, x2 = math.max(xa, xb) + px,
			z1 = math.min(za, zb) - pz, z2 = math.max(za, zb) + pz,
		})
	end
	rect(-longueur - 4, 0, e.bas)
	rect(0, 8, e.haut)
end

local function surChemin(x, z): (boolean, string?)
	for _, c in Config.Chemins do
		for i = 1, #c.points - 1 do
			local a, b = c.points[i], c.points[i + 1]
			if distSegment(x, z, a[1], a[2], b[1], b[2]) < c.largeur / 2 then
				return true, c.nom
			end
		end
	end
	return false, nil
end
Grille.surChemin = surChemin

-- bruit doux et déterministe, pour alterner deux tons sans damier artificiel
local function bruit(x, z): number
	x, z = math.floor(x / 12) * 12, math.floor(z / 12) * 12 -- taches de 12 studs : moins de pièces
	return math.sin(x * 0.041 + 1.3) * math.cos(z * 0.037 - 0.7) + 0.5 * math.sin((x + z) * 0.071 + 2.1)
end

local function quartier(x, z): string
	if z < -84 and x < -72 then return "Foret" end
	if z < -88 and x > 76 then return "Ruines" end
	return "Base"
end
Grille.quartier = quartier

function Grille.lire(x: number, z: number): Case?
	local d = distContour(x, z)
	if not dansPolygone(x, z) then
		-- embouchure du ruisseau : la mer rentre, pas de sable
		if x > 170 and math.abs(z + 78) < 9 then
			return if d < 12 then { genre = "Ecume", h = Config.Niveaux.Mer } else nil
		end
		local ondeSable = 13 + 3 * math.sin(x * 0.06) + 3 * math.cos(z * 0.05)
		local crique = (x + 142) ^ 2 + (z - 152) ^ 2 < 40 ^ 2
		if d < ondeSable or crique then
			return { genre = "Sable", h = Config.Niveaux.Sable }
		end
		local dc = math.sqrt((x + 142) ^ 2 + (z - 152) ^ 2)
		if d < ondeSable + 6 or dc < 46 then
			return { genre = "Ecume", h = Config.Niveaux.Mer }
		end
		return nil
	end

	local h, genre = Config.Niveaux.Base, "Herbe"
	for _, r in Config.Reliefs do
		if dansForme(r, x, z) then h = r.h end
	end
	for _, r in paliers do
		if dansForme(r, x, z) then h = r.h end
	end
	if h == Config.Niveaux.Quai then genre = "Quai" end
	if h == Config.Niveaux.Sable then genre = "Sable" end

	local p = Config.Place
	local rp = math.sqrt((x - p.x) ^ 2 + (z - p.z) ^ 2)
	if rp < p.rayon then
		genre = if rp > 40 or (rp > 16 and rp < 21) then "PlaceB" else "Place"
	elseif surChemin(x, z) and genre ~= "Quai" then
		genre = if quartier(x, z) == "Ruines" then "PavesRuines"
			elseif bruit(x * 2, z * 2) > 0.55 then "CheminB"
			else "Chemin"
	end

	for _, e in Config.Eau do
		if dansForme(e, x, z) then
			return { genre = "FondEau", h = e.fond, eau = e.surface }
		end
	end

	if genre == "Herbe" then
		local q = quartier(x, z)
		if q ~= "Base" then genre = "Herbe" .. q end
		if bruit(x, z) > 0.35 then genre ..= "B" end
	elseif genre == "Quai" and (x // 8) % 4 == 0 then
		genre = "QuaiB"
	end
	return { genre = genre, h = h }
end

local function centre(i: number): number
	return -Grille.DEMI + (i - 0.5) * Grille.CASE
end
Grille.centre = centre

-- Table complète [ix][iz]
local cases: { { Case | false } } = {}
for ix = 1, Grille.N do
	cases[ix] = {}
	for iz = 1, Grille.N do
		cases[ix][iz] = Grille.lire(centre(ix), centre(iz)) or false
	end
end
Grille.cases = cases

function Grille.case(x: number, z: number): Case?
	local ix = math.floor((x + Grille.DEMI) / Grille.CASE) + 1
	local iz = math.floor((z + Grille.DEMI) / Grille.CASE) + 1
	local col = cases[ix]
	return (col and col[iz]) or nil
end

-- Fusionne les cases de même clé en rectangles {x1,z1,x2,z2,cle}. `limite` = taille max en cases.
function Grille.fusionner(cle: (ix: number, iz: number) -> any, limite: number?)
	local max = limite or 16
	local vu, sortie = {}, {}
	for ix = 1, Grille.N do vu[ix] = {} end
	for iz = 1, Grille.N do
		for ix = 1, Grille.N do
			local k = not vu[ix][iz] and cle(ix, iz)
			if k then
				local w = 1
				while w < max and ix + w <= Grille.N and not vu[ix + w][iz] and cle(ix + w, iz) == k do w += 1 end
				local d = 1
				while d < max and iz + d <= Grille.N do
					local ok = true
					for i = ix, ix + w - 1 do
						if vu[i][iz + d] or cle(i, iz + d) ~= k then ok = false break end
					end
					if not ok then break end
					d += 1
				end
				for i = ix, ix + w - 1 do
					for j = iz, iz + d - 1 do vu[i][j] = true end
				end
				local c = Grille.CASE
				table.insert(sortie, {
					x1 = -Grille.DEMI + (ix - 1) * c, x2 = -Grille.DEMI + (ix - 1 + w) * c,
					z1 = -Grille.DEMI + (iz - 1) * c, z2 = -Grille.DEMI + (iz - 1 + d) * c,
					cle = k,
				})
			end
		end
	end
	return sortie
end

return Grille
