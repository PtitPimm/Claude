--[[ POSER LES MOBS IMPORTES - a coller dans la barre de commande de Roblox Studio.
     Avant : File > Import 3D, choisir les .glb du dossier mobs (laisser « Ignore Vertex Colors » decoche),
     et les laisser dans Workspace avec leur nom de fichier (couloir_Renard, couloir_oeuf_TRex, couloir_nid...).
     Le script copie chaque modele sur les reperes jaunes « Emplacement_... » de la map. ]]
local mobs = assert(workspace:FindFirstChild("Mobs"), "Ouvre d'abord Map_Couloir.rbxl")
local function modele(nom: string): Model?
	for _, o in workspace:GetChildren() do
		if o:IsA("Model") and (o.Name == nom or o.Name == nom .. ".glb") then
			return o
		end
	end
	return nil
end
local poses, manquants = 0, {}
for _, repere in mobs:GetChildren() do
	local nom = repere.Name:match("^Emplacement_(.+)$")
	if nom then
		local m = modele("couloir_" .. nom)
		if m then
			local c = m:Clone()
			c:ScaleTo(repere:GetAttribute("Echelle") or 1)
			for _, p in c:GetDescendants() do
				if p:IsA("BasePart") then
					p.Anchored = true
					p.CanCollide = false
				end
			end
			-- pose les pieds au sol, au centre du repere
			c:PivotTo(repere.CFrame)
			local centre, taille = c:GetBoundingBox()
			c:PivotTo(c:GetPivot() + Vector3.new(0, repere.Position.Y - (centre.Position.Y - taille.Y / 2), 0))
			c.Parent = mobs
			repere.Transparency = 1
			poses += 1
		else
			manquants[nom] = true
		end
	end
end
local liste = {}
for nom in manquants do
	table.insert(liste, "couloir_" .. nom)
end
print(("%d mobs poses. Modeles pas encore importes : %s"):format(poses, if #liste > 0 then table.concat(liste, ", ") else "aucun"))
