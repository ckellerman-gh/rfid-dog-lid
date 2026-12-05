#!/usr/bin/env python3
"""Generate a clean 2-layer through-hole KiCad 10 project (85 x 60 mm)
for the 134.2 kHz RFID Dog Food Lid carrier PCB.

Generates:
  pcb/rfid_dog_lid.kicad_pro
  pcb/rfid_dog_lid.kicad_sch
  pcb/rfid_dog_lid.kicad_pcb

All symbols and footprints are pulled directly from the local KiCad 10 installation
so ERC, DRC, and JLCPCB Gerber exports stay 100% schema-accurate.
"""

import json
import math
import os
import re
import uuid

KICAD_SHARE = "/Applications/KiCad/KiCad.app/Contents/SharedSupport"
SYM_DIR = os.path.join(KICAD_SHARE, "symbols")
FP_DIR = os.path.join(KICAD_SHARE, "footprints")
OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def uid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"rfid-dog-lid/{seed}"))


def extract_sexpr(text: str, prefix: str) -> str:
    idx = text.find(prefix)
    if idx < 0:
        raise ValueError(f"Could not find {prefix}")
    depth = 0
    for i in range(idx, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return text[idx : i + 1]
    raise ValueError(f"Unbalanced s-expr for {prefix}")


def load_symbol(lib_file: str, sym_name: str, lib_prefix: str) -> str:
    txt = open(os.path.join(SYM_DIR, lib_file), encoding="utf-8").read()
    block = extract_sexpr(txt, f'(symbol "{sym_name}"')
    # Prefix top-level symbol name for schematic lib_symbols embedding
    block = block.replace(f'(symbol "{sym_name}"', f'(symbol "{lib_prefix}:{sym_name}"', 1)
    return block


def load_footprint(pretty_dir: str, fp_name: str, ref: str, value: str,
                   x: float, y: float, angle: float,
                   pad_nets: dict, fp_id: str) -> str:
    path = os.path.join(FP_DIR, pretty_dir, f"{fp_name}.kicad_mod")
    txt = open(path, encoding="utf-8").read()
    # Replace top header with placement coordinates and library link
    txt = txt.replace(f'(footprint "{fp_name}"',
                      f'(footprint "{pretty_dir.replace(".pretty", "")}:{fp_name}"\n\t(at {x:.3f} {y:.3f} {angle:g})', 1)
    # Assign uuid to footprint
    txt = re.sub(r'\n\t\(layer "F\.Cu"\)',
                 f'\n\t(layer "F.Cu")\n\t(uuid "{uid(fp_id)}")', txt, count=1)

    # Update Reference and Value properties
    txt = txt.replace('"REF**"', f'"{ref}"')
    txt = txt.replace(f'"{fp_name}"', f'"{value}"')

    # Inject (net N "NAME") into each pad matching pad_nets
    def add_net_to_pad(match):
        pad_block = match.group(0)
        pnum = match.group(1)
        if pnum in pad_nets:
            net_id, net_name = pad_nets[pnum]
            pad_block = pad_block.replace(
                '(layers',
                f'(net {net_id} "{net_name}")\n\t\t(layers',
                1,
            )
        return pad_block

    # Process pad blocks cleanly
    out = []
    i = 0
    while i < len(txt):
        m = re.search(r'\(pad "([^"]+)"', txt[i:])
        if not m:
            out.append(txt[i:])
            break
        start = i + m.start()
        out.append(txt[i:start])
        depth = 0
        end = start
        for j in range(start, len(txt)):
            if txt[j] == "(":
                depth += 1
            elif txt[j] == ")":
                depth -= 1
                if depth == 0:
                    end = j + 1
                    break
        pad_str = txt[start:end]
        pnum = m.group(1)
        if pnum in pad_nets:
            net_id, net_name = pad_nets[pnum]
            pad_str = pad_str.replace("(layers", f'(net {net_id} "{net_name}")\n\t\t(layers', 1)
        out.append(pad_str)
        i = end
    return "".join(out)


def write_project():
    pro = {
        "board": {
            "design_settings": {
                "rules": {
                    "min_clearance": 0.2,
                    "min_track_width": 0.25,
                    "min_via_annular_width": 0.15,
                    "min_via_diameter": 0.6,
                    "min_hole_clearance": 0.25,
                    "min_copper_edge_clearance": 0.3,
                    "min_silk_clearance": 0.0,
                    "solder_mask_min_width": 0.0,
                }
            }
        },
        "meta": {"filename": "rfid_dog_lid.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {
                    "clearance": 0.2,
                    "name": "Default",
                    "track_width": 0.4,
                    "via_diameter": 0.8,
                    "via_drill": 0.4,
                },
                {
                    "clearance": 0.25,
                    "name": "Power",
                    "track_width": 1.2,
                    "via_diameter": 1.0,
                    "via_drill": 0.5,
                },
            ]
        },
        "sheets": [[uid("root_sheet"), "Root"]],
    }
    with open(os.path.join(OUT_DIR, "rfid_dog_lid.kicad_pro"), "w", encoding="utf-8") as f:
        json.dump(pro, f, indent=2)


# Schematic helper builders
def sch_pin_xy(sx: float, sy: float, px: float, py: float, angle: float):
    rad = math.radians(angle)
    rx = px * math.cos(rad) - py * math.sin(rad)
    ry = px * math.sin(rad) + py * math.cos(rad)
    return round(sx + rx, 2), round(sy - ry, 2)


def sch_label(name: str, x: float, y: float, angle: float = 0, justify: str = "left bottom") -> str:
    return (
        f'\t(label "{name}" (at {x:.2f} {y:.2f} {angle})\n'
        f'\t\t(effects (font (size 1.27 1.27)) (justify {justify}))\n'
        f'\t\t(uuid "{uid(f"lbl_{name}_{x}_{y}")}")\n\t)\n'
    )


def sch_wire(x1: float, y1: float, x2: float, y2: float) -> str:
    if abs(x1 - x2) < 1e-3 and abs(y1 - y2) < 1e-3:
        return ""
    return (
        f'\t(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f}))\n'
        f'\t\t(stroke (width 0) (type default))\n'
        f'\t\t(uuid "{uid(f"w_{x1}_{y1}_{x2}_{y2}")}")\n\t)\n'
    )


def sch_junc(x: float, y: float) -> str:
    return (
        f'\t(junction (at {x:.2f} {y:.2f}) (diameter 0) (color 0 0 0 0)\n'
        f'\t\t(uuid "{uid(f"junc_{x}_{y}")}")\n\t)\n'
    )


def sch_nc(x: float, y: float) -> str:
    return f'\t(no_connect (at {x:.2f} {y:.2f}) (uuid "{uid(f"nc_{x}_{y}")}"))\n'


def sch_box(x1: float, y1: float, x2: float, y2: float, r: int, g: int, b: int, title: str) -> str:
    return (
        f'\t(rectangle (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f})\n'
        f'\t\t(stroke (width 0.35) (type dash) (color {r} {g} {b} 1))\n'
        f'\t\t(fill (type color) (color {r} {g} {b} 0.04))\n'
        f'\t\t(uuid "{uid(f"box_{title}_{x1}_{y1}")}")\n\t)\n'
        f'\t(text "{title}" (exclude_from_sim no) (at {x1 + 3.0:.2f} {y1 + 4.5:.2f} 0)\n'
        f'\t\t(effects (font (size 1.8 1.8) (bold yes) (color {r} {g} {b} 1)) (justify left))\n'
        f'\t\t(uuid "{uid(f"boxtitle_{title}_{x1}_{y1}")}")\n\t)\n'
    )


