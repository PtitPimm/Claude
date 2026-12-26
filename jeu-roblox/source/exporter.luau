--!strict
-- Relit un .rbxl et l'écrit en JSON pour les contrôles et les aperçus.
-- lune run exporter ../map/IlesDuPhare.rbxl sortie.json
local roblox = require("@lune/roblox")
local fs, serde, process = require("@lune/fs"), require("@lune/serde"), require("@lune/process")
local jeu = roblox.deserializePlace(fs.readFile(process.args[1]))
local pieces = {}
for _, p in jeu:GetService("Workspace"):GetDescendants() do
	if p:IsA("BasePart") and p.ClassName ~= "Terrain" then
		local slim, q = nil, p.Parent
		local chemin = p.Name
		while q and q.ClassName ~= "Workspace" do
			if q:IsA("Model") and q.LevelOfDetail == roblox.Enum.ModelLevelOfDetail.SLIM then slim = q.Name end
			chemin = q.Name .. "/" .. chemin
			q = q.Parent
		end
		local texte, lampe = nil, nil
		for _, e in p:GetChildren() do
			if e.ClassName == "SurfaceGui" then
				local c = e.TextLabel.TextColor3
				texte = { t = e.TextLabel.Text, c = { c.R, c.G, c.B } }
			elseif e.ClassName == "PointLight" then
				lampe = { e.Range, e.Brightness }
			end
		end
		table.insert(pieces, {
			n = p.Name, k = p.ClassName, c = chemin, slim = slim,
			s = { p.Size.X, p.Size.Y, p.Size.Z }, f = { p.CFrame:GetComponents() },
			r = { p.Color.R, p.Color.G, p.Color.B }, t = p.Transparency,
			neon = p.Material == roblox.Enum.Material.Neon, mat = p.Material.Name,
			top = p.TopSurface.Name, cote = p.FrontSurface.Name,
			sol = p.CanCollide, omb = p.CastShadow, anc = p.Anchored, tou = p.CanTouch, qry = p.CanQuery,
			texte = texte, lampe = lampe,
		})
	end
end
fs.writeFile(process.args[2], serde.encode("json", pieces))
print(#pieces, "pièces exportées")
