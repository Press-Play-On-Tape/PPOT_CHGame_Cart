"""The cart's cover and its folders' covers, in the neon toon style of
Bateske's CHBalls and CHGame Casino carts: original art, drawn here with
coverkit.py. The cart's cover has art/PPOT_Logo.png, the logo of the games'
splash screen. make_cart.py uses them and saves them in art/covers/.

A folder without a scene in SCENES gets the logo.
"""
import pathlib

import numpy as np
from PIL import Image

import boxart
from coverkit import (DITHER, SIZE, X, Y, Picture, across, ball, ell, grow, lettering, line, poly, rrect, shift,
                      turned)

LOGO = pathlib.Path(__file__).resolve().parent.parent / "art" / "PPOT_Logo.png"


def dusk(pic, horizon, top=20):
    """The night: indigo, glowing plum toward the horizon."""
    pic.shade(Y < horizon, ["indigo", "plum"], across(0, top, 0, horizon + 25), 1)


def rays(pic, cx, cy, n=12, reach=90):
    a = np.arctan2(Y - cy, X - cx) * n / np.pi
    d = np.hypot(X - cx, Y - cy) / reach
    pic.flat((np.floor(a) % 2 == 0) & (DITHER > d * d), "plum")


# ---- the scenes: each draws below row 32 (or 53 under a name of two lines) ----

def adventure(name):
    p = Picture(brown="AD5129", dark="5A2410")
    dusk(p, 100)
    # the moon, and a castle on the hill, far off
    p.obj(ell(17, 50, 10), ["gold", "cream"], ball(17, 50, 10), outline=None)
    castle = rrect(86, 60, 120, 100) | rrect(82, 54, 92, 100) | rrect(112, 56, 122, 100) | rrect(96, 44, 108, 100)
    for x0, y0, x1 in ((82, 51, 92), (112, 53, 122), (96, 41, 108)):
        for x in np.linspace(x0, x1 - 2.6, 3):
            castle |= rrect(x, y0, x + 2.6, y0 + 4)
    p.flat(castle, "black")
    p.flat(rrect(101, 49, 103, 53) | rrect(86, 58, 88, 61), "gold")
    ground = Y > 92 + 5 * np.sin(X / 22)
    p.flat(grow(ground), "black")
    p.shade(ground, ["indigo", "plum", "violet"], across(0, 130, 0, 82), 0.8)
    # the sword, behind the shield, its hilt showing
    at = lambda *pts: poly(*turned(pts, 40, 88, 33))
    p.obj(at((-5, -36), (5, -36), (5, 12), (-5, 12)), "lav")
    p.flat(at((-5, -36), (0, -36), (0, 12), (-5, 12)), "ice")
    p.obj(at((-2.6, -50), (2.6, -50), (2.6, -36), (-2.6, -36)), ["plum", "pink"], across(74, 60, 62, 46))
    p.obj(at((-12, -39), (12, -39), (12, -34), (-12, -34)), ["orange", "gold", "cream"], across(76, 62, 54, 46))
    p.obj(ell(*turned([(0, -51)], 40, 88, 33)[0], 4), ["orange", "gold", "cream"], ball(*turned([(0, -51)], 40, 88, 33)[0], 4), 0.3)
    # the chest
    cx = 92
    p.shadow(ell(cx, 120, 34, 6))
    box = rrect(cx - 27, 92, cx + 27, 118, 2)
    p.obj(box, ["dark", "brown", "orange"], across(cx + 30, 128, cx - 20, 88))
    lid = (ell(cx, 80, 28, 15) & (Y < 80)) | rrect(cx - 28, 78, cx + 28, 82)
    p.obj(lid, ["dark", "brown", "orange"], across(cx + 30, 92, cx - 14, 62))
    heap = ell(cx, 93, 24, 7) & (Y < 94)
    p.flat(rrect(cx - 27, 83, cx + 27, 94), "black")
    p.obj(heap, "gold")
    for k, (x, y) in enumerate(((-20, 91), (-13, 88), (-5, 90), (2, 86), (10, 89), (18, 90), (-9, 84), (8, 85))):
        p.obj(ell(cx + x, y, 3.6, 3), ["orange", "gold", "cream"], ball(cx + x, y, 4, 3.4), 0.2)
    p.flat(rrect(cx - 28, 94, cx + 28, 95), "black")
    p.obj(rrect(cx - 28, 95, cx + 28, 99), ["orange", "gold"], across(cx + 28, 0, cx - 28, 0), outline=None)
    for x in (cx - 24, cx + 19):
        p.obj(rrect(x, 95, x + 5, 118), ["orange", "gold"], across(x + 5, 118, x, 100))
        p.obj(rrect(x, 66 + (3 if x < cx else 3), x + 5, 82), ["orange", "gold"], across(x + 5, 82, x, 70))
    p.obj(rrect(cx - 5, 94, cx + 5, 106, 2), ["orange", "gold", "cream"], across(cx + 5, 106, cx - 5, 92))
    p.flat(ell(cx, 99, 1.8) | rrect(cx - 1, 99, cx + 1, 104), "black")
    # the shield
    sx, sy = 36, 92
    def heater(s):
        t = np.linspace(0, 1, 16)
        side = [(26 * np.cos(a * 1.45) ** 0.9, -8 + 39 * np.sin(a * np.pi / 2)) for a in t]
        pts = [(-26, -24), (0, -28), (26, -24)] + side + [(0, 32)] + [(-x, y) for x, y in side[::-1]]
        return poly(*[(sx + x * s, sy + y * s) for x, y in pts])
    p.obj(heater(1), ["orange", "gold", "cream"], across(sx + 26, sy + 30, sx - 24, sy - 34), depth=2)
    p.obj(heater(0.8), ["plum", "pink"], across(sx + 30, sy + 26, sx - 8, sy - 20))
    star = [(r * np.sin(k * np.pi / 5), -r * np.cos(k * np.pi / 5)) for k in range(10) for r in [14 if k % 2 == 0 else 6]]
    p.obj(poly(*turned(star, sx, sy - 1, 0)), ["gold", "cream"], across(sx + 10, sy + 12, sx - 8, sy - 12))
    p.spark(17, 72, 2)
    return p


