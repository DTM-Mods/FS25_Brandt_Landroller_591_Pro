-- Scenarios for scripts/BrandtSelectableMulcher.lua (docs/specs/mulcher.md, MULCH-...).
-- Run by tests/test_script.py, which loads the engine stubs below, then the mod's real script, then this file.
-- Every check(cond, "ID ...") is an assertion of that requirement.

local unpack = unpack or table.unpack
local M = BrandtSelectableMulcher

-- ------------------------------------------------------------------------------------------- a fake vehicle
-- config: the roller (tool type) configuration index; opts: isServer, dist, speed, start, ai, mapping
local function vehicle(config, opts)
    opts = opts or {}
    local v = {
        configurations = {roller = config},
        spec_roller = {startActivationTime = opts.start or 0},
        isServer = opts.isServer ~= false,
        currentUpdateDistance = opts.dist or 0,
        speed = opts.speed or 0,
        i3dMappings = {landRoller591A_vis = opts.mapping},
        log = {},
        req = {},
    }
    v.getLastSpeed = function(self) return self.speed end
    v.processBrandtMulcherArea = M.processBrandtMulcherArea   -- what registerFunction gives the vehicle
    if opts.ai ~= false then
        v.clearAIFruitRequirements = function(self) table.insert(self.log, "clearFruitRequirements") end
        v.clearAIFruitProhibitions = function(self) table.insert(self.log, "clearFruitProhibitions") end
        v.clearAITerrainDetailRequiredRange = function(self) table.insert(self.log, "clearTerrainDetail") end
        v.addAIGroundTypeRequirements = function(self, types)
            table.insert(self.log, "groundTypes")
            self.groundTypes = types
        end
        v.addAIFruitRequirement = function(self, index, minState, maxState)
            table.insert(self.req, {index, minState, maxState})
        end
    end
    return v
end

local function area(kind)
    return {type = kind, start = "s", width = "w", height = "h"}
end

local function super(result)
    local calls = {n = 0}
    return function(self, ...)
        calls.n = calls.n + 1
        calls.args = {...}
        return result
    end, calls
end

-- ------------------------------------------------------------------------------------------- specialization
do
    check(M.prerequisitesPresent({Roller, WorkArea}) == true, "MULCH-010 prerequisites met with Roller and WorkArea")
    check(M.prerequisitesPresent({Roller}) == false, "MULCH-010 not met without WorkArea")
    check(M.prerequisitesPresent({WorkArea}) == false, "MULCH-010 not met without Roller")
    check(M.prerequisitesPresent({}) == false, "MULCH-010 not met with neither")

    local vt = {listeners = {}, functions = {}, overwritten = {}}
    M.registerEventListeners(vt)
    M.registerFunctions(vt)
    M.registerOverwrittenFunctions(vt)
    check(#vt.listeners == 1 and vt.listeners[1][1] == "onPostLoad" and vt.listeners[1][2] == M,
        "MULCH-020 listens to onPostLoad")
    check(vt.functions.processBrandtMulcherArea == M.processBrandtMulcherArea,
        "MULCH-020 adds the function processBrandtMulcherArea")
    check(vt.overwritten.loadWorkAreaFromXML == M.loadWorkAreaFromXML
        and vt.overwritten.getIsWorkAreaActive == M.getIsWorkAreaActive
        and vt.overwritten.updateRollerAIRequirements == M.updateRollerAIRequirements,
        "MULCH-020 overwrites loadWorkAreaFromXML, getIsWorkAreaActive and updateRollerAIRequirements")
    local n = 0
    for _ in pairs(vt.overwritten) do n = n + 1 end
    check(n == 3, "MULCH-020 overwrites exactly three functions")
end

-- ------------------------------------------------------------------------------------------- tool types 1, 2
for config = 1, 2 do
    reset()
    g_currentMission.time = 0
    local v = vehicle(config, {start = 1000})
    local wa = area(WorkAreaType.ROLLER)
    local f, calls = super(true)
    check(M.loadWorkAreaFromXML(v, f, wa, "xml", "key") == true and wa.type == WorkAreaType.ROLLER
        and wa.functionName == nil and calls.n == 1,
        "MULCH-030 tool type " .. config .. ": work areas load as the game's roller areas")
    local g, gcalls = super("game")
    check(M.getIsWorkAreaActive(v, g, wa) == "game" and gcalls.n == 1,
        "MULCH-030 tool type " .. config .. ": the game decides if a work area is active")
    local h, hcalls = super("roller AI")
    check(M.updateRollerAIRequirements(v, h) == "roller AI" and hcalls.n == 1 and #v.log == 0 and #v.req == 0,
        "MULCH-030 tool type " .. config .. ": the game's roller AI requirements, nothing changed")
