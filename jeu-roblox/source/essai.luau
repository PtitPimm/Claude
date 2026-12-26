--!nocheck
-- Essai de l'Assembleur sans Studio : on simule l'import du kit (échelle et orientation quelconques), on lance le vrai script,
-- puis on compare la position de chaque pièce posée à celle calculée par ailleurs (attendu.json, écrit par Python).
local roblox, fs, serde, luau, process = require("@lune/roblox"), require("@lune/fs"), require("@lune/serde"), require("@lune/luau"), require("@lune/process")
local fPlace, fDonnees, fAttendu = table.unpack(process.args)
local D, attendu = serde.decode("json", fs.readFile(fDonnees)), serde.decode("json", fs.readFile(fAttendu))
local V3, CF, New = roblox.Vector3.new, roblox.CFrame, roblox.Instance.new
local function cle(x, z) return `{math.round(x * 100)}|{math.round(z * 100)}` end
local sol = {}; for _, e in D.placements do if e.s then sol[cle(e.p[1], e.p[3])] = e.p[2] - e.s end end
roblox.implementMethod("Workspace", "Raycast", function(_, o) local y = sol[cle(o.X, o.Z)] or 10; return { Position = V3(o.X, y, o.Z) } end)        -- sol simulé : le relief calculé
roblox.implementMethod("Lighting", "GetSunDirection", function(l)                                                                     -- modèle G3D approché
	local a, t = 2 * math.pi * l.ClockTime / 24, math.rad(l.GeographicLatitude - 23.5); return V3(math.sin(a) * math.cos(t), -math.cos(a) * math.cos(t), math.sin(t)) end)
roblox.implementMethod("MaterialService", "SetBaseMaterialOverride", function() end)
roblox.implementMethod("Terrain", "ReadVoxelChannels", function() return {} end); roblox.implementMethod("Terrain", "WriteVoxelChannels", function() end)
roblox.implementMethod("HttpService", "JSONDecode", function(_, s) return serde.decode("json", s) end)
roblox.implementMethod("ChangeHistoryService", "SetWaypoint", function() end)

