-- LES MOUVEMENTS DES 40 PERSONNAGES.
-- Ils ont tous le même squelette : chacun choisit ici sa façon de respirer, marcher, danser et fêter un panier.
-- Pour changer un personnage : modifie sa ligne dans Animations.Profils, tout en bas.
-- Angles en degrés, dans les axes du personnage : il regarde vers -Z, +X est sa droite.
local Animations = {}

-- ===== LA POSE : une seule table réutilisée, pour ne rien créer à chaque image =====
local pose = { haut = 0, avant = 0, tasse = 0 }
for _, os in { "Racine", "Tronc", "Tete", "Queue", "BrasG", "BrasD", "MainG", "MainD", "JambeG", "JambeD" } do
	pose[os] = { 0, 0, 0 }
end
local function mettre(os, x, y, z)
	local p = pose[os]
	p[1], p[2], p[3] = x, y or 0, z or 0
end
-- avant : le bras part vers l'avant ; cote : il se lève sur le côté (0 = au repos, 100 = en l'air, -35 = collé au corps)
local function bras(avantG, coteG, avantD, coteD)
	mettre("BrasG", avantG, 0, -coteG)
	mettre("BrasD", avantD, 0, coteD)
end
local function mains(g, d)
	mettre("MainG", 0, 0, -g)
	mettre("MainD", 0, 0, d)
end
local function jambes(g, d, ecart)
	mettre("JambeG", g, 0, -(ecart or 0))
	mettre("JambeD", d, 0, ecart or 0)
end
-- vague douce entre -1 et 1 : n tours par cycle, d = décalage
local function onde(p, n, d)
	return math.sin((p * (n or 1) + (d or 0)) * math.pi * 2)
end
-- bond : une bosse par tour, 0 au sol
local function bond(p, n, d)
	return math.abs(math.sin((p * (n or 1) + (d or 0)) * math.pi))
end
-- coup sec : comme onde, mais reste plus longtemps aux extrêmes, où il arrive en douceur
local function sec(p, n, d)
	local x = math.clamp(onde(p, n, d) * 1.5, -1, 1)
	return x * (3 - x * x) / 2
end
-- saccade : la même chose avec un arrêt net, pour les robots
local function saccade(p, n, d)
	return math.clamp(onde(p, n, d) * 2.2, -1, 1)
end
-- passe de 0 à 1 en douceur entre les instants a et b
local function entre(p, a, b)
	local x = math.clamp((p - a) / (b - a), 0, 1)
	return x * x * (3 - 2 * x)
end
-- un genou qui se lève quand s est positif : il décolle et se repose en douceur, puis reste posé
local function leve(s)
	local x = math.max(s, 0)
	return x * x * (3 - 2 * x)
end
-- ajoute un peu de mouvement à un os, sans effacer celui qu'il a déjà
local function ajouter(os, x, y, z)
	local q = pose[os]
	q[1] += x
	q[2] += y or 0
	q[3] += z or 0
end
-- amène un os vers une position précise : force 0 = il ne bouge pas, 1 = il y est
local function vers(os, force, x, y, z)
	local q = pose[os]
	q[1] += (x - q[1]) * force
	q[2] += ((y or 0) - q[2]) * force
	q[3] += ((z or 0) - q[3]) * force
end
-- Une jambe pendant un pas. Posée, elle recule à vitesse régulière, comme le sol : le pied ne patine pas.
-- Ensuite elle revient devant d'un geste rond, plus rapide au milieu. appui = part du pas passée au sol
local function jambeQuiMarche(u, ampleur, appui)
	u %= 1
	if u < appui then
		return ampleur * (1 - 2 * u / appui)
	end
	local v = (u - appui) / (1 - appui)
	local pente = -2 * ampleur * (1 - appui) / appui
	return ampleur * (6 * v * v - 4 * v * v * v - 1) + pente * v * (2 * v * v - 3 * v + 1)
end
-- Le pas complet : les deux jambes, et le bassin qui se penche pour soulever le pied qui revient devant
local DEMI_BASSIN = 0.45
local function foulee(p, ampleur, appui, bassin, ecart)
	jambes(jambeQuiMarche(p - 0.25, ampleur, appui), jambeQuiMarche(p + 0.25, ampleur, appui), ecart)
	local penche = -bassin * math.cos(p * math.pi * 2)
	ajouter("Racine", 0, 0, penche)
	ajouter("Tronc", 0, 0, penche * -0.7) -- les épaules restent presque droites
	pose.haut += DEMI_BASSIN * math.sin(math.rad(math.abs(penche))) -- le pied d'appui ne rentre pas dans le sol
end
-- tourne tout le corps vers l'avant autour de son ventre (salto), en degrés
local function culbute(angle)
	mettre("Racine", -angle, 0, 0)
	local r = math.rad(angle)
	pose.haut += 1.7 * (1 - math.cos(r))
	pose.avant += 1.7 * math.sin(r)
end