def game_and_watch(name):
    p = Picture(lcd="A5B58C", ghost="8C9A73")
    rays(p, 64, 92, 14, 80)
    p.shadow(ell(66, 122, 56, 5), "black")
    p.obj(rrect(7, 59, 121, 117, 8), ["orange", "gold", "cream"], across(110, 125, 20, 50), depth=5, side="orange")
    p.obj(rrect(12, 64, 116, 112, 4), ["plum", "pink"], across(120, 120, 40, 60))
    p.obj(rrect(33, 67, 95, 107, 2), ["violet", "lav", "ice"], across(95, 108, 33, 66))
    p.obj(rrect(37, 71, 91, 103, 1), "lcd")
    # the screen: shapes that are lit are black, the rest show faintly
    def man(x, y, arm):
        m = ell(x, y - 9, 3.2) | rrect(x - 2, y - 7, x + 2.5, y + 1, 1)
        m |= line(x, y, x - 4, y + 6, 2.2) | line(x, y, x + 4, y + 6, 2.2)
        return m | line(x, y - 5, x + 7 * arm, y - 8, 2) | line(x, y - 5, x - 5 * arm, y - 1, 2)
    p.flat(rrect(38, 100, 90, 101), "black")
    p.flat(man(49, 93, 1) | man(80, 93, 1) | ell(49, 80, 2.2) | ell(74, 76, 2.2), "ghost")
    p.flat(man(64, 93, 1), "black")
    p.flat(rrect(69, 82, 77, 84) | rrect(70, 84, 76, 86), "black")
    for x, y in ((73, 78), (62, 74), (52, 75), (84, 82)):
        p.flat(ell(x, y, 2.3), "black")
    for x, y in ((22, 78), (22, 96), (106, 78), (106, 96)):
        p.obj(ell(x, y, 7, 6), ["orange", "gold", "cream"], ball(x, y, 7.5, 6.5), 0.4, depth=2,
              side="orange")
    p.spark(15, 63, 2)
    return p


