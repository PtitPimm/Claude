--!strict
-- LA PRAIRIE, côté joueur seulement (aucun trafic réseau) : de vrais brins d'herbe poussent autour de la caméra.
--   · le monde est découpé en cases de 8 studs ; une case reçoit un carré de brins, jamais plus de deux ;
--   · loin : des brins larges, un triangle chacun ; près : on ajoute des brins fins par-dessus (rien ne disparaît, donc rien ne saute aux yeux) ;
--   · les carrés qui sortent du champ sont réutilisés plus loin : on ne crée presque plus rien une fois lancé ;
--   · le travail est coupé en tranches d'une milliseconde par image ;
--   · si le jeu ralentit, les rayons diminuent d'eux-mêmes.
-- Pour interdire l'herbe sous une de tes constructions, donne-lui l'étiquette (tag) « SansHerbe ».
local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local CASE, PRES, LOIN = 8, 56, 136 -- studs : côté d'une case, rayon des brins fins, rayon des brins larges
local BUDGET = 0.001 -- secondes de calcul par image, au plus
local VENT = 40 -- rayon où l'herbe ondule
local CIEL, FOND = 260, 320 -- d'où part le rayon, et sa longueur
local POUSSE, ENFOUI = 0.45, 1.7 -- durée de la pousse (s), profondeur de départ (studs)
local GRENIER = CFrame.new(0, 10000, 0) -- où attendent les carrés inutilisés

type Sorte = { pres: { string }, petit: string, bord: string, loin: string }
local SORTES: { [Enum.Material]: Sorte } = {
	[Enum.Material.Grass] = { pres = { "Gazon_A", "Gazon_B" }, petit = "Gazon_Petit", bord = "Gazon_Bord", loin = "Gazon_Loin" },
	[Enum.Material.LeafyGrass] = { pres = { "Foret_A", "Foret_A" }, petit = "Foret_Petit", bord = "Foret_Bord", loin = "Foret_Loin" },
}
local COINS = { Vector3.new(0, 0, 0), Vector3.new(-2, 0, -2), Vector3.new(2, 0, -2), Vector3.new(-2, 0, 2), Vector3.new(2, 0, 2) }
local HAUT = Vector3.new(0, 1, 0)

local trouve = ReplicatedStorage:WaitForChild("Prairie", 20)
if not trouve then
	warn("Prairie absente : lance d'abord l'Assembleur (voir le mode d'emploi).")
	return
end
local modeles = trouve :: Instance
local dossier = Instance.new("Folder")
dossier.Name = "PrairieLocale"
dossier.Parent = workspace

----------------------------------------------------------------------- le sol
local rayon = RaycastParams.new()
rayon.FilterType = Enum.RaycastFilterType.Include
rayon.IgnoreWater = false -- l'eau arrête le rayon : pas d'herbe au fond des mares
local function filtrer()
	local t: { Instance } = { workspace.Terrain }
	local objets = workspace:FindFirstChild("Objets")
	if objets then table.insert(t, objets) end
	for _, o in CollectionService:GetTagged("SansHerbe") do table.insert(t, o) end
	rayon.FilterDescendantsInstances = t
end
filtrer()
CollectionService:GetInstanceAddedSignal("SansHerbe"):Connect(filtrer)
CollectionService:GetInstanceRemovedSignal("SansHerbe"):Connect(filtrer)

local function hasard(i: number, k: number, c: number): number
	local v = math.sin(i * 127.1 + k * 311.7 + c * 74.7) * 43758.5453
	return v - math.floor(v)
end
local function ampleur(x: number, z: number): number -- de grandes vagues de hauteur : herbe haute ici, rase là
	return math.clamp(1 + 0.3 * math.sin(x / 19 + 2) * math.cos(z / 15) + 0.12 * math.sin(x / 7 + z / 9), 0.68, 1.35)
end
local function dresser(p: Vector3, n: Vector3, quarts: number): CFrame -- debout sur la pente, puis tourné d'un quart de tour ou plus
	local axe = HAUT:Cross(n)
	local base = CFrame.new(p)
	if axe.Magnitude > 1e-3 then base *= CFrame.fromAxisAngle(axe.Unit, math.acos(math.clamp(n.Y, -1, 1))) end
	return base * CFrame.Angles(0, quarts * math.pi / 2, 0)
end

