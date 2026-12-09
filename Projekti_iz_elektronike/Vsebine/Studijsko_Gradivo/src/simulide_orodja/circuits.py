"""All simulations for chapter 5.  Usage: python3 circuits.py 511a [511b ...]"""
import sys

import os

import lab
import sim
from sim import Sheet
from lab import source_point

QN = "Q̅"
SHOW = {}          # name -> state used for the figure
CIRCUITS = {}


def circuit(name, show):
    def wrap(func):
        CIRCUITS[name] = func
        SHOW[name] = show
        return func
    return wrap


@circuit("511a_RS_flip-flop", "s2")
def c511a(name):
    s = Sheet()
    g1 = s.gate("Or Gate", 0, -40, inverted=True, high=True, tpd="15 ns")
    g2 = s.gate("Or Gate", 0, 40, inverted=True)
    r = s.source(-96, -44, name="R")
    S = s.source(-96, 44, name="S")
    s.wire(r["y"], g1["a"])
    s.wire(S["y"], g2["b"])
    q, qn = s.junction(48, -40), s.junction(48, 40)
    s.wire(g1["y"], q)
    s.wire(g2["y"], qn)
    pq, pn = s.probe(80, -56, "Q"), s.probe(80, 24, "Qn")
    s.wire(q, pq["a"])
    s.wire(qn, pn["a"])
    s.wire(q, g2["a"], (48, -12), (-32, -12), (-32, 36))
    s.wire(qn, g1["b"], (48, 12), (-48, 12), (-48, -36))
    for x, y, label in ((-144, -52, "R"), (-144, 36, "S"), (96, -48, "Q"), (96, 32, QN)):
        s.text(x, y, label, 14)
    points = {k: source_point(s.parts[k]) for k in ("R", "S")}
    steps = [["start"], ["export", "s0"], ["click", "S"], ["export", "s1"], ["click", "S"],
             ["export", "s2"], ["click", "R"], ["export", "s3"], ["click", "R"],
             ["export", "s4"], ["click", "S"], ["click", "R"], ["export", "s5"]]
    return s, steps, points, ()



def labels(s, items, size=14):
    for x, y, text in items:
        s.text(x, y, text, size)


