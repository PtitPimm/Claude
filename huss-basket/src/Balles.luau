-- LE SHOP. Les balles s'achètent dans l'ordre, une par une. chance = multiplicateur de chance
local Balles = {}
Balles.Liste = {
	{ nom = "Classique", prix = 0, chance = 1, couleur = Color3.fromRGB(255, 125, 30), matiere = Enum.Material.SmoothPlastic },
	{ nom = "Pastèque", prix = 150, chance = 1.3, couleur = Color3.fromRGB(60, 170, 70), matiere = Enum.Material.SmoothPlastic },
	{ nom = "Bois verni", prix = 600, chance = 1.6, couleur = Color3.fromRGB(160, 100, 55), matiere = Enum.Material.Wood },
	{ nom = "Glaçon", prix = 2000, chance = 2, couleur = Color3.fromRGB(150, 220, 255), matiere = Enum.Material.Ice },
	{ nom = "Galet", prix = 7000, chance = 2.5, couleur = Color3.fromRGB(135, 135, 145), matiere = Enum.Material.Slate },
	{ nom = "Denim", prix = 22000, chance = 3, couleur = Color3.fromRGB(60, 90, 160), matiere = Enum.Material.Fabric },
	{ nom = "Lave", prix = 70000, chance = 3.7, couleur = Color3.fromRGB(255, 70, 20), matiere = Enum.Material.CrackedLava },
	{ nom = "Bonbon", prix = 220000, chance = 4.5, couleur = Color3.fromRGB(255, 120, 190), matiere = Enum.Material.SmoothPlastic },
	{ nom = "Néon", prix = 700000, chance = 5.5, couleur = Color3.fromRGB(190, 60, 255), matiere = Enum.Material.Neon },
	{ nom = "Acier", prix = 2200000, chance = 6.7, couleur = Color3.fromRGB(170, 175, 190), matiere = Enum.Material.DiamondPlate },
	{ nom = "Forêt", prix = 7000000, chance = 8, couleur = Color3.fromRGB(50, 130, 60), matiere = Enum.Material.Grass },
	{ nom = "Cuivre", prix = 22000000, chance = 10, couleur = Color3.fromRGB(205, 115, 60), matiere = Enum.Material.CorrodedMetal },
	{ nom = "Or pur", prix = 70000000, chance = 12, couleur = Color3.fromRGB(255, 200, 50), matiere = Enum.Material.Foil },
	{ nom = "Marbre", prix = 220000000, chance = 15, couleur = Color3.fromRGB(235, 235, 240), matiere = Enum.Material.Marble },
	{ nom = "Émeraude", prix = 700000000, chance = 18, couleur = Color3.fromRGB(30, 200, 110), matiere = Enum.Material.Glass },
	{ nom = "Rubis", prix = 2200000000, chance = 22, couleur = Color3.fromRGB(230, 25, 70), matiere = Enum.Material.Glass },
	{ nom = "Orage", prix = 7000000000, chance = 27, couleur = Color3.fromRGB(90, 140, 255), matiere = Enum.Material.ForceField },
	{ nom = "Soleil", prix = 22000000000, chance = 33, couleur = Color3.fromRGB(255, 235, 90), matiere = Enum.Material.Neon },
	{ nom = "Trou noir", prix = 70000000000, chance = 41, couleur = Color3.fromRGB(15, 10, 30), matiere = Enum.Material.Neon },
	{ nom = "Big Bang", prix = 250000000000, chance = 50, couleur = Color3.fromRGB(255, 255, 255), matiere = Enum.Material.Neon },
}

-- Les traînées sont seulement décoratives
Balles.Trainees = {
	{ nom = "Feu", prix = 0, couleur = ColorSequence.new(Color3.fromRGB(255, 220, 90), Color3.fromRGB(255, 80, 20)) },
	{ nom = "Craie", prix = 300, couleur = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(190, 200, 220)) },
	{ nom = "Menthe", prix = 3000, couleur = ColorSequence.new(Color3.fromRGB(150, 255, 210), Color3.fromRGB(20, 190, 150)) },
	{ nom = "Océan", prix = 25000, couleur = ColorSequence.new(Color3.fromRGB(120, 220, 255), Color3.fromRGB(20, 70, 230)) },
	{ nom = "Barbe à papa", prix = 200000, couleur = ColorSequence.new(Color3.fromRGB(255, 170, 225), Color3.fromRGB(150, 140, 255)) },
	{ nom = "Poison", prix = 1500000, couleur = ColorSequence.new(Color3.fromRGB(200, 255, 60), Color3.fromRGB(40, 160, 30)) },
	{ nom = "Électrique", prix = 12000000, couleur = ColorSequence.new(Color3.fromRGB(255, 255, 170), Color3.fromRGB(60, 140, 255)) },
	{ nom = "Lave en fusion", prix = 100000000, couleur = ColorSequence.new(Color3.fromRGB(255, 240, 120), Color3.fromRGB(200, 20, 10)) },
	{ nom = "Fantôme", prix = 800000000, couleur = ColorSequence.new(Color3.fromRGB(230, 255, 250), Color3.fromRGB(90, 230, 220)) },
	{ nom = "Arc-en-ciel", prix = 6000000000, couleur = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 70, 70)), ColorSequenceKeypoint.new(0.25, Color3.fromRGB(255, 220, 60)), ColorSequenceKeypoint.new(0.5, Color3.fromRGB(80, 230, 110)), ColorSequenceKeypoint.new(0.75, Color3.fromRGB(80, 160, 255)), ColorSequenceKeypoint.new(1, Color3.fromRGB(200, 90, 255)) }) },
	{ nom = "Galaxie", prix = 50000000000, couleur = ColorSequence.new(Color3.fromRGB(220, 140, 255), Color3.fromRGB(30, 10, 90)) },
}

function Balles.Trouver(nom): (any, number?)
	for i, b in Balles.Liste do
		if b.nom == nom then
			return b, i
		end
	end
	return nil
end
function Balles.Trainee(nom): (any, number?)
	for i, t in Balles.Trainees do
		if t.nom == nom then
			return t, i
		end
	end
	return nil
end

return Balles
