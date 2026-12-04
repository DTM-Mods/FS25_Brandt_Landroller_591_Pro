"""Offline checks of the mod's data: modDesc.xml, landRoller591A.xml, the i3d files, the images and the build
settings, against docs/specs (MOD, STORE, CFG, VEH). Standard library only.
Usage: python tests/test_data.py        exit code 0 = all passed"""
import fnmatch
import os
import re
import sys
import xml.etree.ElementTree as ET

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


def path(*p):
    return os.path.join(PROJ, *p)


def read(name):
    with open(path(name), encoding="utf-8") as fh:
        return fh.read()


MD = ET.parse(path("modDesc.xml")).getroot()
VEH = ET.parse(path("landRoller591A.xml")).getroot()
I3D = ET.parse(path("landRoller591A.i3d")).getroot()
SCENE = I3D.find("Scene")
STORE = VEH.find("storeData")
MAPPINGS = {m.get("id"): m.get("node") for m in VEH.iter("i3dMapping")}
I3D_BY_NAME = {n.get("name"): n for n in SCENE.iter() if n.get("name")}
PARENT = {c: p for p in SCENE.iter() for c in p}


def modignore():
    pats = []
    for line in read(".modignore").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            pats.append(line)
    return pats


IGNORED = modignore()


def shipped(rel):
    """True when the file exists and the build doesn't leave it out (.modignore)."""
    return os.path.isfile(path(rel)) and not any(fnmatch.fnmatch(rel, p) for p in IGNORED)


def dds(rel):
    """(width, height, mipmaps, fourcc) of a .dds."""
    with open(path(rel), "rb") as fh:
        head = fh.read(128)
    assert head[:4] == b"DDS ", rel
    h = int.from_bytes(head[12:16], "little")
    w = int.from_bytes(head[16:20], "little")
    mips = int.from_bytes(head[28:32], "little")
    fourcc = head[84:88] if int.from_bytes(head[80:84], "little") & 0x4 else b""
    return w, h, mips, fourcc


def en(el):
    return el.find("en").text if el is not None and el.find("en") is not None else ""


def de(el):
    return el.find("de").text if el is not None and el.find("de") is not None else ""


# ------------------------------------------------------------------------------------------------------ MOD
def test_moddesc():
    check(en(MD.find("title")) == "Brandt LandRoller 591A Standalone", "MOD-010 the mod list title")
    check(MD.findtext("author") == "DTM Mods, PropaineX", "MOD-010 the author is 'DTM Mods, PropaineX'")
    check(MD.get("descVersion") == "116", "MOD-020 descVersion is 116")
    mp = MD.find("multiplayer")
    check(mp is not None and mp.get("supported") == "true", "MOD-030 multiplayer supported")
    icon = MD.findtext("iconFilename")
    check(icon == "icon_landRoller591A.dds", "MOD-040 the mod icon is icon_landRoller591A.dds")
    check(shipped(icon) and dds(icon) == (512, 512, 0, b"DXT1"), "MOD-040 the icon is 512x512 DXT1 without mipmaps")
    items = [e.get("xmlFilename") for e in MD.iter("storeItem")]
    check(items == ["landRoller591A.xml"], "MOD-050 exactly one store item, landRoller591A.xml")
    specs = MD.findall("specializations/specialization")
    check(len(specs) == 1 and specs[0].attrib == {"name": "selectableMulcher", "className": "BrandtSelectableMulcher",
                                                  "filename": "scripts/BrandtSelectableMulcher.lua"},
          "MOD-060 the specialization selectableMulcher from scripts/BrandtSelectableMulcher.lua")
    types = MD.findall("vehicleTypes/type")
    check(len(types) == 1 and types[0].get("name") == "brandtSelectableRoller" and types[0].get("parent") == "roller"
          and types[0].get("className") == "Vehicle"
          and [s.get("name") for s in types[0].findall("specialization")] == ["selectableMulcher"],
          "MOD-060 the vehicle type brandtSelectableRoller = roller + selectableMulcher")
    check(VEH.get("type") == "brandtSelectableRoller", "MOD-060 the vehicle XML uses the type brandtSelectableRoller")
    check(MD.find("l10n") is None and MD.find("inputBinding") is None and MD.find("actions") is None
          and MD.find("extraSourceFiles") is None,
          "MOD-070 no l10n, input bindings, actions or extra source files in modDesc")
    check(not os.path.isdir(path("translations")) and not os.path.isdir(path("l10n")), "MOD-070 no l10n folder")
    lua = read("scripts/BrandtSelectableMulcher.lua")
    check("addConsoleCommand" not in lua and "registerActionEvent" not in lua and "InputAction" not in lua,
          "MOD-070 the script adds no console commands and no key actions")