-- ===== LES ANIMATIONS DE DÉPART, préparées dans Blender (style « classique ») =====
local Cles = {
	repos = { duree = 2.6, cles = {
		{ t = 0, BrasG = { 0, 0, 2 }, BrasD = { 0, 0, -2 } },
		{ t = 0.65, Tete = { 0, 0, 3 }, Queue = { 0, 15, 0 }, BrasG = { 0, 0, -3 }, BrasD = { 0, 0, 3 }, tasse = 0.035 },
		{ t = 1.3, Tronc = { -2, 0, 0 }, Tete = { 2, 0, 0 }, BrasG = { 0, 0, -6 }, BrasD = { 0, 0, 6 }, tasse = 0.06 },
		{ t = 1.95, Tete = { 0, 0, -3 }, Queue = { 0, -15, 0 }, BrasG = { 0, 0, -3 }, BrasD = { 0, 0, 3 }, tasse = 0.035 },
	} },
	marche = { duree = 0.56, cles = {
		{ t = 0, JambeG = { 30, 0, 0 }, JambeD = { -28, 0, 0 }, BrasG = { -28, 0, -4 }, BrasD = { 30, 0, 4 }, Tronc = { -4, 5, 3 }, Tete = { 2, -4, -4 }, Queue = { 0, 18, 0 }, haut = 0 },
		{ t = 0.14, Tronc = { -4, 0, 0 }, Tete = { 3, 0, 0 }, JambeG = { 6, 0, 0 }, JambeD = { 6, 0, 0 }, haut = 0.2, tasse = 0.02 },
		{ t = 0.28, JambeD = { 30, 0, 0 }, JambeG = { -28, 0, 0 }, BrasD = { -28, 0, 4 }, BrasG = { 30, 0, -4 }, Tronc = { -4, -5, -3 }, Tete = { 2, 4, 4 }, Queue = { 0, -18, 0 }, haut = 0 },
		{ t = 0.42, Tronc = { -4, 0, 0 }, Tete = { 3, 0, 0 }, JambeG = { 6, 0, 0 }, JambeD = { 6, 0, 0 }, haut = 0.2, tasse = 0.02 },
	} },
	danse = { duree = 1.2, cles = {
		{ t = 0, Tronc = { -3, 8, 7 }, Tete = { 4, -6, -10 }, BrasG = { 15, 0, -105 }, BrasD = { 20, 0, -8 }, MainG = { 0, 0, -20 }, JambeD = { 14, 0, 0 }, Queue = { 0, 25, 0 }, tasse = -0.06, haut = 0 },
		{ t = 0.3, Tronc = { 4, 0, 0 }, Tete = { -6, 0, 0 }, BrasG = { 30, 0, -45 }, BrasD = { 30, 0, 45 }, tasse = -0.2, haut = 0 },
		{ t = 0.6, Tronc = { -3, -8, -7 }, Tete = { 4, 6, 10 }, BrasD = { 15, 0, 105 }, BrasG = { 20, 0, 8 }, MainD = { 0, 0, 20 }, JambeG = { 14, 0, 0 }, Queue = { 0, -25, 0 }, tasse = -0.06, haut = 0 },
		{ t = 0.9, Tronc = { 4, 0, 0 }, Tete = { -6, 0, 0 }, BrasG = { 30, 0, -45 }, BrasD = { 30, 0, 45 }, tasse = -0.2, haut = 0 },
	} },
	joie = { duree = 1.8, cles = {
		{ t = 0, Tronc = { -8, 0, 0 }, Tete = { 8, 0, 0 }, BrasG = { -30, 0, -5 }, BrasD = { -30, 0, 5 }, tasse = -0.3, haut = 0 },
		{ t = 0.3, Tronc = { 6, 0, 0 }, Tete = { 12, 0, 0 }, BrasG = { 10, 0, -98 }, BrasD = { 10, 0, 98 }, MainG = { 0, 0, -15 }, MainD = { 0, 0, 15 }, JambeG = { -10, 0, -14 }, JambeD = { -10, 0, 14 }, Queue = { 25, 0, 0 }, haut = 1.1 },
		{ t = 0.62, Tronc = { -5, 0, 0 }, Tete = { 4, 0, 0 }, BrasG = { 12, 0, -85 }, BrasD = { 12, 0, 85 }, tasse = -0.22, haut = 0 },
		{ t = 0.85, Tronc = { 2, 0, 6 }, Tete = { 6, 0, 8 }, BrasG = { 8, 0, -100 }, BrasD = { 8, 0, 80 }, tasse = -0.03, haut = 0, Queue = { 0, 25, 0 } },
		{ t = 1.1, Tronc = { 2, 0, -6 }, Tete = { 6, 0, -8 }, BrasD = { 8, 0, 100 }, BrasG = { 8, 0, -80 }, tasse = -0.03, haut = 0, Queue = { 0, -25, 0 } },
		{ t = 1.35, Tronc = { 2, 0, 6 }, Tete = { 6, 0, 8 }, BrasG = { 8, 0, -100 }, BrasD = { 8, 0, 80 }, tasse = -0.03, haut = 0, Queue = { 0, 25, 0 } },
		{ t = 1.6, Tronc = { 2, 0, -6 }, Tete = { 6, 0, -8 }, BrasD = { 8, 0, 100 }, BrasG = { 8, 0, -80 }, tasse = -0.03, haut = 0, Queue = { 0, -25, 0 } },
	} },
}

local NUL = { 0, 0, 0 }
-- Passe d'une clé à la suivante sans s'arrêter à chacune : la vitesse ne tombe à zéro que là où le mouvement
-- change de sens. avant, a, b, apres : quatre clés de suite ; da, d, db : les durées entre elles
local function pente(gauche, droite)
	if gauche * droite <= 0 then
		return 0
	end
	return 2 * gauche * droite / (gauche + droite)
end
local function relier(avant, a, b, apres, da, d, db, f)
	local milieu = (b - a) / d
	local m1 = pente((a - avant) / da, milieu) * d
	local m2 = pente(milieu, (apres - b) / db) * d
	local f2, f3 = f * f, f * f * f
	return a * (2 * f3 - 3 * f2 + 1) + m1 * (f3 - 2 * f2 + f) + b * (3 * f2 - 2 * f3) + m2 * (f3 - f2)
end
local function classique(nom)
	local anim = Cles[nom]
	local cles, n = anim.cles, #anim.cles
	local function dureeDe(i) -- durée entre la clé i et la suivante
		return (if i == n then anim.duree else cles[i + 1].t) - cles[i].t
	end
	return { duree = anim.duree, jouer = function(p)
		local t = p * anim.duree
		local i = 1
		while cles[i + 1] and cles[i + 1].t <= t do
			i += 1
		end
		local avant, apres = (i - 2) % n + 1, i % n + 1
		local z, a, b, c = cles[avant], cles[i], cles[apres], cles[apres % n + 1]
		local da, d, db = dureeDe(avant), dureeDe(i), dureeDe(apres)
		local f = (t - a.t) / d
		for os, v in pose do
			if type(v) == "table" then
				local w, x, y, k4 = z[os] or NUL, a[os] or NUL, b[os] or NUL, c[os] or NUL
				for k = 1, 3 do
					v[k] = relier(w[k], x[k], y[k], k4[k], da, d, db, f)
				end
			end
		end
		pose.haut = relier(z.haut or 0, a.haut or 0, b.haut or 0, c.haut or 0, da, d, db, f)
		pose.tasse = relier(z.tasse or 0, a.tasse or 0, b.tasse or 0, c.tasse or 0, da, d, db, f)
	end }
