"""Build one circuit, run a scenario in SimulIDE and check the probe values."""
import html
import json
import os
import re
import shutil
import subprocess

import sim

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(BASE, "tools")


def source_point(part):
    return [part.x - 22, part.y]


def probe_values(svg_path, probes):
    text = open(svg_path, encoding="utf-8").read()
    labels = []
    for block in re.finditer(r'transform="matrix\(([^)]*)\)"[^<]*?>\s*(<text[^>]*>)([^<]*)</text>', text):
        value = html.unescape(block.group(3)).strip()
        match = re.fullmatch(r"(-?[\d.]+) (m?)V", value)
        if not match:
            continue
        numbers = [float(v) for v in block.group(1).split(",")]
        inner = dict(re.findall(r'\b([xy])="(-?[\d.]+)"', block.group(2)))
        x = numbers[0] * float(inner.get("x", 0)) + numbers[2] * float(inner.get("y", 0)) + numbers[4]
        y = numbers[1] * float(inner.get("x", 0)) + numbers[3] * float(inner.get("y", 0)) + numbers[5]
        volts = float(match.group(1)) / (1000 if match.group(2) else 1)
        labels.append((x - 1600, y - 1200, volts))
    result = {}
    if not labels:
        return result
    for name, (px, py) in probes.items():
        best = min(labels, key=lambda lab: (lab[0] - px - 10) ** 2 + (lab[1] - py) ** 2)
        result[name] = 1 if best[2] > 2.5 else 0
    return result


def render(svg_path, png_path, dpi=220):
    text = open(svg_path, encoding="utf-8").read()
    text = text.replace('<rect x="-1600" y="-1200" width="3200" height="2400"/>', "")
    text = re.sub(r"<g [^<]*?#ff00ff[^<]*?>.*?</g>\n", "", text, flags=re.S)
    clean = svg_path.replace(".svg", "_clean.svg")
    open(clean, "w", encoding="utf-8").write(text)
    subprocess.run(["inkscape", "-D", "-d", str(dpi), "--export-background=white",
                    "--export-background-opacity=1", "-o", png_path, clean],
                   check=True, stderr=subprocess.DEVNULL)
    subprocess.run(["magick", png_path, "-bordercolor", "white", "-border", "16", png_path],
                   check=True)
    return clean


def run(name, sheet, steps, points=None, files=()):
    """Write the circuit, run the steps, return {state: {probe: 0/1}}."""
    work = os.path.join(BASE, "lab", name)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    final = os.path.join(work, name + ".sim1")
    sheet.save(final)
    # A copy with a magenta mark is used to calibrate click positions.
    marked = sim.Sheet()
    marked.count = 900
    marked.item("TextComponent", -520, -300, Margin="6 _px", Border="0 _px", Color="#ff00ff",
                Opacity=1, Font="Ubuntu", Font_Color="#ff00ff", Font_Size="10 _px",
                Fixed_Width="false", Text="..")
    body = open(final, encoding="utf-8").read()
    body = body.replace("\n</circuit>", "\n" + marked.items[0] + "\n</circuit>")
    open(os.path.join(work, "_test.sim1"), "w", encoding="utf-8").write(body)
    for path in files:
        shutil.copy(path, work)
    plan = {"dir": work, "circuit": os.path.join(work, "_test.sim1"), "steps": steps,
            "points": points or {}}
    plan_path = os.path.join(work, "plan.json")
    json.dump(plan, open(plan_path, "w"))
    done = subprocess.run(["unshare", "-rn", "python3", "-I", os.path.join(TOOLS, "run.py"),
                           plan_path], capture_output=True, text=True, timeout=400)
    if done.stdout.strip():
        print(done.stdout.strip())
    if done.returncode:
        raise RuntimeError(done.stderr.strip()[-1500:])
    states = {}
    for step in steps:
        if step[0] == "export":
            states[step[1]] = probe_values(os.path.join(work, step[1] + ".svg"), sheet.probes)
    return states


def figure(name, state):
    work = os.path.join(BASE, "lab", name)
    png = os.path.join(work, name + ".png")
    render(os.path.join(work, state + ".svg"), png)
    return png