def test_description():
    d_en, d_de = en(MD.find("description")), de(MD.find("description"))
    lines_en = [l for l in d_en.strip().splitlines()][:5]
    lines_de = [l for l in d_de.strip().splitlines()][:5]
    check([l.split(":")[0] for l in lines_en] == ["Category", "Price", "Required power", "Working width",
                                                  "Working speed"],
          "MOD-100 the English description starts with the vehicle template in order")
    check([l.split(":")[0] for l in lines_de] == ["Shopkategorie", "Preis", "Benötigte Leistung", "Arbeitsbreite",
                                                  "Arbeitsgeschwindigkeit"],
          "MOD-100 the German description starts with the vehicle template in order")
    price = int(STORE.findtext("price"))
    power = int(STORE.findtext("specs/neededPower"))
    width = STORE.findtext("specs/workingWidth")
    speed = VEH.find("base/speedLimit").get("value")
    check(lines_en == ["Category: Rollers", "Price: ${:,}".format(price), "Required power: %d hp" % power,
                       "Working width: %s m" % width, "Working speed: %s kph" % speed],
          "MOD-110 the English template figures match the store data")
    check(lines_de == ["Shopkategorie: Walzen", "Preis: {:,} €".format(price).replace(",", "."),
                       "Benötigte Leistung: %d PS" % power, "Arbeitsbreite: %s m" % width.replace(".", ","),
                       "Arbeitsgeschwindigkeit: %s km/h" % speed],
          "MOD-110 the German template figures match the store data")
    check(STORE.findtext("category") == "rollers" and price == 115000 and power == 275 and width == "27.7"
          and speed == "14", "MOD-110 the store data behind the template: rollers, 115000, 275, 27.7, 14")
    body = d_en.split("Changelog")[0]
    for words in ("Land roller", "Grass roller", "Mulcher", "Main color (default Brandt blue)",
                  "Rim color (default: original rim finish)", "no extra cost", "Original vehicle assets: GIANTS Software"):
        check(words in body, "MOD-120 the English description says '%s'" % words)
    readme = read("README.md")
    check("Main color (default Brandt blue)" in readme and "Rim color (default: original rim finish)" in readme,
          "MOD-120 README.md gives the main color's and the rims' own defaults")
    check("(default Brandt blue)" not in body.replace("Main color (default Brandt blue)", "")
          and "(default Brandt blue)" not in readme.replace("Main color (default Brandt blue)", ""),
          "MOD-120 Brandt blue is named only as the main color's default, not the rims'")
    version = MD.findtext("version")
    for lang, text in (("en", d_en), ("de", d_de)):
        versions = re.findall(r"^Changelog ([\d.]+):", text, re.M)
        check(versions and versions[0] == version, "MOD-130 %s changelog starts with the current version" % lang)
        keys = [tuple(int(x) for x in v.split(".")) for v in versions]
        check(keys == sorted(keys, reverse=True), "MOD-130 %s changelog is newest first" % lang)
        check(text.strip().split("\n\n")[-1].startswith("Changelog"), "MOD-130 %s changelog is at the end" % lang)
    en_versions = re.findall(r"^Changelog ([\d.]+):", d_en, re.M)
    de_versions = re.findall(r"^Changelog ([\d.]+):", d_de, re.M)
    check(en_versions and en_versions == de_versions,
          "MOD-131 the English and German changelogs list the same versions (only en: %s, only de: %s)"
          % (sorted(set(en_versions) - set(de_versions)), sorted(set(de_versions) - set(en_versions))))


def test_no_modder_names():
    texts = [en(MD.find("description")), de(MD.find("description")), en(MD.find("title"))]
    texts += [el.text or "" for el in VEH.iter() if el.tag != "annotation"]
    texts += [v for el in VEH.iter() for k, v in el.attrib.items() if k in ("name", "title")]
    for name in ("PropaineX", "Fennell", "Propainex"):
        check(not any(name in t for t in texts), "MOD-140 no '%s' in the descriptions or the vehicle texts" % name)


