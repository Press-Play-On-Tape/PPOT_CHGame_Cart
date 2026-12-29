"""A small kit for the covers' look: flat toon shapes with black outlines and
dithered shading, and chunky lettering, always at one size. 128 x 128, in
indexes of a palette of at most 11 colours and the menu's own four."""
import numpy as np
from PIL import Image, ImageDraw

SIZE = 128
Y, X = np.mgrid[0:SIZE, 0:SIZE] + 0.5
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16
DITHER = np.tile(BAYER, (32, 32))

BASE = {"black": "000000", "cream": "FFF4D6", "red": "D62020", "neon": "FF00FF",      # free: the menu's
        "indigo": "180C31", "plum": "5A1C5A", "violet": "8C4DFF", "lav": "BDA6EF", "mint": "39FFCE",
        "ice": "DEFFF7", "pink": "FF2C73", "orange": "FF8A18", "gold": "FFCF18"}


# ---- shapes: masks, drawn 8x and thresholded so their edges stay crisp ----

def _mask(draw):
    im = Image.new("L", (SIZE * 8, SIZE * 8))
    draw(ImageDraw.Draw(im))
    return np.asarray(im.resize((SIZE, SIZE), Image.BOX)) >= 128


def poly(*pts):
    return _mask(lambda d: d.polygon([(x * 8, y * 8) for x, y in pts], fill=255))


def ell(cx, cy, rx, ry=None, deg=0):
    ry = rx if ry is None else ry
    a = np.radians(np.arange(0, 360, 3))
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    x, y = rx * np.cos(a), ry * np.sin(a)
    return poly(*zip(cx + x * c - y * s, cy + x * s + y * c))


def rrect(x0, y0, x1, y1, r=0):
    return _mask(lambda d: d.rounded_rectangle((x0 * 8, y0 * 8, x1 * 8 - 1, y1 * 8 - 1), r * 8, fill=255))


def line(x0, y0, x1, y1, w):
    n = np.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / n * w / 2, (x1 - x0) / n * w / 2
    return poly((x0 + px, y0 + py), (x1 + px, y1 + py), (x1 - px, y1 - py), (x0 - px, y0 - py))


def turned(pts, cx, cy, deg, scale=1):
    """Points about (0, 0), turned clockwise and moved to (cx, cy)."""
    c, s = np.cos(np.radians(deg)) * scale, np.sin(np.radians(deg)) * scale
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def shift(m, dx, dy):
    out = np.zeros_like(m)
    out[max(dy, 0):SIZE + min(dy, 0), max(dx, 0):SIZE + min(dx, 0)] = \
        m[max(-dy, 0):SIZE + min(-dy, 0), max(-dx, 0):SIZE + min(-dx, 0)]
    return out


def grow(m):
    return m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)


# ---- light: fields from 0 (dark) to 1 (light) ----

def across(x0, y0, x1, y1):
    """0 at the first point, 1 at the second."""
    dx, dy = x1 - x0, y1 - y0
    return np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1)


def ball(cx, cy, r, ry=None):
    nx, ny = (X - cx) / r, (Y - cy) / (ry or r)
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    return np.clip(-0.5 * nx - 0.55 * ny + 0.67 * nz, 0, 1)