end

-- ===== LES STYLES. p va de 0 à 1 pendant le cycle, qui dure « duree » secondes =====
local Styles = { repos = {}, marche = {}, danse = {}, joie = {} }
for genre in Styles do
	Styles[genre].classique = classique(genre)
end
-- la marche classique garde ses clés, mais ses jambes suivent le même pas que les autres
local cles = Styles.marche.classique.jouer
Styles.marche.classique.jouer = function(p)
	cles(p)
	foulee(p + 0.25, 29, 0.52, 3)
end
local function style(genre, nom, duree, jouer)
	Styles[genre][nom] = { duree = duree, jouer = jouer }
end

-- AU REPOS
style("repos", "mefiant", 5, function(p) -- regarde à gauche, puis à droite
	local r = sec(p)
	mettre("Tronc", -3, r * 10)
	mettre("Tete", 3, r * 38, r * 5)
	bras(14, -14, 14, -14)
	mettre("Queue", 0, onde(p, 3) * 10)
	pose.tasse = onde(p, 3) * 0.03
end)
style("repos", "frissonne", 2.4, function(p) -- grelotte, les bras serrés
	local f = onde(p, 18) * (0.55 + 0.45 * onde(p))
	mettre("Tronc", -7, 0, f * 2)
	mettre("Tete", -6, f * 3, 0)
	bras(42 + f * 5, -30, 42 - f * 5, -30)
	jambes(0, 0, -5)
	mettre("Queue", -12, f * 5) -- la queue serrée grelotte aussi
	pose.tasse = -0.06
end)
style("repos", "flotte", 3.4, function(p) -- en lévitation
	pose.haut = 0.55 + onde(p) * 0.22
	mettre("Tronc", -4 + onde(p, 1, 0.25) * 3, 0, onde(p, 1, 0.1) * 3)
	mettre("Tete", 2, 0, onde(p, 1, 0.3) * -4)
	bras(0, 12 + onde(p, 1, 0.2) * 12, 0, 12 + onde(p, 1, 0.2) * 12)
	jambes(-14 + onde(p, 1, 0.3) * 6, -8 - onde(p, 1, 0.3) * 6)
	mettre("Queue", onde(p, 1, 0.4) * 14)
end)
style("repos", "somnole", 5.2, function(p) -- pique du nez puis sursaute
	local chute = entre(p, 0.1, 0.72) - entre(p, 0.74, 0.8)
	mettre("Tronc", -9 * chute, 0, 4 * chute)
	mettre("Tete", -30 * chute + 8 * (entre(p, 0.76, 0.81) - entre(p, 0.84, 0.98)), 0, 10 * chute)
	bras(6 * chute, -18, 6 * chute, -18)
	mettre("Queue", -10 * entre(p, 0.2, 0.74) + 10 * entre(p, 0.78, 0.98), 14 * (entre(p, 0.75, 0.79) - entre(p, 0.8, 0.95)))
	pose.tasse = -0.1 * chute + onde(p, 2) * 0.03
end)
style("repos", "fier", 3.6, function(p) -- poings sur les hanches, menton haut
	mettre("Tronc", 5 + onde(p) * 2, onde(p, 1, 0.2) * 6)
	mettre("Tete", 7, onde(p, 1, 0.1) * 12)
	bras(-8, 16, -8, 16)
	mains(-75, -75)
	jambes(0, 0, 8)
	mettre("Queue", 10, onde(p, 1, -0.1) * 12)
	pose.tasse = 0.05 + onde(p) * 0.04
end)
style("repos", "pressee", 1.5, function(p) -- tape du pied, impatient
	local tape = entre(onde(p, 3), 0, 1) -- le pied décolle et se repose sans à-coup
	mettre("JambeD", 22 * tape, 0, 6)
	mettre("Tronc", -5, onde(p) * 7, -3)
	mettre("Tete", 0, onde(p) * -16, 5)
	bras(22 + onde(p, 3) * 8, -8, 22 - onde(p, 3) * 8, -8)
	mettre("Queue", 0, onde(p, 3, -0.1) * 14)
	pose.tasse = tape * 0.03
end)
style("repos", "sautille", 0.95, function(p) -- ne tient pas en place
	local b = bond(p, 2)
	pose.haut = b * 0.28
	pose.tasse = -0.12 * (1 - b)
	mettre("Tronc", -2, 0, onde(p) * 6)
	mettre("Tete", 2, 0, onde(p) * -7)
	bras(18, 5 + b * 16, 18, 5 + b * 16)
	mettre("Queue", 8 - b * 16, onde(p) * 12)
end)
style("repos", "machine", 4, function(p) -- balaie la salle par à-coups
	local cran = math.floor(p * 8) / 8
	local r = onde(cran + entre(p * 8 % 1, 0, 0.25) / 8)
	mettre("Tete", 0, r * 45)
	mettre("Tronc", 0, r * -10)
	bras(35, -25, 35, -25)
	mains(onde(p, 4) * 12, onde(p, 4) * 12)
end)
style("repos", "ondule", 2.8, function(p) -- tout ondule, comme sous l'eau
	mettre("Racine", 0, 0, onde(p) * 4)
	mettre("Tronc", 0, onde(p, 1, 0.15) * 8, onde(p, 1, 0.12) * 8)
	mettre("Tete", 0, 0, onde(p, 1, 0.3) * 10)
	bras(onde(p) * 18, 20 + onde(p, 1, 0.2) * 22, onde(p, 1, 0.5) * 18, 20 + onde(p, 1, 0.7) * 22)
	mains(onde(p, 1, 0.35) * 35, onde(p, 1, 0.85) * 35)
	mettre("Queue", onde(p, 1, 0.2) * 12, onde(p) * 22)
end)

