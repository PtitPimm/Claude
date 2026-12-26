--!nocheck
-- Fabrique IlesDuPhare.rbxl : terrain lisse, eau, lumière, zones, point d'arrivée, Assembleur.
-- lune run construire <terrain.bin> <donnees.json> <lieux.json> <sortie.rbxl>
local roblox, fs, serde, process = require("@lune/roblox"), require("@lune/fs"), require("@lune/serde"), require("@lune/process")
local Enum, C3, V3, CF, New = roblox.Enum, roblox.Color3, roblox.Vector3, roblox.CFrame, roblox.Instance.new
local fTerrain, fDonnees, fLieux, sortie = table.unpack(process.args)
local lieux = serde.decode("json", fs.readFile(fLieux))
local jeu = New("DataModel"); local ws = jeu:GetService("Workspace")
local function creer(classe, props, parent) local i = New(classe); for k, v in props do i[k] = v end; i.Parent = parent; return i end
local rgb = C3.fromRGB

-- Monde
ws.StreamingEnabled, ws.StreamingMinRadius, ws.StreamingTargetRadius = true, 128, 1024
ws.StreamOutBehavior, ws.ModelStreamingBehavior = Enum.StreamOutBehavior.Opportunistic, Enum.ModelStreamingBehavior.Improved
ws.FallenPartsDestroyHeight = -200
ws.GlobalWind = V3.new(9, 0, -5)                                  -- fait onduler l'herbe et dériver les nuages
local sp = jeu:GetService("StarterPlayer"); sp.CharacterWalkSpeed, sp.CharacterUseJumpPower, sp.CharacterJumpHeight = 16, false, 7.2

-- Terrain lisse
local t = New("Terrain"); t.Name = "Terrain"; t.SmoothGrid = fs.readFile(fTerrain)
t.Decoration, t.GrassLength = true, 0.3                           -- l'herbe intégrée sert de duvet entre nos brins
t.WaterColor, t.WaterReflectance, t.WaterTransparency, t.WaterWaveSize, t.WaterWaveSpeed = rgb(38, 150, 178), 0.35, 0.55, 0.16, 9
for m, c in { Grass = { 122, 134, 58 }, LeafyGrass = { 92, 96, 52 }, Sand = { 240, 216, 168 }, Rock = { 168, 160, 156 }, Ground = { 188, 148, 104 }, Pavement = { 206, 190, 166 }, Snow = { 240, 246, 255 }, Basalt = { 74, 70, 84 }, Sandstone = { 214, 158, 112 } } do t:SetMaterialColor(Enum.Material[m], rgb(table.unpack(c))) end
t.Parent = ws
creer("Clouds", { Cover = 0.52, Density = 0.55, Color = rgb(255, 250, 244), Enabled = true }, t)

-- Lumière : fin d'après-midi doré, ombres bleutées
local l = jeu:GetService("Lighting")
l.LightingStyle, l.PrioritizeLightingQuality = Enum.LightingStyle.Realistic, true
l.ClockTime, l.GeographicLatitude, l.Brightness, l.ExposureCompensation = 14.5, 65, 2.6, 0.12
l.Ambient, l.OutdoorAmbient = rgb(86, 84, 112), rgb(142, 140, 176)
l.ColorShift_Top, l.ColorShift_Bottom = rgb(255, 226, 180), rgb(0, 0, 0)
l.EnvironmentDiffuseScale, l.EnvironmentSpecularScale, l.GlobalShadows, l.ShadowSoftness = 1, 1, true, 0.25
creer("Atmosphere", { Density = 0.3, Offset = 0.12, Color = rgb(206, 226, 240), Decay = rgb(132, 158, 196), Glare = 0.25, Haze = 1.4 }, l)
creer("BloomEffect", { Intensity = 0.35, Size = 28, Threshold = 1.35 }, l)
creer("ColorCorrectionEffect", { Brightness = 0.02, Contrast = 0.08, Saturation = 0.14, TintColor = rgb(255, 250, 240) }, l)
creer("SunRaysEffect", { Intensity = 0.06, Spread = 0.7 }, l)

-- Point d'arrivée, face au phare
local jouable = creer("Folder", { Name = "Jouable" }, ws)
local a = lieux.apparition
creer("SpawnLocation", { Name = "Arrivee", Size = V3.new(12, 1, 12), CFrame = CF.new(a[1], a[2] + 0.4, a[3]), Anchored = true, Transparency = 1, CanCollide = false, Neutral = true, Duration = 0, TopSurface = Enum.SurfaceType.Smooth }, jouable)

-- Zones et parcelles : invisibles, étiquetées pour les futurs scripts
local z = creer("Folder", { Name = "Zones" }, jouable)
for _, q in lieux.zones do
	local p = creer("Part", { Name = q.nom, Size = V3.new(q.t[1], 90, q.t[2]), CFrame = CF.new(q.c[1], 40, q.c[2]), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Transparency = 1 }, z); p:AddTag("Zone")
