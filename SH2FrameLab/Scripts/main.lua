-- SH2FrameLab 0.2.0 for Silent Hill 2 (Steam 17080069) and UE4SS.
-- Only these two settings are ever written. The shader pack is built offline.
local STREAM_ON_START = true
local SHADOW_ON_START = true
local H = require("UEHelpers")
local streamKey = "r.Streaming.NumStaticComponentsProcessedPerFrame"
local shadowKey = "r.Shadow.CacheWholeSceneShadows"
local pc, generation, ready = nil, 0, false
local streaming, burst, shadowRequested, shadowOwned, deadline = STREAM_ON_START, false, SHADOW_ON_START, false, 0

local function log(msg) print("[SH2FrameLab] " .. msg .. "\n") end
local function notify(msg)
    log(msg)
    if not pc then return end
    pcall(function()
        if pc:IsValid() then pc:ClientMessage("SH2FrameLab: " .. msg, FName("SH2FrameLab"), 3.5) end
    end)
end
local function valid()
    return pc and pc:IsValid() and pc:GetFullName():find("SHPlayerControllerPlay", 1, true)
end
local function get(key)
    return H.GetKismetSystemLibrary():GetConsoleVariableIntValue(key)
end
local function set(key, n)
    local e = H.GetEngine()
    assert(e and e:IsValid(), "Engine unavailable")
    H.GetKismetSystemLibrary():ExecuteConsoleCommand(e, key .. " " .. n, valid() and pc or nil)
    assert(get(key) == n, "Change rejected for " .. key)
end

-- Do not overwrite a different value supplied by the game or another mod.
local function restoreStream()
    if not burst then return end
    if get(streamKey) == 50 then set(streamKey, 25) end
    burst = false
end
local function restoreShadow()
    if shadowOwned and get(shadowKey) == 1 then set(shadowKey, 0) end
    shadowOwned = false
end
local function guard(fn, recover)
    return function(...)
        local ok, err = pcall(fn, ...)
        if not ok then
            log(tostring(err))
            if not pcall(recover) then log("Restart the game to restore settings") end
        end
    end
end
local function reset()
    local ok1 = pcall(restoreStream)
    assert(ok1, "Reset incomplete")
end
local function enableShadow()
    if not valid() then notify("Caché de sombras pendiente: cargá una partida") return end
    if get(shadowKey) == 1 then
        notify("Caché de sombras activa")
        return
    end
    if get(shadowKey) ~= 0 or get("r.Shadow.Virtual.Enable") ~= 0
       or get("r.ShadowQuality") <= 0 then
        notify("Caché de sombras no activada: configuración incompatible")
        return
    end
    set(shadowKey, 1)
    shadowOwned = true
    notify("Caché de sombras activada")
end
local function toggleShadow()
    shadowRequested = not shadowRequested
    if shadowRequested then
        enableShadow()
    else
        local wasOwned = shadowOwned
        restoreShadow()
        notify(wasOwned and "Caché de sombras desactivada" or
            (get(shadowKey) == 1 and "Mod desactivado; otro ajuste mantiene la caché activa" or "Caché de sombras desactivada"))
    end
end
-- On the Windows game runtime os.clock uses elapsed milliseconds.
local function now() return math.floor(os.clock() * 1000 + 0.5) end
local function expire(id)
    if id ~= generation or not burst then return end
    local left = deadline - now()
    if left <= 0 then restoreStream() return end
    ExecuteInGameThreadWithDelay(left, guard(function() expire(id) end, restoreStream))
end
local function loaded()
    if not ready or not streaming or not valid() then return end
    deadline = now() + 4000
    if burst or get(streamKey) ~= 25 then return end
    local id = generation
    ExecuteInGameThreadWithDelay(4000, guard(function() expire(id) end, restoreStream))
    burst = true
    set(streamKey, 50)
end
local function restart(ctx)
    ready = false
    generation = generation + 1
    pc = nil
    reset()
    local player = ctx:get()
    if not player:GetFullName():find("SHPlayerControllerPlay", 1, true) then return end
    pc = player
    local id = generation
    ExecuteInGameThreadWithDelay(18000, guard(function()
        if id == generation and valid() then
            ready = true
            if shadowRequested then enableShadow() end
        end
    end, restoreStream))
end
RegisterHook("/Script/Engine.PlayerController:ClientRestart", guard(restart, reset))
RegisterKeyBind(Key.F11, {ModifierKey.CONTROL, ModifierKey.SHIFT}, function()
    ExecuteInGameThread(guard(toggleShadow, restoreShadow))
end)
local hooked = pcall(RegisterHook,
    "/Script/LevelStreaming.StreamableLevelState:HandleLevelLoaded",
    guard(loaded, restoreStream))
if hooked then
    RegisterKeyBind(Key.F8, {ModifierKey.CONTROL}, function()
        ExecuteInGameThread(guard(function()
            streaming = not streaming
            if not streaming then restoreStream() end
            notify("Aumento de carga " .. (streaming and "activado" or "desactivado"))
        end, restoreStream))
    end)
else
    log("Streaming hook unavailable")
end
log("Loaded. Shadow cache starts enabled when compatible. Ctrl+Shift+F11 toggles it; Ctrl+F8 toggles streaming boost.")
