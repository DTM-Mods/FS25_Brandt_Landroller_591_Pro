# Mulcher script (MULCH)
The specialization `selectableMulcher` in `scripts/BrandtSelectableMulcher.lua`. It turns the roller into a passive
mulcher when the tool type is Mulcher, paints the frame in the main color, and gives the AI helper mulcher targets.
In the Land roller and Grass roller tool types the game's roller does everything.

## Specialization
- **MULCH-010** The specialization needs the game's Roller and WorkArea specializations: its prerequisites are met
  only when both are there.
- **MULCH-020** It listens to `onPostLoad`, adds the vehicle function `processBrandtMulcherArea` and overwrites
  `loadWorkAreaFromXML`, `getIsWorkAreaActive` and `updateRollerAIRequirements`.
- **MULCH-030** Mulcher mode is the tool type configuration 3 (Mulcher). In tool types 1 and 2 (Land roller, Grass
  roller) every overwritten function returns the game's result unchanged.

## Work areas
- **MULCH-100** In Mulcher mode every roller work area that loads becomes a mulcher work area (type MULCHER) whose
  processing function is `processBrandtMulcherArea`; the load result is returned unchanged.
- **MULCH-110** A work area that fails to load, or that isn't a roller area, stays as the game loaded it.
- **MULCH-120** In Mulcher mode a mulcher work area is inactive while the roller's start activation time is still
  ahead of the mission time; after that the game's checks (ground contact, lowered, folding) decide.
- **MULCH-121** A roller without a start activation time (nil) doesn't hold the mulcher work area back and causes no
  error: the game's checks decide (up to 1.4.1.6 the missing time was compared and would have been a script error).

## Mulching
- **MULCH-200** Working a mulcher area erases the tire tracks in the area spanned by its start, width and height
  nodes, on the server and on every client.
- **MULCH-210** On the server, and on a client within the game's mulcher update radius
  (`Mulcher.CLIENT_DM_UPDATE_RADIUS`), it mulches that area with the game's `FSDensityMapUtil.updateMulcherArea` (the
  same ground change as the base game's passive mulching roller) and returns its worked and total area.
- **MULCH-220** On a client farther away than that radius it leaves the ground alone and returns 0, 0.
- **MULCH-230** After mulching, the roller counts as working (its work sound and effects) only while the vehicle
  moves faster than 0.5 km/h (`getLastSpeed`).
- **MULCH-231** On a client beyond the update radius (MULCH-220) the working flag follows the speed the same way, so
  a far roller's work sound and effects don't keep the state they had when it left the radius.
- **MULCH-240** Driving the Mulcher unfolded over a field mulches the stubble and plays the roller's work sound. [manual]

## AI helper
- **MULCH-300** In Mulcher mode, on a vehicle with AI requirements, the helper's targets are replaced: fruit
  requirements, fruit prohibitions and the terrain detail range are cleared, then the game's mulcher ground types
  (`Mulcher.AI_REQUIRED_GROUND_TYPES`) are required.
- **MULCH-310** Every fruit type that allows cultivation is a target from growth state 2 up to 15, or up to the state
  before its mulched state when the mulched state is above its cut state.
- **MULCH-311** A fruit type that allows cultivation but has no mulched state or no cut state is a target from
  growth state 2 up to 15, with no error (up to 1.4.1.5 comparing the missing state stopped the helper's setup with a
  script error).
- **MULCH-320** With the game's weed system, every custom mulcher replacement whose fruit type has a terrain data
  plane is a target at each state it replaces; a fruit type without a data plane, or no weed system, adds nothing.
- **MULCH-321** A weed system that returns no mulcher replacements at all (nil) adds nothing, with no error (up to
  1.4.1.5 that was a script error).
- **MULCH-330** On a vehicle without AI requirements (no `clearAITerrainDetailRequiredRange`) it changes nothing.

## Frame paint
- **MULCH-400** After the vehicle loads, the material of the chosen main color is applied to material slot 1 (counted
  from 0) of the shape `landRoller591A_vis`, the frame paint `landRoller591A_metalPainted_mat6_mat`, keeping that
  material's textures; drums, bolts, hoses and rims keep their own finish.
- **MULCH-410** The i3d mapping of `landRoller591A_vis` may be a table with a `nodeId` or the node itself; both paint.
- **MULCH-411** A mapping table without a `nodeId` paints nothing and causes no error: the table itself is never
  handed to the material as a node (up to 1.4.1.5 it was).
- **MULCH-420** Without a main color material, or without an i3d mapping for `landRoller591A_vis`, nothing is
  painted and no error occurs.
- **MULCH-430** In the shop and in the field the frame shows the chosen main color. [manual]

## Multiplayer
- **MULCH-500** The script sends no network events and writes nothing to the savegame of its own: the tool type and the
  colors are the game's configurations, which the game saves and syncs.