def test_zip():
    build = read(".github/workflows/build.yml")
    m = re.search(r"^\s*zip-name:\s*(\S+)", build, re.M)
    check(m is not None and m.group(1) == "FS25_Brandt_LandRoller591A", "MOD-200 build.yml zip-name is "
                                                                          "FS25_Brandt_LandRoller591A")
    copies = ["landRoller591A_normal.dds", "landRoller591A_vmask.dds", "landRoller591ADecals_diffuse.dds",
              "landRoller591ADecals_normal.dds", "landRoller591AHoses_vmask.dds", "rollerEffect01Array.dds"]
    for f in ["README.txt"] + copies:
        check(not shipped(f), "MOD-210 %s is left out of the zip" % f)
    i3d_files = [f.get("filename") for f in I3D.iter("File")]
    for f in copies:
        refs = [r for r in i3d_files + [e.get("textureFilename") for e in VEH.iter("motionPathEffect")]
                if r and r.endswith("/" + f) or r == f]
        for r in refs:
            check(r == "$data/vehicles/brandt/landRoller591A/" + f, "MOD-210 %s is loaded from $data, not the mod" % f)
    check(any(f in r for r in i3d_files for f in copies[:5]), "MOD-210 the i3d loads the game textures")
    check(all(e.get("textureFilename") == "$data/vehicles/brandt/landRoller591A/rollerEffect01Array.dds"
              for e in VEH.iter("motionPathEffect")), "MOD-210 the effect texture comes from $data")


def test_files_shipped():
    i3ds = ["landRoller591A.i3d"] + [f.get("filename") for f in I3D.iter("File") if f.get("filename").endswith(".i3d")
                                     and not f.get("filename").startswith("$")]
    check(sorted(i3ds[1:]) == sorted(["mulcherCenter.i3d", "mulcherWing.i3d", "spiralCenter.i3d", "spiralWing.i3d",
                                      "ringCenter.i3d", "ringWing.i3d"]), "MOD-220 the main i3d uses the six drum i3d files")
    for name in i3ds:
        check(shipped(name), "MOD-220 %s is shipped" % name)
        root = ET.parse(path(name)).getroot()
        for f in root.iter("File"):
            fn = f.get("filename")
            if not fn.startswith("$"):
                check(shipped(fn), "MOD-220 %s (used by %s) is shipped" % (fn, name))
        shapes = root.find("Shapes")
        ext = shapes.get("externalShapesFile") if shapes is not None else None
        check(ext is not None and shipped(ext), "MOD-220 the shapes file of %s is shipped" % name)
    check(VEH.findtext("base/filename") == "landRoller591A.i3d", "MOD-220 the vehicle XML loads landRoller591A.i3d")
    check(shipped("mulcherDrums_vmask.dds"), "MOD-220 mulcherDrums_vmask.dds is shipped")
    check(shipped(os.path.splitext(STORE.findtext("image"))[0] + ".dds"), "MOD-220 the shop image is shipped")
    for s in MD.iter("specialization"):
        if s.get("filename"):
            check(shipped(s.get("filename")), "MOD-220 the script %s is shipped" % s.get("filename"))
    for el in VEH.iter():
        for k, v in el.attrib.items():
            if k in ("filename", "file") and not v.startswith("$"):
                check(shipped(v), "MOD-220 %s named in the vehicle XML is shipped" % v)


# ------------------------------------------------------------------------------------------------------ STORE
def test_store():
    check(STORE.findtext("name") == "LandRoller 591A Standalone", "STORE-010 the shop name")
    check(STORE.findtext("brand") == "BRANDT", "STORE-010 the brand is BRANDT")
    check(STORE.findtext("category") == "rollers", "STORE-010 the category is rollers")
    check([f.text for f in STORE.iter("function")] == ["$l10n_function_roller"], "STORE-020 the game's roller function")
    check(VEH.findtext("base/typeDesc") == "$l10n_typeDesc_roller", "STORE-020 the game's roller type name")
    check(STORE.findtext("price") == "115000", "STORE-030 the price is 115,000")
    prices = [el.get("price") for el in VEH.iter() if el.tag.endswith("Configuration") or el.tag.endswith("Configurations")]
    prices = [p for p in prices if p is not None]
    check(prices and all(p == "0" for p in prices), "STORE-030 every option costs 0")
    check(STORE.findtext("lifetime") == "600", "STORE-040 the lifetime is 600")
    check(STORE.findtext("specs/neededPower") == "275", "STORE-050 needed power 275 hp")
    check(STORE.findtext("specs/workingWidth") == "27.7", "STORE-050 working width 27.7 m")
    comb = STORE.find("specs/combination")
    check(comb is not None and comb.attrib == {"filterCategory": "weights", "filterSpec": "weight",
                                               "filterSpecMin": "450", "filterSpecMax": "600"},
          "STORE-060 combinations: weights from 450 to 600")


