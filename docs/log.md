# Log

Finished work moved from `todo.md`, oldest first: what changed, the user's decision and its reason, the commit. Measurements up to the rewrite of this log are in `git log -p docs/log.md`; later ones are in the commit messages.

- Side rollers on TTC daughter PCBs, snapped into the bottom shell from above (encoder footprint, pinout, DRC-clean board): built, then dropped by the user for the stock scroll wheels (`7aa227d`).
- Sensor-board mount: the boss the roller pocket had cut off restored from the stock bottom; its insert holes turned into M2 self-tap holes (`ee9b34f`, `39424f0`).
- Bottom shell: unused hex recesses, the countersunk hole above the lens and the floor bumps filled (`1714923`).
- Assembly check: motherboard 3D without the break-away boards, PAW3395 sensor boards on their mounts, `tools/assembly.py` and `tools/check_assembly.py` (`b5510c4`, `2256967`, `0078f9d`).
- Bottom shell under the PAW3395 boards: chip pits, FPC-end post and right board corner cleared (`e9157bb`); the whole recess under each chip lowered 0.3 instead of a swept cut (`07862d4`).
- Top-shell skin: proposal G1, chosen by the user; ball-opening lip run on along its end tangent and the pad-to-rib junction rebuilt with sharp pad edges, both approved by the user (`0fa3644`).
- Top-shell flexures: buttons cut free with a continuous slot following each outline (straight bridge fills accepted), old hinges removed; hinges laid out from the reference compliant shell by translation only (`7f86639`, `70731d7`); leaf gap 0.9 at hinges 12–17 and new heights for full button travel, approved by the user (`10d3af3`); hinges 6/7 and 20/21 turned slightly, approved by the user, to clear the real D2LS-21 switches (`4878afa`).
- Mechanical work moved from STEP and build123d to the `am` mesh workflow (`dbf775f`, `7af1d92`).
- Bottom shell mesh defects fixed before ordering: non-manifold fold in the sensor-recess wall, tunnel and crack beside the left roller pocket (`584ed4f`, `625726b`).
- Motherboard 3D rear corners cut to the KiCad outline (`01ac7c7`).
- Top-shell flexures raised above the switch nubs (user: no hinge part below a nub; every nub preloads its plunger 0.2; leaves 0.6, gap 0.6; plan position and direction kept, height and length free); hinges 0/1 end in the wheel bearing posts, user choice over lowering the post (`a88a303`).
- Rear corners rebuilt concentric with the wheel axis (user: material added outward only, M2 holes through as stock, the bearing-post blind hole as shown, the rim only up to the bridge, the cut into the right sensor-board seat accepted, the right compartment block shortened so the encoder board fits) (`3272371`).
- Scroll wheel: M profile, hex 1.70 across flats, chosen by the user from three test sizes (`3833ddb`, `6adef54`).
- Sensor PCB edges into the motherboard underside, as with the stock shell: accepted by the user, shell unchanged (`0e73e68`).
- Wheel opening clearance 0.5 in both shells, chosen by the user from 0.3 / 0.4 / 0.5 (`b6806c5`).
- Wheel grip: U grooves after the TTC side roller's, then 36 grooves 0.8 deep with C0.8 rim chamfers (user) (`5f92604`, `766dd2b`).
- Top shell: a convex sloped outer band instead of the R4 edge (user: SlimBlade-like, option B2) (`c8ccbca`); the outer wall run straight up to it (`63837bf`); the edge rounded R1.5, R0.3 over the USB-C recess (user) (`bf83080`).
- USB-C plug recess roof lowered 0.3 for a thicker skin above it (user) (`c49c883`).
- Flexure test print dropped (user: the parts are ordered once) (`aa912c6`).
- Shell split moved to the wheel's mid height (user: the top-shell and screw joints move with it, the bottom shell's motherboard and encoder-board mounts stay; a new locating tongue instead of patching the old ledges); wheel windows with round corners and an outer chamfer (user); rear-corner bottom-edge round restored (`9f86f28`).
- Front-corner bottom edges given the straight-wall round; USB-C opening made a rounded rectangle R1.5 with a C0.4 outer edge (user: the top shell now surrounds the opening, so a simple shape instead of the D with the old sill chamfer) (`5fef795`).
- Bottom shell rear corners hollowed to the wall thickness below the wheel windows (user: the outward corner rebuild left them thick, in the way of the new bridge); the bridge under each wheel made a ring about the axis cut by two lines, its outer arc a second, looser location on the wheel's M-profile skirt (user), the bore ring kept whole for its wall (`652cc32`).
- Reset button: the pinhole in the top-shell front wall, which needed a tool, replaced by a lollipop tongue cut free by a slot, pressed by finger like the stock bottom-wall tab (user: rooted toward the left corner with a long thin stick for a soft press, a concentric flat boss on the round head rather than a dome, left side only as the stock, no stop because it would sit over the PCB edge and could not engage before the switch bottoms) (`58636f3`).
- Reset tongue inside simplified: a solid head disc with one flat inner face and a pad, the thin stick running into it with a round (user: option B; a uniformly thin tongue with a lone pad was rejected as ugly and fragile) (`70dae65`).
- Bottom shell front corners: the stock lip groove left open under the rim cap by the split move, with holes in the cap and a slit to the screw post, filled to the split plane (user: fill both sides; it was a powder trap with holes that looked odd) (`c544087`).
- Bottom shell under each PAW3395 board edge: the wedge 07862d4 left in the board's seat at the screw-boss end filled back, the seat one plane again (user: it showed as an odd line; fill back rather than redraw the slope, which would have moved the seat) (`fab640c`).
- Bottom shell review: side-wall rib and blocks left above the split cut to it and the locating tongue run through those stretches (user: not needed); rear rim cap holes filled; floor pockets under the encoder boards filled (user: the board is not through-hole there); front-corner tongue joined across its gap (user: why not joined) (`00c35ca`).
- Bottom shell: side-wall ribs and blocks removed to the floor (user: the stock bottom had no side wall, they only guided the wiring); the shelf left in the right wheel well removed (user: unnecessary structure) (`4d65390`).
- Bottom shell: the disc boss on the wheel side of the right rear BTU post's lump removed, its wall run down to the floor (user: not needed, only the post itself is) (`ba2dac9`).
