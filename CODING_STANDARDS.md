# Design standards

The reviewer applies these rules to every shell and wheel change. Each rule records a decision the user made. Flag any change that breaks one.

## Appearance
- Do not cut or fill a clean continuous face or curve to clear a part. When a part clashes in an area we did not change, first compare against the stock shell and check the part placement; only then consider changing the shell.
- Nothing odd on the exterior wall: no steps, notches or patches. New faces meet their neighbours either coplanar or along a deliberate edge, with no steps under 0.1 mm.
- Fix a self-intersection by rebuilding the feature that made it. A fill or cut that looks discontinuous is rejected.

## Fit claims
- State retention and play as free travel along the load direction until contact, not as the minimum surface distance.