def test_store_images():
    image = STORE.findtext("image")
    check(image == "store_landRoller591A.png", "STORE-070 the XML names store_landRoller591A.png")
    check(not os.path.exists(path(image)) and shipped("store_landRoller591A.dds"),
          "STORE-070 the mod ships the .dds the game loads in place of the .png")
    w, h, mips, fourcc = dds("store_landRoller591A.dds")
    check((w, h, fourcc) == (512, 512, b"DXT5") and mips <= 1, "STORE-070 the shop image is 512x512 DXT5 without mipmaps")
    check(STORE.findtext("rotation") == "0", "STORE-080 shop rotation 0")
    check(STORE.findtext("shopTranslationOffset") == "0 -0.017 0", "STORE-080 shop translation offset")
    check(STORE.findtext("shopRotationOffset") == "-0.511 0 0", "STORE-080 shop rotation offset")


# ------------------------------------------------------------------------------------------------------ CFG
ROLLS = ["armMiddleRoll", "armLeft01Roll", "armLeft02Roll", "armRight01Roll", "armRight02Roll"]
SETS = {"FIELD": "Ring", "GRASS": "Spiral", "MULCHER": "Mulcher"}


def tool_types():
    return VEH.findall("roller/rollerConfigurations/rollerConfiguration")


def test_tool_type():
    confs = VEH.find("roller/rollerConfigurations")
    check(confs is not None and confs.get("title") == "Tool type", "CFG-010 the configuration is titled 'Tool type'")
    tt = tool_types()
    check([(c.get("name"), c.get("saveId")) for c in tt] == [("Land roller", "FIELD"), ("Grass roller", "GRASS"),
                                                              ("Mulcher", "MULCHER")],
          "CFG-010 three tool types in order: Land roller, Grass roller, Mulcher")
    check([c.get("isDefault") for c in tt] == ["true", None, None], "CFG-010 Land roller is the default")
    check(all(c.get("price") == "0" for c in tt), "CFG-010 every tool type costs nothing extra")
    r = [c.find("roller") for c in tt]
    check(r[0].get("isSoilRoller") == "true" and r[0].get("isGrassRoller") == "false", "CFG-020 Land roller rolls soil")
    check(r[1].get("isSoilRoller") == "false" and r[1].get("isGrassRoller") == "true",
          "CFG-030 Grass roller rolls grassland")
    check(r[2].get("isSoilRoller") == "false" and r[2].get("isGrassRoller") == "false"
          and r[2].get("usingAIRequirements") == "false",
          "CFG-040 Mulcher: no soil, no grass roller, no roller AI requirements")
    check(r[0].get("usingAIRequirements") is None and r[1].get("usingAIRequirements") is None,
          "CFG-040 only the Mulcher turns the roller's AI requirements off")
    for c in r + [VEH.find("roller")]:
        check(c.get("onlyActiveWhenLowered") == "false", "CFG-050 works whether lowered or not")
        work = c.find("sounds/work")
        check(work is not None and work.get("template") == "meadowRollerWork" and work.get("volumeScale") == "1.2",
              "CFG-050 the meadowRollerWork sound at volume 1.2")


def test_drums():
    for c in tool_types():
        own = SETS[c.get("saveId")]
        changes = {(o.get("node"), o.get("visibilityActive"), o.get("visibilityInactive")) for o in c.findall("objectChange")}
        want = set()
        for roll in ROLLS:
            want.add((roll + "StockSkin", "false", "true"))
            want.add((roll + own, "true", "false"))
        check(changes == want, "CFG-100 %s hides the five stock drums and shows only its %s drums" % (c.get("name"), own))
    for roll in ROLLS:
        for own in SETS.values():
            node = I3D_BY_NAME.get(roll + own)
            check(node is not None and node.get("visibility") == "false",
                  "CFG-100 the %s drum set %s is hidden by default" % (own, roll + own))
        skin = I3D_BY_NAME.get(roll + "StockSkin")
        check(skin is not None and skin.get("visibility") != "false", "CFG-100 the stock drum %s shows by default" % roll)
    files = {f.get("fileId"): f.get("filename") for f in I3D.iter("File")}
    for roll in ROLLS:
        part = "Center" if roll == "armMiddleRoll" else "Wing"
        for own in SETS.values():
            group = I3D_BY_NAME[roll + own]
            refs = [r for r in group if r.tag == "ReferenceNode"]
            check(len(refs) == 1 and files.get(refs[0].get("referenceId")) == own.lower() + part + ".i3d"
                  and refs[0].get("referenceRuntimeLoaded") == "true",
                  "CFG-110 %s loads %s at run time" % (roll + own, own.lower() + part + ".i3d"))
            check(PARENT.get(group) is I3D_BY_NAME[roll], "CFG-120 %s sits under the rotation node %s" % (roll + own, roll))
    turning = {p.get("node"): p.get("wheelNodes") for p in VEH.iter("speedRotatingPart")}
    for roll in ROLLS:
        check(bool(turning.get(roll)), "CFG-120 the rotation node %s turns with its wheels" % roll)


