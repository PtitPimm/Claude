-- TOUS LES RÉGLAGES DU JEU SONT ICI
local Config = {}

-- RYTHME : trois « huss » assez rapides, une petite pause, et on recommence
Config.TempsHussLent = 0.55 -- secondes entre deux « huss » au début
Config.TempsHussRapide = 0.34 -- au maximum de force (ne descend jamais plus bas)
Config.HussParSerie = 3
Config.PauseHuss = 0.8 -- pause après la série, en nombre de « huss »
Config.TempsEntreSauvegardes = 60 -- secondes
Config.TailleEntrainement = 22 -- côté de la zone d'entraînement
Config.TailleTir = 9 -- côté de la zone de tir, en haut de l'arc à 3 points
Config.ScoreMax = 20 -- la barre défile de 0 à 20
Config.ScoreReussite = 18 -- à partir de là, le panier rentre
Config.TempsBarre = 1.1 -- secondes pour aller de 0 à 20 (plus petit = plus dur)
Config.TempsTape = 0.55 -- durée d'une tape de balle au sol avant le tir
Config.TempsGeste = 0.72 -- durée du geste de tir avant que la balle parte
-- durée de l'apparition du personnage gagné, selon la rareté
Config.TempsApparition = { Commun = 3, Rare = 4, Epique = 5, Legendaire = 6.5, Secret = 8 }
Config.StadeMax = 5
Config.TempsDalle = 0.7 -- secondes à rester sur une dalle pour acheter l'amélioration
Config.SalleMax = 60
Config.NiveauMax = 25

