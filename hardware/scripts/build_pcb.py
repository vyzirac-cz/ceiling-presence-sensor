#!/usr/bin/env python3
"""Build 50mm 4-layer circular KiCad 10 PCB for Loxone DIY Presence Sensor + Freerouting v2.6.0."""
import math
import re
from pathlib import Path
import pcbnew

HW = Path("/home/vyzirac/git/ceiling-presence-sensor/hardware")
NET_FILE = HW / "loxone-presence-sensor.net"
PCB_FILE = HW / "loxone-presence-sensor.kicad_pcb"
DSN_FILE = HW / "loxone-presence-sensor.dsn"
FP_SYS = Path("/app/extensions/Library/footprints")
FP_LOCAL = HW / "loxone_presence.pretty"

MM = 1_000_000
CX, CY = 100.0, 100.0
R_BOARD = 25.0


def pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))


def iter_sexpr_blocks(txt: str, head: str):
    needle = f"({head}"
    pos = 0
    n = len(txt)
    while True:
        idx = txt.find(needle, pos)
        if idx < 0:
            break
        if idx + len(needle) < n and txt[idx + len(needle)] not in " \t\r\n)":
            pos = idx + len(needle)
            continue
        depth = 0
        in_str = False
        esc = False
        end = idx
        for i in range(idx, n):
            ch = txt[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
        yield txt[idx:end]
        pos = end


def parse_netlist(path: Path):
    txt = path.read_text()
    comps = {}
    for blk in iter_sexpr_blocks(txt, "comp"):
        m_ref = re.search(r'\(ref\s+"([^"]+)"\)', blk)
        if not m_ref:
            continue
        ref = m_ref.group(1)
        val = re.search(r'\(value\s+"([^"]*)"\)', blk)
        fp = re.search(r'\(footprint\s+"([^"]*)"\)', blk)
        lcsc = re.search(r'\(property\s+\(name\s+"LCSC"\)\s+\(value\s+"([^"]*)"\)\)', blk)
        mpn = re.search(r'\(property\s+\(name\s+"MPN"\)\s+\(value\s+"([^"]*)"\)\)', blk)
        comps[ref] = {
            "value": val.group(1) if val else "",
            "footprint": fp.group(1) if fp else "",
            "lcsc": lcsc.group(1) if lcsc else "",
            "mpn": mpn.group(1) if mpn else "",
        }
    nets = {}
    for blk in iter_sexpr_blocks(txt, "net"):
        m_code = re.search(r'\(code\s+"(\d+)"\)', blk)
        m_name = re.search(r'\(name\s+"([^"]+)"\)', blk)
        if not (m_code and m_name):
            continue
        nodes = re.findall(r'\(node\s+\(ref\s+"([^"]+)"\)\s+\(pin\s+"([^"]+)"\)', blk)
        nets[m_name.group(1)] = {"code": int(m_code.group(1)), "nodes": nodes}
    return comps, nets


def load_fp(fp_id: str) -> pcbnew.FOOTPRINT:
    lib, name = fp_id.split(":", 1)
    lib_dir = str(FP_LOCAL) if lib == "loxone_presence" else str(FP_SYS / f"{lib}.pretty")
    fp = pcbnew.FootprintLoad(lib_dir, name)
    if fp is None:
        raise RuntimeError(f"Failed to load footprint {fp_id} from {lib_dir}")
    return fp


def add_edge_circle(board, cx, cy, r, width=0.15):
    c = pcbnew.PCB_SHAPE(board)
    c.SetShape(pcbnew.SHAPE_T_CIRCLE)
    c.SetLayer(pcbnew.Edge_Cuts)
    c.SetCenter(pt(cx, cy))
    c.SetEnd(pt(cx + r, cy))
    c.SetWidth(int(width * MM))
    board.Add(c)


def add_thermal_slot_arc(board, cx, cy, r_mid, half_w, a_start_deg, a_end_deg):
    r_in = r_mid - half_w
    r_out = r_mid + half_w
    a1 = math.radians(a_start_deg)
    a2 = math.radians(a_end_deg)
    amid = (a1 + a2) / 2.0

    def arc(p_start, p_mid, p_end):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetArcGeometry(pt(*p_start), pt(*p_mid), pt(*p_end))
        s.SetWidth(int(0.15 * MM))
        board.Add(s)

    def xy(r, a):
        return (cx + r * math.cos(a), cy + r * math.sin(a))

    arc(xy(r_out, a1), xy(r_out, amid), xy(r_out, a2))
    arc(xy(r_in, a2), xy(r_in, amid), xy(r_in, a1))
    c1x, c1y = xy(r_mid, a1)
    cap1_mid = (c1x + half_w * math.cos(a1 - math.pi / 2), c1y + half_w * math.sin(a1 - math.pi / 2))
    arc(xy(r_in, a1), cap1_mid, xy(r_out, a1))
    c2x, c2y = xy(r_mid, a2)
    cap2_mid = (c2x + half_w * math.cos(a2 + math.pi / 2), c2y + half_w * math.sin(a2 + math.pi / 2))
    arc(xy(r_out, a2), cap2_mid, xy(r_in, a2))


def add_track(board, net, layer, p1, p2, width_mm, locked=False):
    if abs(p1[0] - p2[0]) < 1e-4 and abs(p1[1] - p2[1]) < 1e-4:
        return
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(pt(*p1))
    t.SetEnd(pt(*p2))
    t.SetWidth(int(round(width_mm * MM)))
    t.SetLayer(layer)
    t.SetNet(net)
    if locked:
        t.SetLocked(True)
    board.Add(t)


def add_poly_track(board, net, layer, pts_list, width_mm, locked=False):
    for a, b in zip(pts_list, pts_list[1:]):
        add_track(board, net, layer, a, b, width_mm, locked=locked)


def add_via(board, net, x, y, dia_mm=0.55, drill_mm=0.28, locked=False):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pt(x, y))
    v.SetWidth(int(round(dia_mm * MM)))
    v.SetDrill(int(round(drill_mm * MM)))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetNet(net)
    if locked:
        v.SetLocked(True)
    board.Add(v)


