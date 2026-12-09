"""Small generator for SimulIDE 1.1 circuits (.sim1, also opened by 2.0)."""
import html

HEADER = ('<circuit version="1.1.0-SR0" rev="2278" stepSize="1000000" '
          'stepsPS="1000000" NLsteps="100000" reaStep="1000000" animate="0" >\n\n')

LOGIC = dict(Family="Custom", SupplyV="5 V", Input_High_V="2.5 V", Input_Low_V="2.5 V",
             Input_Imped="1000 MΩ", InPullups="0 Ω", Out_High_V="5 V", Out_Low_V="0 V",
             Out_Imped="40 Ω", Oen_Imped="1e+09 Ω", Pullups="0 Ω", Open_Collector="false",
             pd_n="1", Tpd_ps="10 ns", Tr_ps="3 ns", Tf_ps="4 ns", initHigh="false")

FF = dict(initHigh="false", Clock_Inverted="false", Reset_Inverted="false", Input_High_V="2.5 V",
          Input_Low_V="2.5 V", Input_Imped="1000 MΩ", Out_High_V="5 V", Out_Low_V="0 V",
          Out_Imped="40 Ω", pd_n="1 _Gates", Tpd_ps="10 ns", Tr_ps="3 ns", Tf_ps="4 ns")

UNO = {"RST": (-8, 8), "AREF": (-8, 48), "Vin": (-8, 112), "5V0": (-8, 120),
       "3V3": (-8, 128), "GND0": (-8, 144), "GND1": (-8, 152), "GND2": (-8, 160)}
UNO.update({f"A{i}": (56, 48 - 8 * i) for i in range(6)})
UNO.update({str(i): (56, 160 - 8 * i) for i in range(14)})

# 74HC4094 (part "744094" of simulide-edu-si), logic symbol
HC4094 = {"D": (-8, 8), "CK": (-8, 16), "STB": (-8, 24), "OE": (-8, 32),
          "QS": (40, 80), "Q`S": (40, 88)}
HC4094.update({f"Q{i}": (40, 8 + 8 * i) for i in range(8)})
# Pin offsets from the item position, keyed by (kind, rotation).
PINS = {
    ("And Gate", 0): {"a": ("in0", -16, -4), "b": ("in1", -16, 4), "y": ("out", 16, 0)},
    ("Or Gate", 0): {"a": ("in0", -16, -4), "b": ("in1", -16, 4), "y": ("out", 16, 0)},
    ("Xor Gate", 0): {"a": ("in0", -16, -4), "b": ("in1", -16, 4), "y": ("out", 16, 0)},
    ("Buffer", 0): {"a": ("in0", -16, 0), "y": ("out", 16, 0)},
    ("Fixed Voltage", 0): {"y": ("outnod", 16, 0)},
    ("Clock", 0): {"y": ("outnod", 16, 0)},
    ("Probe", -45): {"a": ("inpin", -16, 16)},
    ("Ground", 0): {"g": ("Gnd", 0, -16)},
    ("Rail", 0): {"v": ("outnod", 16, 0)},
    ("Rail", 90): {"v": ("outnod", 0, 16)},
    ("Resistor", 0): {"l": ("lPin", -16, 0), "r": ("rPin", 16, 0)},
    ("Resistor", 90): {"t": ("lPin", 0, -16), "b": ("rPin", 0, 16)},
    ("Led", 0): {"a": ("lPin", -16, 0), "k": ("rPin", 16, 0)},
    ("Push", 0): {"l": ("pinP0", -16, 0), "r": ("switch0pinN", 16, 0)},
    ("Switch", 0): {"l": ("pinP0", -16, 0), "r": ("switch0pinN", 16, 0)},
    ("Potentiometer", 90): {"t": ("PinA", 0, -16), "b": ("PinB", 0, 16), "w": ("PinM", -16, 0)},
    ("Potentiometer", 270): {"b": ("PinA", 0, 16), "t": ("PinB", 0, -16), "w": ("PinM", 16, 0)},
    ("opAmp", 0): {"p": ("inputNinv", -24, -8), "n": ("inputInv", -24, 8), "y": ("output", 24, 0)},
    ("FlipFlopD", 0): {"d": ("in0", -16, 0), "s": ("in1", 0, -16), "r": ("in2", 8, 24),
                       "clk": ("in3", -16, 8), "q": ("out0", 24, 0), "qn": ("out1", 24, 8)},
    ("7-Seg BCD", 0): {f"d{i}": (f"in{i}", 12 - 8 * i, 32) for i in range(4)},
    ("Uno", 0): {k: (k, *v) for k, v in UNO.items()},
    ("744094", 0): {k: (k, *v) for k, v in HC4094.items()},
}
PINS[("LedBar", 0)] = {f"a{i}": (f"led{i}-pinP", -16, -24 + 8 * i) for i in range(8)}
PINS[("ResistorDip", 0)] = {f"l{i}": (f"resistor{i}-ePin{2 * i}", -16, -24 + 8 * i) for i in range(8)}
PINS[("ResistorDip", 0)].update(
    {f"r{i}": (f"resistor{i}-ePin{2 * i + 1}", 16, -24 + 8 * i) for i in range(8)})