-- ===== PLACE DE CHAQUE JOUEUR =====
-- Le terrain est au milieu pour tout le monde. Salles et bancs sont en retrait, des deux côtés.
Config.PlacesTir = { 0, 5, -5, 10, -10, 14, -14, 17 } -- chacun tire dans sa ligne
Config.JoueursMax = #Config.PlacesTir -- règle le même nombre dans les paramètres du jeu sur Roblox
Config.LongueurBase = 46
function Config.Base(place: number)
	local cote = if place % 2 == 1 then 1 else -1
	local z = math.floor((place - 1) / 2) * Config.LongueurBase
	return {
		cote = cote,
		tirX = Config.PlacesTir[(place - 1) % #Config.PlacesTir + 1],
		salle = Vector3.new(cote * 42, 0, z + 4),
		-- le banc regarde le terrain (axe +X du repère)
		banc = CFrame.new(cote * 29, 0, z - 17) * CFrame.Angles(0, if cote == 1 then math.pi else 0, 0),
	}
end
Config.Stand = Vector3.new(0, 0, 42) -- la boutique de balles, derrière le terrain

Config.Zones = {
	{ nom = "Jardin", dernierNiveau = 5, couleur = Color3.fromRGB(92, 180, 80) },
	{ nom = "Toits", dernierNiveau = 10, couleur = Color3.fromRGB(190, 100, 75) },
	{ nom = "Montagne", dernierNiveau = 15, couleur = Color3.fromRGB(125, 125, 135) },
	{ nom = "Nuages", dernierNiveau = 20, couleur = Color3.fromRGB(225, 240, 255) },
	{ nom = "Lune", dernierNiveau = 25, couleur = Color3.fromRGB(165, 160, 185) },
}

-- Distance à atteindre pour chaque niveau (+20 % à chaque fois)
function Config.Distance(niveau: number): number
	return 40 * 1.2 ^ (niveau - 1)
end

-- Force gagnée à chaque « us » : augmente avec le niveau
function Config.GainParUs(niveau: number): number
	return math.floor(1.28 ^ (niveau - 1) + 0.5)
end

-- 0 au début, 1 quand le joueur est très fort : règle la vitesse et l'impact des animations
function Config.Puissance(force: number): number
	return math.clamp(math.log10(force + 1) / 5, 0, 1)
end

function Config.TempsHuss(force: number): number
	return Config.TempsHussLent + (Config.TempsHussRapide - Config.TempsHussLent) * Config.Puissance(force)
end

-- Distance que le joueur peut atteindre avec sa force
-- Début rapide jusqu'à ForceDebut, puis chaque niveau demande environ 2,5 fois plus de force.
-- PenteDistance règle la durée du jeu : 0.21 = environ 4 h, 0.2 = 6 h, 0.19 = 10 h (joueur actif simulé)
Config.ForceDebut = 230
Config.PenteDistance = 0.2
local function porteeDebut(force: number): number
	-- au début, le panier est collé au bout du terrain (30 studs), puis il s'éloigne
	return 30 + 5 * math.sqrt(math.max(force - 25, 0))
end
local DISTANCE_DEBUT = porteeDebut(Config.ForceDebut)
function Config.Portee(force: number): number
	if force <= Config.ForceDebut then
		return porteeDebut(force)
	end
	return DISTANCE_DEBUT * (force / Config.ForceDebut) ^ Config.PenteDistance
end
-- L'inverse : la force qu'il faut pour atteindre cette distance
function Config.ForcePour(distance: number): number
	if distance <= 30 then
		return 0
	elseif distance <= DISTANCE_DEBUT then
		return math.ceil(25 + ((distance - 30) / 5) ^ 2)
	end
	return math.ceil(Config.ForceDebut * (distance / DISTANCE_DEBUT) ^ (1 / Config.PenteDistance))
end

-- La barre monte de 0 à 20 puis redescend. Le client l'affiche, le serveur refait le même calcul
function Config.ScoreBarre(temps: number): number
	local cycle = (temps / Config.TempsBarre) % 2
	return Config.ScoreMax * (if cycle <= 1 then cycle else 2 - cycle)
end
Config.TempsViseeMin = 1.2 -- secondes : un tir plus rapide que ça est impossible à la main
Config.MargeReseau = 0.6 -- secondes d'avance tolérées à cause de la connexion
Config.RetardMax = 3 -- secondes de retard tolérées

-- Le panier garde toujours la même hauteur et la même taille, même très loin
Config.HauteurPanier = 13

-- Le niveau dépend du record de distance
function Config.NiveauPour(distance: number): number
	return math.clamp(math.floor(math.log(math.max(distance, 40) / 40) / math.log(1.2) + 1.0001), 1, Config.NiveauMax)
end

function Config.DistanceMax(): number
	return Config.Distance(Config.NiveauMax) + 100
end

function Config.DureeVol(distance: number): number
	return math.clamp(1.7 + distance / 650, 1.7, 5.5)
end

function Config.Zone(niveau: number)
	for _, zone in Config.Zones do
		if niveau <= zone.dernierNiveau then
			return zone
		end
	end
	return Config.Zones[#Config.Zones]
end

-- Le joueur est-il dans la zone ?
function Config.DansZone(position: Vector3, centre: Vector3, taille: number, marge: number): boolean
	local demi = taille / 2 + marge
	return math.abs(position.X - centre.X) <= demi and math.abs(position.Z - centre.Z) <= demi and position.Y < 25
end

-- ===== CHANCE d'obtenir un meilleur bonhomme =====
-- Exponentielle avec la distance : x4 au début, x16 à 1000 studs, x70 à 2000, x400 au bout de la Lune
function Config.ChanceDistance(distance: number): number
	return 4 * math.exp(math.max(distance - 30, 0) / 700)
end
function Config.ChanceScore(score: number): number
	return 1 + math.max(score - Config.ScoreReussite, 0) * 0.75 -- x1 à 18, x2,5 à 20 : x10 dès le premier niveau
end
function Config.ChanceTrefle(niveau: number): number
	return 1 + 0.2 * niveau -- amélioration achetée au shop
end
function Config.PrixTrefle(niveau: number): number
	return math.floor(100 * 1.8 ^ niveau)
end

-- ===== AMÉLIORATIONS =====
-- Salle d'entraînement : multiplie la force gagnée à chaque « huss »
-- EXPONENTIEL : +25 % par niveau, composés. Les premiers niveaux gardent au moins +0,5 chacun
function Config.GainSalle(niveau: number): number
	return math.floor(math.max(1.25 ^ niveau, 1 + 0.5 * niveau) * 10 + 0.5) / 10
end
function Config.TexteGain(niveau: number): string
	local g = Config.GainSalle(niveau)
	return "x" .. (if g < 100 then (string.format("%.1f", g):gsub("%.0$", "")) else Config.Formater(g))
end
function Config.PrixSalle(niveau: number): number
	return math.floor(60 * 1.6 ^ niveau)
end
-- Stade : plus de places pour les supporters, et un stade plus beau
function Config.Places(niveau: number): number
	return 3 + niveau
end
function Config.PrixStade(niveau: number): number
	return ({ 250, 1500, 9000, 60000, 400000 })[niveau + 1] or math.huge
end

-- Où commence et finit chaque environnement (distance depuis la zone de tir)
function Config.LimitesZone(i: number): (number, number)
	local function fin(j)
		local n = Config.Zones[j].dernierNiveau
		return (Config.Distance(n) + Config.Distance(n + 1)) / 2
	end
	local debut = if i == 1 then 32 else fin(i - 1) -- collé à la ligne de fond
	return debut, if i == #Config.Zones then Config.DistanceMax() + 150 else fin(i)
end

-- ===== FAÇONS D'ARRIVER AU PANIER =====
-- poids = fréquence ; duree = secondes de mise en scène avant l'apparition
Config.Entrees = {
	net = { rentre = true, poids = 34, duree = 0.45 }, -- en plein dans le filet
	arceau = { rentre = true, poids = 24, duree = 1.35 }, -- tape l'arceau devant, derrière, puis rentre
	planche = { rentre = true, poids = 24, duree = 0.85 }, -- tape la planche puis rentre
	tours = { rentre = true, poids = 18, duree = 1.95 }, -- tourne sur l'arceau puis tombe dedans
	rebond = { rentre = true, poids = 0, duree = 1.4 }, -- tir raté... qui rebondit au sol et rentre !
	sorti = { rentre = false, poids = 0, duree = 1.15 }, -- tape l'arceau et ressort
	court = { rentre = false, poids = 0, duree = 0.9 }, -- trop court
}
-- 18 ou plus : rentre TOUJOURS. En dessous : raté, sauf rebond chanceux.
-- Plus on est proche de 18, plus on a de chances : 5 % à 0, 17 % à 14, 31 % à 16, 41 % à 17
function Config.ChanceRebond(score: number): number
	return 0.05 + 0.5 * (math.clamp(score, 0, Config.ScoreReussite) / Config.ScoreReussite) ^ 6
end

-- ===== TIR SPÉCIAL : rare, rentre toujours, et garantit au moins un Épique =====
Config.ChanceSpecial = 0.03
Config.TempsSpecial = 2.6 -- la charge avant le tir
Config.BonusSpecial = 50 -- chance multipliée pour ce tir

-- ===== TÉLÉPHONE : points des mini-jeux et bonus =====
Config.Bonus = {
	{ id = "chance", nom = "Chance x2", detail = "5 minutes", prix = 60, duree = 300, icone = "trefle" },
	{ id = "force", nom = "HUSS x2", detail = "Force doublée, 5 minutes", prix = 50, duree = 300, icone = "force" },
	{ id = "tireur", nom = "Tireur automatique", detail = "Il tire à ta place, 3 minutes", prix = 80, duree = 180, icone = "robot" },
}
Config.TempsTireur = 10 -- secondes entre deux tirs du tireur automatique
Config.PointsMax = 25 -- au plus par partie de mini-jeu
Config.TempsPartie = 12 -- secondes pour regagner le droit à PointsMax points
Config.ReservePoints = 75 -- droit maximum mis de côté

-- Grands nombres : 1.2K, 3.4M, 5.6B, 7.8T...
function Config.Formater(n: number): string
	local suites = { "K", "M", "B", "T", "Qa", "Qi" }
	if n < 1000 then
		return tostring(math.floor(n))
	end
	local i = 0
	while n >= 999.95 and i < #suites do
		n /= 1000
		i += 1
	end
	return string.format("%.1f%s", n, suites[i])
end
function Config.TailleBalle(distance: number): number
	return 2 + math.min(distance / 250, 1.4) -- elle doit passer dans l'anneau
end

return Config