def racing(name):
    p = Picture(blue="4224A5")
    hz = 74
    dusk(p, hz, 26)
    sun = ell(64, 76, 38)
    for y, h in ((55, 1), (61, 2), (68, 3)):
        sun &= ~((Y > y) & (Y < y + h))
    p.shade(sun & (Y < hz), ["pink", "orange", "gold", "cream"], across(0, 78, 0, 36), 0.8)
    for pts in ([(0, 62), (9, 54), (16, 63), (20, 60), (30, 74), (0, 74)], [(128, 58), (119, 53), (112, 63), (108, 61), (98, 74), (128, 74)]):
        p.flat(grow(poly(*pts)), "black")
        p.flat(poly(*pts), "indigo")
        p.flat(poly(*pts) & ~shift(poly(*pts), 1, 1), "violet")
    land = Y > hz
    z = 1 / np.maximum(Y - hz + 2, 0.5)
    p.flat(land, "indigo")
    lane = (X - 64) * z
    p.flat(land & ((np.abs(lane * 1.3 % 1) < 0.09) | (np.floor(150 * z) % 2 == 0) & (np.floor(150 * z) != np.floor(150 / np.maximum(Y - hz + 3, .5)))), "violet")
    road = land & (np.abs(lane) < 1.02)
    stripe = np.floor(260 * z) % 2 == 0
    p.flat(land & (np.abs(lane) < 1.22), "pink")
    p.flat(land & (np.abs(lane) < 1.22) & stripe, "cream")
    p.shade(road, ["black", "plum"], across(0, 70, 0, 175), 1)
    p.flat(road & (np.abs(lane) < 0.03) & stripe, "cream")
    p.flat((Y > hz - 1) & (Y < hz + 1), "mint")
    # the car, from behind
    p.shadow(ell(64, 120, 46, 6), "black")
    for x in (24, 86):
        p.obj(rrect(x, 100, x + 18, 122, 4), "black", outline="plum")
        for y in (106, 111, 116):
            p.flat(rrect(x + 2, y, x + 16, y + 1), "plum")
    cabin = poly((43, 72), (85, 72), (97, 97), (31, 97))
    p.obj(cabin, ["pink", "orange"], across(0, 96, 0, 66))
    p.obj(poly((46, 76), (82, 76), (89, 90), (39, 90)), ["blue", "violet", "mint", "ice"], across(92, 92, 44, 74))
    body = poly((28, 94), (100, 94), (108, 101), (106, 114), (22, 114), (20, 101))
    p.obj(body, ["plum", "pink", "orange"], across(0, 122, 0, 86), depth=2)
    p.obj(rrect(32, 99, 96, 107, 2), "black", outline=None)
    for x in (33, 83):
        p.obj(rrect(x, 100, x + 12, 106, 1), ["red", "orange", "gold"], ball(x + 6, 103, 8, 4), outline=None)
    p.obj(rrect(54, 100, 74, 107, 1), "cream", outline=None)
    for x, w in ((56, 2), (60, 4), (66, 1), (69, 3)):
        p.flat(rrect(x, 102, x + w, 105), "black")
    for x in (40, 82):
        p.obj(ell(x + 3, 114, 3.5, 2.5), "lav")
        p.flat(ell(x + 3, 114, 2, 1.3), "black")
    for x in (36, 88):
        p.obj(rrect(x, 91, x + 4, 97), "plum")
    p.obj(rrect(20, 88, 108, 93, 2), ["pink", "orange", "gold"], across(0, 95, 0, 86), depth=1)
    return p


def table_top(name):
    p = Picture(felt="107939", green="29B652")
    dusk(p, 78, 30)
    table = Y > 76
    p.flat((Y > 75), "black")
    p.shade(table, ["felt", "green"], across(0, 140, 40, 72), 1)
    p.flat((Y > 76) & (Y < 80), "orange")
    p.flat((Y > 80) & (Y < 81), "black")
    # three cards, fanned
    def card(cx, cy, deg, pip, colour):
        at = lambda pts, s=1: turned([(x * s, y * s) for x, y in pts], cx, cy, deg)
        w, h = 17, 25
        outer = poly(*at([(-w + 2, -h), (w - 2, -h), (w, -h + 2), (w, h - 2), (w - 2, h), (-w + 2, h), (-w, h - 2), (-w, -h + 2)]))
        p.obj(outer, ["lav", "cream"], across(cx + 30, cy + 40, cx - 6, cy - 10), 0.5)
        def heart(s, x0, y0, flip=1):
            t = np.linspace(0, 2 * np.pi, 60)
            return [(x0 + s * np.sin(a) ** 3, y0 - flip * s * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16)
                    for a in t]
        def draw(s, x0, y0):
            if pip == "heart":
                return poly(*at(heart(s, x0, y0)))
            if pip == "diamond":
                return poly(*at([(x0, y0 - s * 1.2), (x0 + s * .85, y0), (x0, y0 + s * 1.2), (x0 - s * .85, y0)]))
            stem = [(x0 - s * .45, y0 + s * 1.15), (x0, y0 + s * .2), (x0 + s * .45, y0 + s * 1.15)]
            return poly(*at(heart(s, x0, y0, -1))) | poly(*at(stem))
        p.flat(draw(9.5, 0, 1), colour)
        p.flat(draw(3, -12, -11), colour)
        a = [[(-15, -15), (-13, -22), (-11, -22), (-9, -15), (-11, -15), (-12, -20), (-13, -15)], [(-13.5, -18.6), (-10.5, -18.6), (-10.5, -17), (-13.5, -17)]]
        for q in a:
            p.flat(poly(*at(q)), colour)
    p.shadow(ell(50, 108, 42, 9))
    card(28, 80, -24, "diamond", "red")
    card(48, 72, -6, "heart", "red")
    card(68, 72, 12, "spade", "black")
    # a die, corner on
    def die(cx, cy, s, faces, ramps):
        top, left, right = faces
        ax, bx, up = (s, s * .42), (-s, s * .42), s * 1.12
        o = np.array([cx, cy])
        A, B = np.array(ax), np.array(bx)
        U = np.array([0, up])
        quads = {"top": (o - A - B, A, B), "left": (o - A, A, U), "right": (o - B + A + B - A + B - B, B * 0, U)}
        t = [o - A - B, o - B, o, o - A]
        t = [o + (0, -s * .84), o + (s, -s * .42), o, o + (-s, -s * .42)]
        l = [o + (-s, -s * .42), o, o + U, o + (-s, up - s * .42)]
        r = [o, o + (s, -s * .42), o + (s, up - s * .42), o + U]
        whole = poly(*t) | poly(*l) | poly(*r)
        p.shadow(ell(cx + 4, cy + up - 2, s * 1.35, s * .45))
        p.flat(grow(grow(whole)), "black")
        for q, ramp, n in ((t, ramps[0], top), (l, ramps[1], left), (r, ramps[2], right)):
            q = [np.array(v, float) for v in q]
            p.shade(poly(*q), ramp, across(cx + s, cy + s, cx - s * .6, cy - s * .8), 0.6)
            spots = {1: [(.5, .5)], 2: [(.27, .27), (.73, .73)], 3: [(.24, .24), (.5, .5), (.76, .76)],
                     5: [(.25, .25), (.75, .25), (.5, .5), (.25, .75), (.75, .75)]}[n]
            for u, v in spots:
                e, f = q[1] - q[0], q[3] - q[0]
                c = q[0] + e * u + f * v
                th = np.linspace(0, 2 * np.pi, 24)
                p.flat(poly(*[tuple(c + e * .115 * np.cos(a) + f * .115 * np.sin(a)) for a in th]), "cream")
        for a, b in ((t[3], t[2]), (t[2], t[1]), (t[2], o + U)):
            p.flat(line(*a, *b, 1.2) & whole, "orange")
    die(95, 95, 23, (5, 3, 1), (["pink", "orange"], ["red", "pink"], ["plum", "red"]))
    p.spark(80, 72, 3)
    return p


