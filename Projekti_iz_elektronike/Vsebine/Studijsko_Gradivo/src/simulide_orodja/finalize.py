"""Save a built circuit as native .sim2 and check that file by running the scenario on it.

Usage: python3 finalize.py 503 515 ...  (after circuits.py has been importable)
"""
import json
import os
import shutil
import subprocess
import sys

import circuits
import lab
import sim


def runner(plan, work):
    path = os.path.join(work, "plan.json")
    json.dump(plan, open(path, "w"))
    done = subprocess.run(["unshare", "-rn", "python3", "-I", os.path.join(lab.TOOLS, "run.py"), path],
                          capture_output=True, text=True, timeout=400)
    problems = [l for l in done.stdout.splitlines() if "simulide.com" not in l]
    if done.returncode or problems:
        raise SystemExit(done.stdout + done.stderr)


for number in sys.argv[1:]:
    name = next(k for k in circuits.CIRCUITS if k.split("_")[0] == number)
    built = os.path.join(lab.BASE, "lab", name)
    hexfile = os.path.join(lab.BASE, "ino", name, name + ".hex")
    work = os.path.join(lab.BASE, "native", name)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    shutil.copy(os.path.join(built, name + ".sim1"), work)
    if os.path.exists(hexfile):
        shutil.copy(hexfile, work)
    runner({"dir": work, "circuit": os.path.join(work, name + ".sim1"), "steps": [], "convert": name}, work)
    native = open(os.path.join(work, name + ".sim2"), encoding="utf-8").read()
    # Run the scenario on the native file (.sim1 name only so it loads from the command line).
    _, steps, points, _ = circuits.CIRCUITS[name](name)
    marker = sim.Sheet()
    marker.count = 900
    marker.item("TextComponent", -520, -300, Margin="6 _px", Border="0 _px", Color="#ff00ff",
                Opacity=1, Font="Ubuntu", Font_Color="#ff00ff", Font_Size="10 _px",
                Fixed_Width="false", Text="..")
    head, _, tail = native.rpartition("</circuit>")
    test = os.path.join(work, "_test.sim1")
    open(test, "w", encoding="utf-8").write(head + marker.items[0] + "\n</circuit>" + tail)
    runner({"dir": work, "circuit": test, "steps": steps, "points": points}, work)
    png = os.path.join(work, name + ".png")
    lab.render(os.path.join(work, circuits.SHOW[name] + ".svg"), png)
    diff = subprocess.run(["magick", "compare", "-metric", "AE", png, os.path.join(built, name + ".png"),
                           "null:"], capture_output=True, text=True).stderr.strip()
    program = [part.split('"')[1] for part in native.split() if part.startswith("Program=")]
    print(f"{name}: program={program} header={native.splitlines()[0][:40]!r} differing_pixels={diff}")
