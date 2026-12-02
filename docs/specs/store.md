# Shop entry (STORE)
How the machine appears in the shop: name, brand, category, price and the specs the shop lists. The values live in
the `<storeData>` of `landRoller591A.xml`.

## Name and category
- **STORE-010** The shop lists the machine as "LandRoller 591A Standalone", brand BRANDT, in the category Rollers
  (`rollers`).
- **STORE-020** Its function line is the game's roller text (`$l10n_function_roller`) and its type name is the
  game's roller type (`$l10n_typeDesc_roller`), so the game translates both.

## Price and specs
- **STORE-030** The price is 115,000, the same for every tool type and color (all options cost 0).
- **STORE-040** The lifetime is 600 (the value the game's age-based value loss uses).
- **STORE-050** The shop's specs show needed power 275 hp and working width 27.7 m.
- **STORE-060** The shop suggests combinations from the weights category with a weight from 450 to 600.

## Images
- **STORE-070** The shop image is `store_landRoller591A`: the XML names the `.png`, the mod ships the `.dds` the game
  loads in its place, 512x512, DXT5, without mipmaps.
- **STORE-080** The shop shows the machine at rotation 0 with the translation offset `0 -0.017 0` and the rotation
  offset `-0.511 0 0`.
- **STORE-090** The shop image and the mod icon show all three versions on a clear background: Land roller (blue,
  ring drums), Grass roller (green, spiral drums), Mulcher (orange). [manual]