def test_colors():
    bc = VEH.find("baseColorConfigurations")
    check(bc is not None and bc.get("useDefaultColors") == "true" and bc.get("price") == "0"
          and bc.get("defaultColorMaterialTemplateName") == "calibratedPaint",
          "CFG-200 main color: the full default palette, no cost, calibratedPaint")
    opts = [c.attrib for c in bc.findall("baseColorConfiguration")]
    check(opts == [{"name": "Schouten orange", "color": "SCHOUTEN_ORANGE1", "price": "0", "saveId": "SCHOUTEN_ORANGE"},
                   {"name": "Brandt blue", "color": "0.0000 0.1174 0.3684", "price": "0", "saveId": "BRANDT_BLUE",
                    "isDefault": "true"}],
          "CFG-200 plus Schouten orange and Brandt blue (the default)")
    lua = read("scripts/BrandtSelectableMulcher.lua")
    check('getMaterialByColorConfiguration(self, "baseColor")' in lua and "landRoller591A_vis" in lua,
          "CFG-210 the main color goes only to the frame shape landRoller591A_vis (via the script)")
    rc = VEH.find("rimColorConfigurations")
    check(rc is not None and rc.get("useDefaultColors") == "true" and rc.get("price") == "0",
          "CFG-300 rim color: the full default palette, no cost")
    opts = [c.attrib for c in rc.findall("rimColorConfiguration")]
    check(opts == [{"materialTemplateName": "RIM_DEFAULT", "price": "0", "isDefault": "true", "saveId": "ORIGINAL_RIMS"},
                   {"materialTemplateName": "RIM_CONFIGURATION_CHROME", "price": "0", "saveId": "CHROME_RIMS"}],
          "CFG-300 plus the original rims (default) and chrome")


# ------------------------------------------------------------------------------------------------------ VEH
def test_body():
    base = VEH.find("base")
    check(base.find("mapHotspot").get("type") == "TOOL_TRAILED", "VEH-010 map hotspot TOOL_TRAILED")
    check(base.find("schemaOverlay").get("name") == "IMPLEMENT", "VEH-010 schema overlay IMPLEMENT")
    check(VEH.get("type") == "brandtSelectableRoller" and base.findtext("filename") == "landRoller591A.i3d",
          "VEH-010 type brandtSelectableRoller from landRoller591A.i3d")
    check(base.find("speedLimit").get("value") == "14", "VEH-020 speed limit 14 km/h")
    masses = [float(c.get("mass")) for c in base.findall("components/component")]
    check(masses == [11450] + [1500] * 5 and sum(masses) == 18950, "VEH-030 six components, 18,950 kg in all")
    check(len(base.findall("components/joint")) == 5, "VEH-030 five component joints")
    check(base.find("size").attrib == {"width": "5", "length": "20", "height": "2.25", "lengthOffset": "-5.3"},
          "VEH-040 size 5 x 20 x 2.25 m, length offset -5.3")
    pc = VEH.find("powerConsumer")
    check(pc is not None and pc.get("maxForce") == "22" and pc.get("forceNode") == "landRoller591A_main_component1",
          "VEH-050 power consumer max force 22 on the main component")


def test_hitch():
    joints = VEH.findall("attachable/inputAttacherJoints/inputAttacherJoint")
    check(len(joints) == 1 and joints[0].get("jointType") == "trailer" and joints[0].get("attacherHeight") == "0.7"
          and joints[0].get("rootNode") == "landRoller591A_drawbar_component2",
          "VEH-100 one trailer hitch, height 0.7, on the drawbar")
    oc = joints[0].find("objectChange")
    check(oc is not None and oc.attrib == {"node": "attacherChain", "visibilityActive": "false",
                                           "visibilityInactive": "true"},
          "VEH-100 the chain shows only while not attached")
    check(VEH.find("attachable/brakeForce").get("force") == "3", "VEH-110 brake force 3")
    sup = VEH.find("attachable/support")
    check(sup.get("animationName") == "moveSupport" and sup.get("delayedOnLoad") == "true"
          and any(a.get("name") == "moveSupport" for a in VEH.iter("animation")), "VEH-110 support leg moveSupport")
    hoses = VEH.findall("connectionHoses/hose")
    types = [h.get("type") for h in hoses]
    check(types.count("hydraulicIn") == 4 and types.count("hydraulicOut") == 4 and types.count("electric") == 1
          and len(hoses) == 9, "VEH-120 four hydraulic pairs and one electric line")
    check(all(h.get("length") == "1.32" for h in hoses), "VEH-120 every hose is 1.32 m")
    shared = [s.get("filename") for s in VEH.findall("lights/sharedLight")]
    check(sum("Orange" in s for s in shared) == 2 and sum("Red" in s for s in shared) == 2 and len(shared) == 4,
          "VEH-130 two orange and two red rear lights")
    high = VEH.find("lights/realLights/high")
    check(len(high.findall("light")) == 2 and len(high.findall("brakeLight")) == 2
          and high.find("turnLightLeft") is not None and high.find("turnLightRight") is not None,
          "VEH-130 back, brake and turn lights")
    plates = VEH.findall("licensePlates/licensePlate")
    check(len(plates) == 1 and plates[0].get("position") == "BACK", "VEH-130 one license plate at the back")