def arcade(name):
    p = Picture(blue="4224A5", sky="6B7DE7")
    p.shade(Y > 20, ["indigo", "plum"], across(0, 20, 0, 150), 1)
    floor = Y > 104
    p.flat(floor, "blue")
    p.flat(floor & ((np.floor((X - 64) / np.maximum(Y - 90, 1) * 2.2) + np.floor(300 / (Y - 88 + 1e-6))) % 2 == 0), "violet")
    p.flat((Y > 103) & (Y < 104), "black")
    # the cabinet
    p.shadow(ell(92, 121, 34, 5), "black")
    side = poly((112, 38), (121, 42), (121, 116), (112, 121))
    p.obj(side, ["indigo", "blue"], across(121, 120, 112, 40))
    front = poly((64, 38), (112, 38), (112, 121), (64, 121))
    p.obj(front, ["blue", "violet"], across(112, 130, 64, 50))
    p.obj(rrect(66, 40, 110, 50, 1), ["orange", "gold", "cream"], across(110, 52, 70, 38))
    for k in range(5):
        p.flat(ell(72 + k * 8, 45, 2.4), "pink")
    p.obj(rrect(68, 54, 108, 83, 2), "black", outline="lav")
    bug = ["..#..#..", "...##...", ".######.", "##.##.##", "########", "#.####.#", "#.#..#.#", "..#..#.."]
    for bx, by, c in ((71, 57, "mint"), (84, 57, "pink"), (97, 57, "mint")):
        for j, row in enumerate(bug):
            for i, ch in enumerate(row):
                if ch == "#":
                    p.px[by + j, bx + i] = p.names.index(c)
    p.flat(rrect(87, 68, 88, 73), "cream")
    p.flat(rrect(84, 78, 92, 81) | rrect(87, 75, 89, 79), "gold")
    p.obj(poly((62, 88), (114, 88), (118, 98), (58, 98)), ["plum", "pink", "orange"], across(118, 104, 58, 82), depth=4)
    for x, c in ((94, "mint"), (102, "gold"), (110, "mint")):
        p.obj(ell(x - 2, 92.5, 3, 2), c)
    p.obj(rrect(78, 107, 98, 118, 1), "indigo")
    for x in (82, 91):
        p.obj(rrect(x, 109, x + 4, 115, 1), "orange", outline=None)
        p.flat(rrect(x + 1.5, 110, x + 2.5, 114), "black")
    # the stick, up close
    p.shadow(ell(37, 119, 36, 7), "black")
    p.obj(ell(34, 109, 30, 11), ["blue", "violet", "lav"], across(64, 118, 8, 98), depth=6, side="blue")
    p.obj(ell(34, 107, 13, 5), "black")
    p.obj(line(34, 107, 31, 72, 7), ["violet", "lav", "ice"], across(37, 0, 28, 0))
    p.obj(ell(30, 63, 19), ["plum", "pink", "pink", "orange"], ball(30, 63, 19) * 1.02, 0.5)
    p.flat(ell(23, 55, 5, 3.4, -35), "cream")
    return p