-- EN MARCHE
style("marche", "ninja", 0.4, function(p) -- court plié en deux, bras en arrière
	mettre("Tronc", -30, onde(p) * 6)
	mettre("Tete", 26)
	bras(-75, 5, -75, 5)
	pose.haut = bond(p, 2) * 0.12
	foulee(p, 48, 0.5, 2.5)
	mettre("Queue", 18 + onde(p, 2) * 8)
end)
style("marche", "dandine", 0.72, function(p) -- se balance d'un pied sur l'autre
	local s = onde(p)
	mettre("Racine", 0, s * 8, s * 11)
	mettre("Tete", 0, 0, s * -9)
	bras(0, 22 + s * 14, 0, 22 - s * 14)
	jambes(leve(-s) * 24, leve(s) * 24) -- il avance le pied que le balancement soulève, l'autre porte le poids
	mettre("Queue", 0, s * -28)
	pose.haut = math.abs(s) * 0.1
end)
style("marche", "bondit", 0.62, function(p) -- saute à pieds joints
	local b = bond(p)
	pose.haut = b * 0.95
	pose.tasse = -0.25 * (1 - entre(b, 0, 0.5))
	mettre("Tronc", -10 + b * 8)
	mettre("Tete", 6 - b * 6)
	bras(-30 + b * 70, 5 + b * 20, -30 + b * 70, 5 + b * 20)
	jambes(-20 * b + 8, -20 * b + 8)
	mettre("Queue", b * 25)
end)
style("marche", "glisse", 0.9, function(p) -- avance presque sans lever les pieds
	mettre("Tronc", -14 + onde(p, 2) * 6)
	mettre("Tete", 12 - onde(p, 2, 0.15) * 6)
	bras(28 + onde(p) * 8, -12, 28 - onde(p) * 8, -12)
	foulee(p * 2, 13, 0.6, 1.5) -- petits pas traînés, chaque pied reste longtemps au sol
	mettre("Queue", 0, onde(p, 1, -0.15) * 16)
	pose.tasse = onde(p, 2) * 0.09
end)
style("marche", "plane", 1.6, function(p) -- vole penché vers l'avant, bras ouverts
	pose.haut = 0.95 + onde(p) * 0.2
	mettre("Racine", -26, 0, onde(p, 1, 0.2) * 8)
	mettre("Tete", 22)
	bras(0, 48 + onde(p, 2) * 9, 0, 48 + onde(p, 2) * 9)
	jambes(-24 + onde(p, 2) * 6, -24 - onde(p, 2) * 6)
	mettre("Queue", onde(p, 2) * 12)
end)
style("marche", "bat", 0.42, function(p) -- vole en battant des bras
	pose.haut = 0.8 + onde(p, 1, 0.5) * 0.2
	mettre("Racine", -14)
	mettre("Tete", 12)
	bras(0, 42 + onde(p) * 46, 0, 42 + onde(p) * 46)
	mains(onde(p, 1, -0.15) * 28, onde(p, 1, -0.15) * 28)
	jambes(-18, -10)
end)
style("marche", "parade", 0.84, function(p) -- défile, genoux hauts et torse bombé
	local s = sec(p)
	mettre("Tronc", 6, s * 4)
	mettre("Tete", 5)
	bras(-s * 42, -8, s * 42, -8)
	jambes(leve(onde(p)) * 62 - 6, leve(-onde(p)) * 62 - 6)
	mettre("Racine", 0, 0, s * -3) -- le bassin monte du côté du genou levé
	mettre("Queue", 12, s * -10)
	pose.haut = bond(p, 2) * 0.1 + DEMI_BASSIN * math.sin(math.rad(math.abs(s * 3)))
end)
style("marche", "lourd", 1.05, function(p) -- pas de géant qui écrasent le sol
	local s = onde(p)
	mettre("Tronc", -12, s * 14)
	mettre("Tete", 8, s * -10, math.cos(p * math.pi * 2) * 3)
	local retard = onde(p, 1, -0.06) -- les gros bras pendent et suivent le buste
	bras(-retard * 34, 12, retard * 34, 12)
	mettre("Queue", 0, onde(p, 1, -0.12) * -16)
	pose.haut = bond(p, 2) * 0.16
	foulee(p, 32, 0.58, 6, 6) -- tout le poids passe sur la jambe posée
	pose.tasse = -0.14 * (1 - bond(p, 2)) - 0.05 * onde(p, 2, -0.12)
end)
style("marche", "robot", 0.9, function(p) -- raide, par à-coups
	local s = saccade(p)
	mettre("Tronc", 0, s * 9)
	mettre("Tete", 0, s * -9)
	bras(48 - s * 26, -25, 48 + s * 26, -25)
	jambes(s * 26, -s * 26)
end)
style("marche", "timide", 0.36, function(p) -- petits pas rapides, mains devant la bouche
	mettre("Tronc", -9, 0, onde(p) * 3)
	mettre("Tete", -6, 0, onde(p) * -4)
	bras(72, -32, 72, -32)
	mains(-30, -30)
	pose.haut = bond(p, 2) * 0.05
	foulee(p, 22, 0.55, 2.5)
	mettre("Queue", -8, onde(p) * 8)
end)
style("marche", "zigzag", 0.7, function(p) -- court comme un fou, bras en l'air
	mettre("Racine", 0, onde(p) * 18, onde(p) * 9)
	mettre("Tronc", -6)
	mettre("Tete", 0, onde(p, 2) * 12, onde(p) * -14)
	bras(onde(p, 3) * 30, 92 + onde(p, 3) * 14, -onde(p, 3) * 30, 92 - onde(p, 3) * 14)
	pose.haut = bond(p, 4) * 0.18
	foulee(p * 2, 38, 0.5, 2)
	mettre("Queue", 0, onde(p, 1, -0.15) * -24)
end)

