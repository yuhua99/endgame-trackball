# Design standards

The reviewer applies these rules to every shell, roller and PCB change. Each rule records a decision the user made. Flag any change that breaks one.

## Appearance
- Do not cut or fill a clean continuous face or curve to clear a part. When a part clashes in an area we did not change, first compare against the stock shell and check the part placement; only then consider changing the shell.
- Snap fits: no relief slots or extra flexures; a snap fit flexes through the compliance of an existing wall.
- Nothing odd on the exterior wall: no steps, notches or patches. New faces meet their neighbours either coplanar or along a deliberate edge, with no steps under 0.1 mm.
- Fix a self-intersection by rebuilding the feature that made it. A fill or cut that looks discontinuous is rejected.
- Keep the front / Type-C area simple and symmetric left to right.

## Scope
- Top shell: each button hangs only on its double-leaf flexures; nothing else may hang under or press on the buttons.
- Top-shell flexures follow the tested reference compliant shell (`/win_mnt/endgame-top-shell/reference_compliant.step`): keep each leaf's position, direction and length. Resolve a real clash with the smallest slide or sideways move; never rotate a leaf without the user's approval. Bottom-shell parts (rollers, daughter PCBs) keep clear of the buttons and flexures.
- Keep the 0.5 mm steps on the motherboard supports.

## Fit claims
- State retention and play as free travel along the load direction until contact, not as the minimum surface distance.
- A snap fit names the member that flexes. The press path must not need a rigid member to deform.
- A press or snap fit keeps a positive grip across MJF tolerance on both mating parts; assume ±0.2 mm on each.