def space(name):
    p = Picture(blue="4224A5")
    p.shade(Y > 0, ["indigo", "plum"], np.clip(1 - np.hypot((X - 96) / 90, (Y - 70) / 60), 0, 0.9), 1)
    rng = np.random.default_rng(7)
    for x, y in zip(rng.integers(3, 125, 46), rng.integers(36, 125, 46)):
        p.px[y, x] = p.names.index("lav" if x % 3 else "cream")
    # the ringed planet
    cx, cy, r = 90, 70, 24
    disc = ell(cx, cy, r)
    ring = ell(cx, cy, 41, 11, -20) & ~ell(cx, cy, 31, 6.5, -20)
    front = ring & ((Y - cy) * np.cos(np.radians(-20)) - (X - cx) * np.sin(np.radians(-20)) > 0)
    p.obj(ring, ["orange", "gold", "cream"], across(cx - 40, 0, cx + 40, 0))
    p.obj(disc, ["blue", "violet", "pink", "orange"], ball(cx, cy, r) * 1.02, 0.7)
    for k, (dy, h) in enumerate(((-9, 3), (4, 4), (13, 2))):
        band = ell(cx, cy + dy, r * 1.3, h, -20) & disc
        p.shade(band, ["indigo", "blue", "violet", "pink"], ball(cx, cy, r), 0.7)
    p.flat(grow(front) & ~front, "black")
    p.shade(front, ["orange", "gold", "cream"], across(cx - 40, 0, cx + 40, 0), 0.5)
    p.obj(ell(113, 109, 9), ["violet", "lav", "ice"], ball(113, 109, 9), 0.4)
    for x, y, s in ((110, 106, 2), (116, 111, 2.4), (111, 113, 1.3)):
        p.flat(ell(x, y, s), "violet")
    # the rocket
    at = lambda pts: turned(pts, 43, 80, 38)
    flame = poly(*at([(-9, 26), (-12, 36), (-6, 36), (0, 52), (6, 36), (12, 36), (9, 26)]))
    p.obj(flame, "orange")
    p.flat(poly(*at([(-6, 26), (-6, 33), (0, 43), (6, 33), (6, 26)])), "gold")
    p.flat(poly(*at([(-3, 26), (0, 36), (3, 26)])), "cream")
    for s in (-1, 1):
        fin = poly(*at([(s * 9, 4), (s * 23, 19), (s * 23, 32), (s * 8, 23)]))
        p.obj(fin, ["plum", "pink"], across(60, 110, 20, 70), 0.4)
    t = np.linspace(-1, 1, 20)
    hull = [(14 * np.sqrt(max(1 - ((y + .28) / 1.28) ** 2, 0)) if y > -.28 or True else 0, y) for y in t]
    prof = [(14 * np.sin(np.pi * ((y + 1) / 2.45)) ** 0.75 if y > -1 else 0, y * 32 - 6) for y in t]
    body = poly(*at(prof + [(-x, y) for x, y in prof[::-1]]))
    lx, ly = at([(14, 0)])[0], at([(-14, 0)])[0]
    cross = across(*lx, *ly)
    p.obj(body, ["violet", "lav", "cream", "cream"], cross, 0.6)
    nose = body & poly(*at([(-30, -60), (30, -60), (30, -21), (-30, -21)]))
    p.shade(nose, ["plum", "pink", "pink", "orange"], cross, 0.6)
    p.flat(body & poly(*at([(-30, -21.5), (30, -21.5), (30, -20), (-30, -20)])), "black")
    p.obj(poly(*at([(-9, 23), (9, 23), (7, 28), (-7, 28)])), "blue")
    wx, wy = at([(0, -5)])[0]
    p.obj(ell(wx, wy, 7.5), "gold")
    p.obj(ell(wx, wy, 5), ["blue", "mint", "ice"], across(wx + 5, wy + 6, wx - 4, wy - 5), 0.4)
    p.obj(line(*at([(0, 15)])[0], *at([(0, 27)])[0], 3), "pink")
    for x, y, n in ((62, 42, 2), (12, 50, 3), (76, 116, 2)):
        p.spark(x, y, n)
    return p


