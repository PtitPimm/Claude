--!nocheck
-- L'ASSEMBLEUR : pose le kit importé (KitIlesDuPhare.glb) sur l'île.
-- À lancer une seule fois, dans la barre de commande de Studio :
--     require(game.ServerStorage.Assembleur)()
-- Relançable sans risque : il efface d'abord ce qu'il avait posé.

local Http = game:GetService("HttpService")
local Materiaux = game:GetService("MaterialService")
local Lumiere = game:GetService("Lighting")
local Terrain = workspace.Terrain
local NOM = "Objets"

local D = Http:JSONDecode(script.Donnees.Value)          -- fiches du kit, placements, teintes
local V3, CF = Vector3.new, CFrame.new
local v3 = function(t) return V3(t[1], t[2], t[3]) end
local c3 = function(t) return Color3.fromRGB(t[1], t[2], t[3]) end

----------------------------------------------------------------------- 1. retrouver les pièces du kit
local cles = {}
for objet, f in D.kit do
	for matiere in f.pieces do table.insert(cles, objet .. "__" .. matiere) end
end
table.sort(cles, function(a, b) return #a > #b end)       -- les noms longs d'abord : « Crepi_Rouge » avant « Crepi »
local function cleDe(nom)
	for _, c in cles do if string.sub(nom, 1, #c) == c then return c end end
	return nil
end
local function chercherKit()
	local pieces, n = {}, 0
	for _, ou in { workspace, game:GetService("ServerStorage") } do
		for _, p in ou:GetDescendants() do
			if p:IsA("MeshPart") and not p:FindFirstAncestor(NOM) then
				local c = cleDe(p.Name) or (p.Parent and cleDe(p.Parent.Name))
				if c and not pieces[c] then pieces[c] = p; n += 1 end
			end
		end
		if n > 0 then break end
	end
	return pieces, n
end

----------------------------------------------------------------------- 2. échelle et orientation de l'import
-- Peu importe l'unité ou l'axe choisis à l'import : on compare la position réelle des pièces à celle prévue.
local function reperer(pieces)
	local P = {}
	for c, p in pieces do
		local o, m = string.match(c, "^(.-)__(.+)$")
		table.insert(P, { prevu = v3(D.kit[o].pos) + v3(D.kit[o].pieces[m].c), vu = p.CFrame.Position, nom = c })
	end
	table.sort(P, function(a, b) return a.nom < b.nom end)
	local function loin(note) local m, k = -1, nil; for _, q in P do local d = note(q); if d > m then m, k = d, q end end; return k end
	local A = P[1]
	local B = loin(function(q) return (q.prevu - A.prevu).Magnitude end)
	local C = loin(function(q) return (q.prevu - A.prevu):Cross(B.prevu - A.prevu).Magnitude end)
	local function base(k)
		local x = (B[k] - A[k]).Unit; local c = C[k] - A[k]; local z = (c - x * c:Dot(x)).Unit
		return CFrame.fromMatrix(V3(0, 0, 0), x, z:Cross(x), z)
	end
	local R = base("vu") * base("prevu"):Inverse()
	local s = (B.vu - A.vu).Magnitude / (B.prevu - A.prevu).Magnitude
	local pire, qui = 0, ""
	for _, q in P do
		local e = ((A.vu + R:VectorToWorldSpace(q.prevu - A.prevu) * s) - q.vu).Magnitude / s
		if e > pire then pire, qui = e, q.nom end
	end
	return R, s, pire, qui
end

----------------------------------------------------------------------- 3. gabarits
local COLLISION = { Boite = "Box", Coque = "Hull", Precis = "PreciseConvexDecomposition", Tronc = "Default" }
local SANS_OMBRE = { "Herbe_Haute", "Fougere", "Fleurs_", "Marguerites", "Coquelicots", "Lavande", "Trefles", "Grandes_Feuilles", "Lierre", "Roseaux", "Gazon_", "Foret_", "Guirlande", "Nenuphars", "Nuage_Ecume", "Cascade", "Rive_" }     -- plantes, brins et écume : trop fins pour que leur ombre vaille son prix
local function commence(nom, liste) for _, d in liste do if string.sub(nom, 1, #d) == d then return true end end; return false end
local function gabarits(pieces, R, s)
	local G, sansPBR = {}, 0
	for c, src in pieces do
		local objet, matiere = string.match(c, "^(.-)__(.+)$")
		local f = D.kit[objet]; local fp = f.pieces[matiere]
		local p = src:Clone()
		for _, e in p:GetChildren() do if not e:IsA("SurfaceAppearance") then e:Destroy() end end
		p.Name = matiere
		p.Anchored, p.CanTouch, p.Massless = true, false, true
		p.Color, p.Transparency = Color3.new(1, 1, 1), 0
		p.CastShadow = not commence(objet, SANS_OMBRE)
		local arbre = string.find(objet, "^Arbre") or string.find(objet, "^Sapin") or objet == "Palmier"
		local coll = if arbre then (if matiere == "Ecorce" then "Tronc" else "Non") else f.collision
		if matiere == "Feuillage" or matiere == "Palmes" then coll = "Non" end
		p.CanCollide = coll ~= "Non"
		p.CanQuery = coll ~= "Non"
		pcall(function() p.CollisionFidelity = Enum.CollisionFidelity[COLLISION[coll] or "Box"] end)
		pcall(function() p.RenderFidelity = Enum.RenderFidelity.Automatic end)
		pcall(function() p.DoubleSided = false end)
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		if sa then
			sa.Name = "Texture"
			sa.Color = if D.teintes[matiere] then c3(D.teintes[matiere]) else Color3.new(1, 1, 1)
			if matiere == "Feuillage" or matiere == "Palmes" then sa.AlphaMode = Enum.AlphaMode.Transparency end
		else
			sansPBR += 1
			if D.teintes[matiere] then p.Color = c3(D.teintes[matiere]) end
		end
		local rot = R:Inverse() * src.CFrame.Rotation            -- rotation propre de la pièce dans le repère du kit
		G[objet] = G[objet] or {}
		table.insert(G[objet], { p = p, c = v3(fp.c), rot = rot, taille = src.Size / s, matiere = matiere })
	end
	return G, sansPBR
end

----------------------------------------------------------------------- 4. le terrain reçoit les mêmes textures
local SOLS = {
	{ "Herbe", "Grass", 18, "Organic" }, { "SolForet", "LeafyGrass", 18, "Organic" }, { "Sable", "Sand", 20, "Organic" },
	{ "Roche", "Rock", 24, "Organic" }, { "Sentier", "Ground", 14, "Organic" }, { "Paves", "Pavement", 16, "Regular" },
}
local function habillerSols(pieces)
	local faits = 0
	for _, t in SOLS do
		local p = pieces["Echantillon_" .. t[1] .. "__" .. t[1]]
		local sa = p and p:FindFirstChildOfClass("SurfaceAppearance")
		if sa then
			local nom = "Ile_" .. t[1]
			local mv = Materiaux:FindFirstChild(nom) or Instance.new("MaterialVariant")
			mv.Name, mv.BaseMaterial, mv.StudsPerTile = nom, Enum.Material[t[2]], t[3]
			pcall(function() mv.MaterialPattern = Enum.MaterialPattern[t[4]] end)
			for _, carte in { "ColorMap", "NormalMap", "RoughnessMap" } do mv[carte] = sa[carte] end
			mv.Parent = Materiaux
			Materiaux:SetBaseMaterialOverride(Enum.Material[t[2]], nom)
			faits += 1
		end
	end
	return faits
end

-- Le fichier ne contient que la forme du terrain. Si Studio n'en a pas déduit les collisions, on le réécrit sur place.
local rayon = RaycastParams.new()
rayon.FilterType = Enum.RaycastFilterType.Include
rayon.FilterDescendantsInstances = { Terrain }
rayon.IgnoreWater = true
local function hauteur(x, z, y)
	local r = workspace:Raycast(V3(x, y + 24, z), V3(0, -60, 0), rayon)
	return r and r.Position.Y
end
local function collisionsTerrain()
	if hauteur(0, 30, 10) then return true end
	pcall(function()
		local zone = Region3.new(V3(-320, -32, -320), V3(320, 128, 320))
		local v = Terrain:ReadVoxelChannels(zone, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
		Terrain:WriteVoxelChannels(zone, 4, v)
	end)
	return hauteur(0, 30, 10) ~= nil
end

----------------------------------------------------------------------- 5. poser
local RAYON = { Reperes = { "Phare", "Moulin", "Moulin_Ailes", "Arbre_Geant", "Arche_Ruine", "Voilier", "Portail" }, Batiments = { "Maison", "Etal", "Fontaine", "Puits" }, Ouvrages = { "Pont", "Cascade", "Nuage", "Rive_" }, Rochers = { "Rocher", "Falaise", "Paroi", "Affleurement", "Cristal" }, Nature = { "Arbre", "Sapin", "Palmier", "Buisson", "Fleurs", "Herbe", "Fougere", "Champignon", "Nenuphars", "Roseaux", "Souche", "Marguerites", "Coquelicots", "Lavande", "Trefles", "Grandes_Feuilles", "Lierre" } }
local function dossierDe(objet)
	for _, d in { "Reperes", "Batiments", "Ouvrages", "Rochers", "Nature" } do
		for _, debut in RAYON[d] do if string.sub(objet, 1, #debut) == debut then return d end end
	end
	return "Mobilier"
end
local function abs(v) return V3(math.abs(v.X), math.abs(v.Y), math.abs(v.Z)) end
local function lumiere(parent, position, portee, force)
	local a = Instance.new("Attachment"); a.Parent = parent; a.CFrame = CF(parent.CFrame:PointToObjectSpace(position))
	local l = Instance.new("PointLight"); l.Range, l.Brightness, l.Shadows, l.Color = portee, force, false, Color3.fromRGB(255, 206, 130); l.Parent = a
end
-- Les images des effets d'eau voyagent sur trois boules témoins du kit.
local function image(pieces, nom)
	local p = pieces["Echantillon_" .. nom .. "__" .. nom]; if not p then return nil end
	local sa = p:FindFirstChildOfClass("SurfaceAppearance")
	local id = if sa then sa.ColorMap else nil
	if not id or id == "" then pcall(function() id = p.TextureID end) end
	return if id and id ~= "" then id else nil
end
-- Le voile animé : trois filets étroits, côte à côte, à des vitesses différentes. Une seule couche transparente devant la chute.
-- Étroits, ils peuvent se tourner vers la caméra sans jamais dépasser de la chute, même vue de côté.
-- Leur courbe vient du fichier : c'est celle de la chute, un demi-stud devant.
local function voile(parent, base, ech, texture, filets)
	for i, q in filets do
		local h, b = Instance.new("Attachment"), Instance.new("Attachment"); h.Name, b.Name = "Levre" .. i, "Pied" .. i; h.Parent, b.Parent = parent, parent
		local ta, tb, x = v3(q.ta), v3(q.tb), V3(1, 0, 0)
		h.CFrame = parent.CFrame:ToObjectSpace(base * CFrame.fromMatrix(v3(q.a) * ech, ta, x))
		b.CFrame = parent.CFrame:ToObjectSpace(base * CFrame.fromMatrix(v3(q.b) * ech, tb, x))
		local f = Instance.new("Beam"); f.Name = "Filet" .. i; f.Attachment0, f.Attachment1 = h, b
		f.CurveSize0, f.CurveSize1, f.Width0, f.Width1 = q.ca, q.cb, q.l0, q.l1
		f.Texture = texture; f.TextureLength, f.TextureMode, f.TextureSpeed = q.tuile, Enum.TextureMode.Wrap, q.v
		f.FaceCamera, f.Segments, f.ZOffset, f.LightInfluence, f.LightEmission = true, 10, 0.4, 1, 0.1
		f.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.12, 0.2), NumberSequenceKeypoint.new(0.85, 0.15), NumberSequenceKeypoint.new(1, 0.6) })
		f:SetAttribute("Portee", 420); f:AddTag("EffetProche"); f.Parent = parent
	end
end
local function poser(G, racine, solOK, texVoile)
	local dossiers, n, recales, manquants = {}, 0, 0, {}
	for _, d in { "Reperes", "Batiments", "Ouvrages", "Mobilier", "Rochers", "Nature" } do
		local f = Instance.new("Folder"); f.Name = d; f.Parent = racine; dossiers[d] = f
	end
	for _, e in D.placements do
		local g = G[e.o]
		if not g then manquants[e.o] = true; continue end
		local pos = v3(e.p)
		if e.s and solOK then
			local y = hauteur(pos.X, pos.Z, pos.Y)
			if y and math.abs(y + e.s - pos.Y) < 6 then pos = V3(pos.X, y + e.s, pos.Z); recales += 1 end
		end
		local ech = if type(e.e) == "table" then v3(e.e) else V3(1, 1, 1) * (e.e or 1)
		local base = CF(pos) * CFrame.Angles(0, math.rad(e.r), 0)
		local seul = #g == 1
		local modele = if seul then nil else Instance.new("Model")
		local premier
		for _, k in g do
			local p = k.p:Clone()
			p.Size = k.taille * abs(k.rot:Inverse():VectorToWorldSpace(ech))
			p.CFrame = base * CF(k.c * ech) * k.rot
			if e.t and (k.matiere == "Feuillage" or k.matiere == "Palmes") then
				local sa = p:FindFirstChildOfClass("SurfaceAppearance"); if sa then sa.Color = c3(e.t) else p.Color = c3(e.t) end
			end
			if e.tourne then p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p:SetAttribute("Axe", base.LookVector); p:SetAttribute("Centre", pos); p:AddTag("Tourne") end
			if seul then p.Name = e.o; p.Parent = dossiers[dossierDe(e.o)] else p.Parent = modele end
			premier = premier or p
			n += 1
		end
		if modele then modele.Name = e.o; modele.WorldPivot = base; modele.Parent = dossiers[dossierDe(e.o)] end
		if e.o == "Lanterne" then lumiere(premier, base * V3(2.1, 7.7, 0), 18, 0.8) end
		if e.o == "Phare" then lumiere(premier, base * V3(0, 56, 0), 60, 2) end
		if e.vague then local r = premier; r:SetAttribute("Phase", e.vague); r:AddTag("Rive") end
		if D.voiles[e.o] and texVoile then voile(premier, base, ech, texVoile, D.voiles[e.o]) end
	end
	return n, recales, manquants
end

----------------------------------------------------------------------- 5 bis. la prairie : ses modèles attendent dans ReplicatedStorage, le script « Nature » les sème autour du joueur
local function preparerPrairie(G)
	local ou = game:GetService("ReplicatedStorage")
	local ancien = ou:FindFirstChild("Prairie"); if ancien then ancien:Destroy() end
	local f = Instance.new("Folder"); f.Name = "Prairie"
	local n = 0
	for objet, g in G do
		if commence(objet, { "Gazon_", "Foret_" }) then
			local k = g[1]; local p = k.p:Clone(); p.Name = objet
			p.Size = k.taille
			p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
			pcall(function() p.RenderFidelity = Enum.RenderFidelity.Precise end)          -- déjà léger : inutile que Roblox le simplifie encore
			p:SetAttribute("Centre", k.c); p:SetAttribute("Rotation", k.rot); p:SetAttribute("Haut", abs(k.rot:Inverse():VectorToWorldSpace(V3(0, 1, 0))))
			p.Parent = f; n += 1
		end
	end
	f.Parent = ou
	return n
end

----------------------------------------------------------------------- 6. le soleil, au bon endroit
-- On cherche l'heure et la latitude qui placent le soleil au sud-ouest : il éclaire de face ce que voit le joueur à l'arrivée.
local function reglerSoleil()
	local but = V3(-0.45, 0.59, 0.67).Unit
	local h0, l0 = Lumiere.ClockTime, Lumiere.GeographicLatitude
	local ok = pcall(function()
		local mieux, h, l = -2, h0, l0
		for heure = 8, 17, 0.25 do
			for lat = -90, 90, 5 do
				Lumiere.ClockTime, Lumiere.GeographicLatitude = heure, lat
				local d = Lumiere:GetSunDirection():Dot(but)
				if d > mieux then mieux, h, l = d, heure, lat end
			end
		end
		Lumiere.ClockTime, Lumiere.GeographicLatitude = h, l
	end)
	if not ok then Lumiere.ClockTime, Lumiere.GeographicLatitude = h0, l0 end
	return Lumiere.ClockTime, Lumiere.GeographicLatitude
end

return function()
	local t = os.clock()
	local pieces, n = chercherKit()
	if n == 0 then
		error("Kit introuvable. Importe d'abord KitIlesDuPhare.glb (File > Import), puis relance cette ligne.", 0)
	end
	local R, s, pire, qui = reperer(pieces)
	if pire > 1.5 then
		error(string.format("Le kit a été déplacé ou déformé après l'import (écart de %.1f studs sur « %s »). Supprime-le, réimporte-le sans rien bouger, puis relance.", pire, qui), 0)
	end
	local ancien = workspace:FindFirstChild(NOM); if ancien then ancien:Destroy() end
	local G, sansPBR = gabarits(pieces, R, s)
	local sols = habillerSols(pieces)
	local solOK = collisionsTerrain()
	local racine = Instance.new("Folder"); racine.Name = NOM
	local poses, recales, manquants = poser(G, racine, solOK, image(pieces, "Eau"))
	local brins = preparerPrairie(G)
	for _, em in workspace:GetDescendants() do             -- les particules d'eau reçoivent les images peintes
		if em:IsA("ParticleEmitter") and em:GetAttribute("Image") then local id = image(pieces, em:GetAttribute("Image")); if id then em.Texture = id end end
	end
	racine.Parent = workspace
	local heure, lat = reglerSoleil()
	-- le kit d'origine quitte la scène : il reste dans ServerStorage pour tes futurs ajouts
	local kit = pieces[cles[1]] or select(2, next(pieces))
	local haut = kit; while haut.Parent and haut.Parent ~= workspace and haut.Parent ~= game:GetService("ServerStorage") do haut = haut.Parent end
	if haut.Parent == workspace then haut.Name = "KitIlesDuPhare"; haut.Parent = game:GetService("ServerStorage") end
	pcall(function() game:GetService("ChangeHistoryService"):SetWaypoint("Assembleur : îles du Phare") end)
	print(string.format("✅ %d pièces posées (%d calées sur le relief), %d/6 textures de sol, %d modèles d'herbe, échelle d'import ×%.3f, soleil %.2f h / %d°, en %.1f s", poses, recales, sols, brins, s, heure, lat, os.clock() - t))
	if n < #cles then warn(string.format("⚠️ %d pièces du kit manquent sur %d", #cles - n, #cles)) end
	for o in manquants do warn("⚠️ objet absent du kit : " .. o) end
	if sansPBR > 0 then warn(string.format("⚠️ %d pièces sans texture : l'envoi des images n'est peut-être pas fini. Attends une minute, puis réimporte.", sansPBR)) end
	if not solOK then warn("⚠️ le terrain ne répond pas aux rayons : les objets sont posés aux hauteurs calculées.") end
	return { poses = poses, brins = brins, recales = recales, echelle = s, ecart = pire, sols = sols, sansPBR = sansPBR }
end