end

-- ------------------------------------------------------------------------------------------- work areas
do
    reset()
    local v = vehicle(3)
    local wa = area(WorkAreaType.ROLLER)
    local f, calls = super(true)
    local loaded = M.loadWorkAreaFromXML(v, f, wa, "xml", "key")
    check(loaded == true and calls.n == 1 and calls.args[1] == wa and calls.args[2] == "xml" and calls.args[3] == "key",
        "MULCH-100 the game loads the work area and its result is returned")
    check(wa.type == WorkAreaType.MULCHER, "MULCH-100 a roller area becomes a MULCHER area in Mulcher mode")
    check(wa.functionName == "processBrandtMulcherArea" and wa.processingFunction == M.processBrandtMulcherArea,
        "MULCH-100 its processing function is processBrandtMulcherArea")

    local failed = area(WorkAreaType.ROLLER)
    local ff = super(false)
    check(M.loadWorkAreaFromXML(v, ff, failed, "xml", "key") == false and failed.type == WorkAreaType.ROLLER
        and failed.functionName == nil, "MULCH-110 a work area that fails to load stays as it is")
    local other = area(WorkAreaType.OTHER)
    local fo = super(true)
    check(M.loadWorkAreaFromXML(v, fo, other, "xml", "key") == true and other.type == WorkAreaType.OTHER
        and other.functionName == nil, "MULCH-110 a work area that isn't a roller area stays as it is")
end

do
    reset()
    g_currentMission.time = 5000
    local v = vehicle(3, {start = 6000})
    local wa = area(WorkAreaType.MULCHER)
    local g, calls = super(true)
    check(M.getIsWorkAreaActive(v, g, wa) == false and calls.n == 0,
        "MULCH-120 inactive while the start activation time is ahead of the mission time")
    v.spec_roller.startActivationTime = 5000
    check(M.getIsWorkAreaActive(v, g, wa) == true and calls.n == 1,
        "MULCH-120 at the start activation time the game's checks decide (true)")
    local g2 = super(false)
    v.spec_roller.startActivationTime = 100
    check(M.getIsWorkAreaActive(v, g2, wa) == false, "MULCH-120 after it the game's checks decide (false)")
    -- a non-mulcher area in Mulcher mode is not held back
    v.spec_roller.startActivationTime = 9000
    local g3, c3 = super("game")
    check(M.getIsWorkAreaActive(v, g3, area(WorkAreaType.ROLLER)) == "game" and c3.n == 1,
        "MULCH-120 only mulcher work areas wait for the start activation time")
    -- no start activation time at all: not held back, no error (pcall only here in the test)
    v.spec_roller.startActivationTime = nil
    local g4, c4 = super("game")
    local ok, res = pcall(M.getIsWorkAreaActive, v, g4, wa)
    check(ok, "MULCH-121 a missing start activation time causes no error (" .. tostring(res) .. ")")
    check(ok and res == "game" and c4.n == 1,
        "MULCH-121 a missing start activation time doesn't hold the work area back: the game's checks decide")
end