def tag(s, source, text, size=14):
    """Label to the left of a logic source, clear of its toggle button."""
    width = len(text) * (size * 0.66) + 8
    s.text(source.x - 34 - int(width // 4 * 4), source.y - size // 2 - 4, text, size)


def pulses(name, count=1):
    return [["click", name], ["click", name]] * count


@circuit("501_Logicna_vrata", "s11")
def c501(name):
    s = Sheet()
    a = s.source(-160, 0, name="A")
    b = s.source(-160, 24, name="B")
    rows = [("NE", None, False, 0), ("IN", "And Gate", False, 56), ("ALI", "Or Gate", False, 104),
            ("NE-IN", "And Gate", True, 152), ("NE-ALI", "Or Gate", True, 200),
            ("XOR", "Xor Gate", False, 248)]
    gates = []
    for label, kind, inv, y in rows:
        g = s.inverter(0, y) if kind is None else s.gate(kind, 0, y, inverted=inv)
        gates.append((g, kind, y))
        p = s.probe(56, y - 16, label)
        s.wire(g["y"], p["a"])
        s.text(88, y - 10, label, 14)
    # A bus
    node = s.junction(-88, 0)
    s.wire(a["y"], node)
    s.wire(node, gates[0][0]["a"])
    for g, _, y in gates[1:-1]:
        nxt = s.junction(-88, y - 4)
        s.wire(node, nxt)
        s.wire(nxt, g["a"])
        node = nxt
    g, _, y = gates[-1]
    s.wire(node, g["a"], (-88, y - 4))
    # B bus
    node = s.junction(-56, gates[1][2] + 4)
    s.wire(b["y"], node, (-56, 24))
    s.wire(node, gates[1][0]["b"])
    for g, _, y in gates[2:-1]:
        nxt = s.junction(-56, y + 4)
        s.wire(node, nxt)
        s.wire(nxt, g["b"])
        node = nxt
    g, _, y = gates[-1]
    s.wire(node, g["b"], (-56, y + 4))
    tag(s, a, "A")
    tag(s, b, "B")
    points = {k: source_point(s.parts[k]) for k in ("A", "B")}
    steps = [["start"], ["export", "s00"], ["click", "A"], ["export", "s10"], ["click", "B"],
             ["export", "s11"], ["click", "A"], ["export", "s01"]]
    return s, steps, points, ()


@circuit("511b_Alarm_s_pomnilnikom", "memory")
def c511b(name, temperature="2 kΩ"):
    s = Sheet()
    pot = s.pot(-192, -8, position=temperature, rot=270)
    s.wire(s.rail(-192, -48)["v"], pot["t"])
    s.wire(pot["b"], s.ground(-192, 40)["g"])
    cmp_ = s.comparator(-80, 0)
    s.wire(pot["w"], cmp_["p"])
    top = s.resistor(-152, 56, "10 kΩ", rot=90)
    bottom = s.resistor(-152, 104, "10 kΩ", rot=90)
    ref = s.junction(-152, 80)
    s.wire(s.rail(-152, 16)["v"], top["t"])
    s.wire(top["b"], ref)
    s.wire(ref, bottom["t"])
    s.wire(bottom["b"], s.ground(-152, 144)["g"])
    s.wire(ref, cmp_["n"], (-112, 80), (-112, 8))
    set_gate = s.gate("Or Gate", 32, 4, inverted=True)
    q_gate = s.gate("Or Gate", 32, 84, inverted=True, high=True, tpd="15 ns")
    node_s = s.junction(-32, 0)
    s.wire(cmp_["y"], node_s)
    s.wire(node_s, set_gate["a"])
    ps = s.probe(-16, -24, "S")
    s.wire(node_s, ps["a"], (-32, -8))
    r = s.source(-64, 88, name="R")
    s.wire(r["y"], q_gate["b"])
    s.wire(set_gate["y"], q_gate["a"], (72, 4), (72, 32), (0, 32), (0, 80))
    q, q2 = s.junction(72, 84), s.junction(96, 84)
    s.wire(q_gate["y"], q)
    s.wire(q, set_gate["b"], (72, 56), (-8, 56), (-8, 8))
    s.wire(q, q2)
    pq = s.probe(112, 60, "Q")
    s.wire(q2, pq["a"])
    res = s.resistor(136, 84, "470 Ω")
    s.wire(q2, res["l"])
    led = s.led(184, 84)
    s.wire(res["r"], led["a"])
    s.wire(led["k"], s.ground(216, 120)["g"], (216, 84))
    labels(s, [(-256, -20, "senzor"), (-88, 100, "brisanje"), (168, 100, "alarm")], 12)
    labels(s, [(-48, -40, "S"), (80, 36, "Q")])
    points = {"R": source_point(r), "low": [-197, 11], "high": [-197, -30]}
    steps = [["start"], ["export", "low"], ["drag", "low", "high"], ["export", "hot"],
             ["drag", "high", "low"], ["export", "memory"], ["click", "R"], ["export", "cleared"],
             ["click", "R"], ["export", "again"]]
    return s, steps, points, ()


@circuit("512_D_zapah", "hold")
def c512(name):
    s = Sheet()
    d = s.source(-200, -44, name="D")
    en = s.source(-200, 0, name="EN")
    node_d = s.junction(-160, -44)
    inv = s.inverter(-128, -44)
    and_r = s.gate("And Gate", -64, -40)
    and_s = s.gate("And Gate", -64, 40)
    s.wire(d["y"], node_d)
    s.wire(node_d, inv["a"])
    s.wire(inv["y"], and_r["a"])
    s.wire(node_d, and_s["b"], (-160, 44))
    node_en = s.junction(-96, 0)
    s.wire(en["y"], node_en)
    s.wire(node_en, and_r["b"], (-96, -36))
    s.wire(node_en, and_s["a"], (-96, 36))
    g1 = s.gate("Or Gate", 16, -36, inverted=True, high=True, tpd="15 ns")
    g2 = s.gate("Or Gate", 16, 36, inverted=True)
    s.wire(and_r["y"], g1["a"])
    s.wire(and_s["y"], g2["b"])
    q, qn = s.junction(56, -36), s.junction(56, 36)
    s.wire(g1["y"], q)
    s.wire(g2["y"], qn)
    s.wire(q, s.probe(88, -52, "Q")["a"])
    s.wire(qn, s.probe(88, 20, "Qn")["a"])
    s.wire(q, g2["a"], (56, -12), (-16, -12), (-16, 32))
    s.wire(qn, g1["b"], (56, 12), (-8, 12), (-8, -32))
    tag(s, d, "D")
    tag(s, en, "EN")
    labels(s, [(104, -44, "Q"), (104, 28, QN)])
    points = {k: source_point(s.parts[k]) for k in ("D", "EN")}
    steps = [["start"], ["export", "s0"], ["click", "D"], ["export", "d1"],
             ["click", "EN"], ["export", "en"], ["click", "D"], ["export", "follow0"],
             ["click", "D"], ["export", "follow1"], ["click", "EN"], ["click", "D"],
             ["export", "hold"]]
    return s, steps, points, ()


@circuit("513_D_flip-flop", "differ")
def c513(name):
    s = Sheet()
    d = s.source(-120, -40, name="D")
    clk = s.source(-120, 56, name="CLK")
    latch = s.item("FlipFlopD", 0, -40, Trigger="Enable", UseRS="false", **sim.FF)
    latch.kind = "FlipFlopD"
    flop = s.dff(0, 48)
    nd, nc = s.junction(-72, -40), s.junction(-48, 56)
    s.wire(d["y"], nd)
    s.wire(nd, latch["d"])
    s.wire(nd, flop["d"], (-72, 48))
    s.wire(clk["y"], nc)
    s.wire(nc, flop["clk"])
    s.wire(nc, latch["clk"], (-48, -32))
    s.wire(latch["q"], s.probe(64, -56, "latch")["a"])
    s.wire(flop["q"], s.probe(64, 32, "flop")["a"])
    tag(s, d, "D")
    tag(s, clk, "CLK")
    labels(s, [(-12, -84, "D zapah"), (-24, 84, "D flip-flop")], 12)
    points = {k: source_point(s.parts[k]) for k in ("D", "CLK")}
    steps = [["start"], *pulses("CLK"), ["export", "s0"], ["click", "D"], ["export", "d1"],
             ["click", "CLK"], ["export", "edge"], ["click", "D"], ["export", "differ"],
             ["click", "CLK"], ["export", "low"], ["click", "CLK"], ["export", "edge2"]]
    return s, steps, points, ()


@circuit("514_T_flip-flop", "p1")
def c514(name):
    s = Sheet()
    clk = s.source(-96, 8, name="CLK")
    flop = s.dff(0, 0)
    s.wire(clk["y"], flop["clk"])
    s.wire(flop["qn"], flop["d"], (40, 8), (40, 40), (-32, 40), (-32, 0))
    s.wire(flop["q"], s.probe(72, -16, "Q")["a"])
    tag(s, clk, "CLK")
    s.text(88, -10, "Q", 14)
    points = {"CLK": source_point(clk)}
    steps = [["start"], ["export", "s0"], ["click", "CLK"], ["export", "p1"], ["click", "CLK"],
             ["click", "CLK"], ["export", "p2"], ["click", "CLK"], ["click", "CLK"],
             ["export", "p3"]]
    return s, steps, points, ()


@circuit("521_Asinhroni_stevnik", "n5")
def c521(name):
    s = Sheet()
    clk = s.source(-96, 8, name="CLK")
    flops = [s.dff(96 * i, 0) for i in range(4)]
    s.wire(clk["y"], flops[0]["clk"])
    for i, flop in enumerate(flops):
        x = 96 * i
        s.wire(flop["q"], s.probe(x + 56, -24, f"Q{i}")["a"], (x + 40, 0))
        s.text(x + 44, -62, f"Q{i}", 14)
        if i < 3:
            node = s.junction(x + 48, 8)
            s.wire(flop["qn"], node)
            s.wire(node, flops[i + 1]["clk"])
            s.wire(node, flop["d"], (x + 48, 40), (x - 32, 40), (x - 32, 0))
        else:
            s.wire(flop["qn"], flop["d"], (x + 40, 8), (x + 40, 40), (x - 32, 40), (x - 32, 0))
    tag(s, clk, "CLK")
    points = {"CLK": source_point(clk)}
    steps = [["start"], ["export", "n1"], *pulses("CLK", 4), ["export", "n5"], *pulses("CLK"),
             ["export", "n6"]]
    return s, steps, points, ()


@circuit("522_Sinhroni_stevnik", "n5")
def c522(name):
    s = Sheet()
    clk = s.source(-96, 48, name="CLK")
    flops = [s.tff(144 * i, 0) for i in range(4)]
    s.wire(s.rail(-48, -24)["v"], flops[0]["t"], (-48, 0))
    # common clock bus
    node = s.junction(-24, 48)
    s.wire(clk["y"], node)
    s.wire(node, flops[0]["clk"], (-24, 8))
    for i in (1, 2):
        nxt = s.junction(144 * i - 24, 48)
        s.wire(node, nxt)
        s.wire(nxt, flops[i]["clk"], (144 * i - 24, 8))
        node = nxt
    s.wire(node, flops[3]["clk"], (408, 48), (408, 8))
    and2, and3 = s.gate("And Gate", 224, 0), s.gate("And Gate", 368, 0)
    # Q0 -> T1 and first AND
    q0, q0b = s.junction(48, 0), s.junction(80, 0)
    s.wire(flops[0]["q"], q0)
    s.wire(q0, q0b)
    s.wire(q0b, flops[1]["t"])
    s.wire(q0b, and2["a"], (80, 32), (196, 32), (196, -4))
    q1 = s.junction(184, 0)
    s.wire(flops[1]["q"], q1)
    s.wire(q1, and2["b"], (184, 4))
    c2 = s.junction(256, 0)
    s.wire(and2["y"], c2)
    s.wire(c2, flops[2]["t"])
    s.wire(c2, and3["a"], (256, 24), (340, 24), (340, -4))
    q2 = s.junction(328, 0)
    s.wire(flops[2]["q"], q2)
    s.wire(q2, and3["b"], (328, 4))
    s.wire(and3["y"], flops[3]["t"])
    for i, source in enumerate((q0, q1, q2)):
        s.wire(source, s.probe(source.x + 16, -24, f"Q{i}")["a"], (source.x, -8))
        s.text(source.x + 4, -62, f"Q{i}", 14)
    s.wire(flops[3]["q"], s.probe(488, -24, "Q3")["a"], (472, 0))
    s.text(476, -62, "Q3", 14)
    tag(s, clk, "CLK")
    points = {"CLK": source_point(clk)}
    steps = [["start"], ["export", "n13"], *pulses("CLK", 8), ["export", "n5"], *pulses("CLK", 3),
             ["export", "n8"]]
    return s, steps, points, ()


@circuit("523_Desetiski_stevnik", "n9")
def c523(name):
    s = Sheet()
    clk = s.source(-96, 8, name="CLK")
    flops = [s.dff(96 * i, 0, set_reset=True) for i in range(4)]
    s.wire(clk["y"], flops[0]["clk"])
    for i, flop in enumerate(flops):
        x = 96 * i
        if i < 3:
            node = s.junction(x + 48, 8)
            s.wire(flop["qn"], node)
            s.wire(node, flops[i + 1]["clk"])
            s.wire(node, flop["d"], (x + 48, 40), (x - 32, 40), (x - 32, 0))
        else:
            s.wire(flop["qn"], flop["d"], (x + 40, 8), (x + 40, 40), (x - 32, 40), (x - 32, 0))
    disp = s.display(144, -144)
    gate = s.gate("And Gate", 392, 24)
    heights = [-56, -64, -72, -80]
    # Q0, Q2 go to the display only; Q1, Q3 also feed the reset gate
    for i in (0, 2):
        x, pin = 96 * i + 40, disp[f"d{i}"]
        s.wire(flops[i]["q"], pin, (x, 0), (x, heights[i]), (pin.x, heights[i]))
    for i in (1, 3):
        x, pin = 96 * i + 40, disp[f"d{i}"]
        node = s.junction(x, -32 if i == 1 else -16)
        s.wire(flops[i]["q"], node, (x, 0))
        s.wire(node, pin, (x, heights[i]), (pin.x, heights[i]))
    q1, q3 = s.junctions[-2], s.junctions[-1]
    s.wire(q1, gate["a"], (360, -32), (360, 20))
    s.wire(q3, gate["b"], (344, -16), (344, 28))
    # reset bus
    node = s.junction(296, 64)
    s.wire(gate["y"], node, (424, 24), (424, 64))
    s.wire(node, flops[3]["r"], (296, 24))
    for i in (2, 1):
        nxt = s.junction(96 * i + 8, 64)
        s.wire(node, nxt)
        s.wire(nxt, flops[i]["r"])
        node = nxt
    s.wire(node, flops[0]["r"], (8, 64))
    tag(s, clk, "CLK")
    points = {"CLK": source_point(clk)}
    steps = [["start"], ["export", "n1"], *pulses("CLK", 8), ["export", "n9"], *pulses("CLK"),
             ["export", "n0"], *pulses("CLK", 2), ["export", "n2"]]
    return s, steps, points, ()


@circuit("531_Pomnilni_register", "hold")
def c531(name):
    s = Sheet()
    data = [s.source(-112, 56 * i, name=f"D{i}") for i in range(4)]
    flops = [s.dff(0, 56 * i) for i in range(4)]
    clk = s.source(-112, 216, name="CLK")
    node = s.junction(-40, 176)
    s.wire(clk["y"], node, (-40, 216))
    s.wire(node, flops[3]["clk"])
    for i in (2, 1):
        nxt = s.junction(-40, 56 * i + 8)
        s.wire(node, nxt)
        s.wire(nxt, flops[i]["clk"])
        node = nxt
    s.wire(node, flops[0]["clk"], (-40, 8))
    for i in range(4):
        s.wire(data[i]["y"], flops[i]["d"])
        s.wire(flops[i]["q"], s.probe(64, 56 * i - 16, f"Q{i}")["a"])
        tag(s, data[i], f"D{i}")
        s.text(96, 56 * i - 12, f"Q{i}", 14)
    tag(s, clk, "CLK")
    points = {k: source_point(s.parts[k]) for k in ("D0", "D1", "D2", "D3", "CLK")}
    steps = [["start"], ["export", "s0"], ["click", "D1"], ["click", "D2"], ["export", "set"],
             *pulses("CLK"), ["export", "stored"], ["click", "D0"], ["click", "D2"],
             ["export", "hold"]]
    return s, steps, points, ()


@circuit("532_Pomikalni_register", "p4")
def c532(name):
    s = Sheet()
    data = s.source(-112, 0, name="DATA")
    clk = s.source(-112, 48, name="CLK")
    flops = [s.dff(96 * i, 0) for i in range(4)]
    s.wire(data["y"], flops[0]["d"])
    node = s.junction(-24, 48)
    s.wire(clk["y"], node)
    s.wire(node, flops[0]["clk"], (-24, 8))
    for i in (1, 2):
        nxt = s.junction(96 * i - 24, 48)
        s.wire(node, nxt)
        s.wire(nxt, flops[i]["clk"], (96 * i - 24, 8))
        node = nxt
    s.wire(node, flops[3]["clk"], (264, 48), (264, 8))
    for i in range(3):
        q = s.junction(96 * i + 48, 0)
        s.wire(flops[i]["q"], q)
        s.wire(q, flops[i + 1]["d"])
        s.wire(q, s.probe(96 * i + 64, -24, f"Q{i}")["a"], (96 * i + 48, -8))
        s.text(96 * i + 52, -62, f"Q{i}", 14)
    s.wire(flops[3]["q"], s.probe(344, -24, "Q3")["a"], (328, 0))
    s.text(332, -62, "Q3", 14)
    tag(s, data, "DATA")
    tag(s, clk, "CLK")
    points = {k: source_point(s.parts[k]) for k in ("DATA", "CLK")}
    steps = [["start"], *pulses("CLK", 4), ["export", "p0"], ["click", "DATA"], *pulses("CLK"),
             ["export", "p1"], ["click", "DATA"], *pulses("CLK"), ["export", "p2"],
             ["click", "DATA"], *pulses("CLK"), ["export", "p3"], *pulses("CLK"),
             ["export", "p4"]]
    return s, steps, points, ()


def outputs4094(s, chip, x, top):
    """Resistor and LED on each of Q0..Q7, fanned out from the 8 px pin pitch."""
    lamps = []
    for i in range(8):
        y = top + 24 * i
        res, led = s.resistor(x + 40, y, "1 kΩ", show=False), s.led(x + 88, y)
        a = chip[f"Q{i}"]
        bend = x - 16 + 8 * min(i, 7 - i)
        s.wire(a, res["l"], (bend, a.y), (bend, y))
        s.wire(res["r"], led["a"])
        s.text(x + 128, y - 8, f"Q{i}")
        lamps.append(led)
    cathodes(s, lamps, x + 120)
    s.text(x + 16, top - 26, "8 × 1 kΩ")


@circuit("533_74HC4094", "latched")
def c533(name):
    s = Sheet()
    chip = s.hc4094(0, 0)
    data = s.source(-88, -24, name="DATA")
    cp = s.source(-88, 8, name="CP")
    strobe = s.source(-88, 40, name="STR")
    s.wire(data["y"], chip["D"], (-24, -24), (-24, 8))
    s.wire(cp["y"], chip["CK"], (-32, 8), (-32, 16))
    s.wire(strobe["y"], chip["STB"], (-24, 40), (-24, 24))
    # the model enables the outputs with OE low (the real chip with OE high)
    s.wire(s.ground(-16, 96)["g"], chip["OE"], (-16, 32))
    outputs4094(s, chip, 64, -48)
    for source, label in ((data, "DATA"), (cp, "CP"), (strobe, "STR")):
        tag(s, source, label, 10)
    points = {k: source_point(s.parts[k]) for k in ("DATA", "CP", "STR")}
    # shift in 1, 0, 1 and only then copy to the outputs
    steps = [["start"], ["export", "p0"], ["click", "DATA"], *pulses("CP"), ["click", "DATA"],
             *pulses("CP"), ["click", "DATA"], *pulses("CP"), ["export", "shifted"],
             *pulses("STR"), ["export", "latched"]]
    return s, steps, points, ()


def cathodes(s, lamps, x):
    """Common ground rail for a column of LEDs, listed from top to bottom."""
    nodes = [s.junction(x, lamp["k"].y) for lamp in lamps[1:]]
    s.wire(lamps[0]["k"], nodes[0], (x, lamps[0]["k"].y))
    for lamp, node in zip(lamps[1:], nodes):
        s.wire(lamp["k"], node)
    for upper, lower in zip(nodes, nodes[1:]):
        s.wire(upper, lower)
    s.wire(nodes[-1], s.ground(x, nodes[-1].y + 32)["g"])


@circuit("503_Logika_v_mikrokrmilniku", "one")
def c503(name):
    s = Sheet()
    uno = s.uno(0, 0, name + ".hex")
    outputs = [("10", 72, 32, "XOR (D10)"), ("9", 80, 72, "ALI (D9)"), ("8", 88, 112, "IN (D8)")]
    lamps = []
    for pin, bend, y, label in outputs:
        res, led = s.resistor(120, y, "470 Ω"), s.led(168, y)
        a = uno[pin]
        s.wire(a, res["l"], (bend, a.y), (bend, y))
        s.wire(res["r"], led["a"])
        s.text(212, y - 8, label)
        lamps.append(led)
    j1, j2 = s.junction(200, 72), s.junction(200, 112)
    s.wire(lamps[0]["k"], j1, (200, 32))
    s.wire(lamps[1]["k"], j1)
    s.wire(j1, j2)
    s.wire(lamps[2]["k"], j2)
    s.wire(j2, s.ground(200, 148)["g"])
    a = s.switch(120, 168, name="A")
    b = s.switch(120, 216, name="B")
    s.wire(uno["2"], a["l"], (72, 144), (72, 168))
    s.wire(uno["3"], b["l"], (64, 136), (64, 216))
    node = s.junction(160, 216)
    s.wire(a["r"], node, (160, 168))
    s.wire(b["r"], node)
    s.wire(node, s.ground(160, 248)["g"])
    s.text(88, 152, "A")
    s.text(88, 200, "B")
    points = {"A": [a.x, a.y + 12], "B": [b.x, b.y + 12]}
    steps = [["start"], ["wait", 1], ["export", "none"], ["click", "A"], ["export", "one"],
             ["click", "B"], ["export", "two"], ["shot", "screen"]]
    return s, steps, points, (name,)


@circuit("515_Pomnilnik_v_mikrokrmilniku", "on")
def c515(name):
    s = Sheet()
    uno = s.uno(0, 0, name + ".hex")
    node = s.junction(80, 56)
    s.wire(uno["13"], node)
    s.wire(node, s.probe(96, 32, "D13")["a"], (80, 48))
    res = s.resistor(120, 56, "470 Ω")
    led = s.led(168, 56)
    s.wire(node, res["l"])
    s.wire(res["r"], led["a"])
    s.wire(led["k"], s.ground(200, 96)["g"], (200, 56))
    button = s.push(120, 144, name="T")
    s.wire(uno["2"], button["l"])
    s.wire(button["r"], s.ground(160, 184)["g"], (160, 144))
    labels(s, [(106, 168, "tipka")])
    points = {"T": [button.x, button.y + 12]}
    steps = [["start"], ["wait", 1], ["export", "s0"], ["hold", "T", 0.3], ["export", "on"],
             ["hold", "T", 0.3], ["export", "off"], ["shot", "screen"]]
    return s, steps, points, (name,)


@circuit("524_Stetje_v_mikrokrmilniku", "three")
def c524(name):
    s = Sheet()
    uno = s.uno(0, 0, name + ".hex")
    rows = [("11", 72, 32, "bit 3 (D11)"), ("10", 88, 64, "bit 2 (D10)"),
            ("9", 88, 96, "bit 1 (D9)"), ("8", 72, 128, "bit 0 (D8)")]
    lamps = []
    for pin, bend, y, label in rows:
        res, led = s.resistor(136, y, "470 Ω"), s.led(184, y)
        a = uno[pin]
        s.wire(a, res["l"], (bend, a.y), (bend, y))
        s.wire(res["r"], led["a"])
        s.text(224, y - 8, label)
        lamps.append(led)
    cathodes(s, lamps, 216)
    button = s.push(120, 184, name="T")
    s.wire(uno["5"], button["l"], (64, 120), (64, 184))
    s.wire(button["r"], s.ground(160, 216)["g"], (160, 184))
    labels(s, [(98, 204, "impulzi")])
    points = {"T": [button.x, button.y + 12]}
    steps = [["start"], ["wait", 1], ["export", "s0"], ["hold", "T", 0.2], ["export", "one"],
             ["hold", "T", 0.2], ["hold", "T", 0.2], ["export", "three"], ["shot", "screen"]]
    return s, steps, points, (name,)


@circuit("534_Pomikalni_register_in_mikrokrmilnik", "a")
def c534(name):
    s = Sheet()
    uno = s.uno(0, 0, name + ".hex")
    chip = s.hc4094(120, 64)
    s.wire(uno["11"], chip["D"])
    s.wire(uno["13"], chip["CK"], (96, 56), (96, 80))
    s.wire(uno["10"], chip["STB"], (88, 80), (88, 88))
    s.wire(s.ground(104, 136)["g"], chip["OE"], (104, 96))
    outputs4094(s, chip, 184, 16)
    steps = [["start"], ["wait", 0.5], ["export", "a"], ["wait", 0.3], ["export", "b"]]
    return s, steps, {}, (name,)


def main():
    for name in sys.argv[1:]:
        key = next(k for k in CIRCUITS if k.split("_")[0] == name)

        sheet, steps, points, files = CIRCUITS[key](key)
        files = [os.path.join(lab.BASE, "ino", f, f + ".hex") for f in files]
        states = lab.run(key, sheet, steps, points, files)
        print(key)
        for state, values in states.items():
            if values:
                print(" ", state, "".join(f" {k}={v}" for k, v in values.items()))
        print(" ", lab.figure(key, SHOW[key]))


if __name__ == "__main__":
    main()