def test_wheels():
    confs = VEH.findall("wheels/wheelConfigurations/wheelConfiguration")
    check(len(confs) == 1 and confs[0].get("brand") == "CONTINENTAL" and confs[0].get("price") == "0",
          "VEH-200 one Continental wheel configuration")
    wheels = confs[0].findall("wheels/wheel")
    tire = "$data/shared/wheels/tires/continental/contiCrossTracHS3/385_65R22_5.xml"
    transport = [w for w in wheels if w.get("filename")]
    check(len(transport) == 4 and all(w.get("filename") == tire for w in transport),
          "VEH-200 four transport wheels, CrossTrac HS3 385/65 R22.5")
    check([w.find("additionalWheel") is not None for w in transport] == [True, True, False, False],
          "VEH-200 the two middle wheels are twins")
    check([w.get("hasTireTracks") for w in transport] == ["false", "false", "true", "true"],
          "VEH-200 only the wing-arm wheels leave tire tracks")
    care = [w for w in wheels if w.get("isCareWheel") == "true"]
    check(len(care) == 10 and len(wheels) == 14, "VEH-210 ten care wheels for the drums")
    check(all(w.find("physics").get("radius") == "0.533" and w.find("physics").get("width") == "1.5"
              and w.get("hasTireTracks") == "false" for w in care),
          "VEH-210 care wheels: radius 0.533, width 1.5, no tire tracks")
    turning = {p.get("node") for p in VEH.iter("speedRotatingPart")}
    check(set(ROLLS) | {"wheelMiddleLeftPart", "wheelMiddleRightPart", "armLeft02WheelPart", "armRight02WheelPart"}
          == turning, "VEH-220 the five drums and four transport wheels turn")


def test_work_areas():
    areas = VEH.findall("workAreas/workArea")
    check(len(areas) == 4 and all(a.get("type") == "roller" and a.get("functionName") == "processRollerArea"
                                  for a in areas), "VEH-300 four roller work areas with processRollerArea")
    for a in areas:
        f = a.find("folding")
        check(f.get("minLimit") == "0.0" and f.get("maxLimit") == "0.01", "VEH-310 works only unfolded")
        check(a.find("onlyActiveWhenLowered").get("value") == "false", "VEH-310 lowered or not")
        check(a.get("disableBackwards") == "false" and a.get("needsSetIsTurnedOn") == "false",
              "VEH-310 also backwards, without turning on")
    effects = VEH.findall("workParticles/effect")
    check(sorted(e.get("workAreaIndex") for e in effects) == ["1", "2", "3", "4"], "VEH-320 effects on all four areas")
    check(all(m.get("textureFilename").endswith("/rollerEffect01Array.dds") for m in VEH.iter("motionPathEffect")),
          "VEH-320 the game's rollerEffect01Array.dds")
    p = VEH.find("workParticles/particle/node")
    check(p.get("particleType") == "SOIL_SMOKE" and p.get("speedThreshold") == "1", "VEH-320 dust above speed 1")


def test_folding():
    confs = VEH.findall("foldable/foldingConfigurations/foldingConfiguration")
    parts = confs[0].findall("foldingParts/foldingPart") if confs else []
    check(len(confs) == 1 and len(parts) == 1 and parts[0].get("animationName") == "folding",
          "VEH-400 one folding configuration with the animation 'folding'")
    fold = [a for a in VEH.iter("animation") if a.get("name") == "folding"][0]
    rot = {p.get("node"): p.get("endRot") for p in fold.findall("part") if p.get("node")}
    check(rot.get("componentJointArmLeft01") == "0 90 0" and rot.get("componentJointArmRight01") == "0 -90 0",
          "VEH-400 the wing arms swing 90 degrees")