def add_silk_text(board, text, x, y, layer=pcbnew.B_SilkS, size_mm=1.0, thickness_mm=0.15):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(pt(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pt(size_mm, size_mm))
    t.SetTextThickness(int(round(thickness_mm * MM)))
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)


def add_zone(board, net, layer, poly_pts, clearance_mm=0.2, min_width_mm=0.2, keepout=False, keepout_layers=None):
    z = pcbnew.ZONE(board)
    if keepout:
        z.SetIsRuleArea(True)
        for fn in ("SetDoNotAllowZoneFills", "SetDoNotAllowZones", "SetDoNotAllowCopperPour"):
            if hasattr(z, fn):
                getattr(z, fn)(True)
                break
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        lset = pcbnew.LSET()
        for lyr in keepout_layers:
            lset.AddLayer(lyr)
        z.SetLayerSet(lset)
    else:
        z.SetNet(net)
        z.SetLayer(layer)
        z.SetLocalClearance(int(round(clearance_mm * MM)))
        z.SetMinThickness(int(round(min_width_mm * MM)))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(int(round(0.20 * MM)))
        z.SetThermalReliefSpokeWidth(int(round(0.25 * MM)))
    outline = z.Outline()
    outline.NewOutline()
    for px, py in poly_pts:
        outline.Append(int(round(px * MM)), int(round(py * MM)))
    board.Add(z)
    return z


