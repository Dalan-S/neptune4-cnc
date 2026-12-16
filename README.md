# Neptune 4 Plus → light CNC conversion

Turns an **Elegoo Neptune 4 Plus** 3D printer (Klipper) into a small CNC router for engraving and cutting acrylic, MDF and soft wood, using a **775 DC motor** as the spindle. Everything bolts onto the stock X carriage in place of the printhead, and you can switch back to printing by commenting out one line in `printer.cfg`.

![Parts preview](images/parts_preview.png)

## What's in here

| Path | What it is |
| --- | --- |
| `cnc_parts.py` | Parametric CadQuery model of every printed part. Edit the PARAMETERS block and re-run to regenerate the STLs. |
| `stl/` | Ready-to-print parts: carriage plate, 775 spindle clamp (42 / 44 mm), bed edge clamps, workpiece toe clamps, printed 5 mm → 1/8" bit holders, fit-test pieces. |
| `klipper/cnc_macros.cfg` | Drop-in Klipper add-on: G2/G3 arcs, manual Z zero (`CNC_ZERO`), M3/M5 spindle prompts, CNC-safe speeds and accelerations. |
| `scripts/clean_gcode.py` | Converts grbl-style CAM output into G-code Klipper accepts (strips comments, tool changes and G28 homing; refuses inch files). |
| `gcode/` | First-cut test files: a 30 mm square at 0.3 mm, then 1.5 mm deep in 5 passes. |
| `docs/conversion-plan.md` | Full build plan: limits, spindle and power wiring, print settings, assembly, zeroing, feeds and speeds, and how to go back to printing. |
| `images/` | Assembly diagram and part previews. |

## Assembly

![Assembly side view](images/assembly_diagram.png)

1. Print the parts in **ASA** (settings in the plan). Print `0_standoff_fit_test.stl` first to check the carriage hole spacing; the plate fits 23 to 37 mm.
2. Remove the printhead, bolt the carriage plate on with 3× M3×16, then bolt the spindle clamp to the plate with 4× M4.
3. Slide the 775 motor in from the top and tighten the 3 pinch bolts.
4. Power the motor from its **own 12 V supply** through a PWM speed controller, with a 0.1 µF cap across the motor terminals.
5. Add `[include cnc_macros.cfg]` to `printer.cfg`, zero Z on the stock by hand, and run the test square with the spindle off first.

## Running a job

```bash
python3 scripts/clean_gcode.py part.nc      # writes part_klipper.gcode
```

Upload the cleaned file in Fluidd, jog to your zero corner, run `CNC_ZERO`, then `G0 Z5`, and start it like a print. **Never press Home All in CNC mode.** The Z probe is no longer next to the bit.

## Limits

This is a gantry printer with V-wheels, not a mill. Keep passes at 0.3 to 0.5 mm, ramp into the material instead of plunging, and expect acrylic up to about 3 mm. It will not cut aluminium. Wear glasses and keep the enclosure closed.

## Regenerating parts

```bash
pip install cadquery
python3 cnc_parts.py
```

## Licence

MIT. See [LICENSE](LICENSE).