def test_ai():
    ai = VEH.find("ai")
    m = ai.find("areaMarkers")
    check(m.get("leftNode") and m.get("rightNode") and m.get("backNode"), "VEH-500 left, right and back area markers")
    ct = ai.find("collisionTrigger")
    check(ct.get("width") == "28.4" and ct.get("height") == "2", "VEH-500 collision trigger 28.4 x 2 m")
    check(ai.find("allowTurnBackward").get("value") == "false", "VEH-500 no reversing in turns")
    ag = ai.find("agentAttachment")
    check(ag.get("width") == "4.8" and ag.get("length") == "20", "VEH-500 agent attachment 4.8 x 20 m")


def test_wear():
    w = VEH.find("wearable").attrib
    check(w == {"wearDuration": "480", "workMultiplier": "5", "fieldMultiplier": "2"}, "VEH-600 wear 480, x5, x2")
    d = VEH.find("washable").attrib
    check(d == {"dirtDuration": "90", "washDuration": "1", "workMultiplier": "6", "fieldMultiplier": "2"},
          "VEH-600 dirt 90, wash 1, x6, x2")


def test_body_extras():
    bends = VEH.findall("foliageBending/bendingNode")
    check(len(bends) == 6 and [b.get("node") for b in bends] == [None, None, "armLeft01", "armLeft02", "armRight01",
                                                                  "armRight02"],
          "VEH-060 six foliage bending areas: two on the main frame, one on each arm")
    sa = VEH.find("attachable/steeringAxleAngleScale")
    check(sa is not None and sa.get("backwards") == "true" and sa.get("speedDependent") == "false",
          "VEH-140 steering axle angle scale also backwards, not speed dependent")
    active = VEH.findall("attachable/sounds/active")
    check(len(active) == 1 and active[0].get("file") == "$data/sounds/tools/cultivator/generalRattle_01.wav",
          "VEH-150 the attached rattle is the game's generalRattle_01.wav")
    vol = active[0].find("volume") if active else None
    speed = [(m.get("value"), m.get("modifiedValue")) for m in vol.findall("modifier") if m.get("type") == "SPEED"] \
        if vol is not None else []
    check(speed == [("0.0", "0.0"), ("2.0", "1.0"), ("40.0", "1.0")],
          "VEH-150 the rattle is silent at a standstill and at full volume from 2 km/h")
    susp = [m for m in vol.findall("modifier") if m.get("type") == "WHEEL_SUSPENSION"] if vol is not None else []
    check(len(susp) == 9 and max(float(m.get("modifiedValue")) for m in susp) == 0.25,
          "VEH-150 the rattle gets louder with wheel suspension travel")
    check(vol is not None and vol.get("indoor") == "0.7" and vol.get("outdoor") == "0.9",
          "VEH-150 the rattle is quieter in the cab (0.7) than outside (0.9)")
    hubs = VEH.findall("wheels/hubs/hub")
    check(len(hubs) == 6 and all(h.get("filename") == "$data/shared/wheels/hubs/hub_n10_5.xml"
                                 and h.get("scale") == "0.22 0.22 0.22" for h in hubs),
          "VEH-230 six hubs hub_n10_5.xml at scale 0.22")
    check([h.get("linkNode") for h in hubs] == ["armWheelsMiddleWheelLeft", "armWheelsMiddleWheelRight",
                                                 "armWheelsMiddleWheelLeftHubNode", "armWheelsMiddleWheelRightHubNode",
                                                 "armLeft02WheelArmWheel", "armRight02WheelArmWheel"],
          "VEH-230 two hubs on each twin middle wheel, one on each wing-arm wheel")
    grn = VEH.findall("groundReferenceNodes/groundReferenceNode")
    check(len(grn) == 1 and grn[0].attrib == {"node": "groundReferenceNode", "forceFactor": "1", "threshold": "0.1",
                                              "onlyActiveWhenLowered": "false"},
          "VEH-330 one ground reference node: threshold 0.1, force factor 1, lowered or not")
    areas = VEH.findall("workAreas/workArea")
    check(len(areas) == 4 and all(a.find("groundReferenceNode") is not None
                                  and a.find("groundReferenceNode").get("index") == "1" for a in areas),
          "VEH-330 every work area uses ground reference node 1")
    tools = VEH.findall("cylindered/movingTools/movingTool")
    joints = sorted(int(t.find("componentJoint").get("index")) for t in tools if t.find("componentJoint") is not None)
    check(joints == [1, 2, 3, 4, 5], "VEH-420 the five component joints are moving tools")
    punches = [p.get("node") for p in VEH.iter("movingPart") if p.find("translatingPart") is not None]
    check(sorted(punches) == sorted(["armWheelsMiddleHydraulic", "armLeft02WheelArmHydraulic",
                                     "armRight02WheelArmHydraulic", "drawbarHydraulic", "armLeft02AlignArm",
                                     "armRight02AlignArm", "armLeft02SteeringHydraulic", "armRight02SteeringHydraulic",
                                     "armLeftAlignArmLockHydraulic", "armRightAlignArmLockHydraulic"]),
          "VEH-420 ten hydraulic cylinders extend with their parts")
    deps = {d.get("name"): (d.get("minValue"), d.get("maxValue"), d.get("invert")) for d in VEH.iter("dependentAnimation")}
    check(deps == {"armLeftHoses": ("0", "135", "false"), "armRightHoses": ("-135", "0", "true")},
          "VEH-420 the wing-arm hoses follow the arms' swing")
    names = {a.get("name") for a in VEH.iter("animation")}
    check({"armLeftHoses", "armRightHoses"} <= names, "VEH-420 the hose animations exist")


