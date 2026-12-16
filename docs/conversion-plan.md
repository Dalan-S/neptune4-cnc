# Neptune 4 Plus CNC conversion plan

Nov 29, 2026 · @Dal

## Reality check

This works for engraving and for cutting acrylic up to about 3 mm (6 mm with patience) using shallow passes. It will not cut aluminium, and hardwood will be slow and rough. The machine was built to push a 300 g nozzle around with almost no side force, so treat it like a pen plotter that happens to carve.

| Limit | Why | What to do |
| --- | --- | --- |
| Frame and gantry flex | V-wheels on aluminium extrusion, a tall gantry and a printed mount all deflect under side load | Depth per pass 0.3 to 0.5 mm, light feeds, single-flute bits |
| X carriage wheels | Side load at the bit twists the carriage on its wheels | Keep the bit stick-out short; tighten the eccentric nuts so there is no wobble |
| Z axis | Two lead screws hold the gantry; plunging pushes straight up against them, and a stall loses position silently | Ramp or helix into the material, never plunge straight down; plunge feed 60 to 100 mm/min |
| Y bed | The bed carries the work and is fairly heavy; hard direction changes jerk the work | Keep acceleration modest (macro below) and clamp the spoilboard firmly |
| No Z homing | The Neptune homes Z with the probe on the printhead, which will no longer sit next to the bit | Set Z zero by hand on the stock each job; never press Home All in CNC mode |

The extra weight on X is fine: a 775 motor plus mount is about 450 g, similar to the stock printhead with its fans and extruder.

## Spindle: motor, bit holder and power

Your motor is a 775 DC motor: 42 mm body, 66.7 mm long, 5 mm shaft, rated 12 V and about 12,000 rpm with no load. That is a usable small spindle for acrylic.

**Bit holder.** Small CNC router bits almost always have a 1/8 in (3.175 mm) shank; check yours with calipers. The best holder is an **ER11 extension rod for a 5 mm shaft** plus an **ER11 3.175 mm collet** (about $8 to $12 together). It runs truer than the cheap keyless drill chucks that often ship with 775 motors. If your motor came with one of those little chucks, it is fine to start with, but check runout: a wobbly bit melts acrylic. If any bits have a 1/4 in shank, buy a 6.35 mm ER11 collet too (ER11 goes up to 7 mm).

**Fixed speed vs a speed controller.** Fixed speed is fine. At 12,000 rpm a single-flute bit cuts clean acrylic chips as long as you keep the feed up (see the feeds table). Acrylic melts when the bit rubs instead of cuts, which comes from feeding too slowly for the rpm, not from the rpm alone. A speed controller still helps: it lets you slow down when chips weld or when you engrave at low feed. Get a **PWM DC motor speed controller rated 12 to 24 V, 10 A or more**, with a knob and an on/off switch (about $6 to $10).

**Power.**

- Use a **separate 12 V supply of 10 A or more**, not the printer's 24 V supply. At 24 V the motor runs twice as fast and overheats, and its start-up current can brown out the printer's mainboard.
- Wire: 12 V supply → PWM controller → motor. Put the motor leads through a strain relief zip-tied to the mount.
- Solder a 0.1 µF ceramic capacitor across the motor terminals. Brushed motors spit electrical noise that can upset the printer's USB and the probe wiring.
- Run the motor with the bit fitted for a few minutes before the first cut. Check that it does not vibrate and that the body stays below about 60 °C (warm, not too hot to hold).

### Printed bit holder (instead of a collet)

A printed ASA coupler joins the 5 mm motor shaft to a 1/8" (3.175 mm) bit. It is a 20 mm round, 32 mm long, with three M3 grub screws at each end spaced 120° apart, so it stays balanced. There are two versions: `5_bit_holder_5mm_to_3.175mm.stl` for a round shaft, and `5b_bit_holder_D_flat_shaft.stl` for a shaft with a flat (the flat faces the first screw).

**Hardware:** 6× M3×6 grub screws and 6× M3 nuts. Use 6 mm screws, not 8: every screw must sit below the outer surface, because a screw head sticking out at 12,000 rpm hits anything nearby.

**Print and fit it:**

1. Print it upright, motor end down, exactly as exported. Upright printing makes both bores round and on the same axis. No supports, no brim, 0.12 mm layers, 100% infill, outer wall speed 30 mm/s, other ASA settings as below.
2. Ream the bores by hand: a 5 mm drill through the motor end, then a 1/8" drill (or the bit shank itself) through the bit end. Turn the drill slowly by hand; do not use a power drill.
3. Drop the nuts into the slots from the end faces, then thread in the grub screws.
4. Push it fully onto the shaft and tighten the three shaft screws a little at a time, in turn. Insert the bit until it touches the shaft end, then tighten its three screws the same way.
5. Run the motor with the bit fitted. Look at the bit tip side-on against a light: a visible blur at the tip means runout. Loosen the screws, rotate the holder 120° on the shaft and try again; keep the best position.