type Carre = { nom: string, cf: CFrame, a: number, proche: boolean }
-- Que pousse-t-il sur cette case ? nil : le terrain n'est pas encore chargé.
local function etudier(i: number, k: number): { Carre }?
	local x, z = (i + 0.5) * CASE, (k + 0.5) * CASE
	local y: { number }, g: { Sorte | false }, n: { Vector3 } = {}, {}, {}
	local uni, unique = true, nil :: Sorte?
	for c, d in COINS do
		local r = workspace:Raycast(Vector3.new(x + d.X, CIEL, z + d.Z), Vector3.new(0, -FOND, 0), rayon)
		if not r then return nil end
		local s = if r.Instance == workspace.Terrain then SORTES[r.Material] else nil
		y[c], g[c], n[c] = r.Position.Y, s or false, r.Normal
		if c == 1 then unique = s elseif s ~= unique then uni = false end
	end
	if uni and not unique then return {} end
	local a = math.round(ampleur(x, z) * 10) / 10
	local gx, gz = (y[3] + y[5] - y[2] - y[4]) / 8, (y[4] + y[5] - y[2] - y[3]) / 8
	local m = (y[2] + y[3] + y[4] + y[5]) / 4
	local plat = 0
	for c, d in COINS do plat = math.max(plat, math.abs(m + gx * d.X + gz * d.Z - y[c])) end
	if uni and unique and plat < 0.5 and gx * gx + gz * gz < 1.44 then
		local p, nn, q = Vector3.new(x, (y[1] + 4 * m) / 5, z), Vector3.new(-gx, 1, -gz).Unit, math.floor(hasard(i, k, 1) * 4)
		return {
			{ nom = unique.loin, cf = dresser(p, nn, q), a = a, proche = false },
			{ nom = unique.pres[if hasard(i, k, 2) < 0.35 then 2 else 1], cf = dresser(p, nn, q + 1), a = a, proche = true },
		}
	end
	-- case mêlée (bord de chemin, pied de rocher, bosse) : quatre petits carrés, seulement là où l'herbe a sa place
	local t: { Carre } = {}
	for c = 2, 5 do
		local s = g[c]
		if s and n[c].Y > 0.555 then
			local p, q = Vector3.new(x + COINS[c].X, y[c], z + COINS[c].Z), math.floor(hasard(i, k, 1 + c) * 4)
			table.insert(t, { nom = s.bord, cf = dresser(p, n[c], q), a = a, proche = false })
			table.insert(t, { nom = s.petit, cf = dresser(p, n[c], q + 1), a = a, proche = true })
		end
	end
	return t
end

----------------------------------------------------------------------- les carrés, réutilisés
local libres: { [string]: { BasePart } } = {}
local bouge: { BasePart }, vers: { CFrame } = {}, {} -- tout ce qui bouge pendant l'image part en un seul appel
local function deplacer(p: BasePart, cf: CFrame) table.insert(bouge, p); table.insert(vers, cf) end

type Pose = { p: BasePart, nom: string, cf: CFrame }
local pousses: { [BasePart]: { cf: CFrame, t: number } } = {}
local function poser(c: Carre, anime: boolean): Pose?
	local modele = modeles:FindFirstChild(c.nom)
	if not modele then return nil end
	local pile = libres[c.nom]
	local p = if pile then table.remove(pile) else nil
	if not p then
		p = modele:Clone() :: BasePart
		p.Parent = dossier
	end
	local axe = modele:GetAttribute("Haut") :: Vector3 -- l'axe de la pièce qui pointe vers le ciel
	local taille = (modele :: BasePart).Size * (Vector3.new(1, 1, 1) + axe * (c.a - 1))
	if (p.Size - taille).Magnitude > 0.01 then p.Size = taille end
	local cf = c.cf * CFrame.new((modele:GetAttribute("Centre") :: Vector3) * Vector3.new(1, c.a, 1)) * (modele:GetAttribute("Rotation") :: CFrame)
	if anime then pousses[p] = { cf = cf, t = 0 }; deplacer(p, cf - HAUT * ENFOUI) else deplacer(p, cf) end
	return { p = p, nom = c.nom, cf = cf }
end
local function ranger(t: { Pose })
	for _, q in t do
		pousses[q.p] = nil
		deplacer(q.p, GRENIER)
		local pile = libres[q.nom]
		if pile then table.insert(pile, q.p) else libres[q.nom] = { q.p } end
	end
	table.clear(t)
end

----------------------------------------------------------------------- les cases autour de la caméra
type Case = { x: number, z: number, y: number, loin: { Pose }, pres: { Pose }, fin: boolean }
local cases: { [number]: Case } = {}
local spirale: { Vector3 } = {} -- cases voisines, de la plus proche à la plus lointaine
do
	local r = math.ceil(LOIN / CASE) + 1
	for i = -r, r do for k = -r, r do table.insert(spirale, Vector3.new(i, 0, k)) end end
	table.sort(spirale, function(a, b) return a.Magnitude < b.Magnitude end)
end
local mobile = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local plafond = if mobile then 0.55 else 1
local qualite = plafond

