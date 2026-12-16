#!/usr/bin/env python3
"""Make grbl-style CAM G-code safe for Klipper on the Neptune 4 Plus CNC.
Usage: python3 clean_gcode.py input.nc [output.gcode]
- strips (comments), ;comments, %, O-words, tool changes (T, M6)
- drops modal words Klipper rejects (G17 G40 G49 G80 G53 lines, G28 lines!)
- re-adds the motion G-word on modal lines like "X10 Y5"
- refuses inch programs (G20)
"""
import re, sys

DROP_WORDS = {"G17", "G40", "G49", "G80", "G94", "G21", "G54", "G90.1", "G91.1", "M6"}
MOTION = {"G0", "G1", "G2", "G3"}

def norm(w):
    m = re.match(r"([GM])0*(\d+(?:\.\d+)?)$", w)
    return f"{m.group(1)}{m.group(2)}" if m else w

def main(src, dst):
    out, modal, warn = [], None, []
    for n, raw in enumerate(open(src, errors="ignore"), 1):
        line = re.sub(r"\([^)]*\)", "", raw).split(";")[0].strip().upper()
        if not line or line.startswith("%") or re.match(r"^O\d+", line):
            continue
        line = re.sub(r"^N\d+\s*", "", line)
        words = re.findall(r"[A-Z][-+]?[\d.]+", line)
        words = [norm(w) for w in words]
        if "G20" in words:
            sys.exit(f"line {n}: inch mode (G20) - set your CAM output to millimetres")
        if "G28" in words or "G53" in words or "G30" in words:
            warn.append(f"line {n}: removed '{raw.strip()}' (machine-coordinate/home move)")
            out.append("G0 Z15 ; was " + raw.strip().replace(";", ""))
            continue
        words = [w for w in words if w not in DROP_WORDS and not re.match(r"^T\d+", w)]
        if not words:
            continue
        g = [w for w in words if w in MOTION]
        if g:
            modal = g[-1]
        elif modal and any(w[0] in "XYZIJ" for w in words) and not any(w[0] in "GM" for w in words):
            words.insert(0, modal)
        if words[0] in ("M30", "M2"):
            out.append("M5")
            continue
        # S word on its own (spindle speed) is meaningless for a manual motor
        if all(w[0] == "S" for w in words):
            continue
        out.append(" ".join(w for w in words if not (w[0] == "S" and words[0] not in ("M3", "M4"))))
    with open(dst, "w") as f:
        f.write("; cleaned for Klipper CNC by clean_gcode.py\nG90\n")
        f.write("\n".join(out) + "\nG0 Z15\nM5\n")
    for w in warn:
        print("WARNING", w)
    print(f"wrote {dst}: {len(out)} lines")

if __name__ == "__main__":
    s = sys.argv[1]
    main(s, sys.argv[2] if len(sys.argv) > 2 else s.rsplit(".", 1)[0] + "_klipper.gcode")
