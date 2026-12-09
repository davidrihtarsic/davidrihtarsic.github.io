"""Minimal RFB (VNC) client: screenshot and mouse clicks for a local Qt app.

Usage: python3 -I rfb.py PORT ACTION [ACTION ...]
Actions: shot:FILE.ppm  click:X,Y  press:X,Y  release:X,Y  wait:SECONDS
         rclick:X,Y  type:TEXT  key:Return|Escape|Delete  ctrl:CHAR
"""
import socket
import struct
import sys
import time


def recv_exact(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise ConnectionError("server closed the connection")
        data += chunk
    return bytes(data)


def connect(port):
    sock = socket.create_connection(("127.0.0.1", port), timeout=15)
    version = recv_exact(sock, 12)
    sock.sendall(version)
    if version <= b"RFB 003.003\n":
        recv_exact(sock, 4)
    else:
        count = recv_exact(sock, 1)[0]
        recv_exact(sock, count)
        sock.sendall(b"\x01")
        if version >= b"RFB 003.008\n":
            recv_exact(sock, 4)
    sock.sendall(b"\x01")
    width, height = struct.unpack(">HH", recv_exact(sock, 4))
    recv_exact(sock, 16)
    recv_exact(sock, struct.unpack(">I", recv_exact(sock, 4))[0])
    pixel_format = struct.pack(">BBBBHHHBBB3x", 32, 24, 0, 1, 255, 255, 255, 16, 8, 0)
    sock.sendall(struct.pack(">B3x", 0) + pixel_format)
    sock.sendall(struct.pack(">BxHi", 2, 1, 0))
    return sock, width, height


def screenshot(sock, width, height, path):
    frame = bytearray(width * height * 4)
    sock.sendall(struct.pack(">BBHHHH", 3, 0, 0, 0, width, height))
    while True:
        kind = recv_exact(sock, 1)[0]
        if kind == 0:
            _, rects = struct.unpack(">BH", recv_exact(sock, 3))
            for _ in range(rects):
                x, y, w, h, encoding = struct.unpack(">HHHHi", recv_exact(sock, 12))
                if encoding != 0:
                    raise ValueError(f"unexpected encoding {encoding}")
                pixels = recv_exact(sock, w * h * 4)
                for row in range(h):
                    start = ((y + row) * width + x) * 4
                    frame[start:start + w * 4] = pixels[row * w * 4:(row + 1) * w * 4]
            break
        if kind == 3:
            recv_exact(sock, 3)
            recv_exact(sock, struct.unpack(">I", recv_exact(sock, 4))[0])
    rgb = bytearray(width * height * 3)
    rgb[0::3] = frame[2::4]
    rgb[1::3] = frame[1::4]
    rgb[2::3] = frame[0::4]
    with open(path, "wb") as handle:
        handle.write(f"P6\n{width} {height}\n255\n".encode() + rgb)


def pointer(sock, x, y, mask):
    sock.sendall(struct.pack(">BBHH", 5, mask, x, y))
    time.sleep(0.15)


KEYS = {"Return": 0xFF0D, "Escape": 0xFF1B, "Delete": 0xFFFF, "Control": 0xFFE3}


def key(sock, code, down):
    sock.sendall(struct.pack(">BBxxI", 4, down, code))
    time.sleep(0.02)


def tap(sock, code):
    key(sock, code, 1)
    key(sock, code, 0)


def main():
    sock, width, height = connect(int(sys.argv[1]))
    for action in sys.argv[2:]:
        name, _, value = action.partition(":")
        if name == "shot":
            screenshot(sock, width, height, value)
        elif name == "wait":
            time.sleep(float(value))
        elif name == "type":
            for char in value:
                tap(sock, ord(char))
        elif name == "key":
            tap(sock, KEYS[value])
        elif name == "ctrl":
            key(sock, KEYS["Control"], 1)
            tap(sock, ord(value))
            key(sock, KEYS["Control"], 0)
        elif name == "drag":
            x1, y1, x2, y2 = (int(v) for v in value.split(","))
            for x, y, mask in ((x1, y1, 0), (x1, y1, 1), ((x1 + x2) // 2, (y1 + y2) // 2, 1),
                               (x2, y2, 1), (x2, y2, 0)):
                pointer(sock, x, y, mask)
        elif name == "rclick":
            x, y = (int(v) for v in value.split(","))
            for mask in (0, 4, 0):
                pointer(sock, x, y, mask)
        else:
            x, y = (int(v) for v in value.split(","))
            pointer(sock, x, y, 0)
            if name in ("click", "press"):
                pointer(sock, x, y, 1)
            if name in ("click", "release"):
                pointer(sock, x, y, 0)
    sock.close()


if __name__ == "__main__":
    main()