**Limits of a plastic holder.** This is a temporary part. At 12,000 rpm a printed coupler can wobble (runout gives rough, melted acrylic edges), creep or soften from friction heat at the motor end, and let the bit slip or pull out. Treat it as temporary until you get an ER11 extension and collet, and reduce the risk this way:

- Run the motor slower, at 6 to 9 V (half speed or a bit more) through the PWM controller or a lower-voltage supply. Scale the feeds in the table down by the same ratio.
- Keep cuts light: 0.2 to 0.3 mm per pass, short bit stick-out.
- Check that all six screws are tight before every job, and after the first 10 minutes of a new holder.
- Stop and inspect if the sound changes, the holder feels hot (above about 60 °C ASA starts to creep), or you see the bit moving down.
- Keep the enclosure closed while it runs. It catches a loose bit, but a broken bit or a thrown screw can still damage the enclosure or the printer, so wear glasses when you open it.

## Printed parts and ASA settings

I found no published 775 mount for the Neptune 4 Plus carriage, only generic 775 rings for 3018 CNCs. So the parts are a parametric CadQuery design (`cnc_parts.py`) with the STLs already generated. The spindle mount is two pieces, so each piece prints with its layers in the strong direction and no supports.

| File | Qty | Orientation | Hardware |
| --- | --- | --- | --- |
| `1_carriage_plate.stl` | 1 | Flat on its back, as exported | 3× M3×16 from behind the carriage through the standoffs + 3× M3 nuts, 4× M4 nuts in the back pockets |
| `2_spindle_clamp_775.stl` | 1 | Upright, retaining tabs on the bed, as exported | 4× M4×16 (to the plate; longer ones poke out the back into the carriage), 3× M4×25 + nuts (pinch bolts) |
| `3_bed_edge_clamp_x4.stl` | 4 | Flat, C shape on the bed, as exported | 4× M5×25 bolts + M5 nuts |
| `4_workpiece_toe_clamp_x4.stl` | 4 | As exported (toe lip up) | 4× M5 wood screws into the spoilboard, 4× M5×20 as height-adjust feet + nuts |

The motor slides into the clamp from the top until its front face rests on three small tabs, which leave most of the front vents open. The three M4 pinch bolts close the split ring. There are two clamp versions that bolt to the same plate: `2_spindle_clamp_775_42mm_no_band.stl` (42.35 mm bore, band removed) and `2b_spindle_clamp_775_44mm_with_band.stl` (44.35 mm bore, grips the steel band). The clamp is 42 mm tall, so it holds the front two thirds of the body and keeps clear of the rear vent windows.

**How the plate attaches.** The bare X carriage has three 7.5 mm unthreaded standoffs: A and B side by side at the top, 15 mm apart, and C centred below, 27.3 mm from each (measured by Dal). The plate sits on those standoffs, which keeps it about 4 mm clear of the 3.5 mm wheel bolt heads. Three M3×16 screws go in from behind the carriage, through each standoff and the plate, into M3 nuts recessed in the plate's front. Every hole is a slot with 1.5 mm of play each way, because the measurements are rough. Print `0_standoff_fit_test.stl` first (2 mm thick, about 10 minutes) and drop it over the standoffs to check the pattern before printing the full plate.

### ASA print settings (Neptune 4 Plus, 0.4 mm nozzle)

| Setting | Value |
| --- | --- |
| Nozzle temperature | 250 °C (first layer 255 °C) |
| Bed temperature | 100 °C, textured PEI with a thin glue stick layer |
| Part cooling fan | Off for the first 3 layers, then 10 to 20%; 40% for bridges |
| Layer height | 0.2 mm |
| Walls | 5 perimeters (2 mm) |
| Top and bottom layers | 6 each |
| Infill | 50% gyroid for the plate and spindle clamp, 40% for the clamps |
| Outer wall speed | 60 mm/s; inner walls and infill 120 mm/s or less |
| Brim | 5 mm on the plate and spindle clamp |
| Elephant foot compensation | 0.15 mm, so the bore keeps its size |
| Retraction | Same as your PETG profile as a start, about 0.8 mm at 40 mm/s |

The Neptune 4 Plus is open, and ASA warps and cracks between layers in a draught. Close windows and doors, and ideally put a cardboard box or a cheap printer tent over the printer. Leave each part on the bed until it cools below 40 °C. Print in a ventilated room, since ASA gives off styrene fumes. If the filament crackles or strings, dry it at 65 °C for 4 hours.