def sch_note(text: str, x: float, y: float, size: float = 1.25, bold: bool = False,
             color=(60, 60, 60), justify: str = "left") -> str:
    bflag = " (bold yes)" if bold else ""
    cr, cg, cb = color
    return (
        f'\t(text "{text}" (exclude_from_sim no) (at {x:.2f} {y:.2f} 0)\n'
        f'\t\t(effects (font (size {size:.2f} {size:.2f}){bflag} (color {cr} {cg} {cb} 1)) (justify {justify}))\n'
        f'\t\t(uuid "{uid(f"note_{x}_{y}_{text[:16]}")}")\n\t)\n'
    )


def sch_sym(lib_id: str, ref: str, val: str, fp: str, x: float, y: float,
            angle: float = 0, pins=None, in_bom="yes", on_board="yes",
            ref_off=(0.0, -4.5), val_off=(0.0, 4.5)) -> str:
    pin_lines = ""
    for p in (pins or []):
        pin_lines += f'\t\t(pin "{p}" (uuid "{uid(f"pin_{ref}_{p}")}"))\n'
    hide_ref = " (hide yes)" if ref.startswith("#") else ""
    hide_val = " (hide yes)" if val == "PWR_FLAG" else ""
    return (
        f'\t(symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} {angle}) (unit 1)\n'
        f'\t\t(exclude_from_sim no) (in_bom {in_bom}) (on_board {on_board}) (dnp no)\n'
        f'\t\t(uuid "{uid(f"sym_{ref}_{x}_{y}")}")\n'
        f'\t\t(property "Reference" "{ref}" (at {x + ref_off[0]:.2f} {y + ref_off[1]:.2f} 0) '
        f'(effects (font (size 1.27 1.27)){hide_ref}))\n'
        f'\t\t(property "Value" "{val}" (at {x + val_off[0]:.2f} {y + val_off[1]:.2f} 0) '
        f'(effects (font (size 1.27 1.27)){hide_val}))\n'
        f'\t\t(property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) '
        f'(effects (font (size 1.27 1.27)) (hide yes)))\n'
        f'\t\t(property "Datasheet" "~" (at {x:.2f} {y:.2f} 0) '
        f'(effects (font (size 1.27 1.27)) (hide yes)))\n'
        f'{pin_lines}'
        f'\t\t(instances (project "rfid_dog_lid" (path "/{uid("root_sheet")}" (reference "{ref}") (unit 1))))\n'
        f'\t)\n'
    )


