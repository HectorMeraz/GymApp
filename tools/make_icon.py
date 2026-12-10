"""Draw the Mi Rutina app icon (dumbbell inside a 3/4 progress ring) as PNGs.

Pure Python (no Pillow): shapes are signed distance functions, antialiased by
coverage = clamp(0.5 - distance_in_pixels). Usage: python make_icon.py OUT_DIR
"""
import math, os, struct, sys, zlib

BG = (0x11, 0x12, 0x16)      # --hero, the dark panel
TRACK = (0x2a, 0x2b, 0x31)   # ring track, a step lighter than the panel
LIME = (0xc4, 0xef, 0x52)    # --ac
INK = (0xf4, 0xf4, 0xf5)     # dark-mode ink

def seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1)
    t = max(0.0, min(1.0, t))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

def render(n):
    c, R, W = n / 2, 0.335 * n, 0.078 * n          # ring centre, radius, stroke
    u = 0.0205 * n                                  # one unit of the app's 24-unit icon grid
    sw = 2.5 * u                                    # dumbbell stroke
    ox, oy = c - 12 * u, c - 12 * u
    bars = [(2.5, 10, 2.5, 14), (6, 6.5, 6, 17.5), (18, 6.5, 18, 17.5), (21.5, 10, 21.5, 14), (6, 12, 18, 12)]
    bars = [(ox + a * u, oy + b * u, ox + cc * u, oy + d * u) for a, b, cc, d in bars]
    top = (c, c - R)                                # arc runs clockwise from the top...
    left = (c - R, c)                               # ...three quarters round to the left
    rows = bytearray()
    for y in range(n):
        rows.append(0)
        py = y + 0.5
        for x in range(n):
            px = x + 0.5
            col = list(BG)
            dx, dy = px - c, py - c
            r = math.hypot(dx, dy)
            ring = abs(r - R) - W / 2
            th = math.degrees(math.atan2(dy, dx))
            if -90 <= th <= 180:
                arc = ring
            else:
                arc = min(math.hypot(px - top[0], py - top[1]), math.hypot(px - left[0], py - left[1])) - W / 2
            db = min(seg(px, py, *b) for b in bars) - sw / 2
            for d, rgb in ((ring, TRACK), (arc, LIME), (db, INK)):
                a = max(0.0, min(1.0, 0.5 - d))
                if a:
                    col = [col[i] + (rgb[i] - col[i]) * a for i in range(3)]
            rows += bytes(int(round(v)) for v in col)
    def chunk(t, data):
        return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', n, n, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows), 9)) + chunk(b'IEND', b''))

if __name__ == '__main__':
    out = sys.argv[1]
    for name, n in (('apple-touch-icon.png', 180), ('icon-192.png', 192), ('icon-512.png', 512)):
        with open(os.path.join(out, name), 'wb') as f:
            f.write(render(n))
        print(name, n)
