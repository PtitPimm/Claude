-- Sauvegarde automatique (DataStore Roblox)
-- (ModuleScript dans ServerScriptService)
local Sauvegarde = {}

-- Ces nombres ne font que MONTER. On garde toujours la meilleure valeur,
-- donc une vieille sauvegarde ne peut jamais en écraser une plus récente.
-- Astuce pour l'argent : on ne sauvegarde pas « Pièces » (qui baisse quand
-- on achète) mais « gagnées » et « dépensées », qui ne font que monter.
-- Pièces = PiecesGagnees - PiecesDepensees
local NOMBRES = { "Force", "Niveau", "Paniers", "PiecesGagnees", "PiecesDepensees" }

-- Ces listes ne font que grandir (on ne perd jamais une balle ou un fan)
local LISTES = { "Balles", "Fans" }

-- Réessaie plusieurs fois si Roblox ne répond pas
local function essayer(action)
	local attente = 1
	local ok, resultat
	for essai = 1, 4 do
		ok, resultat = pcall(action)
		if ok then
			return true, resultat
		end
		if essai < 4 then
			task.wait(attente)
			attente *= 2
		end
	end
	warn("[Sauvegarde] " .. tostring(resultat))
	return false, nil
end

-- Renvoie (réussi, données). Un nouveau joueur donne : true, nil
function Sauvegarde.Charger(magasin, cle)
	return essayer(function()
		return (magasin:GetAsync(cle))
	end)
end

function Sauvegarde.Enregistrer(magasin, cle, valeurs)
	return (essayer(function()
		return (magasin:UpdateAsync(cle, function(ancien)
			local nouveau = if type(ancien) == "table" then ancien else {}
			for _, champ in NOMBRES do
				nouveau[champ] = math.max(tonumber(nouveau[champ]) or 0, valeurs[champ] or 0)
			end
			for _, champ in LISTES do
				-- union : tout ce qui était déjà là + ce qu'on a maintenant
				local union = {}
				local vus = {}
				for _, id in (if type(nouveau[champ]) == "table" then nouveau[champ] else {}) do
					if type(id) == "string" and not vus[id] then
						vus[id] = true
						table.insert(union, id)
					end
				end
				for id in valeurs[champ] or {} do
					if not vus[id] then
						vus[id] = true
						table.insert(union, id)
					end
				end
				nouveau[champ] = union
			end
			nouveau.BalleEquipee = valeurs.BalleEquipee
			return nouveau
		end))
	end))
end

return Sauvegarde