def puzzles(name):
    """Props from the puzzle games: Magnets, Mine Sweeper, LeWord, and a jigsaw piece."""
    p = Picture(teal="089A8C", blue="4224A5")
    dusk(p, 92, 24)
    floor = Y > 92
    p.flat(floor, "blue")
    p.flat(floor & ((np.floor((X - 64) / np.maximum(Y - 74, 1) * 2) + np.floor(260 / (Y - 72 + 1e-6))) % 2 == 0), "teal")
    p.flat((Y > 91) & (Y < 93), "black")

    # the jigsaw piece, at the back
    cx, cy, deg, s = 31, 60, -16, 16
    at = lambda *pts: turned(pts, cx, cy, deg)
    m = poly(*at((-s, -s), (s, -s), (s, s), (-s, s)))
    m |= ell(*at((s + 5, 0))[0], 6) | ell(*at((s, 0))[0], 3.6)
    m &= ~(ell(*at((0, -s + 5))[0], 6) | ell(*at((0, -s))[0], 3.6))
    p.obj(m, ["teal", "mint", "mint", "ice"], across(cx + 22, cy + 26, cx - 20, cy - 24), 0.6, depth=4, side="teal")

    # the magnet, pulling
    cx, cy, deg = 89, 71, 18
    at = lambda *pts: turned(pts, cx, cy, deg)
    arc = [(24 * np.cos(a), 24 * np.sin(a)) for a in np.linspace(0, np.pi, 24)]
    hole = [(10 * np.cos(a), 10 * np.sin(a)) for a in np.linspace(np.pi, 0, 24)]
    shoe = poly(*at((24, -26), *arc, (-24, -26), (-10, -26), *hole, (10, -26)))
    p.obj(shoe, ["plum", "red", "red", "pink"], across(cx + 22, cy + 28, cx - 22, cy - 18), 0.6, depth=3)
    tips = shoe & poly(*at((-30, -30), (30, -30), (30, -15), (-30, -15)))
    p.flat(grow(tips) & shoe, "black")
    p.shade(tips, ["violet", "lav", "ice"], across(cx + 30, cy, cx - 16, cy - 30), 0.5)
    for pts in ([(-3, -30), (1, -25), (-2, -22), (3, -15)], [(3, -12), (-2, -8), (2, -5), (-1, 1)]):
        q = at(*pts)
        for u, v in zip(q, q[1:]):
            p.flat(line(*u, *v, 1.8), "gold")

    # the mine
    cx, cy, r = 41, 93, 23
    p.shadow(ell(cx + 4, 118, 30, 6), "black")
    for k in range(8):
        a = k * np.pi / 4 + 0.3
        c, d = np.cos(a), np.sin(a)
        p.obj(line(cx + c * 18, cy + d * 18, cx + c * 30, cy + d * 30, 7), ["violet", "lav"], ball(cx, cy, 32), 0.4)
        p.obj(ell(cx + c * 29, cy + d * 29, 3.6), ["orange", "gold", "cream"], ball(cx + c * 29, cy + d * 29, 4), 0.3)
    p.obj(ell(cx, cy, r), ["black", "indigo", "indigo", "blue", "violet"], ball(cx, cy, r) * 1.02, 0.7)
    p.flat(ell(cx - 9, cy - 11, 5, 3, -40), "cream")
    p.flat(ell(cx - 14, cy - 3, 1.5), "cream")

    # the letter tile
    cx, cy, deg = 96, 103, 9
    at = lambda *pts: turned(pts, cx, cy, deg)
    p.shadow(ell(cx + 2, 122, 25, 4), "black")
    e, k = 17, 3
    tile = poly(*at((-e + k, -e), (e - k, -e), (e, -e + k), (e, e - k), (e - k, e), (-e + k, e), (-e, e - k), (-e, -e + k)))
    p.obj(tile, ["gold", "cream", "cream"], across(cx + 24, cy + 26, cx - 14, cy - 16), 0.6, depth=5, side="orange")
    mark = [(4.2 * np.cos(a) * 1.75, -4.5 + 4.2 * np.sin(a) * 1.4) for a in np.linspace(np.pi, 2 * np.pi + 0.9, 20)] + [(0, 1), (0, 5)]
    q = at(*mark)
    for u, v in zip(q, q[1:]):
        p.flat(line(*u, *v, 4.6) | ell(*v, 2.3), "black")
    p.flat(ell(*at((0, 11))[0], 2.6), "black")
    p.spark(12, 44, 2)
    p.spark(83, 90, 2)
    return p