Print the spindle clamp first and test-fit the motor. It should slide in with a light push and lock solid when the pinch bolts are tight. If it is too tight, raise `BORE_CLEAR` from 0.35 to 0.5 and regenerate.

## Step by step conversion

Print all parts first, while the printer is still a printer. The whole swap then takes about an hour and is fully reversible.

### A. Free the carriage (keep the printhead plugged in)

1. Home the printer, raise Z to about 150 mm, and power it off.
2. Take off the printhead front cover. Remove the two M3×16 screws of the cable holder, then the two M3×8 screws that hold the printhead to the carriage from behind. The whole printhead comes loose ([Bondtech's guide](https://www.bondtech.se/downloads/SetupGuides/bondtech_UPG01LG41739_LGX-Lite-PRO-Upgrade-Kit-for-Elegoo-Neptune-4_HowToGuide_v01.pdf), steps 10 to 13, shows this).
3. **Do not unplug it.** Klipper shuts down if the hotend thermistor disappears. Zip-tie the printhead to the top of the X gantry extrusion or the cable chain, nozzle pointing up, clear of the moving carriage. Keep heaters off for the whole session.
4. Print the fit-test template and check it drops over the three standoffs.

### B. Fit the spindle mount

1. Drop the M4 nuts into the four hex pockets on the back of the plate.
2. Put three M3 nuts in the front slot recesses and set the plate on the three standoffs. Drive the three M3×16 screws in from behind the carriage, through the standoffs, into the nuts. Square the plate to the X rail before tightening.
3. Bolt the spindle clamp to the plate with the four M4×16 bolts.
4. Fit the ER11 extension (or chuck) on the motor shaft first, tightening its grub screws on the shaft flat.
5. Slide the motor in from the top until it sits on the tabs. Turn it so the terminals face the back or a side away from the chips, then tighten the three pinch bolts evenly.
6. Fit a bit with the shortest stick-out that still reaches 1 mm below your stock. Every extra millimetre of stick-out adds flex.
7. Check for wobble: grab the motor and push it side to side. If the carriage rocks, tighten the eccentric nut on the X carriage wheels a little.

### C. Bed, spoilboard and hold-down

1. Take the magnetic PEI sheet off and store it flat. Leave the bed heater off.
2. Cut a **spoilboard** from 6 to 9 mm MDF or plywood, about 300 × 300 mm. Leave the bed's magnetic sticker in place underneath; it does not mind the MDF.
3. Clamp the spoilboard with the four printed bed edge clamps: the lower jaw hooks under the aluminium bed edge, the M5 bolt in the top jaw presses down on the MDF. Keep the clamps away from the bed's leveling screws and cables, and check that nothing hits the frame over the full Y travel.
4. Add a strip of double-sided carpet tape under the spoilboard as well. Bed clamps alone let it creep sideways.
5. Hold the acrylic with the toe clamps screwed into the spoilboard, or with painter's tape on both surfaces and superglue between the tapes (very flat, and nothing in the bit's path). Leave the protective film on the acrylic.
6. After the first job, run a facing pass across the spoilboard (0.3 mm deep) so it is flat to the machine. The machine then has its own reference surface.

## Klipper changes

All CNC changes live in one add-on file, `cnc_macros.cfg`, so your printing setup stays untouched.

1. Open Fluidd in a browser at the printer's IP address, go to Configuration, and back up `printer.cfg` (download it).
2. Upload `cnc_macros.cfg` next to it and add `[include cnc_macros.cfg]` near the top of `printer.cfg`. Save and restart.
3. If Klipper reports that `[gcode_arcs]` or `[force_move]` already exists, delete that section from `cnc_macros.cfg`.

What the file adds:

| Item | Purpose |
| --- | --- |
| `[gcode_arcs]` | CAM programs use G2/G3 arcs; stock Klipper rejects them |
| `[force_move]` | Allows `SET_KINEMATIC_POSITION`, which lets you jog Z without homing it |
| `M3`, `M4`, `M5` | Spindle words. Your motor is manual, so M3 prints a reminder and waits 4 s for spin-up; M5 says to switch off |
| `G21`, `G54`, `G94` | Harmless no-ops for grbl words Klipper does not know |
| `CNC_MODE` | Heaters and fans off, bed mesh off, acceleration down to 1000 mm/s², homes X and Y only, then marks Z as 150 mm so you can jog |
| `CNC_ZERO` | Sets X0 Y0 Z0 at the current bit position (G92) |
| `CNC_ZERO_Z` | Sets only Z0 |

The important rule: **never home Z in CNC mode.** Z homing drives the gantry down until the printhead probe triggers. That probe is now zip-tied out of the way, so the bit would drive into the bed. Raise Z to about 150 mm before you power off for the swap (step A1), so the bit starts high, and never press Home All. `CNC_MODE` tells Klipper Z is at 150 mm, which may not be true, so the Z soft limits are no longer meaningful.

To switch the spindle from G-code later, add a 12 V MOSFET module on a spare output pin and change the M3/M5 macros to `SET_PIN`. That is optional; manual switching is fine.

## CAM and G-code workflow

Draw the part, generate toolpaths with a grbl post-processor, clean the file for Klipper, then run it from Fluidd.

1. **CAM software.** Any of these works and outputs grbl G-code: [Kiri:Moto](https://grid.space/kiri/) (free, runs in the browser), Fusion personal (free for hobby use, choose the "Grbl" post), Carbide Create or Estlcam. Set units to **millimetres** and the work origin to the **front-left corner, top of the stock**.
2. **Tool.** 3.175 mm single-flute "O-flute" bit for cutting acrylic; 20 or 30° V-bit for engraving.
3. **Toolpaths.** Use a ramp or helix entry (2 to 3°), climb milling for clean acrylic edges, and 2 or 3 tabs on cut-outs so the part does not fly loose.
4. **Clean the file.** Run `python3 scripts/clean_gcode.py part.nc`. It writes `part_klipper.gcode` with comments, tool changes and unsupported words removed, adds the missing G0/G1 on modal lines, and replaces any G28 (home) with a safe `G0 Z15`. It refuses inch files.
5. **Run it.**
   1. Upload the cleaned file in Fluidd. Run `CNC_MODE`.
   2. Jog to the front-left corner of the stock. Lower Z in 0.1 mm steps until the bit just pinches a sheet of paper on the stock, then run `CNC_ZERO`.
   3. `G0 Z5`, switch the spindle on, check it runs smoothly, then start the file. On M3 it waits 4 s.
   4. Watch the first passes with your hand near the spindle switch and the Fluidd emergency stop.

### Starting feeds for acrylic (12,000 rpm, fixed speed)

| Job | Bit | Feed | Plunge | Depth per pass |
| --- | --- | --- | --- | --- |
| Cut-out, 3 mm cast acrylic | 3.175 mm single flute | 400 to 600 mm/min | 60 to 100 mm/min, ramped | 0.3 to 0.5 mm |
| Pocket | 3.175 mm single flute | 400 mm/min, 40% stepover | 60 mm/min, ramped | 0.3 mm |
| Engraving | 20 or 30° V-bit | 300 to 500 mm/min | 60 mm/min | 0.2 to 0.4 mm total |
| Wood or MDF | 3.175 mm 2-flute | 500 to 700 mm/min | 100 mm/min | 0.5 to 1 mm |

The depths are set by the frame, not the bit. If you hear chatter or see steps in the wall, halve the depth before lowering the feed. If chips weld into strings, the feed is too low for the rpm: raise the feed or slow the spindle with the PWM controller. Use cast acrylic where you can; extruded acrylic melts much more easily. Blow or brush chips out of the slot between passes so the bit does not recut them.

## Safety and switching back

- Wear safety glasses every time. Acrylic chips are sharp and a snapped 3 mm bit leaves the spindle fast.
- Never leave a job running unattended. Acrylic can melt onto the bit, and MDF dust is flammable near a hot motor.
- Keep fingers and hair away from the spinning bit; switch the spindle off before reaching in to clear chips.
- Wear a dust mask for MDF and wood. Vacuum chips out of the Y rail and the bed wheels after each session, since grit wears the V-wheels.
- Keep the printer's power switch and the spindle switch within reach. Fluidd's emergency stop halts motion but not your manually powered spindle.
- Before each job, check that no clamp, screw or tape sits in the toolpath, and that the gantry clears the clamps over the full Y travel.
- Cover the open electronics and the printhead fans from chips with a sheet of paper or a printed shield.

**Back to printing:** comment out `[include cnc_macros.cfg]` and restart Klipper, remove the spindle mount, screw the printhead back on with its two M3×8 screws (square it before tightening), refit the cable holder and PEI sheet, then home and re-run bed leveling (the bed may have shifted).

## Files and sources

Files delivered with this plan: the six STLs (four mount and clamp parts, two bit holders), `cnc_parts.py` (edit the parameters and re-run to regenerate), `klipper/cnc_macros.cfg`, `scripts/clean_gcode.py` and `parts_preview.png`.

- [Bondtech LGX Lite PRO guide for the Neptune 4 series](https://www.bondtech.se/downloads/SetupGuides/bondtech_UPG01LG41739_LGX-Lite-PRO-Upgrade-Kit-for-Elegoo-Neptune-4_HowToGuide_v01.pdf): printhead removal and its M3 screws
- [Kiri:Moto](https://grid.space/kiri/): free browser CAM
- Motor specifications are from your product photo. Feeds and speeds are typical hobby starting values, not measured on this machine.
