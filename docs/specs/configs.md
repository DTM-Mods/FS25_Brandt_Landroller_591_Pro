# Shop configurations (CFG)
The options the shop offers when buying the machine: the tool type (land roller, grass roller or mulcher), the main
color and the rim color. All of them are the game's own configurations, so the savegame keeps the choice and every
player in multiplayer sees the same.

## Tool type
- **CFG-010** The shop offers a configuration titled "Tool type" with three options in this order: "Land roller"
  (the default, saveId `FIELD`), "Grass roller" (`GRASS`) and "Mulcher" (`MULCHER`), each at no extra cost.
- **CFG-020** The Land roller rolls fields: soil roller on, grass roller off.
- **CFG-030** The Grass roller rolls grassland: grass roller on, soil roller off.
- **CFG-040** The Mulcher is neither a soil nor a grass roller and doesn't use the roller's own AI requirements
  (`usingAIRequirements="false"`); its mulching and AI targets come from the script (MULCH area).
- **CFG-050** Every tool type works whether the machine is lowered or not (`onlyActiveWhenLowered` false) and plays
  the game's `meadowRollerWork` sound at volume scale 1.2.

## Drums
- **CFG-100** Each tool type hides the stock smooth drum surface on all five drums (middle, left 1, left 2, right 1,
  right 2) and shows its own set: Land roller the ring-roller drums, Grass roller the spiral drums, Mulcher the bladed
  drums. The other two sets stay hidden (hidden by default in the i3d, and no tool type shows them).
- **CFG-110** The drum sets load at run time from the mod's own files: the middle drum from `ringCenter.i3d`,
  `spiralCenter.i3d` or `mulcherCenter.i3d`, the four wing drums from `ringWing.i3d`, `spiralWing.i3d` or
  `mulcherWing.i3d`.
- **CFG-120** Every drum set sits under the game's drum rotation node (`armMiddleRoll`, `armLeft01Roll`,
  `armLeft02Roll`, `armRight01Roll`, `armRight02Roll`), which turns with the wheels, so the new drums turn like the
  original ones.
- **CFG-130** The ring drums alternate fat finned rings with skinny toothed rings, the spiral drums carry a raised
  weld bead spiraling the full length (1.80 m per turn), the mulcher drums are black with silver bolts; all are the
  size of the original drums and line up with the frame in the shop and in the field. [manual]

## Main color
- **CFG-200** The main color (the game's base color configuration) offers the game's full default palette plus
  "Schouten orange" (`SCHOUTEN_ORANGE1`, saveId `SCHOUTEN_ORANGE`) and "Brandt blue" (`0.0000 0.1174 0.3684`, saveId
  `BRANDT_BLUE`, the default), all at no cost, painted with the `calibratedPaint` material template.
- **CFG-210** The main color paints only the frame; how the script applies it is MULCH-400.

## Rim color
- **CFG-300** The rim color offers the game's full default palette plus the original rim finish (`RIM_DEFAULT`, saveId
  `ORIGINAL_RIMS`, the default) and chrome (`RIM_CONFIGURATION_CHROME`, saveId `CHROME_RIMS`), all at no cost.
