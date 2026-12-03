# Vehicle (VEH)
The machine's data in `landRoller591A.xml` and `landRoller591A.i3d`: a trailed 27.7 m roller with five drums on a
folding frame, kept as the base-game Brandt LandRoller 591A has it (transport wheels, folding, hitch and physics).

## Body
- **VEH-010** The machine is a trailed tool (map hotspot `TOOL_TRAILED`, schema overlay `IMPLEMENT`) of the type
  `brandtSelectableRoller`, built from `landRoller591A.i3d`.
- **VEH-020** It drives at most 14 km/h.
- **VEH-030** It has six physics components: the main frame of 11,450 kg and five parts of 1,500 kg (drawbar and four
  arms), 18,950 kg in all, held by five component joints.
- **VEH-040** Its size is 5 m wide, 20 m long and 2.25 m high, with a length offset of -5.3 m.
- **VEH-050** It pulls on the tractor with a power consumer of maximum force 22 on the main component.
- **VEH-060** It bends crops and grass under it: six foliage bending areas, two on the main frame and one on each of
  the four arms (`armLeft01`, `armLeft02`, `armRight01`, `armRight02`).

## Hitch, hoses and lights
- **VEH-100** It has one trailer hitch (joint type `trailer`, attacher height 0.7 m) on the drawbar; the parking chain
  shows while it is not attached and hides when it is.
- **VEH-110** Its brake force is 3, and the support leg moves with the animation `moveSupport` (delayed on load).
- **VEH-120** It connects four hydraulic pairs (in and out) and one electric line to the tractor, each hose 1.32 m.
- **VEH-130** It has two orange and two red rear lights from the game's shared lights, back, brake and turn lights,
  and one license plate at the back.
- **VEH-140** Its steering axle angle scale also works when reversing (`backwards` true) and doesn't depend on speed
  (`speedDependent` false).
- **VEH-150** Attached, it rattles with the game's `generalRattle_01.wav`: silent at a standstill, full volume from
  2 km/h, louder over bumps (wheel suspension travel), quieter inside the cab (0.7) than outside (0.9).

## Wheels
- **VEH-200** One wheel configuration (the default, Continental): two twin middle transport wheels and two wing-arm
  wheels, all Continental CrossTrac HS3 385/65 R22.5; only the wing-arm wheels leave tire tracks.
- **VEH-210** The five drums run on ten care wheels (radius 0.533 m, width 1.5 m) that leave no tire tracks.
- **VEH-220** The drums turn with their wheels (speed rotating parts for the five drums and the four transport wheels).
- **VEH-230** The transport wheels carry six hubs from the game's `hub_n10_5.xml` at scale 0.22: two on each twin
  middle wheel and one on each wing-arm wheel.

## Work areas
- **VEH-300** It has four roller work areas, with the game's `processRollerArea` (the script swaps them in Mulcher
  mode, MULCH-100).
- **VEH-310** Each work area works only unfolded (folding limits 0 to 0.01), whether lowered or not, also when driving
  backwards, and without being turned on.
- **VEH-320** Soil effects run along all four work areas with the game's `rollerEffect01Array.dds`, and dust
  (`SOIL_SMOKE`) rises above the speed threshold 1.
- **VEH-330** The work areas find the ground through one ground reference node (`groundReferenceNode`, threshold 0.1,
  force factor 1, active whether lowered or not), and every work area uses it.

## Folding
- **VEH-400** One folding configuration with the animation `folding`; the two wing arms swing 90 degrees between the
  work and the transport position.
- **VEH-410** It folds, hitches and drives in the game like the base-game Brandt LandRoller 591A. [manual]
- **VEH-420** Cylinders and hoses follow the frame: the five component joints are moving tools; ten hydraulic
  cylinders (middle wheels, both wheel arms, drawbar, both align arms, both steering cylinders, both align-arm locks)
  extend with their parts as moving parts with a translating punch; and the wing-arm hoses follow the arms' swing
  (animation `armLeftHoses` over 0 to 135 degrees, `armRightHoses` over -135 to 0 degrees, inverted).

## AI helper
- **VEH-500** An AI helper can work with it: left, right and back area markers, a collision trigger 28.4 m wide and
  2 m high, no reversing in turns, and an agent attachment 4.8 m wide and 20 m long.
- **VEH-510** The AI helper limits its turning radius by the two middle transport wheels (wheels 1 and 2) around the
  hitch (`attacherJoint`), and reverses the tool by the back marker (`aiBackMarker`).

## Wear and dirt
- **VEH-600** It wears with duration 480 (work x5, field x2) and gets dirty with duration 90 (work x6, field x2); a
  wash takes duration 1.

## Data integrity
- **VEH-700** Every node name the vehicle XML uses (node, linkNode, repr, the work area and AI marker nodes, wheel
  nodes, reference points and frames) has an i3d mapping.
- **VEH-710** Every i3d mapping points to the node of the same name in `landRoller591A.i3d`.