def main():
    comps, nets = parse_netlist(NET_FILE)
    print(f"Parsed {len(comps)} components, {len(nets)} nets")

    board = pcbnew.NewBoard(str(PCB_FILE))
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.m_TrackMinWidth = int(0.127 * MM)
    ds.m_ViasMinSize = int(0.45 * MM)
    ds.m_ViasMinDrill = int(0.2 * MM)
    ds.m_CopperEdgeClearance = int(0.3 * MM)
    ds.m_HoleToHoleMin = int(0.25 * MM)
    ds.m_HoleClearance = int(0.25 * MM)
    ds.m_MinClearance = int(0.15 * MM)

    net_objs = {}
    for name in nets:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        net_objs[name] = board.FindNet(name)

    add_edge_circle(board, CX, CY, R_BOARD)

    # Zero-overlap placement across 50.0mm circular PCB (center 100, 100, R=25)
    placements = {
        # TOP (F.Cu) sensors — room-facing
        "U4":  (84.5,  93.5,   0, "F"),   # PIR EKMC1603111 (Ø11mm, THT)
        "U5":  (101.0, 92.5,   0, "F"),   # HLK-LD2410C (22x16mm, THT pins at y=99.0, x=95.9..106.1)
        "U6":  (98.5,  78.2,   0, "F"),   # VEML7700-TT (6.8x2.35mm, top edge for light-pipe)
        "C14": (82.5, 101.0,   0, "F"),   # 100nF PIR decoupling
        "C15": (115.5, 99.0,  90, "F"),   # 10uF Radar decoupling
        "C16": (118.0, 99.0,  90, "F"),   # 100nF Radar decoupling
        "C17": (98.5,  81.5,   0, "F"),   # 100nF VEML7700 decoupling
        # Optional Air Quality sensors on Top (room-facing, far from PIR U4, open lower area)
        "U7":  (111.0, 108.5,  0, "F"),   # Sensirion SCD41 CO2 (10.1x10.1mm, I2C 0x62)
        "C18": (103.5, 108.5, 90, "F"),   # 100nF SCD41 decoupling
        "U8":  (92.0,  109.0,  0, "F"),   # Sensirion SGP41 VOC/NOx (2.44x2.44mm, I2C 0x59)
        "C19": (92.0,  112.5,  0, "F"),   # 100nF SGP41 decoupling

        # BOTTOM (B.Cu) Single Loxone Touch Tree 4-pin vertical header (PTSM 0,5/ 4-HV-2,5-THR for Clamp 200358)
        # Pass-through bridging happens inside the removable Loxone 200358 clamp!
        # Pin 1=+24V (OR), Pin 2=GND (OR-BI), Pin 3=TREE+ (ZE, NC), Pin 4=TREE- (ZE-BI, NC)
        "J1":  (96.25, 117.0,  0, "B"),   # Centered at x=96.25..103.75, y=117.0 — wide open room around it!

        # BOTTOM (B.Cu) ESP32-C6-MINI-1: rot=90 -> antenna points RIGHT (+X) flush with x=125 edge!
        "U3":  (113.5, 92.5,  90, "B"),
        "C11": (104.5, 88.0,  90, "B"),
        "C12": (106.5, 88.0,  90, "B"),
        "R4":  (102.5, 88.0,  90, "B"),
        "C13": (100.5, 88.0,  90, "B"),
        "R5":  (96.5,  88.0,  90, "B"),
        "R6":  (98.5,  88.0,  90, "B"),
        "R7":  (87.5,  84.5,   0, "B"),
        "D3":  (91.0,  84.5,   0, "B"),

        # BOTTOM (B.Cu) USB-C Power & Native USB-JTAG (J3 + R14/R15 5.1k CC + D4/D5 SS34 OR-ing) + BOOT + HW WDT (U10)
        "J3":  (98.2,  79.2,   0, "B"),   # TYPE-C-31-M-12 rot=0 on B.Cu: mouth flush at -Y edge (y=75.0), pads face +Y inward!
        "R14": (96.2,  85.3,   0, "B"),   # 5.1k CC1 pull-down right below J3 pads
        "R15": (100.8, 85.3,   0, "B"),   # 5.1k CC2 pull-down right below J3 pads
        "D4":  (93.8,  88.0,  90, "B"),   # SS34 OR-ing diode: USB_VBUS -> +5V (clear of thermal slot & C8)
        "D5":  (85.2,  99.6,   0, "B"),   # SS34 OR-ing diode: +5V_BUCK -> +5V (clear of thermal slot, U10, L1, C6/C7)
        "SW1": (108.4, 80.0,   0, "B"),   # BOOT button clear of J3 right shield & H2
        "U10": (79.5,  101.5,  0, "B"),   # TPS3823-33DBVR HW watchdog + 2.93V supervisor (1.6s timeout)
        "C23": (79.5,  98.2,   0, "B"),   # 100nF U10 decoupling
        "J2":  (109.2, 118.5,  0, "B"),   # 2.54mm SMD 1x2 WDT_EN jumper (clear of J1, D1 & board edge!)
        "R13": (79.5,  105.0,  0, "B"),   # 1k series on U10 /RESET -> J2 -> RESET (below U10, clear of D5 & H3)

        # BOTTOM (B.Cu) 5V -> 3.3V MCU LDO (always-on) + Switched +3V3_SENS LDO (U9) + Switched +5V_RADAR (Q1/Q2)
        "U2":  (97.0,  93.2,   0, "B"),
        "C8":  (93.5,  93.8,  90, "B"),
        "C9":  (100.5, 91.5,  90, "B"),
        "C10": (100.5, 94.5,  90, "B"),
        # Switched +5V_RADAR high-side switch (AO3401A + 2N7002) — well clear of PIR thermal slot (y>=107)
        "Q1":  (84.5, 107.5,   0, "B"),
        "Q2":  (89.0, 107.5,   0, "B"),
        "R9":  (84.5, 110.5,   0, "B"),
        "R10": (92.2, 107.5,  90, "B"),
        "R11": (81.2, 107.5,  90, "B"),
        "R12": (104.5, 95.8,   0, "B"),
        # Switched +3V3_SENS LDO (U9 TLV75533PDBV with active discharge) in open lower-left area
        "U9":  (88.5, 114.2,   0, "B"),
        "C20": (84.5, 114.2,  90, "B"),
        "R8":  (84.5, 117.2,  90, "B"),
        "C21": (92.2, 113.2,  90, "B"),
        "C22": (92.2, 116.2,  90, "B"),

        # BOTTOM (B.Cu) 24V -> 5V Buck (LMR36510ADDA, rot=180: SW/BOOT left -> L1, VIN/PGND right -> C3/C1/C2)
        "L1":  (93.5, 102.6, 180, "B"),   # 22uH inductor rot=180: pad 1 (SW) faces RIGHT directly into U1.8!
        "C6":  (88.0, 103.5,  90, "B"),   # 22uF 5V out
        "C7":  (85.2, 103.5,  90, "B"),   # 22uF 5V out
        "U1":  (102.5, 104.5, 180, "B"),  # LMR36510ADDA (SW/BOOT/VCC/FB left, PGND/VIN/EN right)
        "C5":  (98.0, 103.0,  90, "B"),   # 100nF BOOT tightly across U1.7 & U1.8
        "C4":  (96.2, 105.5,   0, "B"),   # 1uF VCC clear of U1.6/U1.5
        "R2":  (98.5, 108.2,   0, "B"),   # 100k FB top
        "R3":  (95.0, 108.2,   0, "B"),   # 24.9k FB bot
        "C3":  (107.2, 102.8, 90, "B"),   # 100nF 50V VIN/PGND tightly across U1.1 & U1.2!
        "R1":  (108.8, 106.8,  0, "B"),   # 100k EN clear of U1.4, C2 & VIN track
        "C1":  (111.5, 102.5,  0, "B"),   # 4.7uF 50V VIN
        "C2":  (111.5, 105.2,  0, "B"),   # 4.7uF 50V VIN
        "FB1": (116.2, 104.2, 90, "B"),   # Ferrite bead
        "D2":  (115.0, 109.5,  0, "B"),   # SMBJ28A TVS
        "D1":  (112.0, 114.5,  0, "B"),   # SS34 Schottky
        "F1":  (105.5, 113.5,  0, "B"),   # 250mA PTC fuse right beside J1.1 (+24V)!

        # 4x M2.5 Mounting Holes on R=22.0mm (3.0mm from edge, clear of all parts)
        "H1":  (CX + 22.0 * math.cos(math.radians(-115)), CY + 22.0 * math.sin(math.radians(-115)), 0, "F"),
        "H2":  (CX + 22.0 * math.cos(math.radians(-52)),  CY + 22.0 * math.sin(math.radians(-52)),  0, "F"),
        "H3":  (CX + 22.0 * math.cos(math.radians(152)),  CY + 22.0 * math.sin(math.radians(152)),  0, "F"),
        "H4":  (CX + 22.0 * math.cos(math.radians(22)),   CY + 22.0 * math.sin(math.radians(22)),   0, "F"),
    }

    pad_net_map = {}
    for net_name, info in nets.items():
        for ref, pin in info["nodes"]:
            pad_net_map[(ref, pin)] = net_name

    fp_objs = {}
    for ref, cinfo in comps.items():
        if ref not in placements:
            continue
        x, y, rot, side = placements[ref]
        fp = load_fp(cinfo["footprint"])
        board.Add(fp)
        fp.SetReference(ref)
        fp.SetValue(cinfo["value"])
        if cinfo["lcsc"]:
            fp.SetField("LCSC", cinfo["lcsc"])
        if cinfo["mpn"]:
            fp.SetField("MPN", cinfo["mpn"])
        fp.SetPosition(pt(x, y))
        if side == "B":
            fp.Flip(pt(x, y), False)
        fp.SetOrientationDegrees(rot)
        # Keep silkscreen clean and DRC-compliant (>= 0.8mm height, hide refs on crowded passives if needed)
        fp.Reference().SetTextSize(pt(0.8, 0.8))
        fp.Reference().SetTextThickness(int(0.15 * MM))
        fp.Reference().SetVisible(ref in ("U1", "U2", "U3", "U4", "U5", "U6", "U7", "U8", "U9", "U10", "Q1", "Q2", "J1", "J2", "J3", "SW1", "F1", "D1", "D2", "D4", "D5", "L1"))
        fp.Value().SetVisible(False)
        for pad in fp.Pads():
            nname = pad_net_map.get((ref, pad.GetName()))
            if nname and nname in net_objs:
                pad.SetNet(net_objs[nname])
        fp_objs[ref] = fp

    # Trim U3's oversized 43mm-wide datasheet lateral keepout to the exact antenna section (flush to board edge)
    # so it enforces zero copper under the antenna without blocking components 15mm away on a 50mm circular PCB
    u3 = fp_objs["U3"]
    for z in list(u3.Zones()):
        u3.Remove(z)
    # Add exact 4-layer RF Keepout covering ESP32-C6-MINI-1 antenna section (x >= 119.3 to board edge, y=86..100)
    add_zone(
        board, None, pcbnew.F_Cu,
        [(119.3, 85.5), (125.5, 85.5), (125.5, 100.5), (119.3, 100.5)],
        keepout=True,
        keepout_layers=[pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu],
    )

    def pad_all(ref, pin):
        return [(p.GetPosition().x / MM, p.GetPosition().y / MM)
                for p in fp_objs[ref].Pads() if p.GetName() == str(pin)]

    # 1. Thermal isolation routing slot around PIR (U4 at 84.5, 93.5) + 0.40mm 4-layer copper keepout margin
    add_thermal_slot_arc(board, 84.5, 93.5, r_mid=6.6, half_w=0.5, a_start_deg=-55, a_end_deg=40)
    slot_ko_outer = [(84.5 + 7.50 * math.cos(math.radians(a)), 93.5 + 7.50 * math.sin(math.radians(a))) for a in range(-59, 45, 4)]
    slot_ko_inner = [(84.5 + 5.70 * math.cos(math.radians(a)), 93.5 + 5.70 * math.sin(math.radians(a))) for a in range(44, -60, -4)]
    add_zone(
        board, None, pcbnew.F_Cu, slot_ko_outer + slot_ko_inner,
        keepout=True,
        keepout_layers=[pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu],
    )

    # 2. Local +24V tap (0.8mm) from J1.1 (+24V) -> UP -> RIGHT -> F1.1 (clears J1.2..J1.4!)
    j1_p1 = pad_all("J1", "1")[0]
    f1_p1 = pad_all("F1", "1")[0]
    add_poly_track(board, net_objs["+24V"], pcbnew.B_Cu, [
        j1_p1, (j1_p1[0], f1_p1[1]), f1_p1
    ], 0.8, locked=True)

    # 2b. Pre-routed & LOCKED EMC-critical DC-DC Buck loops purely on B.Cu (0 vias in hot loops!)
    u1_sw = pad_all("U1", "8")[0]
    u1_boot = pad_all("U1", "7")[0]
    u1_fb = pad_all("U1", "5")[0]
    u1_vin = pad_all("U1", "2")[0]
    l1_p1 = pad_all("L1", "1")[0]
    c5_p1, c5_p2 = pad_all("C5", "1")[0], pad_all("C5", "2")[0]
    c3_p1 = pad_all("C3", "1")[0]
    c1_p1, c2_p1 = pad_all("C1", "1")[0], pad_all("C2", "1")[0]
    r2_p2, r3_p1 = pad_all("R2", "2")[0], pad_all("R3", "1")[0]
    # Hot SW node: 1.0mm wide direct B.Cu bridge U1.8 -> L1.1 (< 3.5 mm, 0 vias) + short tap to C5.2
    add_track(board, net_objs["Net-(U1-SW)"], pcbnew.B_Cu, u1_sw, l1_p1, 1.0, locked=True)
    add_poly_track(board, net_objs["Net-(U1-SW)"], pcbnew.B_Cu, [u1_sw, (c5_p2[0], u1_sw[1]), c5_p2], 0.35, locked=True)
    # BOOT cap: short B.Cu trace U1.7 -> C5.1 (< 2.5 mm, 0 vias)
    add_poly_track(board, net_objs["Net-(U1-BOOT)"], pcbnew.B_Cu, [u1_boot, (c5_p1[0], u1_boot[1]), c5_p1], 0.35, locked=True)
    # Quiet FB node: short B.Cu trace U1.5 -> R2.2 -> R3.1 (routed below R2/R3 pads, 0 vias, never cuts In1.Cu!)
    y_fb = max(r2_p2[1], r3_p1[1]) + 1.2
    add_poly_track(board, net_objs["Net-(U1-FB)"], pcbnew.B_Cu, [
        u1_fb, (u1_fb[0], y_fb), (r2_p2[0], y_fb), r2_p2
    ], 0.25, locked=True)
    add_poly_track(board, net_objs["Net-(U1-FB)"], pcbnew.B_Cu, [
        (r2_p2[0], y_fb), (r3_p1[0], y_fb), r3_p1
    ], 0.25, locked=True)
    # Tight VIN loop: 0.8mm wide B.Cu trace U1.2 -> C3.1 -> C1.1/C2.1 (0 vias!)
    add_poly_track(board, net_objs["Net-(U1-VIN)"], pcbnew.B_Cu, [
        u1_vin, (c3_p1[0], u1_vin[1]), c3_p1, (c1_p1[0], c3_p1[1]), c1_p1
    ], 0.8, locked=True)
    add_track(board, net_objs["Net-(U1-VIN)"], pcbnew.B_Cu, c1_p1, c2_p1, 0.8, locked=True)

    # 3. Copper planes: In1.Cu = 100% SOLID unbroken GND plane, In2.Cu = +3V3
    plane_poly = [
        (CX + (R_BOARD - 0.4) * math.cos(math.radians(a)), CY + (R_BOARD - 0.4) * math.sin(math.radians(a)))
        for a in range(0, 360, 10)
    ]
    add_zone(board, net_objs["GND"], pcbnew.In1_Cu, plane_poly, clearance_mm=0.25)
    add_zone(board, net_objs["+3V3"], pcbnew.In2_Cu, plane_poly, clearance_mm=0.25)

    # 3b. Perimeter GND via stitching ring (Faraday shield at r=23.2mm, skipping RF keepout, mounting holes & J3 USB-C)
    for deg in (-165, -135, -75, -35, 18, 45, 70, 95, 115, 135, 175):
        vx = CX + 23.2 * math.cos(math.radians(deg))
        vy = CY + 23.2 * math.sin(math.radians(deg))
        if vx < 118.5:  # strictly outside RF keepout
            add_via(board, net_objs["GND"], vx, vy, 0.6, 0.3, locked=True)

    # 4. Silkscreen markings for Loxone 200358 plug
    add_silk_text(board, "LOXONE 200358", 100.0, 121.0, pcbnew.B_SilkS, 0.8, 0.15)
    add_silk_text(board, "LOXONE PRESENCE v1.0", 100.0, 76.2, pcbnew.F_SilkS, 0.8, 0.15)

    # Fill planes & save
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(PCB_FILE), board)
    ok = pcbnew.ExportSpecctraDSN(board, str(DSN_FILE))
    print(f"Saved {PCB_FILE.name} and ExportSpecctraDSN={ok}")


if __name__ == "__main__":
    main()