class Picture:

    def __init__(self, bg="indigo", **own):
        colours = {**BASE, **own}
        self.names = list(colours)
        self.rgb = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in colours.values()], np.uint8)
        self.px = np.full((SIZE, SIZE), self.names.index(bg))

    def flat(self, m, colour):
        self.px[m] = self.names.index(colour)

    def shade(self, m, ramp, light, soft=0.5):
        """Fills m with ramp (dark to light) by light; neighbouring tones are
        dithered over `soft` of each band."""
        v = np.clip(light, 0, 0.999) * len(ramp)
        i = v.astype(int)
        i = np.clip(i + ((v - i - (1 - soft)) / max(soft, 1e-6) > DITHER), 0, len(ramp) - 1)
        self.px[m] = np.array([self.names.index(c) for c in ramp])[i][m]

    def obj(self, m, ramp, light=None, soft=0.5, depth=0, side="plum", outline="black"):
        """A toon object: outline, an edge `depth` below it, then its face."""
        body = m.copy()
        for k in range(1, depth + 1):
            body |= shift(m, 0, k)
        if outline:
            self.flat(grow(body), outline)
        self.flat(body, side)
        if isinstance(ramp, str):
            self.flat(m, ramp)
        else:
            self.shade(m, ramp, light, soft)

    def shadow(self, m, colour="black"):
        self.flat(m & (DITHER < 0.55), colour)

    def spark(self, x, y, n=2, colour="cream"):
        for k in range(-n, n + 1):
            for a, b in ((x + k, y), (x, y + k)):
                if 0 <= a < SIZE and 0 <= b < SIZE:
                    self.px[b, a] = self.names.index(colour)

    def image(self):
        return Image.fromarray(self.rgb[self.px])


# ---- lettering ----

H = 15          # the letters' height; upright strokes are 4 wide, level ones 3


