# Mod package (MOD)
What modDesc.xml tells the game about the mod and what the built zip contains. The mod adds one vehicle, the
base-game Brandt LandRoller 591A as a standalone machine, and one small specialization that turns it into a mulcher.

## modDesc
- **MOD-010** The mod list shows the title "Brandt LandRoller 591A Standalone" and the author "DTM Mods, PropaineX".
- **MOD-020** modDesc.xml has descVersion 116 (the current game version; GIANTS TestRunner 0.9.24 accepts only 116).
- **MOD-030** The mod declares multiplayer support (`<multiplayer supported="true">`), so it runs on a dedicated
  server.
- **MOD-040** The mod icon is `icon_landRoller591A.dds`: 512x512, DXT1, without mipmaps.
- **MOD-050** The mod adds exactly one store item, `landRoller591A.xml`.
- **MOD-060** The mod registers the specialization `selectableMulcher` (class `BrandtSelectableMulcher` from
  `scripts/BrandtSelectableMulcher.lua`) and the vehicle type `brandtSelectableRoller`: the game's `roller` type
  (class Vehicle) plus `selectableMulcher`. The vehicle XML uses that type.
- **MOD-070** The mod has no l10n files and no input bindings: it adds no keys, actions or console commands.

## Description
- **MOD-100** The English and the German description start with GIANTS' vehicle template, in this order: category,
  price, required power, working width, working speed.
- **MOD-110** The template's figures match the store data: English "Rollers", "$115,000", "275 hp", "27.7 m",
  "14 kph"; German "Walzen", "115.000 €", "275 PS", "27,7 m", "14 km/h".
- **MOD-120** The English description names the three tool types (Land roller, Grass roller, Mulcher), the main color
  and rim color options at no extra cost, the main color's default Brandt blue and the rims' default original rim
  finish (not Brandt blue), and says the original vehicle assets are GIANTS Software's. README.md says the same
  defaults.
- **MOD-130** Both descriptions end with the changelog, newest version first; the first entry is the current
  version in modDesc.xml.
- **MOD-131** The English and the German changelog list the same versions (up to 1.4.1.6 the German one left out
  1.1.4.0, 1.1.3.0 and 1.1.2.0).
- **MOD-140** No modder name (PropaineX, Fennell) appears in the descriptions or in the texts of the vehicle XML;
  the author field is the only place.
- **MOD-150** README.md states the same figures as the store data (working width 27.7 m, 275 hp, 14 km/h, price
  115,000), and modhub/README.md's English and German descriptions are modDesc's descriptions without the changelog.
- **MOD-160** README.md's version badge and modhub/README.md's Version field show the version in modDesc.xml (up to
  1.4.1.6 they still showed 1.4.1.0 and 1.4.1.2).

## The zip
- **MOD-200** The build's zip is named `FS25_Brandt_LandRoller591A.zip` (build.yml `zip-name`), the name players and
  savegames already know.
- **MOD-210** The zip leaves out `README.txt` and the six copies of base-game textures (`landRoller591A_normal.dds`,
  `landRoller591A_vmask.dds`, `landRoller591ADecals_diffuse.dds`, `landRoller591ADecals_normal.dds`,
  `landRoller591AHoses_vmask.dds`, `rollerEffect01Array.dds`); the i3d and the vehicle XML load those textures from
  `$data/vehicles/brandt/landRoller591A/`.
- **MOD-220** Every file the mod's i3d files and the vehicle XML name without `$data` exists in the mod and is
  shipped: the six drum i3d files, every `.shapes` file an i3d uses, `mulcherDrums_vmask.dds`, the shop image and
  the specialization's script.