-- LES DANSES
style("danse", "vague", 1.8, function(p) -- une vague passe d'un bras à l'autre
	bras(0, 55 + onde(p) * 32, 0, 55 + onde(p, 1, 0.5) * 32)
	mains(onde(p, 1, -0.15) * 45, onde(p, 1, 0.35) * 45)
	mettre("Tronc", 0, 0, onde(p, 1, 0.25) * 9)
	mettre("Tete", 0, 0, onde(p, 1, 0.1) * 11)
	mettre("Queue", 0, onde(p) * 25)
	pose.tasse = onde(p, 2) * 0.08
end)
style("danse", "toupie", 2.4, function(p) -- deux pas, puis un tour complet
	local tour = entre(p, 0.5, 0.92)
	mettre("Racine", 0, 360 * tour)
	local pas = onde(p, 4) * (1 - entre(p, 0.42, 0.5))
	mettre("Tronc", 0, 0, pas * 9)
	mettre("Tete", 0, 0, pas * -10)
	local ouvre = entre(p, 0.45, 0.55) - entre(p, 0.9, 1)
	bras(20 * (1 - ouvre), ouvre * 45, 20 * (1 - ouvre), ouvre * 45)
	pose.haut = bond(p, 4) * 0.12 * (1 - ouvre) + ouvre * 0.25
end)
style("danse", "disco", 1.3, function(p) -- un bras vers le ciel, une hanche de chaque côté
	local s = sec(p)
	bras(10, 52 + s * 58, 10, 52 - s * 58)
	mettre("Racine", 0, 0, s * -5)
	mettre("Tronc", 2, s * -10, s * 11)
	mettre("Tete", 6, s * 14, s * -6)
	jambes(math.max(-s, 0) * 14, math.max(s, 0) * 14, 6)
	pose.tasse = -0.1 * bond(p, 2, 0.5)
end)
style("danse", "rock", 0.8, function(p) -- secoue la tête, guitare imaginaire
	local h = onde(p, 2)
	mettre("Tronc", -12 + h * 9)
	mettre("Tete", -8 + h * 24)
	bras(62, 14, 40 + onde(p, 4) * 14, -28)
	mains(-35, -20)
	jambes(-6, 8, 12)
	pose.tasse = -0.08 + h * 0.06
end)
style("danse", "machine", 1.6, function(p) -- danse du robot
	local a, b = saccade(p, 1), saccade(p, 1, 0.25)
	bras(45 + a * 40, -10, 45 - a * 40, -10)
	mains(b * 30, -b * 30)
	mettre("Tronc", 0, b * 22)
	mettre("Tete", a * 5, b * -30)
	pose.tasse = saccade(p, 2) * 0.07
end)
style("danse", "twist", 0.9, function(p) -- hanches d'un côté, épaules de l'autre
	local s = onde(p)
	mettre("Racine", 0, s * 24)
	mettre("Tronc", -4, s * -48)
	mettre("Tete", 2, s * 22)
	bras(38 + s * 26, 2, 38 - s * 26, 2)
	pose.tasse = -0.14
	mettre("Queue", 0, s * -30)
end)
style("danse", "ailes", 1, function(p) -- bat des ailes sur place, façon poule
	local b = onde(p, 2)
	bras(-10, 14 + b * 26, -10, 14 + b * 26)
	mains(-55, -55)
	mettre("Tronc", -14, 0, onde(p) * 7)
	mettre("Tete", 8 + b * 13, 0, 0)
	jambes(math.max(onde(p), 0) * 28, math.max(-onde(p), 0) * 28)
	mettre("Queue", 0, onde(p, 2) * 28)
end)
style("danse", "cosaque", 1, function(p) -- accroupi, lance les jambes
	local s = onde(p)
	bras(68, -28, 68, -28)
	mains(-45, -45)
	jambes(leve(s) * 68, leve(-s) * 68)
	mettre("Tronc", 6, 0, s * 4)
	mettre("Tete", 0, 0, s * -7)
	pose.haut = bond(p, 2) * 0.35
	pose.tasse = -0.22 + bond(p, 2) * 0.12
end)
style("danse", "saut", 0.9, function(p) -- saute bras en l'air, comme dans la foule
	local b = bond(p, 2)
	pose.haut = b * 0.75
	pose.tasse = -0.2 * (1 - entre(b, 0, 0.5))
	bras(12, 82 + b * 22, 12, 82 + b * 22)
	mettre("Tete", 4, 0, onde(p) * 9)
	jambes(-14 * b, -14 * b, 8 * b)
end)
style("danse", "vol", 2.2, function(p) -- tourne lentement en l'air, jambes pendantes
	mettre("Racine", onde(p) * 7, 360 * p, onde(p, 1, 0.25) * 7)
	pose.haut = 1 + onde(p, 2) * 0.25
	bras(0, 40 + onde(p, 2, 0.2) * 20, 0, 40 + onde(p, 2, 0.2) * 20)
	jambes(onde(p, 2) * 16, -onde(p, 2) * 16)
	mettre("Tete", 0, 0, onde(p, 2) * 8)
end)
style("danse", "dribble", 0.8, function(p) -- dribble une balle invisible, d'une main puis de l'autre
	local coup = onde(p, 2)
	local gauche = if p < 0.5 then 1 else 0
	bras(42 + coup * 24 * gauche, -14, 42 + coup * 24 * (1 - gauche), -14)
	mettre("Tronc", -16, onde(p) * 14)
	mettre("Tete", 10, onde(p) * -8)
	jambes(16, -14, 10)
	pose.tasse = -0.14 + coup * 0.05
end)

