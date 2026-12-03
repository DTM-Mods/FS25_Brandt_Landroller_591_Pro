"""Offline tests of scripts/BrandtSelectableMulcher.lua (docs/specs/mulcher.md): loads the mod's real script into
Lua 5.1 (lupa; another Lua of lupa when 5.1 is missing) with small stubs for the engine globals it touches, then runs
tests/mulcher_scenarios.lua. Also checks the script's text and the i3d data the paint code relies on.
Usage: python tests/test_script.py        (needs: pip install lupa)   exit code 0 = all passed"""
import os
import re
import sys
import xml.etree.ElementTree as ET

try:
    import lupa.lua51 as lupa_rt
except ImportError:  # lupa built without Lua 5.1: the default runtime (5.4/5.5, stricter)
    import lupa as lupa_rt

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(PROJ, "scripts", "BrandtSelectableMulcher.lua")
SCENARIOS = os.path.join(PROJ, "tests", "mulcher_scenarios.lua")
# GIANTS Lua knows `continue`; same transformation as .github/ci/fs25_mod.py (line numbers stay)
CONTINUE_RE = re.compile(r"(?<![\w.:'\"])continue(?![\w])")

FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


STUBS = r'''
Roller = {name = "Roller"}
WorkArea = {name = "WorkArea"}
WorkAreaType = {ROLLER = 1, MULCHER = 2, OTHER = 3}
Mulcher = {CLIENT_DM_UPDATE_RADIUS = 30, AI_REQUIRED_GROUND_TYPES = {"STUBBLE_TILLAGE", "CULTIVATED"}}

SpecializationUtil = {
    hasSpecialization = function(spec, list)
        for _, s in ipairs(list) do if s == spec then return true end end
        return false
    end,
    registerEventListener = function(vt, name, spec) table.insert(vt.listeners, {name, spec}) end,
    registerFunction = function(vt, name, fn) vt.functions[name] = fn end,
    registerOverwrittenFunction = function(vt, name, fn) vt.overwritten[name] = fn end,
}

local POS = {s = {1, 2, 3}, w = {4, 5, 6}, h = {7, 8, 9}}
function getWorldTranslation(node) local p = POS[node] return p[1], p[2], p[3] end

FSDensityMapUtil = {
    eraseTireTrack = function(...) table.insert(ERASED, {...}) end,
    updateMulcherArea = function(...) table.insert(MULCHED, {...}) return 12, 20 end,
}

function material()
    return {applyToMaterial = function(self, node, slot, keep) table.insert(APPLIED, {node, slot, keep}) end}
end
VehicleConfigurationItemColor = {
    getMaterialByColorConfiguration = function(vehicle, name)
        COLOR_ASKED = {vehicle, name}
        return COLOR_MATERIAL
    end,
}

g_fruitTypeManager = {types = {}, getFruitTypes = function(self) return self.types end}

function reset()
    ERASED, MULCHED, APPLIED, COLOR_ASKED, COLOR_MATERIAL = {}, {}, {}, {}, nil
    g_currentMission = {time = 0, weedSystem = nil}
    g_fruitTypeManager.types = {}
end
reset()

FAILED = {}
CHECKS = 0
function check(ok, msg)
    CHECKS = CHECKS + 1
    if not ok then table.insert(FAILED, msg) end
end
'''


def lua_source(fn):
    with open(fn, encoding="utf-8") as fh:
        return CONTINUE_RE.sub("do end", fh.read())


def run_scenarios():
    lua = lupa_rt.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(STUBS)
    lua.execute(lua_source(SCRIPT))
    lua.execute(lua_source(SCENARIOS))
    g = lua.globals()
    failed = list(g.FAILED.values())
    for msg in failed:
        FAILS.append(msg)
        print("FAIL " + msg)
    COUNT[0] += int(g.CHECKS)
    check(int(g.CHECKS) > 50, "the Lua scenarios ran (%d checks)" % int(g.CHECKS))


def test_static():
    with open(SCRIPT, encoding="utf-8") as fh:
        src = fh.read()
    code = "\n".join(line.split("--")[0] for line in src.splitlines())
    check("return self.configurations.roller == 3" in code,
          "MULCH-030 Mulcher mode is exactly tool type configuration 3")
    veh = ET.parse(os.path.join(PROJ, "landRoller591A.xml")).getroot()
    names = [c.get("name") for c in veh.findall("roller/rollerConfigurations/rollerConfiguration")]
    check(len(names) >= 3 and names[2] == "Mulcher", "MULCH-030 tool type configuration 3 is the Mulcher")
    for word in ("InitEventClass", "streamWrite", "streamRead", "broadcastEvent", "sendEvent", "saveToXMLFile",
                 "registerSavegameXMLPaths", "raiseDirtyFlags"):
        check(word not in code, "MULCH-500 the script has no %s (no events or savegame data of its own)" % word)
    check(veh.find("baseColorConfigurations") is not None and veh.find("roller/rollerConfigurations") is not None,
          "MULCH-500 tool type and colors are the game's configurations")
    # the paint target: slot 1 (from 0) of landRoller591A_vis is the frame paint
    i3d = ET.parse(os.path.join(PROJ, "landRoller591A.i3d")).getroot()
    shape = [n for n in i3d.find("Scene").iter() if n.get("name") == "landRoller591A_vis"]
    mats = {m.get("materialId"): m.get("name") for m in i3d.iter("Material")}
    slot1 = shape[0].get("materialIds").split(",")[1] if shape else None
    check(slot1 is not None and mats.get(slot1) == "landRoller591A_metalPainted_mat6_mat",
          "MULCH-400 CFG-210 slot 1 of landRoller591A_vis is the frame paint landRoller591A_metalPainted_mat6_mat")
    mapping = [m for m in veh.iter("i3dMapping") if m.get("id") == "landRoller591A_vis"]
    check(len(mapping) == 1, "MULCH-400 landRoller591A_vis has an i3d mapping the script can find")


def main():
    for t in (run_scenarios, test_static):
        try:
            t()
        except Exception as e:  # a Lua error is a failure, the other test still runs
            FAILS.append("%s crashed: %s" % (t.__name__, e))
            print("FAIL %s crashed: %s" % (t.__name__, e))
    print("test_script: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
