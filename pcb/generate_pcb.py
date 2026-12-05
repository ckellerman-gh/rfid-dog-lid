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
def sch_label(name: str, x: float, y: float, angle: float = 0) -> str:
    return (
        f'\t(label "{name}" (at {x:.2f} {y:.2f} {angle})\n'
        f'\t\t(effects (font (size 1.27 1.27)) (justify left bottom))\n'
        f'\t\t(uuid "{uid(f"lbl_{name}_{x}_{y}")}")\n\t)\n'
    )


def sch_wire(x1: float, y1: float, x2: float, y2: float) -> str:
    return (
        f'\t(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f}))\n'
        f'\t\t(stroke (width 0) (type default))\n'
        f'\t\t(uuid "{uid(f"w_{x1}_{y1}_{x2}_{y2}")}")\n\t)\n'
    )


def sch_nc(x: float, y: float) -> str:
    return f'\t(no_connect (at {x:.2f} {y:.2f}) (uuid "{uid(f"nc_{x}_{y}")}"))\n'


def sch_sym(lib_id: str, ref: str, val: str, fp: str, x: float, y: float,
            angle: float = 0, pins=None, in_bom="yes", on_board="yes") -> str:
    pin_lines = ""
    for p in (pins or []):
        pin_lines += f'\t\t(pin "{p}" (uuid "{uid(f"pin_{ref}_{p}")}"))\n'
    return (
        f'\t(symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} {angle}) (unit 1)\n'
        f'\t\t(exclude_from_sim no) (in_bom {in_bom}) (on_board {on_board}) (dnp no)\n'
        f'\t\t(uuid "{uid(f"sym_{ref}_{x}_{y}")}")\n'
        f'\t\t(property "Reference" "{ref}" (at {x:.2f} {y-4:.2f} 0) (effects (font (size 1.27 1.27))))\n'
        f'\t\t(property "Value" "{val}" (at {x:.2f} {y+4:.2f} 0) (effects (font (size 1.27 1.27))))\n'
        f'\t\t(property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        f'\t\t(property "Datasheet" "~" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        f'{pin_lines}'
        f'\t\t(instances (project "rfid_dog_lid" (path "/{uid("root_sheet")}" (reference "{ref}") (unit 1))))\n'
        f'\t)\n'
    )


def write_schematic():
    # Embed official base KiCad symbols (avoiding "(extends ...)" so embedded defs are self-contained)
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
    # Title text
    body.append('\t(text "134.2 kHz RFID Dog Food Lid Carrier PCB\\nPower Modes via J_PWR: [1-2]=5V Direct | [2-3]=9V via LM1084IT-5.0" '
                '(exclude_from_sim no) (at 25.4 22.86 0) (effects (font (size 2.0 2.0) (bold yes)) (justify left))\n'
                f'\t\t(uuid "{uid("title_txt")}"))\n')

    # U1: Arduino Nano placed at (152.4, 88.9). Note KiCad sch Y is down-positive, symbol pin Y is up-positive!
    # In schematic coordinates: sch_x = sym_x + pin_x, sch_y = sym_y - pin_y
    ux, uy = 152.4, 88.9
    body.append(sch_sym("MCU_Module:Arduino_Nano_v2.x", "U1", "Arduino_Nano_v3.x",
                        "Module:Arduino_Nano", ux, uy, 0, [str(i) for i in range(1, 31)]))

    # Exact U1 pin world coords (pin_x, pin_y from Arduino_Nano_v2.x)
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
    for pnum, (px, py) in nano_pins.items():
        wx, wy = ux + px, uy - py
        if pnum in nano_nets:
            if nano_nets[pnum] == "GND":
                body.append(sch_wire(wx, wy, wx, wy + 5.08))
                body.append(sch_sym("power:GND", f"#PWR_U1_{pnum}", "GND", "", wx, wy + 5.08, 0, ["1"], "no", "no"))
            else:
                body.append(sch_label(nano_nets[pnum], wx, wy))
        else:
            body.append(sch_nc(wx, wy))

    # Helper to drop a vertical pin header with net labels on each pin
    # Conn_01x0N pins: at x = -5.08, y = pin_y (1->top, N->bottom), pin length goes right.
    def add_conn(ref, val, fp, n, cx, cy, net_list):
        body.append(sch_sym(f"Connector_Generic:Conn_01x0{n}", ref, val, fp, cx, cy, 0,
                            [str(i) for i in range(1, n + 1)]))
        # Conn_01x02: y=(0, -2.54)? Let's check: KiCad Conn_01x0N puts pins spaced 2.54 mm at x=-5.08!
        # Even safer: query exact pin positions from Conn_01x0N!
        sym_txt = load_symbol("Connector_Generic.kicad_sym", f"Conn_01x0{n}", "CG")
        for pm in re.finditer(r'\(pin\s+\S+\s+\S+\s+\(at\s+([^\)]+)\).*?\(number\s+"(\d+)"', sym_txt, re.S):
            px, py, _ = [float(v) for v in pm.group(1).split()]
            pnum = int(pm.group(2))
            wx, wy = cx + px, cy - py
            net = net_list[pnum - 1]
            if net == "GND":
                body.append(sch_wire(wx, wy, wx - 2.54, wy))
                body.append(sch_sym("power:GND", f"#PWR_{ref}_{pnum}", "GND", "", wx - 2.54, wy, 0, ["1"], "no", "no"))
            elif net == "NC":
                body.append(sch_nc(wx, wy))
            else:
                body.append(sch_wire(wx, wy, wx - 5.08, wy))
                body.append(sch_label(net, wx - 5.08, wy))

    # Connectors
    add_conn("J_RFID", "WL-134_RFID", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
             4, 45.72, 55.88, ["V_RFID", "D5", "RFID_TX", "GND"])
    add_conn("J_SERVO", "SERVO_PWM", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
             3, 223.52, 91.44, ["GND", "+5V", "SERVO_PWM"])
    add_conn("J_IR", "IR_BREAKBEAM", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
             3, 45.72, 134.62, ["+5V", "GND", "D7"])
    add_conn("J_PWR", "PWR_MODE", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
             3, 223.52, 55.88, ["VIN_PROT", "+5V", "VREG_5V"])
    add_conn("J_BTN", "EXT_BTN", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
             2, 45.72, 96.52, ["D2", "GND"])
    add_conn("J_LED", "EXT_LED", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
             2, 45.72, 114.30, ["LED_A", "GND"])

    # Barrel jack J_PWR_IN (pins: 1=(7.62, 2.54), 2=(7.62, -2.54), 3=(7.62, 0))
    jx, jy = 195.58, 38.10
    body.append(sch_sym("Connector:Barrel_Jack_Switch", "J_PWR_IN", "5.5x2.1mm_DC",
                        "Connector_BarrelJack:BarrelJack_CUI_PJ-102AH_Horizontal", jx, jy, 0, ["1", "2", "3"]))
    body.append(sch_wire(jx + 7.62, jy - 2.54, jx + 12.7, jy - 2.54))
    body.append(sch_label("VIN_RAW", jx + 12.7, jy - 2.54))
    body.append(sch_wire(jx + 7.62, jy + 2.54, jx + 12.7, jy + 2.54))
    body.append(sch_sym("power:GND", "#PWR_JACK_GND", "GND", "", jx + 12.7, jy + 2.54, 0, ["1"], "no", "no"))
    body.append(sch_sym("power:PWR_FLAG", "#FLG_GND", "PWR_FLAG", "", jx + 12.7, jy + 2.54, 0, ["1"], "no", "no"))
    body.append(sch_nc(jx + 7.62, jy))

    # D1: 1N5822 Schottky diode (pins: K=1 at (-3.81, 0), A=2 at (3.81, 0)) -> rotate 180 so A is left, K is right
    dx, dy = 228.6, 35.56
    body.append(sch_sym("Device:D_Schottky", "D1", "1N5822",
                        "Diode_THT:D_DO-201AD_P12.70mm_Horizontal", dx, dy, 180, ["1", "2"]))
    body.append(sch_label("VIN_RAW", dx - 3.81, dy))
    body.append(sch_label("VIN_PROT", dx + 3.81, dy))
    body.append(sch_sym("power:PWR_FLAG", "#FLG_VIN", "PWR_FLAG", "", dx + 3.81, dy, 0, ["1"], "no", "no"))

    # U2: Optional LM1084IT-5.0 (pins: 1 GND=(0,-7.62), 2 VO=(7.62,0), 3 VI=(-7.62,0))
    rx, ry = 254.0, 55.88
    body.append(sch_sym("Regulator_Linear:LM1084-3.3", "U2", "LM1084IT-5.0",
                        "Package_TO_SOT_THT:TO-220-3_Vertical", rx, ry, 0, ["1", "2", "3"]))
    body.append(sch_label("VIN_PROT", rx - 7.62, ry))
    body.append(sch_label("VREG_5V", rx + 7.62, ry))
    body.append(sch_sym("power:GND", "#PWR_U2", "GND", "", rx, ry + 7.62, 0, ["1"], "no", "no"))

    # Helper for 2-pin passives (R, C, L, C_Polarized, LED, SW_Push)
    def add_2pin(lib_id, ref, val, fp, px, py, net1, net2, pin1_off=(0, -3.81), pin2_off=(0, 3.81)):
        body.append(sch_sym(lib_id, ref, val, fp, px, py, 0, ["1", "2"]))
        for net, (ox, oy), idx in [(net1, pin1_off, 1), (net2, pin2_off, 2)]:
            wx, wy = px + ox, py + oy
            if net == "GND":
                body.append(sch_sym("power:GND", f"#PWR_{ref}_{idx}", "GND", "", wx, wy, 0, ["1"], "no", "no"))
            else:
                body.append(sch_label(net, wx, wy))

    # Resistors (Device:R pins: 1=(0, -3.81), 2=(0, 3.81) in sch coords)
    add_2pin("Device:R", "R1", "1k", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
             86.36, 55.88, "RFID_TX", "D4")
    add_2pin("Device:R", "R2", "10k", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
             101.60, 55.88, "+5V", "D5")
    add_2pin("Device:R", "R3", "330R", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
             223.52, 114.30, "D9", "SERVO_PWM")
    add_2pin("Device:R", "R4", "330R", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
             86.36, 114.30, "D6", "LED_A")

    # Inductor L1 (Device:L pins: 1=(0, -3.81), 2=(0, 3.81))
    add_2pin("Device:L", "L1", "100uH", "Inductor_THT:L_Radial_D10.0mm_P5.00mm_Fastron_07M",
             86.36, 35.56, "VIN_PROT", "V_RFID")

    # Polarized & Ceramic Caps (Device:C / C_Polarized pins: 1=(0, -3.81), 2=(0, 3.81))
    add_2pin("Device:C_Polarized", "C1", "470uF 16V", "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
             101.60, 35.56, "V_RFID", "GND")
    add_2pin("Device:C", "C2", "100nF", "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm",
             114.30, 35.56, "V_RFID", "GND")
    add_2pin("Device:C_Polarized", "C3", "1000uF 10V", "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
             246.38, 91.44, "+5V", "GND")
    add_2pin("Device:C", "C4", "100nF", "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm",
             259.08, 91.44, "+5V", "GND")
    add_2pin("Device:C_Polarized", "C5", "10uF 25V", "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm",
             241.30, 76.20, "VIN_PROT", "GND")
    add_2pin("Device:C_Polarized", "C6", "22uF 16V", "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm",
             266.70, 76.20, "VREG_5V", "GND")

    # LED D2 (pins: K=1 at (-3.81, 0), A=2 at (3.81, 0)) & SW1 (pins: 1=(-5.08, 0), 2=(5.08, 0))
    add_2pin("Device:LED", "D2", "Status_LED", "LED_THT:LED_D5.0mm",
             106.68, 114.30, "GND", "LED_A", (-3.81, 0), (3.81, 0))
    add_2pin("Switch:SW_Push", "SW1", "Learn_Btn", "Button_Switch_THT:SW_PUSH_6mm",
             106.68, 96.52, "D2", "GND", (-5.08, 0), (5.08, 0))

    # 4 x M3 Mounting Holes (mechanical only, no pins)
    for i, mx in enumerate([25.4, 38.1, 50.8, 63.5], start=1):
        body.append(sch_sym("Mechanical:MountingHole", f"H{i}", "M3",
                            "MountingHole:MountingHole_3.2mm_M3", mx, 157.48, 0, []))

    sch = (
        f'(kicad_sch\n'
        f'\t(version 20250114)\n'
        f'\t(generator "eeschema")\n'
        f'\t(generator_version "10.0")\n'
        f'\t(uuid "{uid("root_sheet")}")\n'
        f'\t(paper "A4")\n'
        f'\t(title_block (title "134.2 kHz RFID Dog Food Lid Carrier") (rev "1.0"))\n'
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
