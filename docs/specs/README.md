# Specs

What this mod must do, as numbered requirements. The offline tests in `tests/` name the IDs they check;
`spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github, `ci/README.md`, section "Specs").
Run everything with `python tests/run_all.py` from the mod's root.

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**CFG-012**~~ Retired in 1.5.0.0, replaced by CFG-031.`); its number is never used again.

| File | Area | IDs |
|------|------|-----|
| [mod.md](mod.md) | The mod package: modDesc.xml (title, author, type, description) and what the zip ships | `MOD-` |
| [store.md](store.md) | The shop entry: name, brand, category, price, specs, images | `STORE-` |
| [configs.md](configs.md) | The shop configurations: tool type (land roller, grass roller, mulcher), main color, rim color | `CFG-` |
| [vehicle.md](vehicle.md) | The vehicle data: components, hitch, work areas, folding, wheels, AI, wear | `VEH-` |
| [mulcher.md](mulcher.md) | The script `scripts/BrandtSelectableMulcher.lua`: mulcher mode, frame paint, AI helper | `MULCH-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, plow; cover crop, not `catch crop`):
the spec check reports British spellings and terms.
