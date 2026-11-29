# TODO

- [x] Encoder height 5.0 → 5.1 mm: daughter PCB moved away from the roller axis.
- [x] Encoder footprint on the shared TTC/Alps/Kailh pattern, pinout fixed.
- [x] Bottom shell PCB slot floor lowered for the 11.8 mm board.
- [x] Encoder footprint shifted toward the roller so the body sits where the 3D model has it and the lugs clear the screw; blind pockets for pins and lugs in the shell wall.
- [x] Daughter PCB fixing: M2 self-tap hole instead of the heat-set insert, swapped with the locating pin.
- [x] Sensor PCB mount: restored the boss the roller pocket had cut off (from `original/FDM_bottom.step`), and turned its 4 heat-set insert holes into M2 self-tap holes.
- [x] B.Cu GND zone refilled; KiCad 9 DRC/ERC clean (ERC keeps the intended 1V8 single-label warning).
- [x] J1 pin 1 carries 1V8 like the stock encoder board (unused on this board).
- [x] Bottom shell: filled the 4 exterior hex recesses, the countersunk hole above the lens, the two blind holes at (±30.17, −40.38) and the 0.01 mm floor bumps around them.
- [x] Daughter PCB and roller drop in from above as one unit and snap in place: no screw or locating pin, shorter board, open lead channels, solid end stops at the PCB ends, press-in U seats for both journals; PCB and roller moved inward so the encoder clears the outer wall.
- [x] Bottom-shell assembly check, step 1: main PCB 3D with the break-away boards (stock sensor board, stock encoder boards) and their parts removed.
- [x] Bottom-shell assembly check, step 2: PAW3395 sensor board 3D (board, sensor, lens) placed on the bottom-shell sensor mount.
- [x] Sensor boards vs bottom shell: chip-edge pit widened and lengthened past each PAW3395 (A2), FPC-end post lobe shrunk to r4.45, left flat 0.55 in (B1), right board corner pocket (stock r2.9) carried through the groove end (C3); no overlaps left.
- [x] Top shell: all 8 buttons cut free and hung on double-leaf parallel flexures copied from the compliant reference shell (fabricio-bastian endgame-shell-compliant-buttons): 24 leaf pairs, 0.6 mm leaves at reference width and length, leaf gap 1.4 mm (1.0–1.2 on three pairs of the +Y buttons where the motherboard leaves no room). Moved from the reference layout: +Y buttons' centre pairs 1.5 mm outward (USB-C); +Y side buttons' inner pairs 2.7 mm outward and 3.5 mm toward +Y (BAT); −Y buttons' edge pairs 1.1 mm toward +Y (screw boss), their side pairs 0.5 mm toward +Y and their centre pairs 0.9 mm outward (rib at the −Y edge); +Y side buttons' outer pairs 3 mm toward −Y (wall ledge); −Y side buttons' inner pairs 0.4 mm outward and +Y side buttons' diagonals 0.5 mm toward the wall (switch). Old skin bridges and side hinges removed, button slots 0.8 → 0.9 mm.
- [ ] Top-shell flexures: pressed-travel check of every button on the final build (earlier builds were checked for six buttons), including leaf deflection against the motherboard parts.
- [ ] Top-shell flexures: MJF test print of the 0.6 mm leaves and the 0.8 × 1.2 mm button posts before ordering the shell.
- [ ] Bottom-shell assembly check, step 3: bottom shell + both rollers + both daughter PCBs + main PCB + sensor board; interference report and renders.
- [ ] Before fab: export Gerbers, drill files and PCB STEP for JLCPCB with kicad-cli, and run a final interference check of top shell, bottom shell, rollers and daughter PCB.
