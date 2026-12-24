-- Sauvegarde automatique (DataStore Roblox)
local Sauvegarde = {}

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

-- Chaque sauvegarde porte un numéro de version qui augmente :
-- une vieille sauvegarde ne peut donc pas en écraser une plus récente.
function Sauvegarde.Enregistrer(magasin, cle, valeurs)
	return (essayer(function()
		return (magasin:UpdateAsync(cle, function(ancien)
			if type(ancien) == "table" and (tonumber(ancien.Version) or 0) > valeurs.Version then
				return nil -- on garde l'ancienne, plus récente
			end
			return valeurs
		end))
	end))
end

return Sauvegarde