def card_games(name):
    """A royal flush, and the chips it won."""
    p = Picture(blue="4224A5", teal="089A8C")
    dusk(p, 104, 40)
    rays(p, 64, 112, 16, 84)
    table = ell(64, 150, 100, 48)
    p.flat(grow(grow(table)), "black")
    p.obj(table, "orange", outline=None)
    p.shade(ell(64, 153, 100, 48), ["blue", "teal"], across(0, 140, 30, 100), 1)
    p.flat(ell(64, 153, 100, 48) & ~ell(64, 154, 100, 48), "black")

    def heart(s, x0, y0):
        return [(x0 + s * np.sin(a) ** 3, y0 - s * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16)
                for a in np.linspace(0, 2 * np.pi, 60)]
    ranks = {"10": [[(0, 0), (0, 7)], [(3, 0), (6, 0), (6, 7), (3, 7), (3, 0)]],
             "J": [[(5, 0), (5, 7), (0, 7), (0, 5)]],
             "Q": [[(0, 0), (5, 0), (5, 7), (0, 7), (0, 0)], [(3, 5), (6, 8.5)]],
             "K": [[(0, 0), (0, 7)], [(5, 0), (0, 3.5), (5, 7)]],
             "A": [[(0, 7), (0, 2), (2.5, 0), (5, 2), (5, 7)], [(0, 4.5), (5, 4.5)]]}
    for rank, deg in zip(ranks, (-34, -17, 0, 17, 34)):
        cx, cy = turned([(0, -62)], 65, 146, deg)[0]
        at = lambda pts: turned(pts, cx, cy, deg)
        w, h = 17, 25
        p.obj(poly(*at([(-w + 2, -h), (w - 2, -h), (w, -h + 2), (w, h - 2), (w - 2, h), (-w + 2, h), (-w, h - 2), (-w, -h + 2)])),
              ["lav", "cream"], across(cx + 30, cy + 40, cx - 6, cy - 10), 0.5)
        for stroke in ranks[rank]:
            q = at([(x - 14, y - 21) for x, y in stroke])
            for u, v in zip(q, q[1:]):
                p.flat(line(*u, *v, 2) | ell(*v, 1) | ell(*u, 1), "red")
        p.flat(poly(*at(heart(4, -11, -8))), "red")

    def chips(cx, base, n, ramp, side):
        p.shadow(ell(cx + 3, base + 2, 19, 6), "black")
        for k in range(n):
            y = base - k * 6
            p.obj(ell(cx, y - 5, 16, 6.5), ramp, across(cx + 16, y, cx - 14, y - 10), 0.5, depth=5, side=side)
            edge = ell(cx, y, 16, 6.5) | ell(cx, y - 2.5, 16, 6.5)
            edge &= ~grow(ell(cx, y - 5, 16, 6.5))
            for x in (cx - 11, cx + (k % 2) * 3 - 2, cx + 9):
                p.flat(edge & (np.abs(X - x) < 2), "cream")
        y = base - (n - 1) * 6 - 5
        p.flat(ell(cx, y, 10, 3.8), "black")
        p.shade(ell(cx, y, 9, 3), ["cream", "cream"], across(0, 0, 1, 1))
    chips(20, 119, 3, ["plum", "pink"], "plum")
    chips(108, 119, 4, ["orange", "gold", "gold"], "orange")
    chips(82, 121, 1, ["teal", "mint"], "teal")

    # one more, face on
    cx, cy = 50, 108
    p.shadow(ell(cx + 4, 125, 17, 3), "black")
    p.obj(ell(cx, cy, 16), ["blue", "violet", "violet", "lav"], across(cx + 14, cy + 14, cx - 12, cy - 14), 0.6, depth=2, side="blue")
    a = np.arctan2(Y - cy, X - cx) / (2 * np.pi) * 6 % 1
    p.flat(ell(cx, cy, 16) & ~ell(cx, cy, 11.5) & (a < 0.42), "cream")
    p.flat(ell(cx, cy, 11.5), "black")
    p.shade(ell(cx, cy, 10.5), ["lav", "cream", "cream"], across(cx + 10, cy + 10, cx - 8, cy - 8), 0.5)
    p.flat(poly(*heart(6.5, cx, cy)), "red")
    p.spark(11, 70, 2)
    p.spark(115, 66, 2)
    return p


