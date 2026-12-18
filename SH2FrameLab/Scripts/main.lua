-- SH2FrameLab 0.3.3 for Silent Hill 2 (Steam 17080069), UE4SS, and ModMenu 1.4.0.
local H = require("UEHelpers")
local ModMenu = require("ModMenu.ModMenu")
local Config = ModMenu.ConfigManager
local streamKey = "r.Streaming.NumStaticComponentsProcessedPerFrame"
local shadowKey = "r.Shadow.CacheWholeSceneShadows"
local STREAM_BASE, STREAM_ENABLED = 25, 50
local pc, generation, ready = nil, 0, false
local streamOwned, shadowOwned = false, false

Config.Init({autosave = false, id = "SH2FrameLab", defaults = {shadowCache = true, persistentStreaming = true}})
local shadowEnabled = Config.Get("shadowCache")
local streamingEnabled = Config.Get("persistentStreaming")
if type(shadowEnabled) ~= "boolean" then shadowEnabled = true end
if type(streamingEnabled) ~= "boolean" then streamingEnabled = true end

local function log(msg) print("[SH2FrameLab] " .. msg .. "\n") end
local function valid()
    return pc and pc:IsValid() and pc:GetFullName():find("SHPlayerControllerPlay", 1, true)
end
local function notify(msg)
    log(msg)
    if not pc then return end
    pcall(function()
        if pc:IsValid() then pc:ClientMessage("SH2FrameLab: " .. msg, FName("SH2FrameLab"), 3.5) end
    end)
end
local function get(key)
    return H.GetKismetSystemLibrary():GetConsoleVariableIntValue(key)
end
local function set(key, n)
    local engine = H.GetEngine()
    assert(engine and engine:IsValid(), "Engine unavailable")
    H.GetKismetSystemLibrary():ExecuteConsoleCommand(engine, key .. " " .. n, valid() and pc or nil)
    assert(get(key) == n, "Change rejected for " .. key)
end
local function applyShadow()
    if not shadowEnabled then
        if shadowOwned and get(shadowKey) == 1 then set(shadowKey, 0) end
        shadowOwned = false
        notify("Caché de sombras desactivada")
        return
    end
    if not valid() then notify("Caché pendiente: cargá una partida") return end
    local current = get(shadowKey)
    if current == 1 then
        if not shadowOwned then notify("Caché ya activa por otro ajuste; se respeta") end
        return
    end
    if current ~= 0 or get("r.Shadow.Virtual.Enable") ~= 0 or get("r.ShadowQuality") <= 0 then
        notify("Caché no aplicada: configuración incompatible")
        return
    end
    set(shadowKey, 1)
    shadowOwned = true
    notify("Caché de sombras activada")
end
local function applyStreaming()
    if not streamingEnabled then
        if streamOwned and get(streamKey) == STREAM_ENABLED then set(streamKey, STREAM_BASE) end
        streamOwned = false
        notify("Procesamiento persistente desactivado")
        return
    end
    if not valid() then notify("Procesamiento pendiente: cargá una partida") return end
    local current = get(streamKey)
    if current == STREAM_ENABLED then
        if not streamOwned then notify("Valor ya en 50 por otro ajuste; se respeta") end
        return
    end
    if current ~= STREAM_BASE then
        notify("Procesamiento no aplicado: el valor inicial no es 25")
        return
    end
    set(streamKey, STREAM_ENABLED)
    streamOwned = true
    notify("Procesamiento persistente activado (25 a 50)")
end
local function saveOption(key, value)
    Config.Set(key, value)
    local ok, err = pcall(Config.Save)
    if not ok or not err then notify("No se pudo guardar config.json") end
end
local function onShadowChanged(value)
    ExecuteInGameThread(function()
        shadowEnabled = value
        saveOption("shadowCache", value)
        applyShadow()
    end)
end
local function onStreamingChanged(value)
    ExecuteInGameThread(function()
        streamingEnabled = value
        saveOption("persistentStreaming", value)
        applyStreaming()
    end)
end

ModMenu.Init({
    title = "SH2 FrameLab",
    instanceId = "SH2FrameLab",
    key = Key.F7,
    keyHint = "F7",
    dock = "right",
    theme = "dark",
    ignoreLook = false,
    passiveInput = true,
    cursorMode = "engine",
    canOpen = function()
        if not ready or not valid() then return false, "Cargá una partida primero" end
        local pawn = pc.Pawn
        if not pawn or not pawn:IsValid() then return false, "Esperando al personaje" end
        log("F7: creando panel en partida")
        return true
    end
})
ModMenu.Register({
    id = "Rendimiento",
    title = "Rendimiento",
    items = {
        {type = "label", label = "F7 cierra el panel. Sin pausar, usá Ctrl + Shift + F11 para sombras y Ctrl + F8 para cargas."},
        {type = "checkbox", id = "shadowCache", label = "Caché de sombras", default = shadowEnabled, onChange = onShadowChanged},
        {type = "checkbox", id = "persistentStreaming", label = "Procesamiento de cargas 25 a 50", default = streamingEnabled, onChange = onStreamingChanged},
        {type = "label", label = "El ajuste de cargas permanece en 50 hasta desactivarlo. Solo se aplica si el valor inicial es 25."}
    }
})

ModMenu.OnOpen(function() log("F7: panel abierto") end)

-- Keep both controls available without constructing any widgets.
local function bindOption(key, modifiers, name, apply)
    RegisterKeyBind(key, modifiers, function()
        ExecuteInGameThread(function()
            if not ready or not valid() then return end
            local value = not ModMenu.Get("Rendimiento", name)
            ModMenu.Set("Rendimiento", name, value)
            apply(value)
        end)
    end)
end
bindOption(Key.F11, {ModifierKey.CONTROL, ModifierKey.SHIFT}, "shadowCache", onShadowChanged)
bindOption(Key.F8, {ModifierKey.CONTROL}, "persistentStreaming", onStreamingChanged)

local function engineReady()
    local engine = H.GetEngine()
    return engine and engine:IsValid()
        and (not shadowEnabled or type(get(shadowKey)) == "number")
        and (not streamingEnabled or type(get(streamKey)) == "number")
end

local function applyWhenReady(id, attempt)
    if id ~= generation or not valid() then return end
    local ok, available = pcall(engineReady)
    if not ok or not available then
        if attempt >= 120 then
            notify("Motor no disponible. Reintentá desde F7.")
            return
        end
        ExecuteInGameThreadWithDelay(250, function() applyWhenReady(id, attempt + 1) end)
        return
    end
    ready = true
    log("Motor disponible. Intento " .. attempt)
    for _, apply in ipairs({applyShadow, applyStreaming}) do
        local applied, err = pcall(apply)
        if not applied then
            log(tostring(err))
            notify("No se pudo aplicar un ajuste. Revisá el registro de UE4SS.")
        end
    end
end

local function restart(ctx)
    ready = false
    generation = generation + 1
    pc = ctx:get()
    if not valid() then pc = nil return end
    local id = generation
    ExecuteInGameThread(function() applyWhenReady(id, 1) end)
end
RegisterHook("/Script/Engine.PlayerController:ClientRestart", restart)
log("Loaded 0.3.3. In gameplay F7 opens the menu. Choices are saved in SH2FrameLab/config.json.")
