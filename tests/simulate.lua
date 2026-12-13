-- Run from the repository root with Lua 5.4.
local stream, cache = "r.Streaming.NumStaticComponentsProcessedPerFrame", "r.Shadow.CacheWholeSceneShadows"
local virtual, quality = "r.Shadow.Virtual.Enable", "r.ShadowQuality"
local values = {[cache]=0, [stream]=25, [virtual]=0, [quality]=5}
local hooks, keys, timers, time, reject = {}, {}, {}, 0, false
local player = {
    IsValid=function() return true end,
    GetFullName=function() return "SHPlayerControllerPlay" end
}
local api = {}
function api:GetConsoleVariableIntValue(key) return assert(values[key]) end
function api:ExecuteConsoleCommand(_, command)
    local key, value = command:match("^(%S+) (%d+)$")
    assert(key == stream or key == cache)
    if not reject then values[key] = tonumber(value) end
end
package.preload.UEHelpers = function()
    return {GetKismetSystemLibrary=function() return api end, GetEngine=function() return player end}
end
os.clock = function() return time / 1000 end
function ExecuteInGameThread(fn) fn() end
function ExecuteInGameThreadWithDelay(ms, fn) table.insert(timers, {time+ms, fn}) end
local function advance(ms)
    local target = time+ms
    while #timers > 0 do
        table.sort(timers, function(a,b) return a[1]<b[1] end)
        if timers[1][1] > target then break end
        local t = table.remove(timers, 1)
        time = t[1]
        t[2]()
    end
    time = target
end
Key, ModifierKey = {F8=8,F11=11}, {CONTROL=1,SHIFT=2}
function RegisterKeyBind(k, mods, fn)
    assert(mods[1]==1 and (k==8 or mods[2]==2))
    keys[k]=fn
end
function RegisterHook(path, fn) hooks[path:match(":(.*)$")]=fn end
dofile("SH2FrameLab/Scripts/main.lua")
local function restart() hooks.ClientRestart({get=function() return player end}) end
local loadLevel = hooks.HandleLevelLoaded
local function expect(s,c) assert(values[stream]==s and values[cache]==c) end
keys[11]() expect(25,0)
restart() advance(17999) loadLevel() expect(25,0)
advance(1) loadLevel() expect(50,0)
advance(3000) loadLevel() advance(3999) expect(50,0)
advance(1) expect(25,0)
loadLevel() keys[8]() loadLevel() expect(25,0)
keys[8]() loadLevel() keys[11]() expect(50,1)
restart() expect(25,0)
advance(18000) loadLevel() values[stream]=32
advance(4000) loadLevel() expect(32,0)
values[virtual]=1 keys[11]() expect(32,0)
values[virtual]=0 values[quality]=0 keys[11]() expect(32,0)
values[quality]=5 values[cache]=1 keys[11]() restart() expect(32,1)
values[cache]=0 reject=true keys[11]() expect(32,0)
reject=false keys[11]() expect(32,1)
keys[11]() expect(32,0)
print("OK")