-- LA JOIE (panier marqué, personnage gagné)
style("joie", "salto", 1.7, function(p) -- s'accroupit, salto, bras en V
	local elan = entre(p, 0, 0.12) - entre(p, 0.14, 0.22)
	local vol = math.clamp((p - 0.17) / 0.38, 0, 1)
	pose.haut = 4 * vol * (1 - vol) * 2.6
	culbute(360 * entre(vol, 0.08, 0.92))
	pose.tasse = -0.32 * elan - 0.25 * (entre(p, 0.53, 0.57) - entre(p, 0.6, 0.68))
	local groupe = entre(p, 0.2, 0.27) - entre(p, 0.45, 0.54)
	local gagne = entre(p, 0.6, 0.7) - entre(p, 0.93, 1)
	bras(-45 * elan + 70 * groupe, gagne * 95 - groupe * 10, -45 * elan + 70 * groupe, gagne * 95 - groupe * 10)
	jambes(65 * groupe, 65 * groupe, 8 * gagne)
	mettre("Tete", -14 * groupe + 10 * gagne, 0, onde(p, 5) * 7 * gagne)
end)
style("joie", "vrille", 1.5, function(p) -- saute en tournant deux fois sur lui-même
	local vol = math.clamp((p - 0.15) / 0.5, 0, 1)
	pose.haut = 4 * vol * (1 - vol) * 1.9
	mettre("Racine", 0, 720 * entre(vol, 0, 1))
	pose.tasse = -0.3 * (entre(p, 0, 0.1) - entre(p, 0.12, 0.2)) - 0.22 * (entre(p, 0.64, 0.68) - entre(p, 0.72, 0.82))
	local l = entre(p, 0.12, 0.25) - entre(p, 0.9, 1)
	bras(0, 104 * l, 0, 104 * l)
	mettre("Tete", 9 * l)
end)
style("joie", "trepigne", 0.7, function(p) -- piétine, poings serrés
	local s = onde(p, 2)
	jambes(math.max(s, 0) * 42, math.max(-s, 0) * 42)
	bras(72 + s * 22, 6, 72 - s * 22, 6)
	mains(-60, -60)
	mettre("Tronc", -4, 0, onde(p) * 8)
	mettre("Tete", 12, onde(p) * 10, onde(p) * -10)
	mettre("Queue", 0, onde(p, 2, -0.12) * 20)
	pose.haut = math.abs(s) * 0.18
	pose.tasse = -0.08 * (1 - math.abs(s)) -- il s'écrase à chaque coup de pied
end)
style("joie", "frime", 2.4, function(p) -- montre ses muscles d'un côté puis de l'autre
	local s = sec(p)
	bras(8, 62 + s * 14, 8, 62 - s * 14)
	mains(75 + s * 25, 75 - s * 25)
	mettre("Racine", 0, s * 24)
	mettre("Tronc", 5, 0, s * -9)
	mettre("Tete", 6, s * 14, s * -8)
	jambes(0, 0, 12)
	mettre("Queue", 8, onde(p, 1, -0.12) * -18)
	pose.tasse = -0.08 + bond(p, 4) * 0.1
end)
style("joie", "envol", 1.8, function(p) -- s'envole en battant des bras et redescend
	local m = entre(p, 0, 0.35) - entre(p, 0.6, 0.95)
	pose.haut = m * 1.9
	-- il se ramasse avant de décoller, puis amortit quand il se repose
	local elan = entre(p, 0, 0.05) - entre(p, 0.07, 0.16)
	local amorti = entre(p, 0.86, 0.91) - entre(p, 0.93, 1)
	pose.tasse = -0.24 * elan - 0.2 * amorti
	mettre("Tronc", -10 * elan - 7 * amorti)
	mettre("Queue", onde(p, 6, -0.25) * 10)
	bras(0, 45 + onde(p, 6) * 45, 0, 45 + onde(p, 6) * 45)
	mains(onde(p, 6, -0.15) * 25, onde(p, 6, -0.15) * 25)
	mettre("Racine", 0, 0, onde(p, 2) * 8 * m)
	mettre("Tete", 9, 0, onde(p, 3) * 8)
	jambes(-18 * m + onde(p, 5) * 14 * m, -18 * m - onde(p, 5) * 14 * m)
end)
style("joie", "roue", 1.6, function(p) -- bascule d'un côté à l'autre en sautant, comme un culbuto
	local s = onde(p)
	mettre("Racine", 0, 0, s * 24)
	mettre("Tronc", 0, 0, s * 9)
	mettre("Tete", 6, 0, s * -20)
	pose.haut = math.abs(s) * 0.55
	pose.tasse = -0.2 * (1 - math.min(math.abs(s) * 2, 1))
	bras(0, 72 - s * 28, 0, 72 + s * 28)
	jambes(0, 0, 14 * math.abs(s))
end)
style("joie", "bravo", 1, function(p) -- applaudit au-dessus de la tête
	local c = onde(p, 2)
	bras(55, 88 + c * 12, 55, 88 + c * 12)
	mains(20 + c * 22, 20 + c * 22)
	pose.haut = bond(p, 2) * 0.32
	pose.tasse = -0.12 * (1 - bond(p, 2))
	mettre("Tronc", 3, 0, onde(p) * 6)
	mettre("Tete", 10, 0, onde(p) * -8)
end)
Animations.Styles = Styles