local function essai(titre, ech, R, dec, suffixe, casse, anonyme)
	local jeu = roblox.deserializePlace(fs.readFile(fPlace)); local ws = jeu:GetService("Workspace")
	local kit = New("Model"); kit.Name = "KitIlesDuPhare"; kit.Parent = ws
	for o, f in D.kit do for m, p in f.pieces do
		local mo = New("Model"); mo.Name = if anonyme then `{o}__{m}_Node` else `{o}__{m}`; mo.Parent = kit
		local mp = New("MeshPart"); mp.Name = if anonyme then m else `{o}__{m}{suffixe}`; mp.Size = V3(table.unpack(p.t)) * ech; mp.CFrame = R * CF.new((V3(table.unpack(f.pos)) + V3(table.unpack(p.c))) * ech) + dec; mp.Parent = mo
		if casse and o == "Phare" then mp.CFrame += V3(9, 0, 0) * ech end
		local sa = New("SurfaceAppearance"); sa.ColorMap = "rbxassetid://1" .. #m; sa.Parent = mp
	end end
	local module = jeu:GetService("ServerStorage"):FindFirstChild("Assembleur")
	local env = { game = jeu, workspace = ws, script = module, Enum = roblox.Enum, Vector3 = roblox.Vector3, CFrame = CF, Color3 = roblox.Color3, Instance = roblox.Instance, Region3 = roblox.Region3, NumberSequence = roblox.NumberSequence, NumberSequenceKeypoint = roblox.NumberSequenceKeypoint, RaycastParams = { new = function() return {} end }, warn = function(...) print("   avertissement :", ...) end }
	local lancer = luau.load(luau.compile(module.Source), { debugName = "Assembleur", environment = env })()
	local ok, r = pcall(lancer)
	if casse then local refus = not ok and string.find(tostring(r), "déplacé ou déformé", 1, true) ~= nil; print(titre, ": refusé avec le bon message =", refus); if not refus then print(r) end; return refus end
	if not ok then print(titre, "ERREUR", r); return false end
	lancer()                                                            -- relance : rien ne doit être posé en double
	local par, n, pire, pireT, absents = {}, 0, 0, 0, 0
	for _, p in ws.Objets:GetDescendants() do if p:IsA("MeshPart") then local objet = if p.Parent:IsA("Model") then p.Parent.Name else p.Name; local c = `{objet}|{if p.Parent:IsA("Model") then p.Name else ""}`; par[c] = par[c] or {}; table.insert(par[c], p); n += 1 end end
	for _, a in attendu do
		local mieux, q = 1e9, nil
		for _, p in par[a.c] or {} do local d = (p.CFrame.Position - V3(table.unpack(a.p))).Magnitude; if d < mieux then mieux, q = d, p end end
		if not q then absents += 1 else pire = math.max(pire, mieux); pireT = math.max(pireT, (q.Size - V3(table.unpack(a.t))).Magnitude) end
	end
	print(string.format("%s : %d pièces posées / %d attendues, absentes %d, écart max position %.3f stud, taille %.3f, échelle lue ×%.4f", titre, n, #attendu, absents, pire, pireT, r.echelle))
	-- l'eau : filets animés sur la courbe de la chute, écume étiquetée, images peintes posées sur les particules
	local filets, rives, images, sansImage, pireF = 0, 0, 0, 0, 0
	for _, o in ws:GetDescendants() do
		if o:IsA("Beam") then
			filets += 1; if o.Texture == "" or not o.Attachment0 or not o.Attachment1 then sansImage += 1 end
			local place = nil; for _, e in D.placements do if e.o == o.Parent.Name or e.o == o.Parent.Parent.Name then place = e end end
			local q = D.voiles[place.o][tonumber(string.match(o.Name, "%d+"))]; local base = CF.new(table.unpack(place.p)) * CF.Angles(0, math.rad(place.r), 0)
			for att, p in { [o.Attachment0] = q.a, [o.Attachment1] = q.b } do pireF = math.max(pireF, ((att.Parent.CFrame * att.CFrame).Position - base * V3(table.unpack(p))).Magnitude) end
		elseif o:HasTag("Rive") then rives += 1
		elseif o:IsA("ParticleEmitter") and o:GetAttribute("Image") then if string.find(o.Texture, "rbxassetid", 1, true) then images += 1 else sansImage += 1 end end
	end
	local prevues = 0; for _, e in D.placements do if e.vague then prevues += 1 end end
	local eau = filets == 6 and rives == prevues and images == 6 and sansImage == 0 and pireF < 0.05
	print(string.format("   eau : %d filets (écart %.3f), %d/%d rubans d'écume, %d effets avec leur image → %s", filets, pireF, rives, prevues, images, if eau then "bon" else "À REVOIR"))
	return eau and n == #attendu and absents == 0 and pire < 0.05 and pireT < 0.05
end
local A = CF.Angles
local bons = { essai("1. import normal", 1, CF.new(), V3(0, 0, 0), "", false), essai("5. pièces renommées par l'import, seul le sous-modèle garde le nom", 1, CF.new(), V3(20, 0, 5), "", false, true), essai("2. en centimètres, tourné de 90°, déplacé", 0.035714, A(0, math.rad(90), 0), V3(400, 12, -80), "_Node", false), essai("3. grand, retourné, incliné", 3.2808, A(math.rad(-90), math.rad(180), 0), V3(-90, 300, 10), "1", false), essai("4. phare déplacé à la main", 1, CF.new(), V3(0, 0, 0), "", true) }
local tous = true; for _, b in bons do tous = tous and b end
print(if tous then "ESSAIS DE L'ASSEMBLEUR : TOUS RÉUSSIS" else "ESSAIS DE L'ASSEMBLEUR : ÉCHEC")