local curseur, ci, ck, manque = 1, 0, 0, false
local function relancer(ici: Vector3)
	curseur, ci, ck, manque = 1, math.floor(ici.X / CASE), math.floor(ici.Z / CASE), false
	for cle, c in cases do
		local d = (Vector3.new(c.x, c.y, c.z) - ici).Magnitude
		if d > LOIN * qualite + CASE then
			ranger(c.loin); ranger(c.pres); cases[cle] = nil
		elseif c.fin and d > PRES * qualite + CASE then
			ranger(c.pres); c.fin = false
		end
	end
end
local function avancer(ici: Vector3, fin: number)
	while curseur <= #spirale and os.clock() < fin do
		local o = spirale[curseur]
		curseur += 1
		local i, k = ci + o.X, ck + o.Z
		local x, z = (i + 0.5) * CASE, (k + 0.5) * CASE
		local plan2 = Vector3.new(x - ici.X, 0, z - ici.Z).Magnitude
		if plan2 > LOIN * qualite then continue end
		local cle = i * 65536 + k
		local c = cases[cle]
		local pres = plan2 <= PRES * qualite and (not c or (Vector3.new(x, c.y, z) - ici).Magnitude <= PRES * qualite)
		if c and (c.fin or not pres) then continue end
		-- On relit le sol quand la case devient proche : une maison a pu se charger entre-temps.
		local t = etudier(i, k)
		if not t then manque = true; continue end
		local y = if t[1] then t[1].cf.Position.Y else ici.Y
		local d = (Vector3.new(x, y, z) - ici).Magnitude
		if d > LOIN * qualite then continue end
		local neuve = c == nil
		if c then ranger(c.loin) else c = { x = x, z = z, y = y, loin = {}, pres = {}, fin = false }; cases[cle] = c end
		c.fin = d <= PRES * qualite
		for _, q in t do
			if q.proche and not c.fin then continue end
			local pose = poser(q, neuve or q.proche)
			if pose then table.insert(if q.proche then c.pres else c.loin, pose) end
		end
	end
end

----------------------------------------------------------------------- à chaque image
local temps, moyenne, depuis, calme = 0, 1 / 60, 0, 0
RunService.PreRender:Connect(function(dt: number)
	local camera = workspace.CurrentCamera
	if not camera then return end
	local ici = camera.CFrame.Position
	temps += dt; depuis += dt; calme += dt
	moyenne += (math.min(dt, 0.2) - moyenne) * 0.03

	-- 1. le jeu rame : moins d'herbe ; il respire depuis longtemps : on en remet
	local change = false
	if depuis > 2 then
		depuis = 0
		if moyenne > 1 / 40 and qualite > 0.35 then qualite = math.max(0.35, qualite - 0.15); calme = 0; change = true
		elseif moyenne < 1 / 55 and qualite < plafond and calme > 30 then qualite = math.min(plafond, qualite + 0.1); calme = 0; change = true end
		if manque then change = true end
	end

	-- 2. la caméra a changé de case : on range ce qui est loin, on fait pousser ce qui approche
	if change or temps == dt or math.floor(ici.X / CASE) ~= ci or math.floor(ici.Z / CASE) ~= ck then relancer(ici) end
	avancer(ici, os.clock() + BUDGET)

	-- 3. les nouveaux carrés sortent de terre
	for p, q in pousses do
		q.t += dt / POUSSE
		if q.t >= 1 then pousses[p] = nil; deplacer(p, q.cf) else deplacer(p, q.cf - HAUT * ENFOUI * (1 - q.t) ^ 2) end
	end

	-- 4. le vent : des vagues qui traversent le pré, sauf sur mobile ou si le joueur a réduit les animations
	local vent = workspace.GlobalWind * Vector3.new(1, 0, 1)
	if not mobile and not GuiService.ReducedMotionEnabled and vent.Magnitude > 0.1 then
		local sens, force = vent.Unit, math.min(vent.Magnitude / 10, 1.5)
		local axe = HAUT:Cross(sens)
		for _, o in spirale do
			if o.Magnitude * CASE > VENT then break end
			local c = cases[(ci + o.X) * 65536 + ck + o.Z]
			if not c or not c.fin then continue end
			local s = (c.x * sens.X + c.z * sens.Z) * 0.16
			local f = force * (0.45 + math.sin(temps * 1.5 - s) + 0.45 * math.sin(temps * 3.3 - s * 2.1 + c.z * 0.2))
			local rot, glisse = CFrame.fromAxisAngle(axe, f * 0.02), sens * f * 0.05
			for _, q in c.pres do if not pousses[q.p] then deplacer(q.p, CFrame.new(q.cf.Position + glisse) * rot * q.cf.Rotation) end end
		end
	end

	if #bouge > 0 then
		workspace:BulkMoveTo(bouge, vers, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(bouge); table.clear(vers)
	end
end)
