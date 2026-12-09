"""Drive SimulIDE headlessly: load a circuit, click inputs, export SVG states.

Run as:  unshare -rn python3 -I run.py PLAN.json
The private network namespace keeps Qt's unauthenticated VNC server local.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rfb  # noqa: E402

PORT = 5901
SIZE = (1900, 1200)
MARKER = (-520, -300)          # scene position of the magenta calibration mark
# window geometry of simulide-edu-si (SimulIDE 2.0) at the size above
SPLITTER, ZOOM, POWER = (1020, 600), (837, 29), (909, 29)
SAVE_AS = (677, 29)
COMPONENTS = os.path.expanduser("~/.local/share/simulide-edu-si/components")


def find_marker(sock, work):
    path = os.path.join(work, "cal.ppm")
    rfb.screenshot(sock, *SIZE, path)
    with open(path, "rb") as handle:
        data = handle.read()
    pixels = data[data.index(b"255\n") + 4:]
    width = SIZE[0]
    start = 0
    while True:
        hit = pixels.find(b"\xff\x00\xff", start)
        if hit < 0:
            raise RuntimeError("calibration mark not visible")
        if hit % 3 == 0:
            index = hit // 3
            return index % width, index // width
        start = hit + 1


def click(sock, x, y, hold=0.0):
    rfb.pointer(sock, x, y, 0)
    rfb.pointer(sock, x, y, 1)
    time.sleep(hold)
    rfb.pointer(sock, x, y, 0)


def export(sock, work, name):
    x, y = 450, 760                                # empty corner of the canvas
    for mask in (0, 4, 0):
        rfb.pointer(sock, x, y, mask)
    time.sleep(0.8)
    click(sock, x + 150, y + 168)
    time.sleep(1.5)
    for char in name + ".svg":
        rfb.tap(sock, ord(char))
    rfb.tap(sock, rfb.KEYS["Return"])
    target = os.path.join(work, name + ".svg")
    for _ in range(40):
        time.sleep(0.25)
        if os.path.exists(target) and os.path.getsize(target) > 0:
            time.sleep(0.5)
            return
    rfb.screenshot(sock, *SIZE, os.path.join(work, "fail.ppm"))
    raise RuntimeError(f"export of {name} failed")


def save_as(sock, work, name):
    """Let the program itself write the circuit in its native .sim2 format."""
    click(sock, *SAVE_AS)
    time.sleep(1.5)
    for char in name + ".sim2":
        rfb.tap(sock, ord(char))
    rfb.tap(sock, rfb.KEYS["Return"])
    target = os.path.join(work, name + ".sim2")
    for _ in range(40):
        time.sleep(0.25)
        if os.path.exists(target) and os.path.getsize(target) > 0:
            time.sleep(0.5)
            return
    rfb.screenshot(sock, *SIZE, os.path.join(work, "fail.ppm"))
    raise RuntimeError(f"saving {name}.sim2 failed")


def main():
    with open(sys.argv[1], encoding="utf-8") as handle:
        plan = json.load(handle)
    work = plan["dir"]
    subprocess.run(["ip", "link", "set", "lo", "up"], check=True)
    home = os.path.join(work, "home")
    config = os.path.join(home, ".local/share/simulide-edu-si")
    shutil.rmtree(home, ignore_errors=True)
    os.makedirs(config)
    with open(os.path.join(config, "simulide.ini"), "w") as handle:
        handle.write("[Circuit]\nshowScroll=false\nhideGrid=true\n")
    os.makedirs(os.path.join(config, "components"))
    shutil.copy(os.path.join(COMPONENTS, "components.txt"), os.path.join(config, "components"))
    for part in ("Arduino", "AVR", "74"):          # sets are scanned in ~/components
        shutil.copytree(os.path.join(COMPONENTS, part), os.path.join(home, "components"),
                        dirs_exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("XDG_")}
    env.update(HOME=home, QT_QPA_PLATFORM=f"vnc:size={SIZE[0]}x{SIZE[1]}:port={PORT}")
    log_path = os.path.join(work, "simulide.log")
    with open(log_path, "w") as log:
        app = subprocess.Popen(["simulide-edu-si", plan["circuit"]], env=env, stdout=log,
                               stderr=subprocess.STDOUT, cwd=work)
    try:
        for _ in range(80):
            time.sleep(0.5)
            with open(log_path, errors="replace") as handle:
                if "Circuit Loaded" in handle.read():
                    break
        else:
            raise RuntimeError("circuit did not load")
        time.sleep(2)
        sock, _, _ = rfb.connect(PORT)
        if "convert" in plan:
            save_as(sock, work, plan["convert"])
            return
        for mask, x in ((0, SPLITTER[0]), (1, SPLITTER[0]), (1, 1500), (1, 1880), (0, 1880)):
            rfb.pointer(sock, x, SPLITTER[1], mask)
        time.sleep(0.5)
        click(sock, *ZOOM)                         # zoom 1:1
        time.sleep(1)
        mx, my = find_marker(sock, work)
        offset = (mx - MARKER[0], my - MARKER[1])
        for step in plan["steps"]:
            action, args = step[0], step[1:]
            if action == "start":
                click(sock, *POWER)
                time.sleep(1.5)
            elif action == "wait":
                time.sleep(args[0])
            elif action == "click":
                x, y = plan["points"][args[0]]
                click(sock, offset[0] + x, offset[1] + y, 0.1)
                time.sleep(0.7)
            elif action == "hold":
                x, y = plan["points"][args[0]]
                click(sock, offset[0] + x, offset[1] + y, args[1])
                time.sleep(0.7)
            elif action == "down":
                x, y = plan["points"][args[0]]
                rfb.pointer(sock, offset[0] + x, offset[1] + y, 0)
                rfb.pointer(sock, offset[0] + x, offset[1] + y, 1)
                time.sleep(0.7)
            elif action == "up":
                x, y = plan["points"][args[0]]
                rfb.pointer(sock, offset[0] + x, offset[1] + y, 0)
                time.sleep(0.7)
            elif action == "drag":
                (x1, y1), (x2, y2) = (plan["points"][a] for a in args)
                x1, y1, x2, y2 = x1 + offset[0], y1 + offset[1], x2 + offset[0], y2 + offset[1]
                for x, y, mask in ((x1, y1, 0), (x1, y1, 1), (x1, (y1 + y2) // 2, 1),
                                   (x2, y2, 1), (x2, y2, 0)):
                    rfb.pointer(sock, x, y, mask)
                time.sleep(0.8)
            elif action == "export":
                export(sock, work, args[0])
            elif action == "rclick":
                for mask in (0, 4, 0):
                    rfb.pointer(sock, args[0], args[1], mask)
                time.sleep(1)
            elif action == "shot":
                rfb.screenshot(sock, *SIZE, os.path.join(work, args[0] + ".ppm"))
        sock.close()
    finally:
        app.terminate()
        try:
            app.wait(timeout=5)
        except subprocess.TimeoutExpired:
            app.kill()
    with open(log_path, errors="replace") as handle:
        problems = [line.strip() for line in handle if re.search(r"ERROR|null (start|end)pin", line)]
    if problems:
        print("\n".join(problems[:10]))


if __name__ == "__main__":
    main()
