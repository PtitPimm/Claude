--!strict
-- Fait tourner les ailes du moulin, côté joueur seulement (aucun trafic réseau).
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local VITESSE = math.rad(14) -- par seconde
local suivis: { [BasePart]: CFrame } = {}

local function suivre(p: Instance)
	if p:IsA("BasePart") then suivis[p] = p.CFrame end
end
CollectionService:GetInstanceAddedSignal("Tourne"):Connect(suivre)
CollectionService:GetInstanceRemovedSignal("Tourne"):Connect(function(p) suivis[p :: BasePart] = nil end)
for _, p in CollectionService:GetTagged("Tourne") do suivre(p) end

local angle = 0
RunService.RenderStepped:Connect(function(dt)
	angle = (angle + VITESSE * dt) % (2 * math.pi)
	for p, depart in suivis do
		local centre, axe = p:GetAttribute("Centre") :: Vector3, p:GetAttribute("Axe") :: Vector3
		p.CFrame = CFrame.new(centre) * CFrame.fromAxisAngle(axe, angle) * CFrame.new(-centre) * depart
	end
end)
