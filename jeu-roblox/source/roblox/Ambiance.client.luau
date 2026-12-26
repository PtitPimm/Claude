--!strict
-- L'ambiance, côté joueur seulement (aucun trafic réseau) :
--   1. les ailes du moulin tournent ;
--   2. l'écume des rives avance et recule ;
--   3. les effets transparents (voile de la cascade, particules) s'éteignent quand le joueur est loin.
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local VITESSE = math.rad(14) -- ailes, par seconde
local HOULE, PERIODE = 0.16, 5.5 -- écume : hauteur en studs, durée d'un va-et-vient en secondes
local PORTEE_RIVES = 450

-- Suit tous les objets d'une étiquette, même quand le streaming les charge ou les retire.
local function suivre<T>(etiquette: string, prendre: (Instance) -> T?): { [Instance]: T }
	local t: { [Instance]: T } = {}
	local function ajouter(o: Instance) local v = prendre(o); if v ~= nil then t[o] = v end end
	CollectionService:GetInstanceAddedSignal(etiquette):Connect(ajouter)
	CollectionService:GetInstanceRemovedSignal(etiquette):Connect(function(o) t[o] = nil end)
	for _, o in CollectionService:GetTagged(etiquette) do ajouter(o) end
	return t
end
local function depart(o: Instance): CFrame? return if o:IsA("BasePart") then o.CFrame else nil end

local ailes = suivre("Tourne", depart)
local rives = suivre("Rive", depart)

local mobile = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local effets = suivre("EffetProche", function(o: Instance): number?
	if mobile and o:IsA("ParticleEmitter") then o.Rate *= 0.6 end -- une seule fois : modifier un émetteur en continu coûte cher
	return o:GetAttribute("Portee") :: number?
end)

local angle, temps = 0, 0
RunService.PreRender:Connect(function(dt: number)
	angle = (angle + VITESSE * dt) % (2 * math.pi)
	for o, d in ailes do
		local centre, axe = o:GetAttribute("Centre") :: Vector3, o:GetAttribute("Axe") :: Vector3;
		(o :: BasePart).CFrame = CFrame.new(centre) * CFrame.fromAxisAngle(axe, angle) * CFrame.new(-centre) * d
	end

	-- L'écume monte : elle s'élargit ; elle descend : l'eau la recouvre. Une douzaine de rubans, et seulement ceux qui sont proches.
	temps = (temps + dt) % (PERIODE * 1000)
	local camera = workspace.CurrentCamera
	if not camera then return end
	local ici = camera.CFrame.Position
	for o, d in rives do
		if (d.Position - ici).Magnitude < PORTEE_RIVES then
			(o :: BasePart).CFrame = d + Vector3.new(0, HOULE * math.sin(temps * 2 * math.pi / PERIODE + (o:GetAttribute("Phase") :: number)), 0)
		end
	end
end)

local function position(o: Instance): Vector3?
	if o:IsA("Beam") then return if o.Attachment0 then o.Attachment0.WorldPosition else nil end
	local p = o.Parent
	return if p and p:IsA("BasePart") then p.Position else nil
end
while true do
	local camera = workspace.CurrentCamera
	if camera then
		for o, portee in effets do
			local p = position(o)
			if p then
				local e = o :: any
				local loin = (p - camera.CFrame.Position).Magnitude
				local actif = loin < (if e.Enabled then portee + 20 else portee) -- marge : pas de clignotement à la limite
				if e.Enabled ~= actif then e.Enabled = actif end
			end
		end
	end
	task.wait(0.5)
end