def applications(name):
    """A home computer with its apps, saying hello in Spanish."""
    p = Picture(teal="089A8C", blue="4224A5")
    dusk(p, 104, 24)
    rays(p, 58, 76, 14, 84)
    desk = Y > 104
    p.shade(desk, ["plum", "violet"], across(0, 150, 0, 100), 1)
    p.flat((Y > 103) & (Y < 105), "black")
    p.shadow(ell(60, 112, 56, 8), "black")
    # the computer
    p.obj(poly((97, 46), (107, 51), (107, 99), (97, 105)), ["indigo", "blue"], across(107, 100, 97, 46))
    p.obj(rrect(14, 42, 98, 105, 5), ["violet", "lav", "ice"], across(104, 116, 16, 36), 0.7, depth=3, side="violet")
    p.obj(rrect(20, 48, 92, 93, 3), "black", outline="violet")
    p.shade(rrect(22, 50, 90, 91, 2), ["indigo", "blue"], across(22, 50, 90, 95), 1)
    for x in range(22, 46, 5):
        p.flat(rrect(x, 97, x + 2, 102), "violet")
    p.obj(rrect(74, 97, 84, 101, 1), "black", outline=None)
    p.flat(rrect(88, 98, 91, 101), "mint")
    # its apps
    def tile(k, j, ramp, side):
        x, y = 26 + k * 16, 54 + j * 18
        p.obj(rrect(x, y, x + 12, y + 12, 2), ramp, across(x + 14, y + 16, x, y - 2), 0.5, depth=2, side=side)
        return x, y
    x, y = tile(0, 0, ["pink", "orange"], "plum")                  # a note
    p.flat(rrect(x + 4, y + 2, x + 9, y + 4) | rrect(x + 4, y + 2, x + 5, y + 9) | rrect(x + 8, y + 2, x + 9, y + 8)
           | rrect(x + 2, y + 8, x + 5, y + 10) | rrect(x + 6, y + 7, x + 9, y + 9), "cream")
    x, y = tile(1, 0, ["teal", "mint"], "teal")                    # a chart
    for k, h in ((2, 3), (5, 5), (8, 8)):
        p.flat(rrect(x + k, y + 10 - h, x + k + 2, y + 10), "black")
    x, y = tile(2, 0, ["orange", "gold"], "orange")                # a clock
    p.flat(ell(x + 6, y + 6, 4.5), "cream")
    p.flat(rrect(x + 5, y + 3, x + 6, y + 7) | rrect(x + 5, y + 6, x + 9, y + 7), "black")
    x, y = tile(0, 1, ["gold", "cream"], "orange")                 # a page
    for k, w in ((3, 8), (5, 8), (7, 8), (9, 5)):
        p.flat(rrect(x + 2, y + k, x + 2 + w, y + k + 1), "violet")
    x, y = tile(1, 1, ["plum", "pink"], "plum")                    # a heart
    p.flat(ell(x + 4.2, y + 4.8, 2.4) | ell(x + 7.8, y + 4.8, 2.4) | poly((x + 1.8, y + 5.6), (x + 10.2, y + 5.6), (x + 6, y + 10.5)), "cream")
    # the keyboard
    p.obj(poly((20, 110), (86, 110), (94, 121), (12, 121)), ["violet", "lav"], across(0, 126, 0, 106), 0.6, depth=3, side="violet")
    for j, (y, x0, x1, n) in enumerate(((112, 22, 84, 11), (115, 20, 86, 11))):
        for x in np.linspace(x0, x1 - 4, n):
            p.flat(rrect(round(x), y, round(x) + 4, y + 2), "black")
    p.flat(rrect(34, 118, 72, 120), "black")
    p.flat(rrect(18, 118, 30, 120) | rrect(76, 118, 88, 120), "pink")
    # what it says
    bubble = rrect(66, 68, 125, 95, 7)
    tail = poly((74, 92), (88, 92), (70, 104))
    p.shadow(shift(bubble | tail, 2, 4), "black")
    p.obj(bubble | tail, ["gold", "cream", "cream"], across(125, 104, 78, 70), 0.6, depth=2, side="orange")
    hola = ["#..#..#..###..#.....##...#",
            "...#..#.#...#.#....#..#..#",
            "#..#..#.#...#.#....#..#..#",
            "#..####.#...#.#....####..#",
            "#..#..#.#...#.#....#..#...",
            "#..#..#..###..####.#..#..#"]
    for j, row in enumerate(hola):
        for i, c in enumerate(row):
            if c == "#":
                p.flat(rrect(70 + i * 2, 75 + j * 2, 72 + i * 2, 77 + j * 2), "red")
    p.spark(8, 56, 2)
    p.spark(116, 52, 3)
    p.spark(112, 112, 2)
    return p


SCENES = {"ADVENTURE": adventure, "GAME & WATCH": game_and_watch, "RACING": racing, "TABLE TOP": table_top,
          "CARD GAMES": card_games,
          "ARCADE": arcade, "SPACE": space, "PUZZLES": puzzles,
          "APPLICATIONS": applications}

# What the cover says, for a name too wide for the screen at the letters' one size.
SHORT = {"APPLICATIONS": "APPS"}


# ---- the logo ----

def paste_logo(pic, x, y):
    """The logo at twice its size, its lettering outlined in black instead of on a black box."""
    src = np.asarray(Image.open(LOGO).convert("RGB"))
    own = [0] + [pic.names.index(c) for c in LOGO_COLOURS]          # black, and the logo's
    small = np.array([[min(own, key=lambda k: np.abs(pic.rgb[k].astype(int) - c).sum()) for c in row] for row in src[:31]])
    # Twice 65 is wider than the screen: one of the two blank columns either side of the blue bar is left out.
    small = np.hstack([small[:, 0:27], small[:, 28:30], small[:, 31:65]])
    big = small.repeat(2, 0).repeat(2, 1)
    full = np.full((SIZE, SIZE), -1)
    full[y:y + big.shape[0], x:x + big.shape[1]] = big
    solid = full > 0
    solid[y:y + big.shape[0], x:x + 52] = True                 # the cassette keeps its black
    pic.flat(grow(grow(solid)), "black")
    pic.px[solid] = full[solid]


LOGO_COLOURS = {"lwhite": "FFFFFF", "lblue": "259BFF", "lgreen": "0F7740", "lorange": "FD9209", "lred": "FB003D",
                "lyellow": "FFFF0A", "ldeep": "0000FF"}


def cart_cover():
    p = Picture(**LOGO_COLOURS)
    rays(p, 64, 50, 14, 120)
    paste_logo(p, 1, 13)
    lettering(p, "COLLECTION", 93, side="lred", top="lwhite")
    return boxart.png(p.image())


def folder_cover(name):
    scene = SCENES.get(name)
    if scene:
        p = scene(name)
        lettering(p, SHORT.get(name, name), 10)
    else:
        p = Picture(**LOGO_COLOURS)
        rays(p, 64, 88, 14, 100)
        paste_logo(p, 1, 58)
        lettering(p, name, 10, side="lred", top="lwhite")
    return boxart.png(p.image())