-- ===== LES PETITS GESTES. De temps en temps, au repos, chacun fait le sien par-dessus son style =====
-- c va de 0 à 1 pendant le geste ; e est sa force (0 au début et à la fin) ; cote vaut 1 ou -1, une fois sur deux
-- (le squelette n'a pas de paupières : aucun ne peut cligner des yeux)
local Gestes = {}
local function brasCote(cote) -- la main et le bras du côté choisi, et le sens « vers l'extérieur »
	if cote > 0 then
		return "BrasD", "MainD", 1
	end
	return "BrasG", "MainG", -1
end
Gestes.regarde = { duree = 2.2, jouer = function(c, e, cote) -- quelque chose passe dans le ciel, il le suit
	vers("Tete", e, 18, cote * (34 - 60 * entre(c, 0.25, 0.8)), 0)
	ajouter("Tronc", 3 * e, cote * (8 - 14 * entre(c, 0.3, 0.85)) * e)
end }
Gestes.gratte = { duree = 2, jouer = function(c, e, cote) -- se gratte la tête
	local b, m, dehors = brasCote(cote)
	vers(b, e, 62, 0, dehors * 66)
	vers(m, e, 0, 0, dehors * (-52 + onde(c, 7) * 16))
	ajouter("Tete", -5 * e, 0, cote * -11 * e)
end }
Gestes.hausse = { duree = 1.5, jouer = function(c, e, cote) -- hausse les épaules
	vers("BrasG", e, 26, 0, -34)
	vers("BrasD", e, 26, 0, 34)
	vers("MainG", e, 0, 0, -32)
	vers("MainD", e, 0, 0, 32)
	ajouter("Tete", 0, 0, cote * 13 * e)
	pose.tasse += 0.09 * e
end }
Gestes.baille = { duree = 2.8, jouer = function(c, e, cote) -- s'étire et bâille
	vers("BrasG", e, -6, 0, -92 - onde(c, 2) * 6)
	vers("BrasD", e, -6, 0, 92 - onde(c, 2) * 6)
	vers("Tete", e, 24, 0, cote * 6)
	ajouter("Tronc", 7 * e, 0, cote * 4 * e)
	pose.tasse += 0.1 * e
end }
Gestes.salue = { duree = 1.9, jouer = function(c, e, cote) -- fait coucou
	local b, m, dehors = brasCote(cote)
	vers(b, e, 12, 0, dehors * (88 + onde(c, 4) * 9))
	vers(m, e, 0, 0, dehors * onde(c, 4, -0.1) * 28)
	ajouter("Tete", 4 * e, 0, cote * -8 * e)
	ajouter("Tronc", 0, 0, cote * -4 * e)
end }
Gestes.hoche = { duree = 1.6, jouer = function(c, e, _) -- approuve, l'air de tout savoir
	ajouter("Tete", onde(c, 3) * 12 * e, 0, 0)
	ajouter("Tronc", onde(c, 3, -0.1) * 2 * e)
end }
Gestes.nie = { duree = 1.7, jouer = function(c, e, _) -- fait non, très mécontent
	ajouter("Tete", -7 * e, onde(c, 3) * 24 * e)
	ajouter("Tronc", 0, onde(c, 3, -0.12) * 5 * e)
	pose.tasse -= 0.05 * e
end }
Gestes.ebroue = { duree = 1.3, jouer = function(c, e, _) -- s'ébroue, de la tête à la queue
	ajouter("Tete", -4 * e, onde(c, 6) * 15 * e, 0)
	ajouter("Tronc", -4 * e, onde(c, 6, -0.12) * 8 * e, 0)
	ajouter("Queue", 0, onde(c, 6, -0.28) * 26 * e, 0)
	ajouter("BrasG", 0, 0, (onde(c, 6, -0.2) - 1) * 6 * e)
	ajouter("BrasD", 0, 0, (onde(c, 6, -0.2) + 1) * 6 * e)
end }
Gestes.curieux = { duree = 2, jouer = function(c, e, cote) -- se penche de côté pour mieux voir
	ajouter("Tronc", -8 * e, cote * 7 * e, cote * -7 * e)
	ajouter("Tete", 5 * e, cote * 12 * e, cote * -14 * e)
	ajouter("Queue", 0, cote * 22 * e, 0)
end }
Gestes.hop = { duree = 1.1, jouer = function(c, e, cote) -- un petit bond, pour rien
	local vol = math.clamp((c - 0.25) / 0.45, 0, 1)
	pose.haut += 4 * vol * (1 - vol) * 0.5
	pose.tasse -= 0.14 * (entre(c, 0, 0.18) - entre(c, 0.22, 0.32)) + 0.12 * (entre(c, 0.66, 0.74) - entre(c, 0.8, 1))
	local ouvre = entre(c, 0.2, 0.4) - entre(c, 0.65, 0.95)
	ajouter("BrasG", 0, 0, -30 * ouvre)
	ajouter("BrasD", 0, 0, 30 * ouvre)
	ajouter("Tete", 5 * ouvre, 0, cote * 6 * ouvre)
end }
Gestes.parade = { duree = 2.1, jouer = function(c, e, cote) -- bombe le torse et montre un biceps
	local b, m, dehors = brasCote(cote)
	vers(b, e, 6, 0, dehors * 62)
	vers(m, e, 0, 0, dehors * (68 + onde(c, 3) * 14))
	ajouter("Tronc", 5 * e, cote * -8 * e)
	vers("Tete", e, 6, cote * -26, 0)
	pose.tasse += 0.05 * e
end }
Gestes.guette = { duree = 2.4, jouer = function(c, e, cote) -- une main en visière, il cherche au loin
	local b, m, dehors = brasCote(cote)
	vers(b, e, 84, 0, dehors * 42)
	vers(m, e, 0, 0, dehors * -58)
	vers("Tete", e, 3, cote * (24 - 48 * entre(c, 0.3, 0.75)), 0)
	ajouter("Tronc", -7 * e)
end }
Animations.Gestes = Gestes

-- ===== QUI BOUGE COMMENT. tempo : 1 = normal, 1.3 = plus nerveux, 0.7 = plus lourd =====
-- geste : son petit geste au repos, une fois toutes les « tous » secondes
local function profil(repos, marche, danse, joie, tempo, geste, tous)
	return { repos = repos, marche = marche, danse = danse, joie = joie, tempo = tempo or 1, geste = geste, tous = tous or 8 }
end
Animations.Defaut = profil("classique", "classique", "classique", "classique")
Animations.Profils = {
	-- Jardin
	["Chou Grincheux"] = profil("mefiant", "lourd", "twist", "trepigne", 1.1, "nie", 7),
	["Taupe Pressée"] = profil("pressee", "timide", "dribble", "trepigne", 1.25, "guette", 6.5),
	["Escargot Sprinteur"] = profil("ondule", "glisse", "vague", "roue", 0.8, "curieux", 9),
	["Gnome Turbo"] = profil("sautille", "ninja", "cosaque", "vrille", 1.2, "salue", 6),
	["Tournesol Bavard"] = profil("ondule", "dandine", "disco", "bravo", 1, "salue", 7.5),
	["Abeille Coach"] = profil("flotte", "bat", "vol", "envol", 1.25, "hoche", 6),
	["Carotte Ninja"] = profil("mefiant", "ninja", "toupie", "salto", 1.15, "guette", 8),
	["Roi Tondeuse"] = profil("fier", "parade", "rock", "frime", 1, "parade", 9),
	-- Toits
	["Pigeon Patron"] = profil("fier", "dandine", "ailes", "envol", 1, "hoche", 7),
	["Chat de Gouttière"] = profil("somnole", "bondit", "vague", "salto", 1.1, "baille", 11),
	["Pizza Oubliée"] = profil("somnole", "glisse", "toupie", "roue", 1, "gratte", 12),
	["Antenne Folle"] = profil("machine", "zigzag", "machine", "vrille", 1.2, "ebroue", 6),
	["Laveur de Vitres"] = profil("pressee", "parade", "disco", "bravo", 1.1, "gratte", 7),
	["Hibou Vigile"] = profil("machine", "plane", "ailes", "envol", 0.9, "curieux", 8),
	["Roi des Gouttières"] = profil("fier", "lourd", "disco", "frime", 0.95, "regarde", 9.5),
	["Néon Fantôme"] = profil("flotte", "plane", "machine", "vrille", 1, "ebroue", 8.5),
	-- Montagne
	["Caillou Grognon"] = profil("mefiant", "lourd", "rock", "trepigne", 0.8, "hausse", 10),
	["Pingouin Perdu"] = profil("frissonne", "dandine", "ailes", "roue", 1.1, "guette", 8),
	["Flocon Timide"] = profil("frissonne", "timide", "toupie", "bravo", 0.9, "regarde", 9),
	["Bouquetin DJ"] = profil("sautille", "bondit", "rock", "salto", 1, "hoche", 6.5),
	["Moufle Géante"] = profil("frissonne", "bondit", "saut", "bravo", 0.9, "salue", 9),
	["Loup Surgelé"] = profil("mefiant", "ninja", "rock", "frime", 0.95, "ebroue", 9),
	["Yéti Frisquet"] = profil("classique", "classique", "classique", "classique", 1, "baille", 9.5),
	["Dragon Glaçon"] = profil("fier", "bat", "vol", "envol", 0.8, "ebroue", 10),
	-- Nuages
	["Nuage Ronchon"] = profil("flotte", "plane", "twist", "trepigne", 0.85, "nie", 8),
	["Goutte Pressée"] = profil("pressee", "timide", "saut", "vrille", 1.2, "hop", 5.5),
	["Cerf-volant Égaré"] = profil("ondule", "plane", "vague", "envol", 1.15, "regarde", 7),
	["Facteur Volant"] = profil("pressee", "bat", "dribble", "bravo", 1.05, "salue", 8),
	["Montgolfière Bébé"] = profil("flotte", "plane", "vol", "roue", 0.7, "baille", 12),
	["Orage de Poche"] = profil("frissonne", "zigzag", "rock", "trepigne", 1.3, "nie", 6),
	["Ange Dunkeur"] = profil("flotte", "bat", "dribble", "salto", 0.95, "regarde", 8.5),
	["Licorne en Retard"] = profil("pressee", "bondit", "toupie", "vrille", 1.1, "ebroue", 7),
	-- Lune
	["Martien Timide"] = profil("mefiant", "timide", "vague", "bravo", 1, "gratte", 8.5),
	["Caillou Orbital"] = profil("flotte", "bondit", "toupie", "roue", 0.75, "curieux", 11),
	["Chaussette Spatiale"] = profil("ondule", "bondit", "twist", "salto", 0.9, "hop", 7.5),
	["Fromage Lunaire"] = profil("somnole", "dandine", "saut", "roue", 0.9, "hausse", 11),
	["Robot Rouillé"] = profil("machine", "robot", "machine", "trepigne", 0.85, "hoche", 9),
	["Pieuvre Cosmique"] = profil("ondule", "glisse", "vague", "frime", 1.1, "parade", 8),
	["Empereur Comète"] = profil("fier", "plane", "disco", "salto", 1.05, "nie", 10),
	["Trou Noir Affamé"] = profil("flotte", "lourd", "vol", "vrille", 0.65, "hausse", 12),
}

-- Calcule la pose d'un personnage à l'instant t. La table renvoyée est réutilisée : lis-la tout de suite
function Animations.Pose(p, genre: string, t: number)
	for _, v in pose do
		if type(v) == "table" then
			v[1], v[2], v[3] = 0, 0, 0
		end
	end
	pose.haut, pose.avant, pose.tasse = 0, 0, 0
	local st = Styles[genre][p[genre]]
	st.jouer(t * p.tempo / st.duree % 1)
	if genre == "repos" then
		-- la respiration : lente, elle ne suit pas le cycle du style, le repos ne se répète donc jamais tout à fait
		local souffle = math.sin(t * p.tempo * 1.7)
		ajouter("Tronc", souffle * 0.9)
		ajouter("Tete", souffle * -0.6)
		ajouter("BrasG", 0, 0, souffle * -1.6)
		ajouter("BrasD", 0, 0, souffle * 1.6)
		pose.tasse += souffle * 0.018
		-- son petit geste, à la fin de chaque période
		local g = Gestes[p.geste]
		if g then
			local c = (t % p.tous - (p.tous - g.duree)) / g.duree
			if c > 0 then
				local cote = if math.floor(t / p.tous) % 2 == 0 then 1 else -1
				g.jouer(c, entre(c, 0, 0.25) - entre(c, 0.75, 1), cote)
			end
		end
	end
	return pose
end

return Animations
