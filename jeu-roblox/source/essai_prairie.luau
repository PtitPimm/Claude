--!nocheck
-- Essai du script « Nature » sans Studio : faux ciel, vrai script. On promène une caméra, puis on compare chaque carré d'herbe
-- à celui que calcule prairie.py de son côté. On vérifie aussi que les carrés sont bien réutilisés, et que l'herbe s'allège quand le jeu rame.
-- lune run essai_prairie <IlesDuPhare.rbxl> <prairie.json>
local roblox, fs, serde, luau, process = require("@lune/roblox"), require("@lune/fs"), require("@lune/serde"), require("@lune/luau"), require("@lune/process")
local fPlace, fPrairie = table.unpack(process.args)
local J = serde.decode("json", fs.readFile(fPrairie)); local V3, CF, New, Enum = roblox.Vector3.new, roblox.CFrame, roblox.Instance.new, roblox.Enum
local M = { [1] = Enum.Material.Grass, [2] = Enum.Material.LeafyGrass, [0] = Enum.Material.Sand }
local jeu = roblox.deserializePlace(fs.readFile(fPlace)); local ws = jeu:GetService("Workspace"); local terrain = ws:FindFirstChildOfClass("Terrain")
local rayons, camera, boucle, tactile, trous = 0, New("Camera"), nil, false, false
roblox.implementMethod("Workspace", "Raycast", function(_, o)
	rayons += 1; local s = J.sol[`{math.round(o.X)}|{math.round(o.Z)}`]
	if not s or trous then return nil end
	return { Position = V3(o.X, s[1], o.Z), Normal = V3(s[3], s[4], s[5]), Material = M[s[2]], Instance = terrain }
end)
roblox.implementMethod("Workspace", "BulkMoveTo", function(_, p, c) assert(#p == #c, "listes de tailles différentes"); for i, q in p do q.CFrame = c[i] end end)
camera.Parent = ws; ws.CurrentCamera = camera
local faux = {                                                              -- services que lune ne simule pas
	RunService = { PreRender = { Connect = function(_, f) boucle = f end } }, GuiService = { ReducedMotionEnabled = false },
	UserInputService = setmetatable({}, { __index = function(_, k) if k == "TouchEnabled" then return tactile end; return not tactile end }),
}
local faussePartie = { GetService = function(_, n) return faux[n] or jeu:GetService(n) end }
roblox.implementMethod("CollectionService", "GetTagged", function() return {} end)
for _, n in { "GetInstanceAddedSignal", "GetInstanceRemovedSignal" } do roblox.implementMethod("CollectionService", n, function() return { Connect = function() end } end) end
roblox.implementMethod("ReplicatedStorage", "WaitForChild", function(s, n) return s:FindFirstChild(n) end)

-- les modèles, comme l'Assembleur les range
local f = New("Folder"); f.Name = "Prairie"
for nom, q in J.modeles do local p = New("MeshPart"); p.Name = nom; p.Size = V3(table.unpack(q.t)); p:SetAttribute("Centre", V3(table.unpack(q.c))); p:SetAttribute("Rotation", CF.new()); p:SetAttribute("Haut", V3(0, 1, 0)); p.Parent = f end
f.Parent = jeu:GetService("ReplicatedStorage")
local script = jeu:GetService("StarterPlayer"):FindFirstChildOfClass("StarterPlayerScripts"):FindFirstChild("Nature")
local env = { game = faussePartie, workspace = ws, script = script, Enum = Enum, Vector3 = roblox.Vector3, CFrame = CF, Instance = roblox.Instance, RaycastParams = { new = function() return {} end }, warn = warn, print = print }
local function lancer() local d = ws:FindFirstChild("PrairieLocale"); if d then d:Destroy() end; luau.load(luau.compile(script.Source), { debugName = "Nature", environment = env })() end
local function images(n, dt) for _ = 1, n do boucle(dt or 1 / 60) end end
local function visibles() local t, n = {}, 0; for _, p in ws.PrairieLocale:GetChildren() do if p.CFrame.Position.Y < 5000 then table.insert(t, p); n += 1 end end; return t, n, #ws.PrairieLocale:GetChildren() end
local tous = true; local function dire(ok, t) tous = tous and ok; print(if ok then "✅" else "❌", t) end

lancer(); local crees
for v, vue in J.vues do
	camera.CFrame = CF.new(V3(table.unpack(vue.oeil))); local r0 = rayons; images(700)
	local t, n, total = visibles(); local par, manque, trop, pire = {}, 0, 0, 0
	for _, p in t do local c = p.CFrame.Position; local k = `{p.Name}|{math.floor(c.X / 4)}|{math.floor(c.Z / 4)}`; par[k] = par[k] or {}; table.insert(par[k], p) end
	for _, a in vue.carres do                                           -- a : nom, centre attendu, hauteur attendue
		local mieux = 1e9
		for i = -1, 1 do for k = -1, 1 do for _, p in par[`{a[1]}|{math.floor(a[2] / 4) + i}|{math.floor(a[4] / 4) + k}`] or {} do mieux = math.min(mieux, (p.CFrame.Position - V3(a[2], a[3], a[4])).Magnitude + math.abs(p.Size.Y - a[5])) end end end
		if mieux > 0.6 then manque += 1 else pire = math.max(pire, mieux) end
	end
	dire(manque == 0 and pire < 0.35 and n <= vue.max + 60, string.format("vue %d : %d carrés affichés, %d/%d attendus retrouvés, écart max %.2f stud (vent compris), %d rayons", v, n, #vue.carres - manque, #vue.carres, pire, rayons - r0)); crees = total
end
camera.CFrame = CF.new(V3(table.unpack(J.vues[1].oeil))); images(700); local _, _, apres = visibles(); dire(apres <= crees * 1.15, string.format("réemploi : %d pièces en tout après %d vues, %d après être revenu au départ", crees, #J.vues, apres))
local _, avant = visibles(); images(500, 1 / 20); local _, rame = visibles(); dire(rame < avant * 0.6, string.format("jeu qui rame (20 images/s) : %d carrés → %d", avant, rame))
trous = true; lancer(); images(200); local _, vide = visibles(); trous = false; images(900); local _, plein = visibles(); dire(vide == 0 and plein > 100, string.format("terrain pas encore chargé : %d carré, puis %d une fois chargé", vide, plein))
tactile = true; lancer(); images(700); local _, mob = visibles(); dire(mob < avant * 0.5, string.format("sur téléphone : %d carrés au lieu de %d", mob, avant))
print(if tous then "ESSAIS DE LA PRAIRIE : TOUS RÉUSSIS" else "ESSAIS DE LA PRAIRIE : ÉCHEC")
