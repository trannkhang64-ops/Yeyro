-- LocalScript: Menu Nut Tron Den Dinh Sat Khung • Keo Gian Phong To Thu Nho • Full Tinh Nang + ESP Dinh Vi (Da Bo AI Nho)
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CoreGui = game:GetService("CoreGui")

local player = Players.LocalPlayer
if not player then
	player = Players.PlayerAdded:Wait()
end

local GUI_NAME = "BongDauBongCleanMenu"
local ESP_NAME = "BongDauBongESPFolder"

local function destroyOldGuis()
	local targets = { CoreGui }
	local pg = player:FindFirstChildOfClass("PlayerGui")
	if pg then table.insert(targets, pg) end
	if typeof(gethui) == "function" then
		local ok, h = pcall(gethui)
		if ok and typeof(h) == "Instance" then table.insert(targets, h) end
	end
	for _, container in ipairs(targets) do
		pcall(function()
			for _, child in ipairs(container:GetChildren()) do
				if child.Name == GUI_NAME or child.Name == ESP_NAME then
					child:Destroy()
				end
			end
		end)
	end
end

destroyOldGuis()

local connections = {}
local function bind(conn)
	if conn then table.insert(connections, conn) end
	return conn
end

local function clearAllBinds()
	for _, c in ipairs(connections) do
		if c and c.Connected then pcall(function() c:Disconnect() end) end
	end
	table.clear(connections)
end

local blockServerSend = true
local espEnabled = false
local loopDelay = 0.16

local function safeFireRemote(remoteObj, ...)
	if blockServerSend or not remoteObj then return false end
	local args = { ... }
	return pcall(function()
		if remoteObj:IsA("RemoteEvent") then
			remoteObj:FireServer(table.unpack(args))
		elseif remoteObj:IsA("RemoteFunction") then
			remoteObj:InvokeServer(table.unpack(args))
		end
	end)
end

local defaults = {
	walkSpeed = 16,
	jumpPower = 50,
	jumpHeight = 7.2,
	sliderSpeed = 120,
	sliderJump = 210,
	savedTexts = {},
	savedCanCollide = {},
	savedTransparency = {},
}

local function isValidNumber(val, minBound, maxBound)
	if typeof(val) ~= "number" or val ~= val or val == math.huge or val == -math.huge then
		return false
	end
	if minBound and val < minBound then return false end
	if maxBound and val > maxBound then return false end
	return true
end

local function getHumanoid()
	local char = player.Character
	return char and char:FindFirstChildOfClass("Humanoid")
end

local function getRootPart()
	local char = player.Character
	return char and (char:FindFirstChild("HumanoidRootPart") or char.PrimaryPart)
end

local function captureDefaults(hum)
	if not hum then return end
	if isValidNumber(hum.WalkSpeed, 4, 120) then defaults.walkSpeed = hum.WalkSpeed end
	if hum.UseJumpPower then
		if isValidNumber(hum.JumpPower, 10, 200) then defaults.jumpPower = hum.JumpPower end
	else
		if isValidNumber(hum.JumpHeight, 2, 40) then defaults.jumpHeight = hum.JumpHeight end
	end
end

do
	local initHum = getHumanoid()
	if initHum then captureDefaults(initHum) end
end

local function computeTargetJumpHeight(rawJumpVal)
	return math.clamp(math.floor((rawJumpVal or defaults.sliderJump) / 4), 7, 80)
end

local function applyJumpToHumanoid(hum, rawJumpVal)
	if not hum then return end
	if hum.UseJumpPower then
		hum.JumpPower = rawJumpVal
	else
		hum.JumpHeight = computeTargetJumpHeight(rawJumpVal)
	end
end

local function restoreJumpToHumanoid(hum)
	if not hum then return end
	if hum.UseJumpPower then
		hum.JumpPower = defaults.jumpPower
	else
		hum.JumpHeight = defaults.jumpHeight
	end
end

local function findBall()
	local root = getRootPart()
	local bestPart = nil
	local bestDist = math.huge
	for _, obj in ipairs(workspace:GetDescendants()) do
		if obj:IsA("BasePart") then
			local n = string.lower(obj.Name)
			if string.find(n, "ball") or string.find(n, "bong") or string.find(n, "orb") or string.find(n, "sphere") then
				if root then
					local d = (obj.Position - root.Position).Magnitude
					if d < bestDist then bestDist = d; bestPart = obj end
				elseif not bestPart then
					bestPart = obj
				end
			end
		end
	end
	return bestPart
end

local function findNearbyBalls(maxRange)
	local char = player.Character
	local root = getRootPart()
	local results = {}
	if not char or not root then return results end
	for _, obj in ipairs(workspace:GetDescendants()) do
		if obj:IsA("BasePart") and not obj.Anchored and not obj:IsDescendantOf(char) then
			local n = string.lower(obj.Name)
			if string.find(n, "ball") or string.find(n, "bong") or string.find(n, "orb") or string.find(n, "sphere") then
				if (obj.Position - root.Position).Magnitude <= (maxRange or 85) then
					table.insert(results, obj)
				end
			end
		end
	end
	return results
end

-- ================= ESP ĐỊNH VỊ VỪA PHẢI =================
local espFolder = Instance.new("Folder")
espFolder.Name = ESP_NAME

local function clearESP()
	for _, item in ipairs(espFolder:GetChildren()) do
		pcall(function() item:Destroy() end)
	end
	espFolder.Parent = nil
end

local function update