-- ------------------------------------------------------------------------------------------- mulching
do
    reset()
    local v = vehicle(3, {isServer = true, dist = 500, speed = 8})
    local worked, total = v:processBrandtMulcherArea(area(WorkAreaType.MULCHER), 16)
    check(#ERASED == 1 and table.concat(ERASED[1], " ") == "1 3 4 6 7 9",
        "MULCH-200 the server erases the tire tracks between start, width and height")
    check(#MULCHED == 1 and table.concat(MULCHED[1], " ") == "1 3 4 6 7 9",
        "MULCH-210 the server mulches the area with FSDensityMapUtil.updateMulcherArea")
    check(worked == 12 and total == 20, "MULCH-210 returns the worked and total area")
    check(v.spec_roller.isWorking == true, "MULCH-230 counts as working at speed 8")

    reset()
    local near = vehicle(3, {isServer = false, dist = Mulcher.CLIENT_DM_UPDATE_RADIUS, speed = 0.5})
    worked, total = near:processBrandtMulcherArea(area(WorkAreaType.MULCHER), 16)
    check(#ERASED == 1, "MULCH-200 a client erases the tire tracks too")
    check(#MULCHED == 1 and worked == 12 and total == 20,
        "MULCH-210 a client within the update radius mulches and returns the areas")
    check(near.spec_roller.isWorking == false, "MULCH-230 not working at speed 0.5")

    reset()
    local far = vehicle(3, {isServer = false, dist = Mulcher.CLIENT_DM_UPDATE_RADIUS + 0.1, speed = 8})
    worked, total = far:processBrandtMulcherArea(area(WorkAreaType.MULCHER), 16)
    check(#ERASED == 1, "MULCH-200 a far client still erases the tire tracks")
    check(#MULCHED == 0 and worked == 0 and total == 0,
        "MULCH-220 a client beyond the update radius leaves the ground alone and returns 0, 0")
    check(far.spec_roller.isWorking == true, "MULCH-231 a far client still counts as working at speed 8")
    far.spec_roller.isWorking = true
    far.speed = 0
    far:processBrandtMulcherArea(area(WorkAreaType.MULCHER), 16)
    check(far.spec_roller.isWorking == false, "MULCH-231 a far client that stops no longer counts as working")

    reset()
    local server_far = vehicle(3, {isServer = true, dist = 10000, speed = 0.6})
    server_far:processBrandtMulcherArea(area(WorkAreaType.MULCHER), 16)
    check(#MULCHED == 1, "MULCH-210 the server mulches at any distance")
    check(server_far.spec_roller.isWorking == true, "MULCH-230 working just above 0.5")
end

-- ------------------------------------------------------------------------------------------- AI helper
local function reqs(v)
    local out = {}
    for _, r in ipairs(v.req) do out[#out + 1] = table.concat(r, ":") end
    return table.concat(out, " ")
end

do
    reset()
    g_fruitTypeManager.types = {
        {index = 1, isCultivationAllowed = true, mulchedState = 10, cutState = 9},    -- mulched above cut: 2..9
        {index = 2, isCultivationAllowed = true, mulchedState = 9, cutState = 9},     -- not above: 2..15
        {index = 3, isCultivationAllowed = true, mulchedState = 4, cutState = 8},     -- below: 2..15
        {index = 4, isCultivationAllowed = false, mulchedState = 10, cutState = 9},   -- no cultivation: none
    }
    g_currentMission.weedSystem = nil
    local v = vehicle(3)
    local h, calls = super("roller AI")
    local result = M.updateRollerAIRequirements(v, h)
    check(calls.n == 0 and result == nil, "MULCH-300 Mulcher mode doesn't use the roller's AI requirements")
    check(table.concat(v.log, ",") == "clearFruitRequirements,clearFruitProhibitions,clearTerrainDetail,groundTypes",
        "MULCH-300 clears fruit requirements, prohibitions and terrain detail range, then sets ground types")
    check(v.groundTypes == Mulcher.AI_REQUIRED_GROUND_TYPES, "MULCH-300 requires the game's mulcher ground types")
    check(reqs(v) == "1:2:9 2:2:15 3:2:15",
        "MULCH-310 cultivable fruits from state 2 to 15, or to the state before mulched when mulched > cut")
    check(reqs(v) ~= "" and not reqs(v):find("4:"), "MULCH-310 a fruit that doesn't allow cultivation is no target")
    check(#v.req == 3, "MULCH-320 no weed system adds nothing")

    -- a cultivable fruit without a mulched or a cut state: 2..15, no error (pcall only here in the test)
    reset()
    g_fruitTypeManager.types = {
        {index = 1, isCultivationAllowed = true, mulchedState = nil, cutState = 9},
        {index = 2, isCultivationAllowed = true, mulchedState = 10, cutState = nil},
        {index = 3, isCultivationAllowed = true},
        {index = 4, isCultivationAllowed = true, mulchedState = 10, cutState = 9},
    }
    local n = vehicle(3)
    local ok, err = pcall(M.updateRollerAIRequirements, n, super())
    check(ok, "MULCH-311 a fruit type without mulched or cut state causes no error (" .. tostring(err) .. ")")
    check(reqs(n) == "1:2:15 2:2:15 3:2:15 4:2:9",
        "MULCH-311 a fruit type without mulched or cut state is a target from 2 to 15 (" .. reqs(n) .. ")")
end

do
    reset()
    g_fruitTypeManager.types = {}
    g_currentMission.weedSystem = {
        getMulcherReplacements = function(self)
            return {custom = {
                {fruitType = {index = 7, terrainDataPlaneId = 42}, replacements = {[3] = 0, [5] = 0}},
                {fruitType = {index = 8, terrainDataPlaneId = nil}, replacements = {[2] = 0}},
            }}
        end,
    }
    local v = vehicle(3)
    M.updateRollerAIRequirements(v, super())
    local got = {}
    for _, r in ipairs(v.req) do got[#got + 1] = table.concat(r, ":") end
    table.sort(got)
    check(table.concat(got, " ") == "7:3:3 7:5:5",
        "MULCH-320 each custom mulcher replacement with a data plane is a target at its replaced state")
    check(not table.concat(got, " "):find("8:"), "MULCH-320 a replacement fruit without a data plane adds nothing")

    reset()
    g_fruitTypeManager.types = {}
    g_currentMission.weedSystem = {getMulcherReplacements = function(self) return {} end}
    local w = vehicle(3)
    M.updateRollerAIRequirements(w, super())
    check(#w.req == 0 and #w.log == 4, "MULCH-320 a weed system without custom replacements adds nothing")

    reset()
    g_fruitTypeManager.types = {{index = 1, isCultivationAllowed = true, mulchedState = 10, cutState = 9}}
    g_currentMission.weedSystem = {getMulcherReplacements = function(self) return nil end}
    local x = vehicle(3)
    local ok, err = pcall(M.updateRollerAIRequirements, x, super())
    check(ok, "MULCH-321 a weed system returning no replacements causes no error (" .. tostring(err) .. ")")
    check(reqs(x) == "1:2:9" and #x.log == 4, "MULCH-321 a weed system returning no replacements adds nothing")
end

do
    reset()
    g_fruitTypeManager.types = {{index = 1, isCultivationAllowed = true, mulchedState = 10, cutState = 9}}
    local v = vehicle(3, {ai = false})
    local h, calls = super("roller AI")
    check(M.updateRollerAIRequirements(v, h) == nil and calls.n == 0 and #v.req == 0 and #v.log == 0,
        "MULCH-330 without AI requirements nothing changes")
end

-- ------------------------------------------------------------------------------------------- frame paint
do
    for config = 1, 3 do
        reset()
        COLOR_MATERIAL = material()
        local v = vehicle(config, {mapping = {nodeId = 77}})
        M.onPostLoad(v, nil)
        check(COLOR_ASKED[1] == v and COLOR_ASKED[2] == "baseColor",
            "MULCH-400 tool type " .. config .. ": asks for the base color (main color) material")
        check(#APPLIED == 1 and APPLIED[1][1] == 77 and APPLIED[1][2] == 1 and APPLIED[1][3] == true,
            "MULCH-400 tool type " .. config .. ": paints slot 1 of landRoller591A_vis keeping its textures")
    end
    reset()
    COLOR_MATERIAL = material()
    M.onPostLoad(vehicle(1, {mapping = 55}), nil)
    check(#APPLIED == 1 and APPLIED[1][1] == 55, "MULCH-410 a plain node mapping paints too")
    reset()
    COLOR_MATERIAL = material()
    M.onPostLoad(vehicle(1, {mapping = {nodeId = 66}}), nil)
    check(#APPLIED == 1 and APPLIED[1][1] == 66, "MULCH-410 a table mapping paints its nodeId")
    reset()
    COLOR_MATERIAL = material()
    local ok, err = pcall(M.onPostLoad, vehicle(1, {mapping = {}}), nil)
    check(ok and #APPLIED == 0, "MULCH-411 a mapping table without nodeId paints nothing (" .. tostring(err) .. ")")
    for _, a in ipairs(APPLIED) do
        check(type(a[1]) ~= "table", "MULCH-411 the mapping table itself is never handed to the material as a node")
    end

    reset()
    COLOR_MATERIAL = nil
    M.onPostLoad(vehicle(1, {mapping = {nodeId = 77}}), nil)
    check(#APPLIED == 0, "MULCH-420 no main color material: nothing painted, no error")
    reset()
    COLOR_MATERIAL = material()
    M.onPostLoad(vehicle(1, {mapping = nil}), nil)
    check(#APPLIED == 0, "MULCH-420 no i3d mapping for the frame: nothing painted, no error")
end
