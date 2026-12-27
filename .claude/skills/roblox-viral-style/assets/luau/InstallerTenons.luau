--[[ INSTALLER LES TENONS (studs) - a coller dans la barre de commande de Roblox Studio.
     1. Dans Studio : Asset Manager > importer stud_color.png et stud_normal.png.
     2. Copier leurs identifiants ci-dessous.
     3. Coller tout ce script dans la barre de commande (View > Command Bar), puis Entree.
     Relancer le script ne casse rien. Ctrl+Z annule. ]]
local COULEUR = 0 -- identifiant de stud_color.png
local RELIEF = 0 -- identifiant de stud_normal.png
local ECART = nil -- studs entre deux tenons ; nil = automatique (1 couloir, 2 allee de tir)

assert(COULEUR ~= 0 and RELIEF ~= 0, "Remplis d'abord COULEUR et RELIEF avec tes identifiants d'images.")
local MaterialService = game:GetService("MaterialService")
local Historique = game:GetService("ChangeHistoryService")
local allee = workspace:FindFirstChild("LigneDeTir") ~= nil
local ecart = ECART or (if allee then 2 else 1)

local function variante(nom: string, studsParTuile: number)
	local v = MaterialService:FindFirstChild(nom) or Instance.new("MaterialVariant")
	v.Name = nom
	v.BaseMaterial = Enum.Material.Plastic
	v.ColorMap = "rbxassetid://" .. COULEUR
	v.NormalMap = "rbxassetid://" .. RELIEF
	v.StudsPerTile = studsParTuile -- l'image contient 4 x 4 tenons
	v.Parent = MaterialService
end
variante("Tenons", 4 * ecart)
variante("TenonsMob", 4)

local FACES = { "TopSurface", "BottomSurface", "FrontSurface", "BackSurface", "LeftSurface", "RightSurface" }
local n = 0
for _, p in workspace:GetDescendants() do
	if p:IsA("Part") and p.Material == Enum.Material.Plastic then
		p.MaterialVariant = if p:FindFirstAncestor("Mobs") then "TenonsMob" else "Tenons"
		for _, f in FACES do
			(p :: any)[f] = Enum.SurfaceType.Smooth
		end
		n += 1
	end
end
Historique:SetWaypoint("Tenons installes")
print(("Tenons poses sur %d pieces"):format(n))