def test_ai_turning():
    ai = VEH.find("ai")
    tr = ai.find("turningRadiusLimitation")
    check(tr is not None and tr.get("rotationJointNode") == "attacherJoint" and tr.get("wheelIndices") == "1 2",
          "VEH-510 the turning radius is limited by wheels 1 and 2 around the hitch")
    wheels = VEH.findall("wheels/wheelConfigurations/wheelConfiguration/wheels/wheel")
    check([w.find("physics").get("repr") for w in wheels[:2]] == ["armWheelsMiddleWheelLeft", "armWheelsMiddleWheelRight"],
          "VEH-510 wheels 1 and 2 are the middle transport wheels")
    rev = ai.find("toolReverserDirectionNode")
    check(rev is not None and rev.get("node") == "aiBackMarker", "VEH-510 the tool reverses by the back marker")


def test_docs_figures():
    readme = read("README.md")
    m = re.search(r"Working width ([\d.]+) m, (\d+) hp, (\d+) km/h, price ([\d,]+)\.", readme)
    check(m is not None and m.groups() == (STORE.findtext("specs/workingWidth"), STORE.findtext("specs/neededPower"),
                                           VEH.find("base/speedLimit").get("value"),
                                           "{:,}".format(int(STORE.findtext("price")))),
          "MOD-150 README.md states the store data's width, power, speed and price")
    hub = read("modhub/README.md")
    for lang, title in (("en", "Description English"), ("de", "Description German")):
        block = re.search(r"## " + title + r"\n```text\n(.*?)\n```", hub, re.S)
        desc = MD.find("description/" + lang).text.split("Changelog")[0].strip()
        check(block is not None and block.group(1).strip() == desc,
              "MOD-150 modhub/README.md's %s description is modDesc's without the changelog" % lang)
    version = MD.findtext("version")
    badge = re.search(r'badge/version-([\d.]+)-[0-9A-Fa-f]+" alt="Version ([\d.]+)"', readme)
    check(badge is not None and badge.groups() == (version, version),
          "MOD-160 README.md's version badge shows modDesc's version %s" % version)
    field = re.search(r"^\| Version \| (.*) \|$", hub, re.M)
    check(field is not None and field.group(1) == " ".join("`%s`" % p for p in version.split(".")),
          "MOD-160 modhub/README.md's Version field shows modDesc's version %s" % version)


NODE_ATTRS = {"node", "linkNode", "repr", "startNode", "widthNode", "heightNode", "rootNode", "forceNode", "adapterNode",
              "leftNode", "rightNode", "backNode", "jointNode", "rotationJointNode", "referencePoint", "referenceFrame",
              "localReferencePoint", "wheelNodes"}


def test_integrity():
    missing = []
    used = 0
    for el in VEH.iter():
        if el.tag == "i3dMapping":
            continue
        for k, v in el.attrib.items():
            if k in NODE_ATTRS:
                for name in v.split():
                    used += 1
                    if name not in MAPPINGS:
                        missing.append("%s=%s" % (k, name))
    check(used > 100 and not missing, "VEH-700 every node name has an i3d mapping (missing: %s)" % missing)
    top = list(SCENE)
    wrong = []
    for name, p in MAPPINGS.items():
        comp, rest = p.split(">")
        node = top[int(comp)] if int(comp) < len(top) else None
        for i in (rest.split("|") if rest else []):
            kids = list(node) if node is not None else []
            node = kids[int(i)] if int(i) < len(kids) else None
        if node is None or node.get("name") != name:
            wrong.append(name)
    check(len(MAPPINGS) > 100 and not wrong, "VEH-710 every i3d mapping points to its node (wrong: %s)" % wrong)


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        try:
            t()
        except Exception as e:  # a crash in one test is a failure, the others still run
            FAILS.append("%s crashed: %r" % (t.__name__, e))
            print("FAIL %s crashed: %r" % (t.__name__, e))
    print("test_data: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