PINS[("FlipFlopT", 0)] = {"t": ("in0", -16, 0), "clk": ("in3", -16, 8), "q": ("out0", 24, 0),
                          "qn": ("out1", 24, 8)}


def fmt(value):
    return html.escape(str(value), quote=True)


class Pin:
    def __init__(self, ident, x, y):
        self.ident, self.x, self.y = ident, x, y


class Part:
    def __init__(self, kind, ident, x, y, rot):
        self.kind, self.ident, self.x, self.y, self.rot = kind, ident, x, y, rot

    def __getitem__(self, name):
        pin, dx, dy = PINS[(self.kind, self.rot)][name]
        return Pin(f"{self.ident}-{pin}", self.x + dx, self.y + dy)


class Junction:
    def __init__(self, ident, x, y):
        self.ident, self.x, self.y, self.used = ident, x, y, 0

    def pin(self):
        if self.used > 2:
            raise ValueError(f"{self.ident} at {self.x},{self.y} already has three wires")
        self.used += 1
        return Pin(f"{self.ident}-{self.used - 1}", self.x, self.y)


class Sheet:
    def __init__(self):
        self.items, self.wires, self.count = [], [], 0
        self.parts, self.probes, self.junctions = {}, {}, []

    def _next(self, kind):
        self.count += 1
        return f"{kind}-{self.count}"

    def item(self, kind, x, y, rot=0, name=None, extra=None, child="", **props):
        ident = self._next(kind)
        attrs = {"itemtype": "Subcircuit" if kind in ("Uno", "744094") else kind,
                 "CircId": ident, "mainComp": "false", "Show_id": "false",
                 "Show_Val": "false", "Pos": f"{x},{y}", "rotation": rot,
                 "hflip": 1, "vflip": 1, "label": ident, "idLabPos": "-16,-24",
                 "labelrot": 0, "valLabPos": "-16,20", "valLabRot": 0}
        attrs.update(extra or {})
        attrs.update(props)
        body = " ".join(f'{k}="{fmt(v)}"' for k, v in attrs.items())
        if child:
            self.items.append(f"<item {body}>\n{child}\n</item>\n")
        else:
            self.items.append(f"<item {body} />\n")
        part = Part(kind, ident, x, y, rot)
        if name:
            self.parts[name] = part
        return part

    # ---- sources, meters -------------------------------------------------
    def source(self, x, y, name=None, on=False):
        return self.item("Fixed Voltage", x, y, name=name, Voltage="5 V",
                         Out="true" if on else "false")

    def clock(self, x, y, freq="1 Hz", name=None):
        return self.item("Clock", x, y, name=name, Out="false", Running="true",
                         Voltage="5 V", Freq=freq, Always_On="false")

    def probe(self, x, y, name):
        part = self.item("Probe", x, y, rot=-45, ShowVolt="true", Threshold="2.5 V",
                         extra={"Show_Val": "true", "idLabPos": "16,-16", "labelrot": 45,
                                "valLabPos": "16,0", "valLabRot": 45})
        self.probes[name] = (x, y)
        return part

    def ground(self, x, y):
        return self.item("Ground", x, y)

    def rail(self, x, y, volts="5 V", rot=90):
        label = {"valLabPos": "-12,6", "valLabRot": -90} if rot == 90 else {
            "valLabPos": "-18,-6", "valLabRot": 0}
        return self.item("Rail", x, y, rot=rot, Voltage=volts,
                         extra={"Show_Val": "true", "ShowProp": "Voltage", **label})

    # ---- logic -------------------------------------------------------------
    def gate(self, kind, x, y, inverted=False, name=None, high=False, tpd="10 ns"):
        """kind: 'And Gate', 'Or Gate', 'Xor Gate'; inverted gives NAND/NOR."""
        props = dict(LOGIC, initHigh="true" if high else "false", Tpd_ps=tpd)
        return self.item(kind, x, y, name=name, Num_Inputs=2, Invert_Inputs="false",
                         Inverted="true" if inverted else "false", **props)

    def inverter(self, x, y, name=None):
        return self.item("Buffer", x, y, name=name, Invert_Inputs="false",
                         Tristate="false", Inverted="true", **LOGIC)

    def dff(self, x, y, name=None, set_reset=False):
        return self.item("FlipFlopD", x, y, name=name, Trigger="Clock",
                         UseRS="true" if set_reset else "false", **FF)

    def tff(self, x, y, name=None):
        return self.item("FlipFlopT", x, y, name=name, Trigger="Clock", UseRS="false", **FF)

    def display(self, x, y, name=None):
        return self.item("7-Seg BCD", x, y, name=name, Show_Point_Pin="false",
                         Show_Enable_Pin="false")

    # ---- passive, outputs --------------------------------------------------
    def resistor(self, x, y, value, rot=0, name=None, show=True):
        label = "-16,-18" if rot == 0 else "-8,-8"
        return self.item("Resistor", x, y, rot=rot, name=name, Resistance=value,
                         extra={"Show_Val": "true" if show else "false", "ShowProp": "Resistance" if show else "",
                                "valLabPos": label, "valLabRot": 0 if rot == 0 else -90})

    def led(self, x, y, color="Red", name=None):
        return self.item("Led", x, y, name=name, Color=color, Grounded="false",
                         Threshold="1.8 V", MaxCurrent="8 mA", Resistance="0.6 Ω")

    def ledbar(self, x, y, size=8, name=None):
        return self.item("LedBar", x, y, name=name, Color="Red", Size=f"{size} _Leds",
                         Grounded="true", Threshold="1.8 V", MaxCurrent="0.008 A",
                         Resistance="1 Ω")

    def resarray(self, x, y, value, size=8, name=None):
        part = self.item("ResistorDip", x, y, name=name, Resistance=value,
                         Size=f"{size} Resist.", PullUp="false", PuVolt="5 V")
        self.text(x - 24, y - 52, f"{size} \u00d7 {value}", 10)
        return part

    def switch(self, x, y, name=None):
        return self.item("Switch", x, y, name=name, Norm_Close="false", DT="false", Poles=1)

    def push(self, x, y, name=None):
        return self.item("Push", x, y, name=name, Norm_Close="false", DT="false", Poles=1)

    def pot(self, x, y, value="10 kΩ", position="5 kΩ", rot=90, name=None):
        return self.item("Potentiometer", x, y, rot=rot, name=name, Resistance=value,
                         Value_Ohm=position, Slider="true", Scale=1,
                         extra={"Show_Val": "true", "ShowProp": "Resistance",
                                "valLabPos": "15,-20"})

    def comparator(self, x, y, name=None):
        """Op-amp without supply pins, 0..5 V output: behaves as a comparator."""
        return self.item("opAmp", x, y, name=name, Gain=1000, Out_Imped="10 Ω",
                         Power_Pins="false", Switch_Pins="false", Volt_Pos="5 V",
                         Volt_Neg="0 V")

    # ---- modules -------------------------------------------------------------
    def uno(self, x, y, hexfile):
        child = (f'<mainCompProps MainCompId="mega328-109" Package="1- mega328_DIP" '
                 f'Frequency="16 MHz" ForceFreq="true" savePGM="false" '
                 f'Program="{fmt(hexfile)}" Auto_Load="true" saveEepr="true" '
                 f'MainMcu="true" SerialMon="-1" />')
        return self.item("Uno", x, y, name="uno", child=child, Package="2- Logic Symbol", Logic_Symbol="true",
                         extra={"Show_id": "true", "idLabPos": "0,-20", "label": "Arduino Uno"})

    def hc4094(self, x, y):
        return self.item("744094", x, y, name="hc4094", Logic_Symbol="true",
                         extra={"Show_id": "true", "idLabPos": "-8,-16", "label": "74HC4094"})

    # ---- wires and text -------------------------------------------------------
    def junction(self, x, y):
        ident = self._next("Node")
        self.items.append(f'<item itemtype="Node" CircId="{ident}" mainComp="false" '
                          f'Pos="{x},{y}" />\n')
        node = Junction(ident, x, y)
        self.junctions.append(node)
        return node

    def wire(self, start, end, *via):
        """Connect two pins or junctions through the given corner points."""
        a = start.pin() if isinstance(start, Junction) else start
        b = end.pin() if isinstance(end, Junction) else end
        points = [(a.x, a.y), *via, (b.x, b.y)]
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            if x1 != x2 and y1 != y2:
                raise ValueError(f"skewed segment {x1},{y1} -> {x2},{y2} "
                                 f"({a.ident} to {b.ident})")
        flat = ",".join(f"{x},{y}" for x, y in points)
        uid = self._next("Connector")
        self.wires.append(f'<item itemtype="Connector" uid="{uid}" '
                          f'startpinid="{fmt(a.ident)}" endpinid="{fmt(b.ident)}" '
                          f'pointList="{flat}" />\n')

    def text(self, x, y, string, size=10):
        font = "DejaVu Sans" if "\u0305" in string else "Ubuntu"
        self.item("TextComponent", x, y, Margin="2 _px", Border="0 _px", Color="#ffffff",
                  Opacity=0, Font=font, Font_Color="#000000", Font_Size=f"{size} _px",
                  Fixed_Width="false", Text=string)

    def save(self, path):
        loose = [j.ident for j in self.junctions if j.used != 3]
        if loose:
            raise ValueError(f"junctions without exactly three wires: {loose}")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(HEADER + "\n".join(self.items) + "\n" + "\n".join(self.wires)
                         + "\n</circuit>\n")