def write_schematic():
    # Embed official base KiCad symbols (self-contained, no "(extends ...)")
    lib_syms = "\n".join([
        load_symbol("MCU_Module.kicad_sym", "Arduino_Nano_v2.x", "MCU_Module"),
        load_symbol("Regulator_Linear.kicad_sym", "LM1084-3.3", "Regulator_Linear"),
        load_symbol("Connector.kicad_sym", "Barrel_Jack_Switch", "Connector"),
        load_symbol("Connector_Generic.kicad_sym", "Conn_01x02", "Connector_Generic"),
        load_symbol("Connector_Generic.kicad_sym", "Conn_01x03", "Connector_Generic"),
        load_symbol("Connector_Generic.kicad_sym", "Conn_01x04", "Connector_Generic"),
        load_symbol("Device.kicad_sym", "D_Schottky", "Device"),
        load_symbol("Device.kicad_sym", "R", "Device"),
        load_symbol("Device.kicad_sym", "C", "Device"),
        load_symbol("Device.kicad_sym", "C_Polarized", "Device"),
        load_symbol("Device.kicad_sym", "L", "Device"),
        load_symbol("Device.kicad_sym", "LED", "Device"),
        load_symbol("Switch.kicad_sym", "SW_Push", "Switch"),
        load_symbol("Mechanical.kicad_sym", "MountingHole", "Mechanical"),
        load_symbol("power.kicad_sym", "GND", "power"),
        load_symbol("power.kicad_sym", "PWR_FLAG", "power"),
    ])

    body = []

    # Top Sheet Header
    body.append(sch_note("134.2 kHz RFID DOG FOOD LID — CARRIER PCB CIRCUIT DIAGRAM",
                         20.32, 19.05, size=2.6, bold=True, color=(20, 30, 60)))
    body.append(sch_note("85 x 60 mm 2-Layer Through-Hole Carrier  |  Dual-Mode 5V/9V Power  |  Zero-Interrupt Timer1 Servo PWM",
                         20.32, 24.13, size=1.45, color=(80, 90, 110)))

    # Functional Zone Boxes
    body.append(sch_box(20.32, 30.48, 162.56, 127.00, 59, 91, 219,
                        "1. POWER INPUT, PROTECTION & DUAL-MODE 5V SUPPLY"))
    body.append(sch_box(20.32, 134.62, 162.56, 246.38, 12, 133, 153,
                        "2. 134.2 kHz RFID INTERFACE & LC PI-FILTER (WL-134)"))
    body.append(sch_box(170.18, 30.48, 261.62, 236.22, 52, 58, 64,
                        "3. ARDUINO NANO V3 (5V)"))
    body.append(sch_box(269.24, 30.48, 401.32, 132.08, 217, 72, 15,
                        "4. HIGH-CURRENT SERVO RAIL (DS3218 / MG996R)"))
    body.append(sch_box(269.24, 139.70, 401.32, 236.22, 43, 138, 62,
                        "5. USER CONTROLS, STATUS LED & IR ANTI-PINCH"))
    body.append(sch_box(20.32, 251.46, 162.56, 281.94, 100, 108, 118,
                        "6. PCB MOUNTING HOLES (77 x 52 mm M3 PITCH)"))

    # Helper to place a Conn_01x0N and return dict {pin_num: (wx, wy)}
    def place_conn(ref, val, fp, n, cx, cy, ref_off=(0.0, -7.5), val_off=(0.0, 7.5)):
        body.append(sch_sym(f"Connector_Generic:Conn_01x0{n}", ref, val, fp, cx, cy, 0,
                            [str(i) for i in range(1, n + 1)], ref_off=ref_off, val_off=val_off))
        sym_txt = load_symbol("Connector_Generic.kicad_sym", f"Conn_01x0{n}", "CG")
        pts = {}
        for pm in re.finditer(r'\(pin\s+\S+\s+\S+\s+\(at\s+([^\)]+)\).*?\(number\s+"(\d+)"', sym_txt, re.S):
            px, py, _ = [float(v) for v in pm.group(1).split()]
            pts[int(pm.group(2))] = (round(cx + px, 2), round(cy - py, 2))
        return pts

    # =========================================================================
    # BLOCK 1: POWER INPUT, REVERSE PROTECTION & DUAL-MODE 5V SUPPLY
    # =========================================================================
    jx, jy = 35.56, 55.88
    body.append(sch_sym("Connector:Barrel_Jack_Switch", "J_PWR_IN", "5.5x2.1mm DC",
                        "Connector_BarrelJack:BarrelJack_CUI_PJ-102AH_Horizontal",
                        jx, jy, 0, ["1", "2", "3"], ref_off=(0.0, -7.0), val_off=(0.0, 7.0)))
    jp1 = (jx + 7.62, jy - 2.54)   # 43.18, 53.34 (+VIN_RAW)
    jp2 = (jx + 7.62, jy + 2.54)   # 43.18, 58.42 (GND)
    jp3 = (jx + 7.62, jy)          # 43.18, 55.88 (Switch NC)
    body.append(sch_nc(*jp3))

    # Ground + PWR_FLAG on barrel jack sleeve
    body.append(sch_wire(*jp2, jp2[0] + 5.08, jp2[1]))
    body.append(sch_wire(jp2[0] + 5.08, jp2[1], jp2[0] + 5.08, 66.04))
    body.append(sch_sym("power:GND", "#PWR_JACK_GND", "GND", "", jp2[0] + 5.08, 66.04, 0, ["1"], "no", "no"))
    body.append(sch_sym("power:PWR_FLAG", "#FLG_GND", "PWR_FLAG", "", jp2[0] + 5.08, 66.04, 0, ["1"], "no", "no"))

    # D1 (1N5822 Schottky, angle=180 -> A is left at -3.81, K is right at +3.81)
    d1x, d1y = 66.04, 53.34
    body.append(sch_sym("Device:D_Schottky", "D1", "1N5822",
                        "Diode_THT:D_DO-201AD_P12.70mm_Horizontal",
                        d1x, d1y, 180, ["1", "2"], ref_off=(0.0, -4.5), val_off=(0.0, 4.5)))
    body.append(sch_wire(*jp1, d1x - 3.81, d1y))
    body.append(sch_label("VIN_RAW", 50.80, d1y))

    # VIN_PROT bus from D1.K (69.85, 53.34) -> junction (81.28, 53.34) -> U2.VI (96.52, 53.34)
    u2x, u2y = 104.14, 53.34
    body.append(sch_sym("Regulator_Linear:LM1084-3.3", "U2", "LM1084IT-5.0",
                        "Package_TO_SOT_THT:TO-220-3_Vertical",
                        u2x, u2y, 0, ["1", "2", "3"], ref_off=(0.0, -6.5), val_off=(0.0, -4.0)))
    body.append(sch_wire(d1x + 3.81, d1y, u2x - 7.62, u2y))
    body.append(sch_junc(81.28, d1y))
    body.append(sch_wire(81.28, d1y, 81.28, 43.18))
    body.append(sch_label("VIN_PROT", 81.28, 43.18))
    body.append(sch_sym("power:PWR_FLAG", "#FLG_VIN", "PWR_FLAG", "", 81.28, 43.18, 0, ["1"], "no", "no"))

    # C5 (10uF 25V) on VIN_PROT
    c5x, c5y = 81.28, 68.58
    body.append(sch_sym("Device:C_Polarized", "C5", "10uF 25V",
                        "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm",
                        c5x, c5y, 0, ["1", "2"], ref_off=(-5.0, -1.5), val_off=(-5.0, 2.0)))
    body.append(sch_wire(81.28, d1y, c5x, c5y - 3.81))
    body.append(sch_wire(c5x, c5y + 3.81, c5x, 78.74))
    body.append(sch_sym("power:GND", "#PWR_C5", "GND", "", c5x, 78.74, 0, ["1"], "no", "no"))

    # U2 GND pin -> GND
    body.append(sch_wire(u2x, u2y + 7.62, u2x, 68.58))
    body.append(sch_sym("power:GND", "#PWR_U2", "GND", "", u2x, 68.58, 0, ["1"], "no", "no"))

    # U2 VO (111.76, 53.34) -> junction (121.92, 53.34) -> C6 (22uF) + J_PWR pin 3
    body.append(sch_wire(u2x + 7.62, u2y, 121.92, u2y))
    body.append(sch_junc(121.92, u2y))
    c6x, c6y = 121.92, 68.58
    body.append(sch_sym("Device:C_Polarized", "C6", "22uF 16V",
                        "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm",
                        c6x, c6y, 0, ["1", "2"], ref_off=(-5.0, -1.5), val_off=(-5.0, 2.0)))
    body.append(sch_wire(121.92, u2y, c6x, c6y - 3.81))
    body.append(sch_wire(c6x, c6y + 3.81, c6x, 78.74))
    body.append(sch_sym("power:GND", "#PWR_C6", "GND", "", c6x, 78.74, 0, ["1"], "no", "no"))

    # J_PWR (PWR_MODE 1x03) on right of Block 1
    jpwr = place_conn("J_PWR", "PWR_MODE", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
                      3, 149.86, 58.42, ref_off=(0.0, -7.5), val_off=(0.0, 7.5))
    # Pin 1 -> VIN_PROT (via top wire to 81.28, 43.18)
    body.append(sch_wire(*jpwr[1], 132.08, jpwr[1][1]))
    body.append(sch_wire(132.08, jpwr[1][1], 132.08, 43.18))
    body.append(sch_wire(132.08, 43.18, 81.28, 43.18))
    body.append(sch_junc(81.28, 43.18))
    # Pin 2 -> +5V rail label
    body.append(sch_wire(*jpwr[2], jpwr[2][0] - 5.08, jpwr[2][1]))
    body.append(sch_label("+5V", jpwr[2][0] - 5.08, jpwr[2][1], justify="right bottom"))
    # Pin 3 -> VREG_5V wired from U2 VO junction (121.92, 53.34)
    body.append(sch_wire(*jpwr[3], 134.62, jpwr[3][1]))
    body.append(sch_wire(134.62, jpwr[3][1], 134.62, 53.34))
    body.append(sch_wire(134.62, 53.34, 121.92, 53.34))
    body.append(sch_label("VREG_5V", 125.00, 53.34))

    body.append(sch_note("J_PWR [1-2] = Mode A (5V-DIRECT): 5V 3A adapter, leave U2/C5/C6 unpopulated",
                         24.13, 91.44, size=1.3))
    body.append(sch_note("J_PWR [2-3] = Mode B (9V-REG): clean 9V 2-3A adapter + LM1084IT-5.0 + heatsink",
                         24.13, 97.79, size=1.3))
    body.append(sch_note("  -> Linear 5V (zero switching noise) + 9V VIN_PROT gives max WL-134 read range",
                         24.13, 104.14, size=1.3))
    body.append(sch_note("D1 (1N5822): 3A Schottky reverse-polarity protection",
                         24.13, 113.03, size=1.3))

    # =========================================================================
    # BLOCK 2: 134.2 kHz RFID INTERFACE & LC PI-FILTER
    # =========================================================================
    l1x, l1y = 48.26, 152.40
    body.append(sch_sym("Device:L", "L1", "100uH",
                        "Inductor_THT:L_Radial_D10.0mm_P5.00mm_Fastron_07M",
                        l1x, l1y, 90, ["1", "2"], ref_off=(0.0, -4.5), val_off=(0.0, 4.5)))
    l1_p1 = sch_pin_xy(l1x, l1y, 0, 3.81, 90)   # (44.45, 152.40)
    l1_p2 = sch_pin_xy(l1x, l1y, 0, -3.81, 90)  # (52.07, 152.40)
    body.append(sch_wire(33.02, 152.40, *l1_p1))
    body.append(sch_label("VIN_PROT", 33.02, 152.40))

    # V_RFID bus from L1.2 (52.07, 152.40) -> C1, C2 -> J_RFID.1
    jrfid = place_conn("J_RFID", "WL-134_RFID", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
                       4, 142.24, 177.80, ref_off=(0.0, -9.5), val_off=(0.0, 9.5))
    body.append(sch_wire(*l1_p2, 124.46, 152.40))
    body.append(sch_wire(124.46, 152.40, 124.46, jrfid[1][1]))
    body.append(sch_wire(124.46, jrfid[1][1], *jrfid[1]))
    body.append(sch_label("V_RFID", 88.90, 152.40))

    c1x, c1y = 63.50, 167.64
    body.append(sch_sym("Device:C_Polarized", "C1", "470uF 16V",
                        "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
                        c1x, c1y, 0, ["1", "2"], ref_off=(-7.5, -1.5), val_off=(-7.5, 2.0)))
    body.append(sch_junc(c1x, 152.40))
    body.append(sch_wire(c1x, 152.40, c1x, c1y - 3.81))
    body.append(sch_wire(c1x, c1y + 3.81, c1x, 177.80))
    body.append(sch_sym("power:GND", "#PWR_C1", "GND", "", c1x, 177.80, 0, ["1"], "no", "no"))

    c2x, c2y = 78.74, 167.64
    body.append(sch_sym("Device:C", "C2", "100nF",
                        "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm",
                        c2x, c2y, 0, ["1", "2"], ref_off=(5.0, -1.5), val_off=(5.0, 2.0)))
    body.append(sch_junc(c2x, 152.40))
    body.append(sch_wire(c2x, 152.40, c2x, c2y - 3.81))
    body.append(sch_wire(c2x, c2y + 3.81, c2x, 177.80))
    body.append(sch_sym("power:GND", "#PWR_C2", "GND", "", c2x, 177.80, 0, ["1"], "no", "no"))

    # J_RFID pin 2 (RST) -> D5 + R2 (10k pull-up to +5V)
    r2x, r2y = 104.14, 167.64
    body.append(sch_sym("Device:R", "R2", "10k",
                        "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                        r2x, r2y, 0, ["1", "2"], ref_off=(-4.0, -1.5), val_off=(-4.0, 2.0)))
    body.append(sch_wire(r2x, r2y - 3.81, r2x, 158.75))
    body.append(sch_label("+5V", r2x, 158.75))
    body.append(sch_wire(*jrfid[2], 93.98, jrfid[2][1]))
    body.append(sch_label("D5", 93.98, jrfid[2][1]))
    body.append(sch_junc(r2x, jrfid[2][1]))
    body.append(sch_wire(r2x, r2y + 3.81, r2x, jrfid[2][1]))

    # J_RFID pin 3 (TX) -> R1 (1k) -> D4
    r1x, r1y = 109.22, 187.96
    body.append(sch_sym("Device:R", "R1", "1k",
                        "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                        r1x, r1y, 90, ["1", "2"], ref_off=(0.0, -4.0), val_off=(0.0, 4.0)))
    r1_p1 = sch_pin_xy(r1x, r1y, 0, 3.81, 90)
    r1_p2 = sch_pin_xy(r1x, r1y, 0, -3.81, 90)
    body.append(sch_wire(*jrfid[3], 124.46, jrfid[3][1]))
    body.append(sch_wire(124.46, jrfid[3][1], 124.46, r1y))
    body.append(sch_wire(124.46, r1y, *r1_p2))
    body.append(sch_label("RFID_TX", 115.57, r1y))
    body.append(sch_wire(*r1_p1, 93.98, r1y))
    body.append(sch_label("D4", 93.98, r1y))

    # J_RFID pin 4 -> GND
    body.append(sch_wire(*jrfid[4], 129.54, jrfid[4][1]))
    body.append(sch_wire(129.54, jrfid[4][1], 129.54, 198.12))
    body.append(sch_sym("power:GND", "#PWR_JRFID", "GND", "", 129.54, 198.12, 0, ["1"], "no", "no"))

    body.append(sch_note("J_RFID pins: 1=+V_RFID | 2=RST (active LOW) | 3=TX (9600 8N2) | 4=GND",
                         24.13, 208.28, size=1.3))
    body.append(sch_note("LC Pi-Filter (L1+C1+C2): isolates WL-134 analog front-end from servo EMI",
                         24.13, 214.63, size=1.3))
    body.append(sch_note("R1 (1k): protects D4 RX  |  R2 (10k): keeps RST pulled HIGH when floating",
                         24.13, 220.98, size=1.3))
    body.append(sch_note("External ~580 uH loop antenna arch connects directly to L1/L2 on WL-134 PCB",
                         24.13, 227.33, size=1.3))

    # =========================================================================
    # BLOCK 3: ARDUINO NANO V3 (5V)
    # =========================================================================
    ux, uy = 223.52, 127.00
    body.append(sch_sym("MCU_Module:Arduino_Nano_v2.x", "U1", "Arduino_Nano_v3.x",
                        "Module:Arduino_Nano", ux, uy, 0, [str(i) for i in range(1, 31)],
                        ref_off=(-10.0, -28.0), val_off=(0.0, 34.0)))

    nano_pins = {
        1: (-12.7, 12.7), 2: (-12.7, 15.24), 3: (12.7, 12.7), 4: (0, -25.4),
        5: (-12.7, 10.16), 6: (-12.7, 7.62), 7: (-12.7, 5.08), 8: (-12.7, 2.54),
        9: (-12.7, 0), 10: (-12.7, -2.54), 11: (-12.7, -5.08), 12: (-12.7, -7.62),
        13: (-12.7, -10.16), 14: (-12.7, -12.7), 15: (-12.7, -15.24), 16: (-12.7, -17.78),
        17: (2.54, 25.4), 18: (12.7, 5.08), 19: (12.7, 0), 20: (12.7, -2.54),
        21: (12.7, -5.08), 22: (12.7, -7.62), 23: (12.7, -10.16), 24: (12.7, -12.7),
        25: (12.7, -15.24), 26: (12.7, -17.78), 27: (5.08, 25.4), 28: (12.7, 15.24),
        29: (2.54, -25.4), 30: (-2.54, 25.4),
    }
    nano_nets = {
        4: "GND", 29: "GND", 27: "+5V",
        5: "D2", 7: "D4", 8: "D5", 9: "D6", 10: "D7", 12: "D9",
    }
    nano_roles = {
        5: "Btn (Learn/Open)",
        7: "WL-134 RX",
        8: "WL-134 RST",
        9: "Status LED",
        10: "Opt. IR Safety",
        12: "Timer1 Servo PWM",
    }
    # Join U1 GND pins (4 & 29) cleanly to one shared GND symbol
    g4x, g4y = round(ux + 0.0, 2), round(uy + 25.4, 2)
    g29x, g29y = round(ux + 2.54, 2), round(uy + 25.4, 2)
    body.append(sch_wire(g4x, g4y, g4x, g4y + 5.08))
    body.append(sch_wire(g4x, g4y + 5.08, g29x, g29y + 5.08))
    body.append(sch_wire(g29x, g29y, g29x, g29y + 5.08))
    body.append(sch_junc(g29x, g29y + 5.08))
    body.append(sch_wire(g29x, g29y + 5.08, g29x, g29y + 8.89))
    body.append(sch_sym("power:GND", "#PWR_U1_GND", "GND", "", g29x, g29y + 8.89, 0, ["1"], "no", "no"))

    for pnum, (px, py) in nano_pins.items():
        wx, wy = round(ux + px, 2), round(uy - py, 2)
        if pnum in (4, 29):
            continue
        if pnum in nano_nets:
            net = nano_nets[pnum]
            if net == "+5V":
                body.append(sch_wire(wx, wy, wx, wy - 7.62))
                body.append(sch_label("+5V", wx, wy - 7.62))
            else:
                body.append(sch_wire(wx, wy, wx - 12.70, wy))
                body.append(sch_label(net, wx - 12.70, wy))
                if pnum in nano_roles:
                    body.append(sch_note(nano_roles[pnum], wx - 15.50, wy + 0.4, size=1.15,
                                         color=(80, 90, 110), justify="right"))
        else:
            body.append(sch_nc(wx, wy))

    body.append(sch_note("USB Serial: 115200 baud CLI", 174.0, 185.0, size=1.3))
    body.append(sch_note("('status', 'list', 'cal closed', 'cal open')", 174.0, 191.0, size=1.2))
    body.append(sch_note("EEPROM: 4 tags + CRC-8", 174.0, 198.0, size=1.3))

    # =========================================================================
    # BLOCK 4: HIGH-CURRENT SERVO RAIL
    # =========================================================================
    jservo = place_conn("J_SERVO", "SERVO_PWM", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
                        3, 368.30, 66.04, ref_off=(0.0, -7.5), val_off=(0.0, 9.0))
    # +5V rail across C3 (1000uF) & C4 (100nF) -> J_SERVO pin 2 (+5V)
    body.append(sch_wire(284.48, 53.34, 342.90, 53.34))
    body.append(sch_label("+5V", 284.48, 53.34))
    body.append(sch_wire(342.90, 53.34, 342.90, jservo[2][1]))
    body.append(sch_wire(342.90, jservo[2][1], *jservo[2]))

    c3x, c3y = 302.26, 68.58
    body.append(sch_sym("Device:C_Polarized", "C3", "1000uF 10V",
                        "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
                        c3x, c3y, 0, ["1", "2"], ref_off=(-8.0, -1.5), val_off=(-8.0, 2.0)))
    body.append(sch_junc(c3x, 53.34))
    body.append(sch_wire(c3x, 53.34, c3x, c3y - 3.81))
    body.append(sch_wire(c3x, c3y + 3.81, c3x, 78.74))
    body.append(sch_sym("power:GND", "#PWR_C3", "GND", "", c3x, 78.74, 0, ["1"], "no", "no"))

    c4x, c4y = 325.12, 68.58
    body.append(sch_sym("Device:C", "C4", "100nF",
                        "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm",
                        c4x, c4y, 0, ["1", "2"], ref_off=(5.0, -1.5), val_off=(5.0, 2.0)))
    body.append(sch_junc(c4x, 53.34))
    body.append(sch_wire(c4x, 53.34, c4x, c4y - 3.81))
    body.append(sch_wire(c4x, c4y + 3.81, c4x, 78.74))
    body.append(sch_sym("power:GND", "#PWR_C4", "GND", "", c4x, 78.74, 0, ["1"], "no", "no"))

    # J_SERVO pin 1 -> GND
    body.append(sch_wire(*jservo[1], 353.06, jservo[1][1]))
    body.append(sch_wire(353.06, jservo[1][1], 353.06, 48.26))
    body.append(sch_sym("power:GND", "#PWR_JSERVO", "GND", "", 353.06, 48.26, 0, ["1"], "no", "no"))

    # D9 -> R3 (330R) -> SERVO_PWM -> J_SERVO pin 3
    r3x, r3y = 314.96, 91.44
    body.append(sch_sym("Device:R", "R3", "330R",
                        "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                        r3x, r3y, 90, ["1", "2"], ref_off=(0.0, -4.0), val_off=(0.0, 4.0)))
    r3_p1 = sch_pin_xy(r3x, r3y, 0, 3.81, 90)
    r3_p2 = sch_pin_xy(r3x, r3y, 0, -3.81, 90)
    body.append(sch_wire(284.48, r3y, *r3_p1))
    body.append(sch_label("D9", 284.48, r3y))
    body.append(sch_wire(*r3_p2, 347.98, r3y))
    body.append(sch_wire(347.98, r3y, 347.98, jservo[3][1]))
    body.append(sch_wire(347.98, jservo[3][1], *jservo[3]))
    body.append(sch_label("SERVO_PWM", 326.00, r3y))

    body.append(sch_note("C3 (1000uF) buffers 1.5-2A DS3218/MG996R stalls; prevents Nano brownouts",
                         273.05, 106.68, size=1.3))
    body.append(sch_note("D9 Hardware Timer1 PWM (50Hz, 0.5us step): zero jitter during RFID reads",
                         273.05, 113.03, size=1.3))
    body.append(sch_note("J_SERVO pinout: 1=GND (Brown) | 2=+5V (Red) | 3=PWM (Orange)",
                         273.05, 119.38, size=1.3))

    # =========================================================================
    # BLOCK 5: USER CONTROLS, STATUS LED & IR ANTI-PINCH
    # =========================================================================
    # Learn/Open Button: D2 -> SW1 (onboard) + J_BTN (panel) -> GND
    jbtn = place_conn("J_BTN", "EXT_BTN", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
                      2, 368.30, 157.48, ref_off=(0.0, -6.5), val_off=(0.0, 6.5))
    swx, swy = 312.42, 154.94
    body.append(sch_sym("Switch:SW_Push", "SW1", "Learn_Btn",
                        "Button_Switch_THT:SW_PUSH_6mm",
                        swx, swy, 0, ["1", "2"], ref_off=(0.0, -4.5), val_off=(0.0, 4.5)))
    body.append(sch_wire(284.48, swy, swx - 5.08, swy))
    body.append(sch_label("D2", 284.48, swy))
    body.append(sch_junc(297.18, swy))
    body.append(sch_wire(297.18, swy, 297.18, 147.32))
    body.append(sch_wire(297.18, 147.32, 353.06, 147.32))
    body.append(sch_wire(353.06, 147.32, 353.06, jbtn[1][1]))
    body.append(sch_wire(353.06, jbtn[1][1], *jbtn[1]))
    body.append(sch_wire(swx + 5.08, swy, swx + 10.16, swy))
    body.append(sch_wire(swx + 10.16, swy, swx + 10.16, 162.56))
    body.append(sch_sym("power:GND", "#PWR_SW1", "GND", "", swx + 10.16, 162.56, 0, ["1"], "no", "no"))
    body.append(sch_wire(*jbtn[2], 353.06, jbtn[2][1]))
    body.append(sch_wire(353.06, jbtn[2][1], 353.06, 165.10))
    body.append(sch_sym("power:GND", "#PWR_JBTN", "GND", "", 353.06, 165.10, 0, ["1"], "no", "no"))

    # Status LED: D6 -> R4 (330R) -> LED_A -> D2 (onboard) + J_LED (panel) -> GND
    jled = place_conn("J_LED", "EXT_LED", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
                      2, 368.30, 182.88, ref_off=(0.0, -6.5), val_off=(0.0, 6.5))
    r4x, r4y = 297.18, 180.34
    body.append(sch_sym("Device:R", "R4", "330R",
                        "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                        r4x, r4y, 90, ["1", "2"], ref_off=(0.0, -4.0), val_off=(0.0, 4.0)))
    r4_p1 = sch_pin_xy(r4x, r4y, 0, 3.81, 90)
    r4_p2 = sch_pin_xy(r4x, r4y, 0, -3.81, 90)
    body.append(sch_wire(284.48, r4y, *r4_p1))
    body.append(sch_label("D6", 284.48, r4y))

    # D2 LED rotated 180: A(2) on LEFT at -3.81, K(1) on RIGHT at +3.81
    d2x, d2y = 325.12, 180.34
    body.append(sch_sym("Device:LED", "D2", "Status_LED", "LED_THT:LED_D5.0mm",
                        d2x, d2y, 180, ["1", "2"], ref_off=(0.0, -4.5), val_off=(0.0, 4.5)))
    body.append(sch_wire(*r4_p2, d2x - 3.81, d2y))
    body.append(sch_label("LED_A", 307.34, d2y))
    body.append(sch_junc(314.96, d2y))
    body.append(sch_wire(314.96, d2y, 314.96, 172.72))
    body.append(sch_wire(314.96, 172.72, 353.06, 172.72))
    body.append(sch_wire(353.06, 172.72, 353.06, jled[1][1]))
    body.append(sch_wire(353.06, jled[1][1], *jled[1]))
    body.append(sch_wire(d2x + 3.81, d2y, d2x + 7.62, d2y))
    body.append(sch_wire(d2x + 7.62, d2y, d2x + 7.62, 187.96))
    body.append(sch_sym("power:GND", "#PWR_D2", "GND", "", d2x + 7.62, 187.96, 0, ["1"], "no", "no"))
    body.append(sch_wire(*jled[2], 353.06, jled[2][1]))
    body.append(sch_wire(353.06, jled[2][1], 353.06, 190.50))
    body.append(sch_sym("power:GND", "#PWR_JLED", "GND", "", 353.06, 190.50, 0, ["1"], "no", "no"))

    # Optional IR Break-Beam Sensor header J_IR
    jir = place_conn("J_IR", "IR_BREAKBEAM", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
                     3, 368.30, 207.01, ref_off=(0.0, -7.5), val_off=(0.0, 9.0))
    body.append(sch_wire(*jir[1], jir[1][0] - 12.70, jir[1][1]))
    body.append(sch_label("+5V", jir[1][0] - 12.70, jir[1][1]))
    body.append(sch_wire(*jir[2], 342.90, jir[2][1]))
    body.append(sch_wire(342.90, jir[2][1], 342.90, 214.63))
    body.append(sch_sym("power:GND", "#PWR_JIR", "GND", "", 342.90, 214.63, 0, ["1"], "no", "no"))
    body.append(sch_wire(*jir[3], jir[3][0] - 12.70, jir[3][1]))
    body.append(sch_label("D7", jir[3][0] - 12.70, jir[3][1]))

    body.append(sch_note("Button: Short=Open/Close | Hold 3s=Learn Tag | Hold 10s=Clear EEPROM",
                         273.05, 224.79, size=1.25))
    body.append(sch_note("Optional 5V IR Break-Beam on J_IR (enable ENABLE_IR_SAFETY in config.h)",
                         273.05, 231.14, size=1.25))

    # =========================================================================
    # BLOCK 6: M3 MOUNTING HOLES (77 x 52 mm pitch)
    # =========================================================================
    for i, mx in enumerate([35.56, 66.04, 96.52, 127.00], start=1):
        body.append(sch_sym("Mechanical:MountingHole", f"H{i}", "M3_3.2mm",
                            "MountingHole:MountingHole_3.2mm_M3", mx, 270.00, 0, [],
                            ref_off=(0.0, -4.5), val_off=(0.0, 5.0)))

    sch = (
        f'(kicad_sch\n'
        f'\t(version 20250114)\n'
        f'\t(generator "eeschema")\n'
        f'\t(generator_version "10.0")\n'
        f'\t(uuid "{uid("root_sheet")}")\n'
        f'\t(paper "A3")\n'
        f'\t(title_block\n'
        f'\t\t(title "134.2 kHz RFID Dog Food Lid — Carrier PCB")\n'
        f'\t\t(date "2026-12-04")\n'
        f'\t\t(rev "1.0")\n'
        f'\t\t(comment 1 "85 x 60 mm 2-layer THT carrier | Matching Arduino Nano firmware v1.0")\n'
        f'\t\t(comment 2 "Power Mode Jumper J_PWR: [1-2]=5V Direct | [2-3]=9V via LM1084IT-5.0")\n'
        f'\t)\n'
        f'\t(lib_symbols\n{lib_syms}\n\t)\n'
        + "".join(body)
        + f'\t(sheet_instances (path "/" (page "1")))\n'
        f')\n'
    )
    with open(os.path.join(OUT_DIR, "rfid_dog_lid.kicad_sch"), "w", encoding="utf-8") as f:
        f.write(sch)


def write_pcb():
    # Net dictionary
    nets = [
        (0, ""),
        (1, "GND"),
        (2, "+5V"),
        (3, "VIN_RAW"),
        (4, "VIN_PROT"),
        (5, "VREG_5V"),
        (6, "V_RFID"),
        (7, "RFID_TX"),
        (8, "D2"),
        (9, "D4"),
        (10, "D5"),
        (11, "D6"),
        (12, "D7"),
        (13, "D9"),
        (14, "SERVO_PWM"),
        (15, "LED_A"),
    ]
    net_id = {name: idx for idx, name in nets}

    def n(name):
        return (net_id[name], name)

    # Component placements on 85 x 60 mm board (USB & Barrel jack at rear y = 60)
    # Nano U1 at (34.88, 21.0, 0): center x = 42.50, USB at y = 56.56
    nano_pads = {str(i): n("") for i in range(1, 31)}
    nano_pads["4"] = n("GND")
    nano_pads["29"] = n("GND")
    nano_pads["27"] = n("+5V")
    nano_pads["5"] = n("D2")
    nano_pads["7"] = n("D4")
    nano_pads["8"] = n("D5")
    nano_pads["9"] = n("D6")
    nano_pads["10"] = n("D7")
    nano_pads["12"] = n("D9")

    fps = [
        # 4 x M3 Mounting holes (77 x 52 mm pitch matching cad/electronics_bay.scad)
        load_footprint("MountingHole.pretty", "MountingHole_3.2mm_M3", "H1", "M3", 4.0, 4.0, 0, {}, "H1"),
        load_footprint("MountingHole.pretty", "MountingHole_3.2mm_M3", "H2", "M3", 81.0, 4.0, 0, {}, "H2"),
        load_footprint("MountingHole.pretty", "MountingHole_3.2mm_M3", "H3", "M3", 4.0, 56.0, 0, {}, "H3"),
        load_footprint("MountingHole.pretty", "MountingHole_3.2mm_M3", "H4", "M3", 81.0, 56.0, 0, {}, "H4"),

        # Center Arduino Nano
        load_footprint("Module.pretty", "Arduino_Nano", "U1", "Arduino_Nano_v3.x", 34.88, 21.0, 0, nano_pads, "U1"),

        # Left side: RFID filter & headers
        load_footprint("Connector_PinHeader_2.54mm.pretty", "PinHeader_1x04_P2.54mm_Vertical",
                       "J_RFID", "WL-134", 8.0, 14.0, 0,
                       {"1": n("V_RFID"), "2": n("D5"), "3": n("RFID_TX"), "4": n("GND")}, "J_RFID"),
        load_footprint("Inductor_THT.pretty", "L_Radial_D10.0mm_P5.00mm_Fastron_07M",
                       "L1", "100uH", 16.0, 7.5, 0, {"1": n("VIN_PROT"), "2": n("V_RFID")}, "L1"),
        load_footprint("Capacitor_THT.pretty", "CP_Radial_D10.0mm_P5.00mm",
                       "C1", "470uF", 16.0, 19.5, 0, {"1": n("V_RFID"), "2": n("GND")}, "C1"),
        load_footprint("Capacitor_THT.pretty", "C_Disc_D5.0mm_W2.5mm_P5.00mm",
                       "C2", "100nF", 26.0, 13.0, 90, {"1": n("V_RFID"), "2": n("GND")}, "C2"),
        load_footprint("Resistor_THT.pretty", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                       "R1", "1k", 15.0, 29.0, 0, {"1": n("RFID_TX"), "2": n("D4")}, "R1"),
        load_footprint("Resistor_THT.pretty", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                       "R2", "10k", 15.0, 34.0, 0, {"1": n("+5V"), "2": n("D5")}, "R2"),

        # Bottom-left: Button & LED
        load_footprint("Button_Switch_THT.pretty", "SW_PUSH_6mm",
                       "SW1", "Learn_Btn", 8.0, 39.5, 0, {"1": n("D2"), "2": n("GND")}, "SW1"),
        load_footprint("Connector_PinHeader_2.54mm.pretty", "PinHeader_1x02_P2.54mm_Vertical",
                       "J_BTN", "EXT_BTN", 22.0, 39.5, 0, {"1": n("D2"), "2": n("GND")}, "J_BTN"),
        load_footprint("Resistor_THT.pretty", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                       "R4", "330R", 15.0, 49.0, 0, {"1": n("D6"), "2": n("LED_A")}, "R4"),
        load_footprint("LED_THT.pretty", "LED_D5.0mm",
                       "D2", "LED", 12.0, 55.0, 0, {"1": n("GND"), "2": n("LED_A")}, "D2"),
        load_footprint("Connector_PinHeader_2.54mm.pretty", "PinHeader_1x02_P2.54mm_Vertical",
                       "J_LED", "EXT_LED", 22.0, 55.0, 0, {"1": n("LED_A"), "2": n("GND")}, "J_LED"),

        # Top center: IR sensor & Power mode jumper
        load_footprint("Connector_PinHeader_2.54mm.pretty", "PinHeader_1x03_P2.54mm_Vertical",
                       "J_IR", "IR_SNS", 38.0, 8.0, 0, {"1": n("+5V"), "2": n("GND"), "3": n("D7")}, "J_IR"),
        load_footprint("Connector_PinHeader_2.54mm.pretty", "PinHeader_1x03_P2.54mm_Vertical",
                       "J_PWR", "PWR_MODE", 54.0, 8.0, 0, {"1": n("VIN_PROT"), "2": n("+5V"), "3": n("VREG_5V")}, "J_PWR"),

        # Right side: Regulator, Diode, Barrel Jack, Servo + Bulk caps
        load_footprint("Package_TO_SOT_THT.pretty", "TO-220-3_Vertical",
                       "U2", "LM1084IT-5.0", 67.0, 7.0, 0,
                       {"1": n("GND"), "2": n("VREG_5V"), "3": n("VIN_PROT")}, "U2"),
        load_footprint("Capacitor_THT.pretty", "CP_Radial_D6.3mm_P2.50mm",
                       "C6", "22uF", 60.0, 12.0, 0, {"1": n("VREG_5V"), "2": n("GND")}, "C6"),
        load_footprint("Capacitor_THT.pretty", "CP_Radial_D6.3mm_P2.50mm",
                       "C5", "10uF", 77.0, 13.0, 0, {"1": n("VIN_PROT"), "2": n("GND")}, "C5"),
        load_footprint("Capacitor_THT.pretty", "CP_Radial_D10.0mm_P5.00mm",
                       "C3", "1000uF", 57.5, 22.5, 0, {"1": n("+5V"), "2": n("GND")}, "C3"),
        load_footprint("Capacitor_THT.pretty", "C_Disc_D5.0mm_W2.5mm_P5.00mm",
                       "C4", "100nF", 68.5, 22.5, 0, {"1": n("+5V"), "2": n("GND")}, "C4"),
        load_footprint("Connector_PinHeader_2.54mm.pretty", "PinHeader_1x03_P2.54mm_Vertical",
                       "J_SERVO", "SERVO", 78.0, 21.0, 0,
                       {"1": n("GND"), "2": n("+5V"), "3": n("SERVO_PWM")}, "J_SERVO"),
        load_footprint("Resistor_THT.pretty", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                       "R3", "330R", 58.0, 30.0, 0, {"1": n("D9"), "2": n("SERVO_PWM")}, "R3"),
        load_footprint("Diode_THT.pretty", "D_DO-201AD_P12.70mm_Horizontal",
                       "D1", "1N5822", 60.0, 36.0, 0, {"1": n("VIN_PROT"), "2": n("VIN_RAW")}, "D1"),
        load_footprint("Connector_BarrelJack.pretty", "BarrelJack_CUI_PJ-102AH_Horizontal",
                       "J_PWR_IN", "DC_IN", 70.5, 45.5, 0,
                       {"1": n("VIN_RAW"), "2": n("GND"), "3": n("")}, "J_PWR_IN"),
    ]

    # Clean Manhattan routing helper (F.Cu / B.Cu segments + vias)
    segs = []
    vias = []

    def seg(pts, width, layer, net_name):
        nid = net_id[net_name]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if abs(x1 - x2) < 1e-4 and abs(y1 - y2) < 1e-4:
                continue
            segs.append(
                f'\t(segment (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) '
                f'(width {width:.2f}) (layer "{layer}") (net {nid}) '
                f'(uuid "{uid(f"seg_{net_name}_{layer}_{x1}_{y1}_{x2}_{y2}")}"))'
            )

    def via(x, y, net_name):
        nid = net_id[net_name]
        vias.append(
            f'\t(via (at {x:.3f} {y:.3f}) (size 0.8) (drill 0.4) (layers "F.Cu" "B.Cu") '
            f'(net {nid}) (uuid "{uid(f"via_{net_name}_{x}_{y}")}"))'
        )

    # Note pad positions for key nets:
    # U1 pads: 4(GND)=(34.88,28.62), 5(D2)=(34.88,31.16), 7(D4)=(34.88,36.24),
    # 8(D5)=(34.88,38.78), 9(D6)=(34.88,41.32), 10(D7)=(34.88,43.86), 12(D9)=(34.88,48.94)
    # 27(+5V)=(50.12,28.62), 29(GND)=(50.12,23.54)

    # 1. VIN_RAW (1.2 mm power): J_PWR_IN.1 (70.5, 45.5) -> D1.2 (72.7, 36.0)
    seg([(70.5, 45.5), (70.5, 39.0), (72.7, 39.0), (72.7, 36.0)], 1.2, "F.Cu", "VIN_RAW")

    # 2. VIN_PROT (0.6 mm width passes cleanly between U1 at x=50.12 and J_PWR at x=54.0):
    # D1.1 (60, 36) -> routed cleanly at x = 52.05 on B.Cu up to J_PWR.1 (54, 8)
    seg([(60.0, 36.0), (52.05, 36.0), (52.05, 8.0), (54.0, 8.0)], 0.6, "B.Cu", "VIN_PROT")
    # J_PWR.1 (54, 8) -> U2.3 (72.08, 7) on F.Cu above U2
    seg([(54.0, 8.0), (54.0, 3.5), (72.08, 3.5), (72.08, 7.0)], 1.0, "F.Cu", "VIN_PROT")
    # U2.3 (72.08, 7) -> C5.1 (77, 13)
    seg([(72.08, 7.0), (77.0, 7.0), (77.0, 13.0)], 1.0, "F.Cu", "VIN_PROT")
    # J_PWR.1 (54, 8) -> L1.1 (16, 7.5) across top edge
    seg([(54.0, 8.0), (50.0, 4.0), (16.0, 4.0), (16.0, 7.5)], 1.0, "F.Cu", "VIN_PROT")

    # 3. VREG_5V (1.0 mm): U2.2 (69.54, 7) -> C6.1 (60, 12) -> J_PWR.3 (54, 13.08)
    seg([(69.54, 7.0), (69.54, 10.5), (60.0, 10.5), (60.0, 12.0)], 1.0, "F.Cu", "VREG_5V")
    seg([(60.0, 12.0), (60.0, 13.08), (54.0, 13.08)], 1.0, "F.Cu", "VREG_5V")

    # 4. V_RFID (1.0 mm): L1.2 (21, 7.5) -> C1.1 (16, 19.5) -> C2.1 (26, 13) -> J_RFID.1 (8, 14)
    seg([(21.0, 7.5), (21.0, 11.0), (26.0, 11.0), (26.0, 13.0)], 1.0, "F.Cu", "V_RFID")
    seg([(21.0, 11.0), (16.0, 11.0), (16.0, 19.5)], 1.0, "F.Cu", "V_RFID")
    seg([(16.0, 14.0), (8.0, 14.0)], 1.0, "F.Cu", "V_RFID")
    seg([(16.0, 11.0), (16.0, 14.0)], 1.0, "F.Cu", "V_RFID")

    # 5. +5V (1.0 mm power rail):
    # J_PWR.2 (54, 10.54) -> left around x=48.5 -> y=17.5 -> drop down to C3.1 (57.5, 22.5), C4.1 (68.5, 22.5), J_SERVO.2 (78, 23.54)
    seg([(54.0, 10.54), (48.5, 10.54), (48.5, 17.5), (57.5, 17.5), (57.5, 22.5)], 1.0, "F.Cu", "+5V")
    seg([(57.5, 17.5), (68.5, 17.5), (68.5, 22.5)], 1.0, "F.Cu", "+5V")
    seg([(68.5, 17.5), (75.5, 17.5), (75.5, 23.54), (78.0, 23.54)], 1.0, "F.Cu", "+5V")
    # +5V to U1.27 (50.12, 28.62) staying clear of U1.30 (50.12, 21.0) at x = 52.8
    seg([(52.8, 17.5), (52.8, 28.62), (50.12, 28.62)], 0.8, "F.Cu", "+5V")
    # +5V from (48.5, 10.54) on F.Cu via to B.Cu -> J_IR.1 (38, 8) (avoids B.Cu VIN_PROT at x=52.05)
    via(48.5, 10.54, "+5V")
    seg([(48.5, 10.54), (46.0, 10.54), (46.0, 8.0), (38.0, 8.0)], 0.8, "B.Cu", "+5V")
    # +5V to R2.1 (15, 34) avoiding R1.1 (15, 29) by stepping at x=12.5
    seg([(38.0, 8.0), (30.5, 8.0), (30.5, 25.0), (12.5, 25.0), (12.5, 34.0), (15.0, 34.0)], 0.6, "B.Cu", "+5V")

    # 6. Signals (0.4 mm):
    # RFID_TX: J_RFID.3 (8, 19.08) -> R1.1 (15, 29)
    seg([(8.0, 19.08), (10.5, 19.08), (10.5, 29.0), (15.0, 29.0)], 0.4, "F.Cu", "RFID_TX")
    # D4: R1.2 (25.16, 29) -> U1.7 (34.88, 36.24)
    seg([(25.16, 29.0), (29.0, 29.0), (29.0, 36.24), (34.88, 36.24)], 0.4, "F.Cu", "D4")
    # D5: J_RFID.2 (8, 16.54) -> R2.2 (25.16, 34) -> U1.8 (34.88, 38.78)
    seg([(8.0, 16.54), (9.8, 16.54), (9.8, 36.5), (25.16, 36.5), (25.16, 34.0)], 0.4, "B.Cu", "D5")
    seg([(25.16, 34.0), (27.5, 34.0), (27.5, 38.78), (34.88, 38.78)], 0.4, "F.Cu", "D5")
    # D2: SW1.1 (8, 39.5) -> J_BTN.1 (22, 39.5) -> U1.5 (34.88, 31.16)
    seg([(8.0, 39.5), (22.0, 39.5)], 0.4, "F.Cu", "D2")
    seg([(22.0, 39.5), (31.5, 39.5), (31.5, 31.16), (34.88, 31.16)], 0.4, "B.Cu", "D2")
    # D6: U1.9 (34.88, 41.32) -> R4.1 (15, 49) going above R4.2 (25.16, 49) at y = 46.5
    seg([(34.88, 41.32), (29.5, 41.32), (29.5, 46.5), (15.0, 46.5), (15.0, 49.0)], 0.4, "F.Cu", "D6")
    # LED_A: R4.2 (25.16, 49) -> J_LED.1 (22, 55) -> D2.2 (14.54, 55)
    seg([(25.16, 49.0), (25.16, 55.0), (22.0, 55.0)], 0.4, "F.Cu", "LED_A")
    seg([(22.0, 55.0), (14.54, 55.0)], 0.4, "F.Cu", "LED_A")
    # D7: J_IR.3 (38, 13.08) -> straight down center under Nano (x=42.5) -> U1.10 (34.88, 43.86)
    seg([(38.0, 13.08), (42.5, 13.08), (42.5, 43.86), (34.88, 43.86)], 0.4, "F.Cu", "D7")
    # D9: U1.12 (34.88, 48.94) -> B.Cu bottom loop (y=58.6) -> via (54.5, 42) -> F.Cu to R3.1 (58, 30)
    seg([(34.88, 48.94), (31.5, 48.94), (31.5, 58.6), (54.5, 58.6), (54.5, 42.0)], 0.4, "B.Cu", "D9")
    via(54.5, 42.0, "D9")
    seg([(54.5, 42.0), (54.5, 30.0), (58.0, 30.0)], 0.4, "F.Cu", "D9")
    # SERVO_PWM: R3.2 (68.16, 30) -> J_SERVO.3 (78, 26.08)
    seg([(68.16, 30.0), (75.0, 30.0), (75.0, 26.08), (78.0, 26.08)], 0.4, "F.Cu", "SERVO_PWM")

    # Board outline (85 x 60 mm on Edge.Cuts)
    edge_cuts = (
        f'\t(gr_rect (start 0 0) (end 85 60)\n'
        f'\t\t(stroke (width 0.15) (type default)) (fill none) (layer "Edge.Cuts")\n'
        f'\t\t(uuid "{uid("board_outline")}"))\n'
    )

    # Clear silkscreen labels (positioned away from pads and tracks)
    silk = (
        f'\t(gr_text "RFID DOG LID v1.0" (at 34.0 2.0 0) (layer "F.SilkS") '
        f'(effects (font (size 1.4 1.4) (thickness 0.25))) (uuid "{uid("silk_title")}"))\n'
        f'\t(gr_text "1-2:5V  2-3:9V" (at 54.0 16.5 0) (layer "F.SilkS") '
        f'(effects (font (size 0.85 0.85) (thickness 0.15))) (uuid "{uid("silk_jpwr")}"))\n'
    )

    # Full B.Cu GND copper pour zone (0.5 mm margin inside Edge.Cuts)
    gnd_zone = (
        f'\t(zone (net 1) (net_name "GND") (layer "B.Cu") (uuid "{uid("gnd_zone")}")\n'
        f'\t\t(hatch edge 0.5)\n'
        f'\t\t(connect_pads (clearance 0.3))\n'
        f'\t\t(min_thickness 0.25)\n'
        f'\t\t(filled_areas_thickness no)\n'
        f'\t\t(fill yes (thermal_gap 0.3) (thermal_bridge_width 0.5))\n'
        f'\t\t(polygon (pts (xy 0.5 0.5) (xy 84.5 0.5) (xy 84.5 59.5) (xy 0.5 59.5)))\n'
        f'\t)\n'
    )

    # Copy setup/layers header from KiCad's Arduino_Nano template to guarantee valid KiCad 9/10 stackup
    tmpl_pcb = open(os.path.join(KICAD_SHARE, "template/Arduino_Nano/Arduino_Nano.kicad_pcb"), encoding="utf-8").read()
    setup_block = extract_sexpr(tmpl_pcb, "(setup")
    layers_block = extract_sexpr(tmpl_pcb, "(layers")

    net_decls = "\n".join([f'\t(net {idx} "{name}")' for idx, name in nets])
    pcb = (
        f'(kicad_pcb\n'
        f'\t(version 20241229)\n'
        f'\t(generator "pcbnew")\n'
        f'\t(generator_version "10.0")\n'
        f'\t(general (thickness 1.6) (legacy_teardrops no))\n'
        f'\t(paper "A4")\n'
        f'\t{layers_block}\n'
        f'\t{setup_block}\n'
        f'{net_decls}\n'
        + "\n".join(fps)
        + "\n"
        + edge_cuts
        + silk
        + "\n".join(segs)
        + "\n"
        + "\n".join(vias)
        + "\n"
        + gnd_zone
        + ")\n"
    )
    with open(os.path.join(OUT_DIR, "rfid_dog_lid.kicad_pcb"), "w", encoding="utf-8") as f:
        f.write(pcb)


def main():
    write_project()
    write_schematic()
    write_pcb()
    print(f"Generated KiCad project files in {OUT_DIR}")


if __name__ == "__main__":
    main()