end
local pa = creer("Folder", { Name = "Parcelles" }, jouable)
for i, q in lieux.parcelles do
	local p = creer("Part", { Name = "Parcelle" .. i, Shape = Enum.PartType.Cylinder, Size = V3.new(1, 36, 36), CFrame = CF.new(q[1], q[3], q[2]) * CF.Angles(0, 0, math.rad(90)), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Transparency = 1 }, pa); p:AddTag("Parcelle"); p:SetAttribute("Numero", i)
end
local b = creer("Folder", { Name = "Limites" }, jouable)
for i, q in { { 0, -760, 1520, 4 }, { 0, 760, 1520, 4 }, { -760, 0, 4, 1520 }, { 760, 0, 4, 1520 } } do creer("Part", { Name = "Limite" .. i, Size = V3.new(q[3], 400, q[4]), CFrame = CF.new(q[1], 100, q[2]), Anchored = true, Transparency = 1, CanQuery = false, CanTouch = false, CastShadow = false }, b) end

-- Vie : embruns, fumées de cheminée, lucioles
local vie = creer("Folder", { Name = "Vie" }, ws)
local NS, NR, CS = roblox.NumberSequence.new, roblox.NumberRange.new, roblox.ColorSequence.new
local K = roblox.NumberSequenceKeypoint.new
local STYLES = {
	fumee = { Texture = "rbxasset://textures/particles/smoke_main.dds", Color = CS(rgb(236, 232, 240)), Size = NS({ K(0, 0.8), K(1, 4.5) }), Transparency = NS({ K(0, 0.6), K(1, 1) }), Lifetime = NR(4, 6), Rate = 3, Speed = NR(1.6, 2.4), SpreadAngle = roblox.Vector2.new(6, 6), WindAffectsDrag = true, Drag = 0.4, Rotation = NR(0, 360), RotSpeed = NR(-10, 10) },
	lucioles = { Color = CS(rgb(255, 236, 150)), Size = NS(0.22), Transparency = NS({ K(0, 1), K(0.3, 0), K(0.7, 0), K(1, 1) }), Lifetime = NR(4, 7), Rate = 5, Speed = NR(0.3, 0.9), SpreadAngle = roblox.Vector2.new(180, 180), LightEmission = 1 },
}
local FUMEE = "rbxasset://textures/particles/smoke_main.dds"                  -- en attendant l'Assembleur, qui pose les images peintes du kit
local function suite(t) local k = {}; for i, q in t do k[i] = K(q[1], q[2]) end; return NS(k) end
for nom, q in lieux.effets do
	STYLES[nom] = { Texture = FUMEE, Color = CS(rgb(238, 250, 255)), Size = suite(q.taille), Transparency = suite(q.transp), Lifetime = NR(q.duree[1], q.duree[2]), Rate = q.debit, Speed = NR(q.vitesse[1], q.vitesse[2]), SpreadAngle = roblox.Vector2.new(q.ecart, q.ecart), Acceleration = V3.new(q.acc[1], q.acc[2], q.acc[3]), Drag = q.frein,
		LightEmission = 0.25, LightInfluence = 0.6, Rotation = NR(0, 360), RotSpeed = NR(-q.tourne, q.tourne), Orientation = if q.plat then Enum.ParticleOrientation.VelocityPerpendicular else Enum.ParticleOrientation.FacingCamera }
end
for _, e in lieux.vie do
	local p = creer("Part", { Name = e.style, Size = V3.new(table.unpack(e.t)), CFrame = CF.new(table.unpack(e.p)) * CF.Angles(0, math.rad(e.r or 0), 0), Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Transparency = 1 }, vie)
	local props = table.clone(STYLES[e.style]); props.Name = "Particules"
	local q = lieux.effets[e.style]
	if q and e.ech ~= 1 then props.Size = suite({ { 0, q.taille[1][2] * e.ech }, { 1, q.taille[2][2] * e.ech } }); props.Speed = NR(q.vitesse[1] * e.ech, q.vitesse[2] * e.ech) end
	local em = creer("ParticleEmitter", props, p)
	em:SetAttribute("Portee", if q then q.portee else 260); em:AddTag("EffetProche")                     -- éteint par « Ambiance » quand le joueur est loin
	if q then em:SetAttribute("Image", q.image) end
end

-- L'Assembleur et ses données
local ss = jeu:GetService("ServerStorage")
local m = creer("ModuleScript", { Name = "Assembleur", Source = fs.readFile("roblox/Assembleur.luau") }, ss)
creer("StringValue", { Name = "Donnees", Value = fs.readFile(fDonnees) }, m)
local sps = sp:FindFirstChildOfClass("StarterPlayerScripts") or creer("StarterPlayerScripts", {}, sp)
for _, nom in { "Ambiance", "Nature" } do creer("LocalScript", { Name = nom, Source = fs.readFile(`roblox/{nom}.client.luau`) }, sps) end

fs.writeFile(sortie, roblox.serializePlace(jeu))
local r = roblox.deserializePlace(fs.readFile(sortie)); local rt = r:GetService("Workspace"):FindFirstChildOfClass("Terrain")
print(`{sortie} : terrain relu à l'identique = {rt.SmoothGrid == fs.readFile(fTerrain)}, données {#fs.readFile(fDonnees)} caractères, {#r:GetDescendants()} instances`)