def _letters():
    def cut(g, corners):
        w = g.shape[1]
        for c in corners:
            for i, j in ((0, 0), (0, 1), (1, 0)):
                g[i if c in "ab" else H - 1 - i, j if c in "ac" else w - 1 - j] = False       # a b / c d
        return g

    def bars(parts, corners="", w=10):
        g = np.zeros((H, w), bool)
        boxes = {"L": (0, H, 0, 4), "R": (0, H, w - 4, w), "T": (0, 3, 0, w), "M": (6, 9, 0, w), "B": (12, H, 0, w),
                 "l": (0, 8, 0, 4), "r": (0, 8, w - 4, w), "k": (7, H, 0, 4), "q": (7, H, w - 4, w),
                 "t": (0, 5, w - 4, w), "b": (10, H, w - 4, w), "C": (0, H, w // 2 - 2, w // 2 + 2),
                 "m": (6, 9, 0, w - 2), "g": (7, 10, 5, w), "j": (9, H, 0, 4), "s": (0, 5, 0, 4), "u": (10, H, 0, 4)}
        for p in parts:
            y0, y1, x0, x1 = boxes[p]
            g[y0:y1, x0:x1] = True
        return cut(g, corners)

    def slant(g, x0, x1, y0=0, y1=H, w=4):
        for y in range(y0, y1):
            x = int(round(x0 + (x1 - x0) * (y - y0) / max(y1 - y0 - 1, 1)))
            g[y, max(x, 0):x + w] = True
        return g

    def notch(g):                                    # the waist of B, R, 3, 8
        g[7, -1] = False
        return g

    f = {"A": bars("LRTM", "ab"), "B": notch(bars("LRTMB", "bd")), "C": bars("LTBtb", "abcd"), "D": bars("LRTB", "bd"),
         "E": bars("LTmB"), "F": bars("LTm"), "G": bars("LTBtqg", "abcd"), "H": bars("LRM"), "I": bars("L", w=4),
         "J": bars("RBj", "cd"), "L": bars("LB"), "O": bars("LRTB", "abcd"), "P": bars("LTMr", "bd"),
         "S": bars("TMBlqtu", "abcd"), "T": bars("TC"), "U": bars("LRB", "cd"), "-": bars("M", w=7),
         "0": bars("LRTB", "abcd"), "2": bars("TMBrks", "ab"), "3": notch(bars("TMBRsu", "bd")), "4": bars("lMR"),
         "5": bars("TMBlqu", "cd"), "6": bars("LTMBq", "acd"), "7": bars("TR", "b"), "8": notch(bars("LRTMB", "abcd")),
         "9": bars("lRTMBu", "abd"), "1": bars("L", w=4)}
    p = bars("LTMr", "b")
    p[8, -1] = False
    f["P"] = p
    f["R"] = notch(bars("LRTM", "b"))
    f["K"] = slant(slant(bars("L"), 6, 3, 0, 8), 3, 6, 7, H)
    f["N"] = slant(bars("LR", w=11), 1, 6, 1, H - 2)
    m = bars("LR", w=14)
    f["M"] = slant(slant(m, 1, 5, 0, 9), 9, 5, 0, 9)
    f["W"] = f["M"][::-1].copy()
    f["V"] = slant(slant(bars("lr"), 0, 3, 7), 6, 3, 7)
    f["X"] = slant(slant(bars(""), 0, 6), 6, 0)
    f["Y"] = slant(slant(bars("C"), 0, 3, 0, 8), 6, 3, 0, 8)
    f["Y"][:4, 4:6] = False
    f["Z"] = slant(bars("TB"), 6, 0, 2, H - 2)
    q = bars("LRTB", "abcd")
    f["Q"] = slant(q, 4, 7, 9, H)
    f["&"] = np.array([[c == "#" for c in r] for r in (
        "..#####.....", ".#######....", ".###.###....", ".###.###....", ".###.###....", "..#####.....", "..####......",
        ".######.###.", "###.###.###.", "###..######.", "###...####..", "###...####..", "###########.", ".######.####",
        "..####...###")])
    f["'"] = np.pad(np.ones((5, 3), bool), ((0, H - 5), (0, 0)))
    f["!"] = bars("L", w=4)
    f["!"][9:12] = False
    f["."] = np.pad(np.ones((4, 4), bool), ((H - 4, 0), (0, 0)))
    return f


LETTERS = _letters()


def word(text):
    """The word's mask, H high."""
    out = np.zeros((H, 0), bool)
    for k, c in enumerate(text.upper()):
        if c == " ":
            out = np.pad(out, ((0, 0), (0, 4)))
            continue
        if c not in LETTERS:
            raise SystemExit(f"covers: no letter {c!r} in scripts/coverkit.py, for {text!r}")
        out = np.hstack([np.pad(out, ((0, 0), (0, 2))) if out.shape[1] else out, LETTERS[c]])
    return out


def wrap(text, width=112):
    lines = []
    for w in text.split():
        if lines and word(lines[-1] + " " + w).shape[1] <= width:
            lines[-1] += " " + w
        else:
            lines.append(w)
    return lines


def lettering(pic, text, y, side="pink", under="plum", top="ice", frame=True):
    """text in lines from row y: ice to mint to violet, a deep edge, an
    outline and the neon frame. The row below it all."""
    lines = wrap(text)
    faces = []
    for k, t in enumerate(lines):
        m = word(t)
        full = np.zeros((SIZE, SIZE), bool)
        x, y0 = (SIZE - m.shape[1] - 2) // 2, y + k * (H + 6)
        full[y0:y0 + H, x:x + m.shape[1]] = m
        faces.append((full, y0, x, x + m.shape[1]))
    bottom = faces[-1][1] + H + 3
    if frame:
        x0, x1 = min(f[2] for f in faces) - 6, max(f[3] for f in faces) + 8
        x0, x1, y0, y1 = max(x0, 2), min(x1, 126), y - 6, bottom + 4
        def oct_(i):
            a, b, c, d, k = x0 + i, y0 + i, x1 - i, y1 - i, 6 - i * 0.6
            return poly((a + k, b), (c - k, b), (c, b + k), (c, d - k), (c - k, d), (a + k, d), (a, d - k), (a, b + k))
        pic.flat(grow(oct_(0)), "black")
        pic.flat(oct_(0), "neon")
        pic.flat(oct_(2), "black")
        pic.flat(oct_(3), "indigo")
        bottom = y1 + 1
    for m, y0, _, _ in faces:
        deep = m.copy()
        right = np.zeros_like(m)
        for k in (1, 2, 3):
            deep |= shift(m, min(k, 2), k)
            right |= shift(m, min(k, 2), k - 1)
        pic.flat(grow(deep | right), "black")
        pic.flat(deep | right, side)
        low = (shift(m, 0, 1) | shift(m, 0, 2) | shift(m, 1, 3) | shift(m, 0, 3))
        pic.flat(low & (deep | right), under)
        pic.shade(m, ["violet", "mint", top], across(0, y0 + H + 1, 0, y0 - 1), 0.75)
    return bottom
