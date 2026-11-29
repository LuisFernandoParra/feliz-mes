"""
a bouquet, written in code.  (v2)
original by Red Ivan Clay. modified copy: adds carnations, cempasuchil, blue butterflies, day/night, bees and music.


click the sun or the moon (or press d) = day / night
click the music note (or press space) = pause the song  |  q = quit

make it yours without touching the code (all optional):
    BOUQUET_TO="someone"              "for someone" glows above the bouquet
    BOUQUET_FROM="your name"          changes the signature
    BOUQUET_MESSAGE="one custom line" replaces the rotating messages
    BOUQUET_INTRO=0                   skip the blooming intro
    BOUQUET_FPS / BOUQUET_SPIN / BOUQUET_TILT / BOUQUET_CAMERA_DISTANCE

tip: make the terminal big (or zoom out with ctrl + minus) and the flowers get way more detailed.
"""
import ctypes
import math
import os
import random
import shutil
import sys
import textwrap
import time


def _env_float(name, default, minimum=None):
    try:
        value = float(os.getenv(name, default))
        if not math.isfinite(value):
            value = float(default)
    except (TypeError, ValueError):
        value = float(default)
    return max(minimum, value) if minimum is not None else value


def _env_text(name, default):
    value = os.getenv(name)
    return default if value is None else value


def _env_flag(name, default):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() not in ("0", "false", "no", "off", "")


TO_NAME = _env_text("BOUQUET_TO", "")  # empty = nothing at the top
FROM_NAME = _env_text("BOUQUET_FROM", "Red Ivan Clay")
SIGNATURE = _env_text("BOUQUET_SIGNATURE", "Quise escribirte una letra y no soy romántico, soy ingeniero.")


MESSAGES = [
    "Si tuviera una sola flor por cada vez que pienso en ti, podría caminar por siempre en mi jardín.",
    "Una flor no puede florecer sin la luz del sol, y un hombre no puede vivir sin amor.",
    "las rosas son #ff005f, las violetas son #af87ff, hice todo este ramo en código porque estaba muy aburrido,,, argh",
    "sin agua, sin luz del sol, solo un poquito de python",
    "",
]
if os.getenv("BOUQUET_MESSAGE"):
    MESSAGES = [os.getenv("BOUQUET_MESSAGE")]


# =================== LETRA DE LA CANCION ===================
# Pega la letra entre las comillas de abajo, una frase por renglon.
# Para que salga al ritmo de la cancion, escribe antes de cada frase el
# minuto:segundo en que empieza:
#
#     0:15 aqui va la primera frase
#     0:19 aqui va la segunda
#     0:30
#
# (un tiempo sin texto borra la frase; tambien sirve el contenido de un .lrc)
# La letra sale despues del mensaje que termina en "sin amor".
# Si lo dejas vacio, salen los mensajes de siempre.
LYRICS = r"""
[0:06.9] So I guess that it's true
[0:10.5] Time can heal even the worst of wounds
[0:14.1] And the clichés I knew
[0:17.4] Seemed so commonplace when I saw you
[0:21.3] Let's just walk in the dark
[0:24.7] Hop the fence in the park
[0:28.2] Baby boy, honeybee
[0:32.1] God, I love the way you look at me
[0:35.9]
[0:36.7] And it's too hard to describe this
[0:40.0] In a way that feels honest
[0:43.7] But even when I'm quiet
[0:47.8] I love you, baby, I promise
[0:50.5] And I hope I never see what your face looks like going
[0:58.1] A face I swear that I could spend my whole life knowing
[1:04.6] Here's to hoping
[1:07.6]
[1:10.1] Pick me up, walk me home
[1:13.7] And it feels like God threw me a bone
[1:17.3] Sticky sweet, tangerine
[1:20.6] Would you sit and keep me company?
[1:24.0] In the dark, I'm not scared
[1:27.8] I just reach and you're right there
[1:31.3] Shooting stars, racing cars
[1:34.9] Everything I own just feels like ours
[1:39.2]
[1:39.3] It's too hard to describe this
[1:43.3] In a way that feels honest
[1:46.8] But even when I'm quiet
[1:51.1] I love you, baby, I promise
[1:53.7] And I hope I never see what your face looks like going
[2:01.3] A face I swear that I could spend my whole life knowing
[2:07.8] Here's to hoping
[2:11.0]
[2:41.5] I hope I never see what your face looks like going
[2:48.9] A face I swear that I could spend my whole life knowing
[2:55.2] Here's to hoping
[3:00.3]
[3:03.4] It's too hard to describe this
[3:06.7] In a way that feels honest
[3:10.3] But even when I'm quiet
[3:16.2] I promise
[3:17.4] And I hope I never see what your face looks like going
[3:25.4] A face I swear that I could spend my whole life knowing
[3:31.5] Here's to hoping
[3:35.0]
"""
# ===========================================================
SONG_SECONDS = 224


FPS = max(1, int(_env_float("BOUQUET_FPS", 24, 1)))
SPIN_SPEED = _env_float("BOUQUET_SPIN", 0.55)
TILT = _env_float("BOUQUET_TILT", 0.30)
CAM_DIST = _env_float("BOUQUET_CAMERA_DISTANCE", 4.0, 0.5)
INTRO = _env_flag("BOUQUET_INTRO", True)

NUM_HEARTS = 16
NUM_PETALS = 26
TYPE_CPS = 28.0  
HEART = "\u2665"


DAISY_WHITE = [244, 248, 251, 254, 255, 231]
ASTER = [54, 97, 103, 140, 183, 189]
ROSE_RED = [52, 88, 125, 161, 197, 204, 211]
ROSE_BLUSH = [95, 132, 175, 181, 217, 224, 231]
ROSE_PEACH = [130, 166, 172, 209, 215, 216, 223]
ROSE_LAV = [54, 97, 103, 140, 147, 183, 189]
ROSE_CORAL = [88, 124, 160, 166, 203, 209, 216]
SUN_PETAL = [130, 172, 178, 214, 220, 227]
SUN_CENTER = [52, 58, 94, 94, 130, 136]
GOLD_CENTER = [94, 136, 178, 214, 220]
SAKURA_PAL = [132, 168, 175, 211, 218, 224, 231]
SAKURA_CENTER = [89, 125, 162, 198, 223]
LILY_PINK = [89, 125, 161, 205, 211, 218, 225]
LILY_WHITE = [138, 181, 187, 224, 230, 231]
LILY_CENTER = [100, 136, 172, 214, 220]
TULIP_RED = [52, 88, 124, 160, 196, 203]
TULIP_PINK = [132, 168, 205, 211, 218, 225]
TULIP_YELLOW = [136, 178, 214, 220, 226, 229]
TULIP_PURPLE = [54, 91, 97, 134, 140, 183]
BLUE = [61, 68, 69, 75, 111, 117, 153]
LAVENDER = [54, 55, 97, 98, 134, 140, 183]
GREENS = [22, 28, 28, 34, 35, 71, 77, 114]
EUCALYPTUS = [22, 28, 29, 35, 65, 72, 107, 108, 114]
CORE_GREEN = [22, 22, 23, 28, 29, 34]
PAPER_PINK = [95, 132, 168, 174, 211, 217, 224]
PAPER_LAV = [97, 103, 140, 146, 183, 189, 225]
PAPER_CREAM = [101, 137, 144, 180, 187, 223, 230, 231]
TISSUE = [138, 175, 181, 218, 224, 225, 231]
TISSUE_LAV = [97, 103, 140, 147, 183, 189, 225]
RIBBON = [52, 88, 124, 160, 197, 204, 217, 231]
HEART_PRINT = [89, 125, 161, 197]
TWINE = [94, 137, 180, 223]
TAG_PAL = [137, 180, 187, 223, 230, 231]
CUT_END = [151, 187, 230]
HEART_COLORS = [161, 197, 204, 205, 211, 218]
PETAL_COLORS = [175, 211, 217, 218, 224, 225]
CLAVEL_ROJO = [52, 88, 124, 160, 196, 203, 210]
CLAVEL_ROSA = [89, 125, 162, 198, 205, 212, 219]
CLAVEL_BLANCO = [138, 175, 181, 224, 225, 231]
MUERTO_NARANJA = [94, 130, 166, 202, 208, 214, 220]
MUERTO_AMBAR = [94, 130, 172, 208, 214, 220, 221]
MSG_COLORS = [161, 168, 205, 211, 218, 225, 218, 211, 205, 168]

SHADE = ".:-=+*%@"
PETAL_SHADE = ".:+*#%"
CORE_SHADE = ".:-=+*"
PETAL_CHARS = ",'`."
RESET = "\033[0m"


PIVOT_Y = 0.22
TOP_Y = 1.06
INV_2PI = 1.0 / (2.0 * math.pi)
AMBIENT = 0.34  

_L = (-0.45, 0.6, 0.66)
_n = math.sqrt(sum(v * v for v in _L))
LX, LY, LZ = (v / _n for v in _L)

CEN = (0.0, 0.14, 0.0)  
DOME = 0.68  
CORE_R = 0.50  
NECK = (0.0, -0.10, 0.0)  
STEM_CUT = 0.24  


Y0, Y1, R0, R1 = -0.30, 0.30, 0.05, 0.44
KC = (R1 - R0) / (Y1 - Y0)
BY = -0.06  

ROSE, SUN, DAISY, SAKURA, LILY, TULIP, HYDRA, CLAVEL, MUERTO = range(9)
RADIAL = {ROSE: 1.0, SUN: 0.99, DAISY: 0.98, SAKURA: 1.0, LILY: 1.04, TULIP: 1.10, HYDRA: 0.96, CLAVEL: 1.02, MUERTO: 1.0}

SPEC = {
    ROSE: (0.0, 0.50, 0.0, 0.45, 0, None),
    SUN: (0.46, 0.50, 0.20, 0.10, 18, SUN_CENTER),
    DAISY: (0.30, 0.62, 0.15, 0.10, 13, GOLD_CENTER),
    SAKURA: (0.13, 0.56, 0.35, 0.05, 5, SAKURA_CENTER),
    LILY: (0.15, 0.50, 0.50, 0.10, 6, LILY_CENTER),
    CLAVEL: (0.0, 0.54, 0.10, 0.35, 16, None),
    MUERTO: (0.0, 0.56, 0.0, 0.55, 20, None),
}
NTAB = 96



def norm(v):
    m = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1.0
    return (v[0] / m, v[1] / m, v[2] / m)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def basis(axis):
    helper = (0.0, 1.0, 0.0) if abs(axis[1]) < 0.9 else (1.0, 0.0, 0.0)
    u = norm(cross(helper, axis))
    return u, cross(axis, u)


def add(p, d, k):
    return (p[0] + d[0] * k, p[1] + d[1] * k, p[2] + d[2] * k)


def dist(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def palette_index(brightness, palette):
    """Return a valid palette index, even at brightness boundary values."""
    return min(len(palette) - 1, max(0, int(brightness * len(palette))))


def ease_out_back(x):
    x = min(1.0, max(0.0, x))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * (x - 1.0) ** 3 + c1 * (x - 1.0) ** 2


def _rot(v, ca, sa, ct, st):
    xr = v[0] * ca - v[2] * sa
    zr = v[0] * sa + v[2] * ca
    return xr, v[1] * ct - zr * st, v[1] * st + zr * ct


def cone_r(y):
    """Radius of the paper cone at height y (never thinner than the tip)."""
    return max(R0, R0 + KC * (y - Y0))


def on_cone(xo, y, lift):
    """Wrap a flat (x, y) spot at the front of the cone onto its surface."""
    rad = cone_r(y)
    phi = max(-1.5, min(1.5, xo / rad))
    sp, cp = math.sin(phi), math.cos(phi)
    return rad * sp, rad * cp + lift, norm((sp, -KC, cp))



class Flower:
    __slots__ = ("kind", "pos", "axis", "u", "v", "pal", "cpal", "R", "seed", "delay",
                 "reach", "tone", "cr", "base", "slope", "cup")

    def __init__(self, kind, pos, axis, pal, R, seed, delay):
        self.kind, self.pos, self.axis, self.pal, self.R = kind, pos, axis, pal, R
        self.seed, self.delay = seed, delay
        self.u, self.v = basis(axis)
        self.cr, self.base, self.slope, self.cup, petals, self.cpal = SPEC.get(
            kind, (0.0, 0.5, 0.0, 0.0, 0, None))
        self.reach, self.tone = _tables(kind, petals)


def _zigzag(x):
    """Triangle wave between 0 and 1 with period 1."""
    return abs((x % 1.0) - 0.5) * 2.0


def _tables(kind, petals):
    """Petal outline (reach) and petal shading (tone) around the flower, as lookup tables."""
    reach, tone = [], []
    for i in range(NTAB):
        ph = (i + 0.5) / NTAB * 2 * math.pi
        r, tn = 1.0, 0.0
        if kind == ROSE:
            r = 0.90 + 0.10 * math.cos(5 * ph)
        elif kind in (DAISY, SUN):
            c = abs(math.cos(petals * ph / 2))
            r = 0.34 + 0.66 * c ** 1.2 if kind == DAISY else 0.52 + 0.48 * c ** 0.7
            tn = 0.14 * (c - 0.5)
        elif kind == SAKURA:
            pa = (ph * 5 / (2 * math.pi)) % 1.0
            r = 0.64 + 0.36 * max(0.0, math.sin(math.pi * pa)) ** 0.6
            dn = abs(pa - 0.5)
            if dn < 0.07:
                r -= 0.18 * (1 - dn / 0.07)  
            tn = -0.20 * math.exp(-((pa - 0.5) / 0.09) ** 2)
        elif kind == LILY:
            r = 0.28 + 0.72 * abs(math.cos(3 * ph)) ** 1.6
            tn = -0.22 * math.exp(-(math.sin(3 * ph) / 0.22) ** 2)
        elif kind == CLAVEL:  # jagged, fringed edge
            r = 0.78 + 0.22 * _zigzag(petals * ph / (2 * math.pi))
        elif kind == MUERTO:  # round pompom, small scallops
            r = 0.87 + 0.13 * abs(math.cos(petals * ph / 2)) ** 0.5
        reach.append(r)
        tone.append(tn)
    return reach, tone




class Scene:
    __slots__ = ("pts", "flowers", "babies", "sparkles", "flies", "stars", "K")


def build_scene(density=1.0):
    rnd = random.Random(21)
    K = max(0.6, min(1.6, density))

    def n1(n):
        return max(3, int(n * K))

    pts = []

    def P(x, y, z, n, pal, tone=0.0, two=True, ov=None, zb=0.0):
        pts.append((x, y, z, n[0], n[1], n[2], pal, tone, two, ov, zb))

 
    wish = []
    for pal in (ROSE_RED, ROSE_BLUSH, ROSE_PEACH, ROSE_LAV):
        wish.append((ROSE, pal, 0.175))
    for pal in (CLAVEL_ROJO, CLAVEL_ROSA, CLAVEL_BLANCO, CLAVEL_ROJO):
        wish.append((CLAVEL, pal, 0.165))
    wish += [(MUERTO, MUERTO_NARANJA, 0.21), (MUERTO, MUERTO_AMBAR, 0.20)]
    for pal in (MUERTO_NARANJA, MUERTO_AMBAR, MUERTO_NARANJA):
        wish.append((MUERTO, pal, 0.18))
    wish += [(SAKURA, SAKURA_PAL, 0.135)] * 5
    wish += [(DAISY, DAISY_WHITE, 0.125)] * 4 + [(DAISY, ASTER, 0.125)]
    for pal in (TULIP_RED, TULIP_PINK, TULIP_YELLOW, TULIP_PURPLE):
        wish.append((TULIP, pal, 0.13))
    wish += [(HYDRA, BLUE, 0.11)] * 3

   
    placed, slots = [], []
    shi = math.sin(math.radians(86))
    for idx in sorted(range(len(wish)), key=lambda i: -wish[i][2]):
        kind, pal, R = wish[idx]
        slo = math.sin(math.radians(40 if kind == TULIP else 12))
        factor, pos, d = 0.82, None, None
        for attempt in range(480):
            if attempt and attempt % 80 == 0:
                factor *= 0.92
            s = rnd.uniform(slo, shi)
            c = math.sqrt(1 - s * s)
            az = rnd.uniform(0, 2 * math.pi)
            d = (c * math.cos(az), s, c * math.sin(az))
            pos = add(CEN, d, DOME * RADIAL[kind] * rnd.uniform(0.97, 1.04))
            if all(dist(pos, q) >= factor * (R + Rq) for q, Rq in placed):
                break
        placed.append((pos, R))
        slots.append((kind, pal, R, pos, d))
    slots.sort(key=lambda s: s[4][1])  

    flowers = []
    for rank, (kind, pal, R, pos, d) in enumerate(slots):
        axis = norm((d[0] + rnd.uniform(-0.18, 0.18), d[1] + rnd.uniform(-0.08, 0.20),
                     d[2] + rnd.uniform(-0.18, 0.18)))
        
        base = add(pos, axis, -0.03)
        if base[1] > STEM_CUT:
            tcut = (base[1] - STEM_CUT) / (base[1] - NECK[1])
            ns = n1(22)
            for j in range(ns):
                tt = tcut * j / (ns - 1)
                P(base[0] + (NECK[0] - base[0]) * tt, base[1] + (NECK[1] - base[1]) * tt,
                  base[2] + (NECK[2] - base[2]) * tt, (axis[0], 0.0, axis[2]), GREENS, -0.25)
        if kind == HYDRA:  
            for _ in range(n1(70)):
                v = norm((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
                q = add(pos, v, R * rnd.uniform(0.78, 1.0))
                P(q[0], q[1], q[2], v, BLUE, rnd.uniform(-0.1, 0.12), False, rnd.choice("*o+*"))
            continue
        flowers.append(Flower(kind, pos, axis, pal, R, rnd.uniform(0, 6.28),
                              0.45 + rank * 0.085 + rnd.uniform(0, 0.12)))

   
    def leaf(q, e, f, ln, wd, tone):
        n = norm(cross(e, f))
        for a, b in LEAF_OFFS:
            P(q[0] + e[0] * a * ln + f[0] * b * wd, q[1] + e[1] * a * ln + f[1] * b * wd,
              q[2] + e[2] * a * ln + f[2] * b * wd, n, EUCALYPTUS, tone - 0.10 + 0.10 * a - 0.05 * abs(b))

   
    for i in range(10):
        az = (i + rnd.uniform(0.0, 0.8)) / 10 * 2 * math.pi
        c, s = math.cos(az), math.sin(az)
        d = norm((c, rnd.uniform(0.15, 0.7), s))
        side = (-s, 0.0, c)
        base = (0.30 * c, 0.27, 0.30 * s)
        Ls, droop = rnd.uniform(0.42, 0.58), rnd.uniform(0.10, 0.22)

        def sp(u, base=base, d=d, Ls=Ls, droop=droop):
            return (base[0] + d[0] * Ls * u, base[1] + d[1] * Ls * u - droop * u * u, base[2] + d[2] * Ls * u)

        nst = n1(12)
        for j in range(nst):
            p = sp(j / (nst - 1))
            P(p[0], p[1], p[2], (c, 0.3, s), EUCALYPTUS, -0.2)
        for k in range(6):
            u = 0.28 + 0.12 * k
            p, p2 = sp(u), sp(min(1.0, u + 0.05))
            tang = norm((p2[0] - p[0], p2[1] - p[1], p2[2] - p[2]))
            for sgn in (-1, 1):
                e = norm((tang[0] + side[0] * sgn * 0.9, tang[1], tang[2] + side[2] * sgn * 0.9))
                f = norm(cross(e, (0.0, 1.0, 0.0)))
                if f == (0.0, 0.0, 0.0):
                    f = basis(e)[0]
                q = add(p, e, 0.03)
                leaf(q, e, f, 0.062 - 0.012 * k / 5, 0.034, rnd.uniform(-0.08, 0.08))

   
    for i in range(8):
        a = (i + 0.5) / 8 * 2 * math.pi + rnd.uniform(-0.1, 0.1)
        c, s = math.cos(a), math.sin(a)
        base = (0.30 * c, 0.27, 0.30 * s)
        d = norm((c, 0.30 + rnd.uniform(-0.1, 0.15), s))
        side = (-s, 0.0, c)
        n = norm(cross(side, d))
        Ll, W = rnd.uniform(0.30, 0.40), 0.075
        nu, nv = n1(24), n1(9) | 1
        for ti in range(nu):
            t = ti / (nu - 1)
            wid = W * math.sin(math.pi * t ** 0.85) * (1 + 0.10 * math.sin(26 * t))  
            for wi in range(nv):
                w = wi / (nv - 1) * 2 - 1
                rib = 0.22 if wi == nv // 2 else 0.0
                P(base[0] + d[0] * Ll * t + side[0] * wid * w + n[0] * 0.03 * w * w,
                  base[1] + d[1] * Ll * t - 0.16 * t * t + n[1] * 0.03 * w * w,
                  base[2] + d[2] * Ll * t + side[2] * wid * w + n[2] * 0.03 * w * w,
                  n, GREENS, rib - 0.28 - 0.15 * abs(w))

    
    for i in range(7):
        az = i / 7 * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        el = math.radians(rnd.uniform(48, 80))
        d = (math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az))
        bu, bv = basis(d)
        r_end = rnd.uniform(0.95, 1.07)
        for j in range(n1(14)):
            q = add(CEN, d, 0.45 + (r_end * 0.78 - 0.45) * j / (n1(14) - 1))
            P(q[0], q[1], q[2], (d[0], 0.0, d[2]), GREENS, -0.1)
        nb = n1(16)
        for j in range(nb):
            rr = r_end * 0.76 + (r_end - r_end * 0.76) * j / (nb - 1)
            for k in range(3):
                ang_k = k / 3 * 2 * math.pi + j * 1.7
                off = 0.013 * (1 - 0.5 * j / nb)
                q = add(add(add(CEN, d, rr), bu, off * math.cos(ang_k)), bv, off * math.sin(ang_k))
                P(q[0], q[1], q[2], d, LAVENDER, rnd.uniform(-0.1, 0.12), False, ";" if k else ":", 0.01)

   
    rings = n1(52)
    two_pi = 2 * math.pi
    for i in range(rings):
        t = i / (rings - 1)
        r = R0 + (R1 - R0) * t
        cnt = max(10, int(170 * r * K))
        for j in range(cnt):
            ph = (j + rnd.random() * 0.9) / cnt * two_pi
            c, s = math.cos(ph), math.sin(ph)
            cuff = t > 0.9
            rr = r * (1.0 + 0.05 * (0.3 + 0.7 * t) * math.sin(7 * ph + 1.3 * t))  
            if cuff:
                rr *= 1.0 + 0.08 * (t - 0.9) / 0.1  
            y = Y0 + (Y1 - Y0) * t + 0.045 * (abs(math.sin(5 * ph + 0.3)) - 0.55) * t ** 4  
            d = (ph - (0.7 + 2.1 * t) + math.pi) % two_pi - math.pi
            tone = 0.30 + 0.17 * math.cos(7 * ph + 1.3 * t) - 0.14 * (1 - t)
            if cuff:
                pal, tone = PAPER_CREAM, tone + 0.10
            elif abs(d) < 0.55:  
                pal = PAPER_LAV
                if abs(abs(d) - 0.55) < 0.05:
                    tone += 0.30
            else:
                pal = PAPER_PINK
            P(rr * c, y, rr * s, norm((c, -KC, s)), pal, tone)

    
    for k in range(7):
        t = 0.14 + 0.11 * k
        r = R0 + (R1 - R0) * t
        cnt = max(5, int(r * 17 * K))
        for j in range(cnt):
            ph = (j + 0.5 * (k % 2)) / cnt * two_pi
            d = (ph - (0.7 + 2.1 * t) + math.pi) % two_pi - math.pi
            if abs(d) < 0.68:
                continue
            c, s = math.cos(ph), math.sin(ph)
            rr = r * (1.0 + 0.05 * (0.3 + 0.7 * t) * math.sin(7 * ph + 1.3 * t)) * 1.012
            P(rr * c, Y0 + (Y1 - Y0) * t, rr * s, norm((c, -KC, s)), HEART_PRINT, 0.30, False, HEART, 0.03)

    
    def collar(ya, yb, ra, rb, nrings, k_cnt, pal, crink, rim_amp, phase):
        nr = n1(nrings)
        slope = (rb - ra) / (yb - ya)
        for i in range(nr):
            t = i / (nr - 1)
            r = ra + (rb - ra) * t ** 0.8
            cnt = max(10, int(k_cnt * r * K))
            for j in range(cnt):
                ph = (j + rnd.random()) / cnt * two_pi
                c, s = math.cos(ph), math.sin(ph)
                rr = r * (1.0 + crink * t * (math.sin(9 * ph + 3 * t + phase) + 0.5 * math.sin(23 * ph + phase)))
                y = ya + (yb - ya) * t + rim_amp * t ** 3 * (abs(math.sin(6.5 * ph + phase)) - 0.5)
                tone = 0.18 + 0.22 * math.cos(9 * ph + 3 * t + phase) + 0.10 * math.sin(23 * ph) - 0.10 * (1 - t)
                P(rr * c, y, rr * s, norm((c, -slope * 0.8, s)), pal, tone)

    collar(0.24, 0.45, 0.34, 0.66, 18, 120, TISSUE, 0.07, 0.07, 0.4)
    collar(0.24, 0.56, 0.32, 0.50, 14, 100, TISSUE_LAV, 0.06, 0.06, 2.0)

   
    br = cone_r(BY) + 0.012
    nb = n1(110)
    for j in range(nb):
        ph = j / nb * two_pi
        c, s = math.cos(ph), math.sin(ph)
        for dy in (-0.016, -0.005, 0.005, 0.016):
            rr = br + KC * dy
            P(rr * c, BY + dy, rr * s, (c, -0.1, s), RIBBON, 0.28 + 0.12 * math.sin(3 * ph) + (0.12 if dy == 0.005 else 0.0))

    k0y = BY
    k0z = cone_r(BY) + 0.03
    e1 = (1.0, 0.0, 0.0)
    e2 = norm((0.0, 1.0, KC))
    nB = norm((0.0, -KC, 1.0))

    def bow(xx, yy, h):
        return (xx * e1[0] + yy * e2[0] + nB[0] * h,
                k0y + xx * e1[1] + yy * e2[1] + nB[1] * h,
                k0z + xx * e1[2] + yy * e2[2] + nB[2] * h)

    L, W = 0.20, 0.075
    nu, nv = n1(24), n1(9)
    for side in (-1, 1):
        alpha = 0.42
        dx2, dy2 = side * math.cos(alpha), math.sin(alpha)
        px, py = -dy2, dx2
        for iu in range(nu):
            u = 0.06 + 0.94 * iu / (nu - 1)
            wv = W * max(0.0, math.sin(math.pi * u ** 0.8)) ** 0.8 * min(1.0, 0.35 + u * 1.2)
            for iv in range(nv):
                v = iv / (nv - 1) * 2 - 1
                xx = dx2 * L * u + px * wv * v
                yy = dy2 * L * u + py * wv * v
                tone = 0.26 - 0.34 * (1 - abs(v)) * math.sin(math.pi * u) + (0.10 if abs(v) > 0.8 else 0.0)
                p = bow(xx, yy, 0.010)
                P(p[0], p[1], p[2], nB, RIBBON, tone, True, None, 0.01)
    for i in range(6):  # the knot
        for j in range(6):
            p = bow((i / 5 * 2 - 1) * 0.030, (j / 5 * 2 - 1) * 0.026, 0.020)
            P(p[0], p[1], p[2], nB, RIBBON, 0.40 - 0.08 * j / 5, True, None, 0.02)

   
    for i in range(9):
        a = i / 9 * two_pi + rnd.uniform(-0.2, 0.2)
        ca_, sa_ = math.cos(a), math.sin(a)
        spread = rnd.uniform(0.02, 0.07)
        ey = -0.56 - rnd.uniform(0, 0.03)
        ns = n1(26)
        for j in range(ns):
            t = j / (ns - 1)
            rad = 0.02 + (spread - 0.02) * t
            P(rad * ca_, (Y0 + 0.04) + (ey - Y0 - 0.04) * t, rad * sa_, (ca_, 0.0, sa_), GREENS, 0.0)
        P(spread * ca_, ey, spread * sa_, (ca_, -1.0, sa_), CUT_END, 0.2, True, "o", 0.01)
    for yy in (-0.43, -0.445):
        for j in range(24):
            ph = j / 24 * two_pi
            P(0.055 * math.cos(ph), yy, 0.055 * math.sin(ph), (math.cos(ph), 0.0, math.sin(ph)), TWINE, 0.25, True, None, 0.02)

   
    babies = []  
    for _ in range(n1(130)):
        a = rnd.random() * two_pi
        el = rnd.uniform(0.15, 1.45)
        rr = rnd.uniform(0.62, 0.88)
        babies.append((rr * math.cos(a) * math.cos(el), CEN[1] + rr * math.sin(el),
                       rr * math.sin(a) * math.cos(el), rnd.uniform(0, 6.28)))
    sparkles = []
    for _ in range(40):
        a = rnd.random() * two_pi
        rr = rnd.uniform(0.80, 1.05)
        sparkles.append((rr * math.cos(a), rnd.uniform(-0.3, 1.0), rr * math.sin(a),
                         rnd.uniform(0, 6.28), rnd.uniform(1.5, 4.0)))
    flies = []  
    for _ in range(12):
        flies.append((rnd.uniform(0.85, 1.15), rnd.uniform(-0.2, 0.9), rnd.uniform(0.4, 0.9) * rnd.choice((-1, 1)),
                      rnd.uniform(0, 6.28)))
    stars = [(rnd.random(), rnd.random(), rnd.uniform(0, 6.28), rnd.uniform(0.6, 2.2)) for _ in range(70)]

    sc = Scene()
    sc.pts, sc.flowers, sc.babies, sc.sparkles, sc.flies, sc.stars, sc.K = pts, flowers, babies, sparkles, flies, stars, K
    return sc


LEAF_OFFS = [(-0.7, 0.0), (-0.3, -0.45), (-0.3, 0.0), (-0.3, 0.45),
             (0.1, -0.5), (0.1, 0.0), (0.1, 0.5), (0.5, 0.0)]


def dynamic_points(t, K):
    out = []
    nu, nv = max(8, int(24 * K)), max(3, int(5 * K))
    for side in (-1, 1):  
        for i in range(nu):
            u = i / (nu - 1)
            sway = 0.035 * math.sin(t * 1.7 + side * 0.9 + u * 2.0) * u
            xo = side * (0.040 + 0.065 * u) + sway
            y = BY - 0.045 - 0.30 * u
            for j in range(nv):
                v = j / (nv - 1) * 2 - 1
                if u > 1 - 0.14 * (1 - abs(v)):
                    continue
                x, z, nn = on_cone(xo + 0.020 * v, y, 0.016)
                out.append((x, y, z, nn[0], nn[1], nn[2], RIBBON, 0.28 + 0.2 * math.sin(5 * u + side) + 0.08 * (1 - abs(v)),
                            True, None, 0.015))
    nc = max(14, int(28 * K))
    for k in range(4):  
        side = -1 if k % 2 == 0 else 1
        ph0 = k * 1.3
        for i in range(nc):
            u = i / (nc - 1)
            sway = 0.03 * math.sin(t * 1.9 + k) * u
            xo = side * (0.050 + 0.05 * u + 0.012 * k) + 0.016 * math.sin(u * math.pi * 7 + ph0) * (0.3 + u) + sway
            y = BY - 0.05 - (0.20 + 0.03 * k) * u
            x, z, nn = on_cone(xo, y, 0.018 + 0.018 * math.cos(u * math.pi * 7 + ph0) * u)
            out.append((x, y, z, nn[0], nn[1], nn[2], RIBBON, 0.32 + 0.2 * math.cos(u * 20 + k), True, None, 0.02))
    
    th = 0.16 * math.sin(t * 1.25)
    ax, ay = math.sin(th), -math.cos(th)
    px, py = math.cos(th), math.sin(th)
    p0x, p0y, ls = 0.0, BY - 0.02, 0.07
    tx, ty = p0x + ax * ls, p0y + ay * ls
    for k in range(6):
        u = k / 5
        x, z, nn = on_cone(p0x + ax * ls * u, p0y + ay * ls * u, 0.040)
        out.append((x, p0y + ay * ls * u, z, nn[0], nn[1], nn[2], TWINE, 0.0, True, None, 0.01))
    hw, hh = 0.050, 0.068
    gx, gy = max(5, int(6 * K)), max(7, int(8 * K))
    for i in range(gx):
        for j in range(gy):
            qx = (i / (gx - 1) * 2 - 1) * hw
            qy = j / (gy - 1) * 2 * hh
            edge = i in (0, gx - 1) or j in (0, gy - 1)
            x, z, nn = on_cone(tx + px * qx + ax * qy, ty + py * qx + ay * qy, 0.046)
            out.append((x, ty + py * qx + ay * qy, z, nn[0], nn[1], nn[2], TAG_PAL, 0.0 if edge else 0.26,
                        True, None, 0.02))
    x, z, nn = on_cone(tx + ax * hh, ty + ay * hh, 0.046)
    out.append((x, ty + ay * hh, z, nn[0], nn[1], nn[2], HEART_PRINT, 0.5, False, HEART, 0.06))
    return out



def layout(cols, rows, msg_rows):
    view_rows = max(6, rows - msg_rows - 1)
    scale = max(1.0, min((view_rows - 2) / 1.80, (cols - 2) / 6.6))  # leaves room at the sides
    return view_rows, scale


def draw_core(cam, zbuf, chars, colors, view_rows, cols):
    ca, sa, ct, st, cx, cy, sxs, scale = cam
    x, y, z = CEN
    xr = x * ca - z * sa
    zr = x * sa + z * ca
    yp = y - PIVOT_Y
    yt = yp * ct - zr * st
    zt = yp * st + zr * ct
    f = CAM_DIST / (CAM_DIST - zt)
    fx, fy = cx + xr * f * sxs, cy - yt * f * scale
    rx, ry = CORE_R * f * sxs, CORE_R * f * scale
    for row in range(max(0, int(fy - ry) - 1), min(view_rows, int(fy + ry) + 2)):
        dy = (row + 0.5 - fy) / ry
        zrow, crow, clrow = zbuf[row], chars[row], colors[row]
        for col in range(max(0, int(fx - rx) - 1), min(cols, int(fx + rx) + 2)):
            dx = (col + 0.5 - fx) / rx
            q = dx * dx + dy * dy
            if q >= 1.0:
                continue
            nzv = math.sqrt(1.0 - q)
            zz = zt + CORE_R * nzv
            if zz <= zrow[col]:
                continue
            oy, oz = -dy * CORE_R, nzv * CORE_R
            yw = CEN[1] + oy * ct + oz * st
            if yw < 0.27:
                continue
            ox = dx * CORE_R
            zr2 = -oy * st + oz * ct
            xo = ox * ca + zr2 * sa
            zo = -ox * sa + zr2 * ca
            h = ((int((xo + 4) * 20) * 73856093) ^ (int((yw + 4) * 20) * 19349663)
                 ^ (int((zo + 4) * 20) * 83492791)) & 7
            dot = dx * LX - dy * LY + nzv * LZ
            b = 0.30 + 0.35 * max(0.0, dot) + (h - 3.5) * 0.035
            b = min(0.999, max(0.0, b))
            zrow[col] = zz
            crow[col] = CORE_SHADE[int(b * len(CORE_SHADE))]
            clrow[col] = CORE_GREEN[int(b * len(CORE_GREEN))]


def draw_points(plist, cam, zbuf, chars, colors, view_rows, cols):
    ca, sa, ct, st, cx, cy, sxs, scale = cam
    cam_dist, piv = CAM_DIST, PIVOT_Y
    lx, ly, lz = LX, LY, LZ
    shade, ns = SHADE, len(SHADE)
    for x, y, z, nx, ny, nz, pal, tone, two, ov, zb in plist:
        xr = x * ca - z * sa
        zr = x * sa + z * ca
        yp = y - piv
        yt = yp * ct - zr * st
        zt = yp * st + zr * ct
        f = cam_dist / (cam_dist - zt)
        col = int(cx + xr * f * sxs)
        row = int(cy - yt * f * scale)
        if row < 0 or row >= view_rows or col < 0 or col >= cols:
            continue
        zz = zt + zb
        zrow = zbuf[row]
        if zz <= zrow[col]:
            continue
        nxr = nx * ca - nz * sa
        nzr = nx * sa + nz * ca
        nyt = ny * ct - nzr * st
        nzt = ny * st + nzr * ct
        dot = nxr * lx + nyt * ly + nzt * lz
        if two and dot < 0:
            dot = -dot * 0.55
        b = AMBIENT + 0.70 * (dot if dot > 0.0 else 0.0) + tone
        b = 0.0 if b < 0.0 else (0.999 if b > 0.999 else b)
        zrow[col] = zz
        chars[row][col] = ov or shade[int(b * ns)]
        colors[row][col] = pal[int(b * len(pal))]


def raster_flower(fl, g, t, cam, zbuf, chars, colors, view_rows, cols):
    ca, sa, ct, st, cx, cy, sxs, scale = cam
    x, y, z = fl.pos
    xr = x * ca - z * sa
    zr = x * sa + z * ca
    yp = y - PIVOT_Y
    yt = yp * ct - zr * st
    zt = yp * st + zr * ct
    f = CAM_DIST / (CAM_DIST - zt)
    fx, fy = cx + xr * f * sxs, cy - yt * f * scale
    R = fl.R * g * (1.0 + 0.03 * math.sin(t * 1.6 + fl.seed))  
    dim = -0.4 * (1.0 - min(1.0, max(0.0, (zt + 0.6) / 1.2)))  
    pal = fl.pal
    npal = len(pal)
    Rx, Ry = R * f * sxs, R * f * scale
    PS, NP = PETAL_SHADE, len(PETAL_SHADE)

    if fl.kind == TULIP:  
        rx, ry = Rx * 0.8, Ry * 1.35
        if ry < 0.5:
            return
        for row in range(max(0, int(fy - ry) - 1), min(view_rows, int(fy + ry) + 2)):
            dy = (row + 0.5 - fy) / ry
            v = (1 - dy) / 2
            if v < 0 or v > 1:
                continue
            hw = 0.62 * math.sin(math.pi * 0.5 * min(1.0, v * 1.5 + 0.05))
            if hw <= 0:
                continue
            for col in range(max(0, int(fx - rx) - 1), min(cols, int(fx + rx) + 2)):
                dx = (col + 0.5 - fx) / rx
                if abs(dx) > hw:
                    continue
                xn = dx / hw
                if v > 0.72 + 0.28 * math.cos(1.5 * math.pi * xn) ** 2:
                    continue
                if zt + 0.03 <= zbuf[row][col]:
                    continue
                seam = -0.25 if abs(abs(xn) - 0.33) < 0.12 and v > 0.3 else 0.0
                rim = -0.25 if abs(xn) > 0.84 or v < 0.06 else 0.0
                b = min(0.999, max(0.0, 0.52 - 0.3 * xn + 0.1 * v + seam + rim + dim))
                zbuf[row][col] = zt + 0.03
                chars[row][col] = PS[int(b * NP)]
                colors[row][col] = pal[int(b * npal)]
        return

    uxr, uyt, uzt = _rot(fl.u, ca, sa, ct, st)
    vxr, vyt, vzt = _rot(fl.v, ca, sa, ct, st)
    axr, ayt, azt = _rot(fl.axis, ca, sa, ct, st)
    m11, m12, m21, m22 = uxr * Rx, vxr * Rx, -uyt * Ry, -vyt * Ry
    big = max(abs(m11), abs(m12), abs(m21), abs(m22))
    if big < 0.55:  
        c0, r0 = int(fx), int(fy)
        if 0 <= r0 < view_rows and 0 <= c0 < cols and zt > zbuf[r0][c0] and big > 0.05:
            zbuf[r0][c0] = zt
            chars[r0][c0] = "o"
            colors[r0][c0] = GREENS[-1]
        return
    det = m11 * m22 - m12 * m21
    thr = 0.55 * big  
    if abs(det) < thr:
        det = thr if det >= 0 else -thr
    inv = 1.0 / det
    ex, ey = math.hypot(m11, m12), math.hypot(m21, m22)

    back = azt < -0.08  
    bl = 0.20 * (axr * LX + ayt * LY + azt * LZ)
    kz = R * fl.cup * azt
    off = (fl.seed + t * 0.3 + (1.0 - min(g, 1.0)) * 2.5) * INV_2PI
    kind, cr, base, slope = fl.kind, fl.cr, fl.base, fl.slope
    reach, tone, cpal = fl.reach, fl.tone, fl.cpal
    ncp = len(cpal) if cpal else 1

    for row in range(max(0, int(fy - ey) - 1), min(view_rows, int(fy + ey) + 2)):
        sy = row + 0.5 - fy
        zrow, crow, clrow = zbuf[row], chars[row], colors[row]
        shy = -0.26 * sy / ey
        for col in range(max(0, int(fx - ex) - 1), min(cols, int(fx + ex) + 2)):
            sx = col + 0.5 - fx
            a = (m22 * sx - m12 * sy) * inv
            b2 = (m11 * sy - m21 * sx) * inv
            s2 = a * a + b2 * b2
            if s2 > 1.0:
                continue
            zc = zt + R * (a * uzt + b2 * vzt) + kz * (1.0 - s2)
            if zc <= zrow[col]:
                continue
            s = math.sqrt(s2)
            u01 = math.atan2(b2, a) * INV_2PI + off
            ti = int((u01 % 1.0) * NTAB)
            if ti >= NTAB:
                ti = NTAB - 1
            rch = reach[ti]
            if s > rch:
                continue
            sh = shy - 0.20 * sx / ex  
            if back:
                if s < 0.5:
                    b = 0.30 + sh + dim * 0.5
                    b = min(0.999, max(0.0, b))
                    ch, color = "%", GREENS[int(b * len(GREENS))]
                else:
                    b = min(0.999, max(0.0, 0.30 + sh + dim - (0.2 if s > rch - 0.10 else 0.0)))
                    ch, color = PS[int(b * NP)], pal[int(b * npal)]
            elif kind == ROSE:
                sw = (s * 2.4 - u01) % 1.0  
                b = base + sh + bl + dim
                if sw < 0.22:
                    b -= 0.30
                elif sw > 0.82:
                    b += 0.16
                if s < 0.14:
                    b -= 0.22
                elif s > rch - 0.10:
                    b -= 0.28
                b = min(0.999, max(0.0, b))
                ch, color = PS[int(b * NP)], pal[int(b * npal)]
            elif kind == CLAVEL:  # stacked ruffled layers with toothed edges
                ring = (s * 3.2 + 0.30 * _zigzag(u01 * 13.0)) % 1.0
                b = base + sh + bl + dim + slope * (s - 0.5)
                if ring < 0.24:
                    b -= 0.30
                elif ring > 0.76:
                    b += 0.20
                if s > rch - 0.08:
                    b += 0.08
                b = min(0.999, max(0.0, b))
                ch, color = PS[int(b * NP)], pal[int(b * npal)]
            elif kind == MUERTO:  # many tiny petals packed in rings
                layer = int(s * 5.0)
                across = (u01 * (7 + 4 * layer) + 0.5 * layer) % 1.0
                along = (s * 5.0) % 1.0
                b = (base + sh + bl + dim + 0.34 * (math.sin(math.pi * across) - 0.64)
                     + 0.28 * (along - 0.5))
                b = min(0.999, max(0.0, b))
                ch, color = PS[int(b * NP)], pal[int(b * npal)]
            elif s < cr:  
                if kind == SUN:  
                    chk = (int(s * 9.0) + int((u01 % 1.0) * 23.0)) & 1
                    b = 0.30 + 0.38 * chk + 0.5 * sh + 0.5 * bl + 0.5 * dim
                    ch = "@" if chk else "o"
                else:
                    b = 0.55 + 1.5 * sh + dim
                    ch = "@" if s < cr * 0.55 else "o"
                b = min(0.999, max(0.0, b))
                color = cpal[int(b * ncp)]
            else:
                b = base + sh + tone[ti] + bl + dim + slope * (s - 0.5)
                if s > rch - 0.10:
                    b -= 0.25  
                b = min(0.999, max(0.0, b))
                ch, color = PS[int(b * NP)], pal[int(b * npal)]
            zrow[col] = zc
            crow[col] = ch
            clrow[col] = color


# --- blue monarch butterflies -------------------------------------------------
NUM_BUTTERFLIES = 7          # change this to have more or fewer
BF_BLUE = [20, 26, 27, 33, 39, 45, 81]
BF_BORDER = 19
BF_VEIN = 18
BF_DOT = 255
BF_BODY = 103
BF_FILL = "+*#%"


class Butterfly:
    __slots__ = ("x", "y", "vx", "vy", "z", "tx", "ty", "phase", "speed", "size",
                 "mode", "timer", "cool", "delay", "hub", "ang", "side")


BOUQUET_R = 1.12             # round space the bouquet takes up: nothing ever enters it
BOUQUET_Y = 0.14
FRONT = 1.35


class Zone:
    """Where the bouquet is on screen, so butterflies and bees can float around it."""

    def __init__(self, cols, view_rows, scale):
        self.sx = 2.0 * scale / cols      # screen width and height of one bouquet unit
        self.sy = scale / view_rows
        self.cy = (1 + (TOP_Y - BOUQUET_Y) * scale) / view_rows
        self.bf_pad = max(0.20, 2.8 / scale)    # half the size of a butterfly
        self.bee_pad = max(0.12, 2.4 / scale)   # half the size of a bee

    def covers(self, x, y, pad):
        r = BOUQUET_R + pad
        return ((x - 0.5) / (r * self.sx)) ** 2 + ((y - self.cy) / (r * self.sy)) ** 2 < 1.0

    def keep_out(self, b, pad):
        """Never let it touch the bouquet: slide it back out to its own side."""
        r = BOUQUET_R + pad
        dy = (b.y - self.cy) / (r * self.sy)
        if abs(dy) >= 1.0:
            return
        edge = r * self.sx * math.sqrt(1.0 - dy * dy)
        if (b.x - 0.5) * b.side < edge:
            b.x = 0.5 + b.side * edge
            if b.vx * b.side < 0:
                b.vx = 0.0

    def spot(self, side, pad):
        """A random free point beside the bouquet: left (-1) or right (1)."""
        for _ in range(60):
            x = random.uniform(0.04, 0.46) if side < 0 else random.uniform(0.54, 0.96)
            y = random.uniform(0.07, 0.9)
            if not self.covers(x, y, pad + 0.04):
                return x, y
        return (0.05 if side < 0 else 0.95), random.uniform(0.07, 0.9)


def new_butterfly(i):
    b = Butterfly()
    b.side = -1 if i % 2 == 0 else 1   # half on the left, half on the right
    if INTRO:  # they fly in from both sides once the flowers are opening
        b.x, b.delay = (-0.12 if i % 2 == 0 else 1.12), 2.5 + i * 0.45
    else:
        b.x, b.delay = (0.08 if i % 2 == 0 else 0.92), 0.0
    b.y = random.uniform(0.12, 0.75)
    b.vx = b.vy = 0.0
    b.z = FRONT
    b.tx, b.ty = b.x, b.y
    b.phase = random.uniform(0, 6.28)
    b.speed = random.uniform(0.17, 0.27)
    b.size = random.uniform(0.14, 0.175)
    b.mode, b.timer, b.cool = "free", 0.0, random.uniform(1.0, 5.0)
    b.hub, b.ang = None, 0.0
    return b


def _bf_wander(b, zone, cool=None):
    """Pick a new place to float to, on its own side of the bouquet."""
    b.mode = "free"
    b.tx, b.ty = zone.spot(b.side, zone.bf_pad)
    b.timer = random.uniform(2.5, 5.0)
    if cool is not None:
        b.cool = cool


def update_butterflies(bugs, t, dt, aspect, zone):
    while len(bugs) < NUM_BUTTERFLIES:
        bugs.append(new_butterfly(len(bugs)))
    awake = [b for b in bugs if t >= b.delay]

    # two free butterflies that meet on the same side start dancing around each other
    for i, a in enumerate(awake):
        for b in awake[i + 1:]:
            if (a.mode == "free" and b.mode == "free" and a.cool <= 0 and b.cool <= 0
                    and math.hypot((a.x - b.x) * aspect, a.y - b.y) < 0.30
                    and a.side == b.side
                    and 0.05 < a.x < 0.95 and 0.05 < b.x < 0.95):
                hub = [min(0.9, max(0.1, (a.x + b.x) / 2)), min(0.78, max(0.2, (a.y + b.y) / 2))]
                while zone.covers(hub[0], hub[1], zone.bf_pad + 0.10) and 0.1 < hub[0] < 0.9:
                    hub[0] += a.side * 0.01
                length = random.uniform(3.5, 5.5)
                start = math.atan2(a.y - hub[1], (a.x - hub[0]) * aspect)
                for bug, offset in ((a, 0.0), (b, math.pi)):
                    bug.mode, bug.hub, bug.ang, bug.timer = "dance", hub, start + offset, length

    for b in awake:
        b.timer -= dt
        b.cool = max(0.0, b.cool - dt)
        gain, top = 1.8, b.speed

        if b.mode == "free":
            if b.timer <= 0 or math.hypot((b.tx - b.x) * aspect, b.ty - b.y) < 0.06:
                _bf_wander(b, zone)
        else:  # dancing
            b.ang += dt * 2.3
            b.tx = b.hub[0] + math.cos(b.ang) * 0.12 / aspect
            b.ty = b.hub[1] + math.sin(b.ang) * 0.14
            gain, top = 5.0, 0.55
            if b.timer <= 0:
                _bf_wander(b, zone, cool=random.uniform(9.0, 15.0))

        dx, dy = b.tx - b.x, b.ty - b.y
        d = math.hypot(dx * aspect, dy) or 1e-6
        sp = min(top, d * gain)
        wx, wy = dx / d * sp, dy / d * sp
        if b.mode == "free":  # fluttery, irregular path
            wx += 0.05 * math.cos(t * 3.1 + b.phase) / aspect
            wy += 0.09 * math.sin(t * 5.3 + b.phase)
            for o in awake:  # keep a little distance from the others
                gap = math.hypot((b.x - o.x) * aspect, b.y - o.y)
                if o is not b and 1e-6 < gap < 0.24:
                    wx += (b.x - o.x) / gap * (0.24 - gap) * 1.5
                    wy += (b.y - o.y) / gap * (0.24 - gap) * 1.5
        k = min(1.0, dt * (6.0 if b.mode == "dance" else 3.0))
        b.vx += (wx - b.vx) * k
        b.vy += (wy - b.vy) * k
        b.x += b.vx * dt
        b.y = min(0.95, max(0.04, b.y + b.vy * dt))
        zone.keep_out(b, zone.bf_pad)


def wing_cell(lx, ly, spread):
    """Character and colour at (lx, ly) of a butterfly (-1..1), or None if empty there."""
    ax = abs(lx)
    if ax < 0.075 and -0.38 < ly < 0.58:
        return ("o" if ly < -0.18 else "|"), BF_BODY
    if -0.78 < ly <= -0.38 and abs(ax - (0.04 + (-0.38 - ly) * 0.55)) < 0.05:
        return ("\\" if lx < 0 else "/"), BF_BODY
    wx = ax / spread
    if wx < 0.04:
        return None
    # forewing: long ellipse pointing up and out. hindwing: rounder, below
    dx, dy = wx - 0.52, ly + 0.27
    u, v = dx * 0.85 - dy * 0.52, dx * 0.52 + dy * 0.85
    fore = (u / 0.64) ** 2 + (v / 0.38) ** 2
    hind = ((wx - 0.38) / 0.43) ** 2 + ((ly - 0.37) / 0.41) ** 2
    q = min(fore, hind)
    if q > 1.0:
        return None
    around = math.atan2(v, u) if fore <= hind else math.atan2(ly - 0.37, wx - 0.38)
    if q > 0.60 and wx > 0.28:  # dark monarch border with white dots
        if 0.74 < q and int((around + math.pi) * 4.5) % 2 == 0:
            return "o", BF_DOT
        return "#", BF_BORDER
    vein = (math.atan2(ly - 0.03, wx) * 3.4) % 1.0
    if vein < 0.13 and wx > 0.25:
        return "%", BF_VEIN
    light = min(0.999, max(0.0, 1.05 - q - 0.12 * ly))
    return BF_FILL[int(light * len(BF_FILL))], BF_BLUE[int(light * len(BF_BLUE))]


def draw_butterflies(bugs, t, scale, zbuf, chars, colors, view_rows, cols, daylight=0.0, fill=None):
    for b in bugs:
        if t < b.delay:
            continue
        z = b.z
        spread = 0.28 + 0.72 * abs(math.cos(t * 6.5 + b.phase))
        half = max(2.5, scale * b.size * 1.1)  # half height, in rows
        fx, fy = b.x * cols, b.y * view_rows
        lean = max(-0.45, min(0.45, b.vx * 1.8))
        cl, sl = math.cos(lean), math.sin(lean)
        reach = half * 1.3
        for row in range(max(0, int(fy - reach) - 1), min(view_rows, int(fy + reach) + 2)):
            py = (row + 0.5 - fy) / half
            for col in range(max(0, int(fx - 2 * reach) - 1), min(cols, int(fx + 2 * reach) + 2)):
                if z <= zbuf[row][col]:
                    continue
                px = (col + 0.5 - fx) / (2 * half)
                cell = wing_cell(px * cl + py * sl, py * cl - px * sl, spread)
                if cell:
                    zbuf[row][col] = z
                    ch, color = cell
                    if daylight > 0.5 and fill is not None:  # filled by day, like the bouquet
                        color = creature_block(fill, (row, col), ch, color, BUTTERFLY_BLOCKS)
                    chars[row][col], colors[row][col] = ch, color


# --- day and night, and bees ---------------------------------------------------
NUM_BEES = 7                 # change this to have more or fewer
DAWN_SECONDS = 3.0           # how long sunrise and sunset take
DAY_SKY = [68, 74, 75, 111, 117, 153]      # top to bottom
DAWN_SKY = [(0.16, 17), (0.32, 54), (0.48, 96), (0.64, 138), (0.80, 110)]
DAY_INK = [52, 53, 89, 125, 161, 125, 89, 53]
BEE_YELLOW = 220
BEE_DARK = 16
BEE_WING = 231
NIGHT_BEE = {16: 94, 236: 242}
RAINBOW = [196, 208, 226, 46, 39, 63, 129]   # from the outer band to the inner one
RAINBOW_Y = -0.50            # height of the centre of the arc, in bouquet units
RAINBOW_SECONDS = 3.0        # how long it takes to appear


# --- colours used only by day, so everything stands out on the light sky ----------
# one day version of every bouquet palette, with the same number of shades
# (from the darkest to the brightest), so no shadow or texture gets lost
DAY_PALETTES = {
    "ROSE_RED": [52, 88, 124, 160, 161, 196, 197],
    "ROSE_BLUSH": [53, 89, 125, 161, 162, 198, 205],
    "ROSE_PEACH": [52, 88, 94, 130, 166, 167, 202],
    "ROSE_LAV": [53, 54, 55, 91, 92, 128, 129],
    "ROSE_CORAL": [52, 88, 124, 130, 160, 166, 202],
    "CLAVEL_ROJO": [52, 88, 124, 125, 160, 161, 196],
    "CLAVEL_ROSA": [53, 89, 90, 126, 127, 163, 199],
    "CLAVEL_BLANCO": [90, 127, 128, 164, 165, 170],
    "MUERTO_NARANJA": [52, 88, 124, 130, 166, 202, 208],
    "MUERTO_AMBAR": [58, 94, 130, 166, 136, 172, 208],
    "SUN_PETAL": [94, 130, 166, 136, 172, 208],
    "GOLD_CENTER": [58, 94, 130, 166, 172],
    "SAKURA_PAL": [89, 90, 126, 127, 163, 164, 200],
    "SAKURA_CENTER": [52, 53, 89, 125, 161],
    "LILY_PINK": [52, 89, 125, 161, 197, 198, 204],
    "LILY_WHITE": [53, 54, 91, 128, 134, 170],
    "LILY_CENTER": [58, 94, 130, 136, 172],
    "DAISY_WHITE": [125, 161, 162, 197, 198, 199],
    "ASTER": [54, 55, 91, 92, 128, 129],
    "TULIP_RED": [52, 88, 124, 160, 196, 197],
    "TULIP_PINK": [89, 125, 161, 162, 198, 205],
    "TULIP_YELLOW": [94, 130, 136, 172, 208, 214],
    "TULIP_PURPLE": [53, 54, 55, 91, 92, 129],
    "BLUE": [17, 18, 19, 20, 56, 57, 63],
    "LAVENDER": [17, 54, 55, 56, 57, 93, 99],
    "GREENS": [22, 22, 23, 58, 28, 29, 64, 34],
    "EUCALYPTUS": [22, 22, 23, 24, 58, 29, 30, 64, 65],
    "PAPER_PINK": [52, 89, 125, 161, 162, 168, 169],
    "PAPER_LAV": [53, 54, 91, 97, 98, 134, 140],
    "PAPER_CREAM": [58, 94, 130, 131, 166, 167, 172, 173],
    "TISSUE": [89, 126, 127, 132, 133, 169, 170],
    "TISSUE_LAV": [54, 55, 61, 97, 98, 99, 134],
    "RIBBON": [52, 88, 124, 160, 196, 197, 203, 204],
    "HEART_PRINT": [52, 88, 124, 160],
    "TWINE": [58, 94, 130, 136],
    "TAG_PAL": [58, 94, 130, 136, 172, 178],
    "CUT_END": [58, 64, 100],
}
# (the list the flowers use, its night colours, its day colours)
PALETTE_SWAPS = [(globals()[name], list(globals()[name]), shades)
                 for name, shades in DAY_PALETTES.items()]


def use_day_palettes(day):
    """Change the bouquet colours in place: the flowers keep using the same lists."""
    for palette, night, light in PALETTE_SWAPS:
        palette[:] = light if day else night


DAY_SPARKLES = (199, 129, 125)              # "*", "+" and the little dot
DAY_TRAIL = (202, 199, 161, 125)            # the lights that go around the bouquet
DAY_BABY = (90, 54)                         # the tiny flowers: star and dot
DAY_HEARTS = {161: 124, 197: 160, 204: 196, 205: 198, 211: 161, 218: 125}
DAY_PETALS = {175: 125, 211: 161, 217: 160, 218: 162, 224: 198, 225: 129}


# --- by day the bouquet is filled with colour, like the rainbow --------------------
DAY_BRIGHT = True        # True: same bright colours as at night. False: deeper day colours


def xterm_rgb(color):
    """Red, green and blue (0..1) of a colour number between 16 and 255."""
    if color >= 232:
        grey = (8 + 10 * (color - 232)) / 255.0
        return grey, grey, grey
    steps = (0, 95, 135, 175, 215, 255)
    v = color - 16
    return tuple(steps[i] / 255.0 for i in (v // 36, (v // 6) % 6, v % 6))


XTERM = {c: xterm_rgb(c) for c in range(16, 256)}


def texture_ink(color):
    """Colour of the symbol over a filled cell: darker, or lighter on dark cells."""
    r, g, b = XTERM[color]
    if 0.3 * r + 0.59 * g + 0.11 * b < 0.22:
        want = [v + (1.0 - v) * 0.35 for v in (r, g, b)]
    elif min(r, g, b) > 0.75 and max(r, g, b) - min(r, g, b) < 0.2:
        return 181       # soft pink over white
    else:
        want = [v * 0.62 for v in (r, g, b)]
    return min(XTERM, key=lambda c: sum((x - y) ** 2 for x, y in zip(XTERM[c], want)))


TEXTURE_INK = {c: texture_ink(c) for c in XTERM}


def solid_bouquet(chars, colors, zbuf, view_rows, cols):
    """Fill every cell of the bouquet and close its small holes. Returns the backgrounds."""
    fill = {}
    for r in range(view_rows):
        for c in range(cols):
            if zbuf[r][c] > -40:  # only the bouquet is this close
                color = colors[r][c]
                if color in TEXTURE_INK:
                    fill[(r, c)] = color
                    colors[r][c] = TEXTURE_INK[color]
    around = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
    for _ in range(2):  # the holes between petals and leaves get a shadow colour
        # only empty cells touching the bouquet can be holes
        edge = {(r + a, c + b) for r, c in fill for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1))}
        holes = {}
        for r, c in edge.difference(fill):
            if 0 <= r < view_rows and 0 <= c < cols:
                near = [fill[(r + a, c + b)] for a, b in around if (r + a, c + b) in fill]
                if len(near) >= 5:
                    holes[(r, c)] = max(near, key=near.count)
        for (r, c), color in holes.items():
            fill[(r, c)] = TEXTURE_INK[color]
            chars[r][c], colors[r][c], zbuf[r][c] = ":", color, -39.0
    return fill


THIN_PARTS = "\\/'-"        # antennae and stinger stay as thin lines
# colour of a creature -> (background, colour of the symbol over it); the rest keep their own
BUTTERFLY_BLOCKS = {BF_DOT: (16, 255), BF_BORDER: (16, 19), BF_VEIN: (17, 27), BF_BODY: (16, 103)}
BEE_BLOCKS = {BEE_DARK: (16, 94), 236: (16, 242), BEE_WING: (231, 153), 195: (195, 117)}


def creature_block(fill, cell, ch, color, blocks):
    """Fill the cell of a bee or butterfly; returns the colour for its symbol."""
    if ch in THIN_PARTS:
        fill.pop(cell, None)
        return 16
    back, ink = blocks.get(color) or (color, TEXTURE_INK[color])
    fill[cell] = back
    return ink


# --- buttons: the sun or the moon, and a music note ---------------------------------
SKY_BUTTON_Y = 0.19          # height of the sun and the moon, as a part of the screen


def sky_buttons(cols, view_rows, scale):
    """Screen areas that react to a click: {key it stands for: (left, top, right, bottom)}."""
    r = max(2.0, scale * 0.12)
    sx, sy = cols * 0.86, view_rows * SKY_BUTTON_Y
    return {"d": (int(sx - r * 2.8), int(sy - r * 1.6), int(sx + r * 2.8), int(sy + r * 1.6)),
            " ": (1, 0, 6, 2)}


def button_at(col, row, buttons):
    for key, (left, top, right, bottom) in buttons.items():
        if left <= col <= right and top <= row <= bottom:
            return key
    return ""


def draw_moon(t, daylight, plot, cols, view_rows, scale):
    """The night button: a crescent moon where the sun comes up, which sets at dawn."""
    r = max(2.0, scale * 0.12)
    sx = cols * 0.86
    sy = view_rows * (SKY_BUTTON_Y + 0.96 * daylight)
    for row in range(int(sy - r * 1.2), int(sy + r * 1.2) + 1):
        for col in range(int(sx - r * 2.4), int(sx + r * 2.4) + 1):
            dx, dy = (col + 0.5 - sx) / (2 * r), (row + 0.5 - sy) / r
            d = math.hypot(dx, dy)
            if d <= 1.0 and math.hypot(dx - 0.55, dy + 0.25) > 0.85:
                plot(col, row, -79, "@" if d < 0.8 else "#", 230 if d < 0.8 else 187)
    # a few soft twinkles around it, so it looks like something to touch
    for i, (ox, oy) in enumerate(((-1.7, -0.6), (1.4, -1.0), (1.7, 0.7), (-1.4, 1.0))):
        glow = math.sin(t * 1.6 + i * 1.7)
        if glow > 0.1:
            plot(int(sx + ox * 2 * r), int(sy + oy * r), -79,
                 "+" if glow > 0.7 else "\u00b7", 230 if glow > 0.7 else 187)


def draw_song_button(paused, daylight, chars, colors, paint):
    """A small note at the top left; it turns into a play arrow while the song is paused."""
    back, ink = (225, 89) if daylight > 0.5 else (53, 225)
    for i, ch in enumerate(" \u25ba " if paused else " \u266b "):
        chars[1][2 + i], colors[1][2 + i] = ch, ink
        paint[(1, 2 + i)] = back


def sky_color(daylight, row, rows):
    """Background colour of a row, or None at night (keeps the terminal's own)."""
    if daylight <= 0.02:
        return None
    for limit, color in DAWN_SKY:
        if daylight < limit:
            return color
    return DAY_SKY[min(len(DAY_SKY) - 1, row * len(DAY_SKY) // max(1, rows))]


def draw_day_sky(t, daylight, plot, cols, view_rows, scale):
    # the sun rises from below on the right
    r = max(2.0, scale * 0.12)
    sx = cols * 0.86
    sy = view_rows * (1.15 - 0.96 * daylight)
    for row in range(int(sy - r * 1.9), int(sy + r * 1.9) + 1):
        for col in range(int(sx - r * 3.8), int(sx + r * 3.8) + 1):
            dx, dy = (col + 0.5 - sx) / (2 * r), (row + 0.5 - sy) / r
            d = math.hypot(dx, dy)
            if d <= 1.0:
                plot(col, row, -85, "@" if d < 0.65 else "#", 226 if d < 0.65 else 220)
            elif 1.25 < d < 1.85:
                a = math.atan2(dy, dx) + t * 0.15
                if abs(math.sin(a * 5)) < 0.22:
                    plot(col, row, -86, "*", 227)
    if daylight < 0.7:
        return
    for base, height, speed, size in ((0.10, 0.20, 0.012, 1.0), (0.52, 0.09, 0.008, 0.75),
                                      (0.85, 0.46, 0.016, 0.85)):
        cx = (((base + t * speed) % 1.4) - 0.2) * cols
        cy = height * view_rows
        r = max(1.5, scale * 0.085 * size)
        puffs = ((-2.4, 0.25, 0.75), (-0.8, -0.2, 1.05), (0.9, 0.0, 0.95), (2.4, 0.3, 0.65))
        for row in range(int(cy - r * 1.4), int(cy + r * 1.2) + 1):
            for col in range(int(cx - r * 7), int(cx + r * 7) + 1):
                px, py = (col + 0.5 - cx) / (2 * r), (row + 0.5 - cy) / r
                q = min(((px - a) ** 2 + (py - b) ** 2) / (c * c) for a, b, c in puffs)
                if q <= 1.0 and py < 0.75:
                    plot(col, row, -84, "#" if q < 0.45 else ":", 231 if q < 0.7 else 255)


class Bee:
    __slots__ = ("x", "y", "vx", "vy", "z", "tx", "ty", "phase", "speed", "face",
                 "mode", "timer", "leader", "side")


def new_bee(i):
    b = Bee()
    b.side = -1 if i % 2 == 0 else 1
    b.x = -0.1 if i % 2 == 0 else 1.1
    b.y = random.uniform(0.1, 0.8)
    b.vx = b.vy = 0.0
    b.z = FRONT
    b.tx, b.ty = b.x, b.y
    b.phase = random.uniform(0, 6.28)
    b.speed = random.uniform(0.28, 0.40)
    b.face = 1 if b.x < 0.5 else -1
    b.mode, b.timer = "free", 0.0
    b.leader = None
    return b


def update_bees(bees, t, dt, aspect, zone):
    if INTRO and t < 3.0:  # wait for the flowers to open
        return
    while len(bees) < NUM_BEES:
        bees.append(new_bee(len(bees)))
    for b in bees:
        b.timer -= dt
        if b.mode == "follow" and b.timer <= 0:
            b.mode, b.leader, b.timer = "free", None, 0.0

        arrived = math.hypot((b.tx - b.x) * aspect, b.ty - b.y) < 0.06
        if b.mode == "free" and (b.timer <= 0 or arrived):
            others = [o for o in bees if o is not b and o.mode == "free" and o.side == b.side]
            if others and random.random() < 0.3:  # buzz after a neighbour
                b.mode, b.leader, b.timer = "follow", random.choice(others), random.uniform(2.0, 4.0)
            else:
                b.tx, b.ty = zone.spot(b.side, zone.bee_pad)
                b.timer = random.uniform(1.0, 2.8)
        if b.mode == "follow":
            side = -1 if b.leader.vx > 0 else 1
            b.tx = min(0.97, max(0.03, b.leader.x + side * 0.14 / aspect))
            b.ty = min(0.93, max(0.05, b.leader.y + 0.04 * math.sin(t * 4 + b.phase)))

        dx, dy = b.tx - b.x, b.ty - b.y
        d = math.hypot(dx * aspect, dy) or 1e-6
        sp = min(b.speed, d * 3.0)
        wx, wy = dx / d * sp, dy / d * sp
        wx += 0.07 * math.cos(t * 7.3 + b.phase) / aspect  # zig-zag buzzing
        wy += 0.14 * math.sin(t * 9.1 + b.phase)
        k = min(1.0, dt * 5.0)
        b.vx += (wx - b.vx) * k
        b.vy += (wy - b.vy) * k
        b.x += b.vx * dt
        b.y = min(0.96, max(0.03, b.y + b.vy * dt))
        if abs(b.vx) > 0.04:
            b.face = 1 if b.vx > 0 else -1
        zone.keep_out(b, zone.bee_pad)


def bee_cell(u, v, flap):
    """Character and colour at (u, v) of a bee looking towards +u, or None."""
    if (u - 0.62) ** 2 / 0.10 + (v - 0.18) ** 2 / 0.12 <= 1.0:  # head
        if abs(u - 0.70) < 0.12 and abs(v - 0.08) < 0.17:
            return "o", 231
        return "@", 236
    if ((u + 0.14) / 0.64) ** 2 + ((v - 0.28) / 0.50) ** 2 <= 1.0:  # striped body
        if int((u + 0.80) * 3.6) % 2:
            return "#", BEE_DARK
        return ("%" if v > 0.45 else "#"), (214 if v > 0.45 else BEE_YELLOW)
    if -0.98 < u <= -0.76 and abs(v - 0.30) < 0.22:
        return "-", BEE_DARK
    for wu, width in ((-0.32, 0.27), (0.16, 0.22)):  # two beating wings
        height = 0.22 + 0.36 * flap
        q = ((u - wu) / width) ** 2 + ((v - (-0.18 - height * 0.7)) / height) ** 2
        if q <= 1.0:
            return ("o" if q > 0.45 else ":"), (BEE_WING if q > 0.45 else 195)
    if 0.66 < u < 0.98 and -0.62 < v < -0.14 and abs(v - (-0.14 - (u - 0.66) * 1.5)) < 0.17:
        return "'", 236
    return None


def draw_bees(bees, t, scale, zbuf, chars, colors, view_rows, cols, daylight=0.0, fill=None):
    for b in bees:
        z = b.z
        fx, fy = b.x * cols, b.y * view_rows
        flap = abs(math.sin(t * 19.0 + b.phase))
        half = max(2.2, scale * 0.095 * 1.1)
        for row in range(max(0, int(fy - half) - 1), min(view_rows, int(fy + half) + 2)):
            v = (row + 0.5 - fy) / half
            for col in range(max(0, int(fx - 2 * half) - 1), min(cols, int(fx + 2 * half) + 2)):
                if z <= zbuf[row][col]:
                    continue
                cell = bee_cell((col + 0.5 - fx) / (2 * half) * b.face, v, flap)
                if cell:
                    zbuf[row][col] = z
                    ch, color = cell
                    if daylight < 0.5:  # lighter outlines so they show on the night sky
                        color = NIGHT_BEE.get(color, color)
                    elif daylight > 0.5 and fill is not None:  # filled by day
                        color = creature_block(fill, (row, col), ch, color, BEE_BLOCKS)
                    chars[row][col], colors[row][col] = ch, color


def paint_rainbow(paint, zbuf, zone, grown, cols, view_rows, scale):
    """An arc that rises at both sides and goes behind the bouquet, never over it."""
    outer = min(1.7, cols / (4.0 * scale) - 0.03)
    band = 0.49 / len(RAINBOW)
    for r in range(view_rows):
        up = max(0.0, TOP_Y - (r + 0.5 - 1) / scale - RAINBOW_Y)  # straight legs below
        for c in range(cols):
            wx = (c + 0.5 - cols / 2) / (2.0 * scale)
            i = int((outer - math.hypot(wx, up)) // band)
            if not 0 <= i < len(RAINBOW) or math.atan2(up, wx) < math.pi * (1.0 - grown) - 1e-9:
                continue
            if zone.covers((c + 0.5) / cols, (r + 0.5) / view_rows, 0.0):
                continue
            if zbuf[r][c] < -1e8 or zbuf[r][c] == -50:  # open sky, hearts and petals
                paint[(r, c)] = RAINBOW[i]


def compose(chars, colors, rows, cols, daylight, paint=None):
    """Turn the grid into one string of coloured text, painting the sky by day."""
    out_lines = []
    for r in range(rows):
        rc, rcol = chars[r], colors[r]
        sky = sky_color(daylight, r, rows)
        last, back = -1, sky
        parts = [] if sky is None else ["\033[48;5;%dm" % sky]
        for c in range(cols):
            ch = rc[c]
            if paint:
                wanted = paint.get((r, c), sky)
                if wanted != back:
                    back = wanted
                    parts.append("\033[49m" if back is None else "\033[48;5;%dm" % back)
            if ch != " " and rcol[c] != last:
                last = rcol[c]
                parts.append("\033[38;5;%dm" % last)
            parts.append(ch)
        if back != sky:
            parts.append("\033[49m" if sky is None else "\033[48;5;%dm" % sky)
        # erase to the end of the line with the right background
        parts.append(RESET + "\033[K" if sky is None else "\033[K" + RESET)
        out_lines.append("".join(parts))
    sky = sky_color(daylight, rows - 1, rows)
    spare = "\033[K" if sky is None else "\033[48;5;%dm\033[K" % sky  # unused bottom row
    return "\033[H" + "\n".join(out_lines) + "\n" + spare + RESET


def render(scene, t, ang, cols, rows, view_rows, scale, hearts, petals, msg, paused,
           bugs=(), bees=(), daylight=0.0, rainbow=0.0):
    chars = [[" "] * cols for _ in range(rows)]
    colors = [[0] * cols for _ in range(rows)]
    zbuf = [[-1e9] * cols for _ in range(rows)]

    tilt = TILT + 0.035 * math.sin(t * 0.5)
    ca, sa = math.cos(ang), math.sin(ang)
    ct, st = math.cos(tilt), math.sin(tilt)
    sxs = scale * 2.0
    cx = cols / 2
    cy = 1 + (TOP_Y - PIVOT_Y) * scale
    cam = (ca, sa, ct, st, cx, cy, sxs, scale)

    def plot(col, row, z, ch, color):
        if 0 <= row < view_rows and 0 <= col < cols and z > zbuf[row][col]:
            zbuf[row][col] = z
            chars[row][col] = ch
            colors[row][col] = color

    def project(x, y, z):
        xr = x * ca - z * sa
        zr = x * sa + z * ca
        yp = y - PIVOT_Y
        yt = yp * ct - zr * st
        zt = yp * st + zr * ct
        f = CAM_DIST / (CAM_DIST - zt)
        return int(cx + xr * f * sxs), int(cy - yt * f * scale), zt

   
    ink = DAY_INK if daylight > 0.5 else MSG_COLORS
    use_day_palettes(daylight > 0.5 and not DAY_BRIGHT)
    if daylight > 0.02:
        draw_day_sky(t, daylight, plot, cols, view_rows, scale)
    if daylight < 0.45:
        draw_moon(t, daylight, plot, cols, view_rows, scale)
    for sx_, sy_, ph, spd in (scene.stars if daylight < 0.3 else ()):
        tw = math.sin(t * spd + ph)
        col, row = int(sx_ * cols), int(sy_ * view_rows)
        if tw > 0.93:
            plot(col, row, -80, "+", 252)
        elif tw > 0.5:
            plot(col, row, -80, "\u00b7", 247)
        elif tw > 0.0:
            plot(col, row, -80, "\u00b7", 240)
    for x, y, _, phase, color in hearts:
        col = int((x + 0.015 * math.sin(t * 1.2 + phase)) * cols) % cols
        if daylight > 0.5:
            color = DAY_HEARTS.get(color, color)
        plot(col, int(y * view_rows), -50, HEART, color)
    for x, y, _, phase, color in petals:
        col = int((x + 0.04 * math.sin(t * 0.9 + phase)) * cols) % cols
        if daylight > 0.5:
            color = DAY_PETALS.get(color, color)
        plot(col, int(y * view_rows), -50, PETAL_CHARS[int(t * 2.2 + phase * 3) % 4], color)

    # --- the bouquet
    draw_core(cam, zbuf, chars, colors, view_rows, cols)
    for fl in scene.flowers:
        g = ease_out_back((t - fl.delay) / 1.1) if INTRO else 1.0
        if g > 0.02:
            raster_flower(fl, g, t, cam, zbuf, chars, colors, view_rows, cols)
    draw_points(scene.pts, cam, zbuf, chars, colors, view_rows, cols)
    draw_points(dynamic_points(t, scene.K), cam, zbuf, chars, colors, view_rows, cols)
    solid = solid_bouquet(chars, colors, zbuf, view_rows, cols) if daylight > 0.5 else {}
    draw_butterflies(bugs, t, scale, zbuf, chars, colors, view_rows, cols, daylight, solid)
    draw_bees(bees, t, scale, zbuf, chars, colors, view_rows, cols, daylight, solid)

 
    show = 1.0 if not INTRO else min(1.0, max(0.0, (t - 2.5) / 2.0))
    if show > 0:
        for i, (x, y, z, phase) in enumerate(scene.babies):
            if i / len(scene.babies) > show:
                break
            col, row, zt = project(x, y, z)
            star = math.sin(t * 2 + phase) > 0.6
            shades = DAY_BABY if daylight > 0.5 else (231, 255)
            plot(col, row, zt + 0.02, "*" if star else "\u00b7", shades[0] if star else shades[1])
        glow = DAY_SPARKLES if daylight > 0.5 else (231, 225, 218)
        for x, y, z, phase, speed in scene.sparkles:
            col, row, zt = project(x, y, z)
            tw = math.sin(t * speed + phase)
            if tw > 0.85:
                plot(col, row, zt, "*", glow[0])
            elif tw > 0.4:
                plot(col, row, zt, "+", glow[1])
            elif tw > 0.0:
                plot(col, row, zt, "\u00b7", glow[2])
        trail = DAY_TRAIL if daylight > 0.5 else (229, 223, 218, 175)
        for rad, y0, omega, phase in scene.flies:
            for k, (chh, colr) in enumerate(zip(("*", "+", "\u00b7", "\u00b7"), trail)):
                a = phase + t * omega - k * 0.10 * (1 if omega > 0 else -1)
                yy = y0 + 0.08 * math.sin(t * 0.9 + phase)
                col, row, zt = project(rad * math.cos(a), yy, rad * math.sin(a))
                plot(col, row, zt + 0.1, chh, colr)


    paint = None
    if daylight > 0.02:  # by day: a rainbow at the sides
        paint = dict(solid)
        if rainbow > 0:
            paint_rainbow(paint, zbuf, Zone(cols, view_rows, scale), rainbow, cols, view_rows, scale)

    shift = int(t * 8)
    if TO_NAME:
        label = "para " + TO_NAME
        st0 = max(0, (cols - len(label)) // 2)
        for i, ch in enumerate(label):
            if st0 + i < cols and ch != " ":
                chars[0][st0 + i] = ch
                colors[0][st0 + i] = ink[(i + shift) % len(ink)]
    lines, lo, hi = msg
    n_total = sum(len(s) for s in lines)
    typing = lo == 0 and hi < n_total and int(t * 3) % 2 == 0
    idx = 0
    for li, line in enumerate(lines):
        r = view_rows + li
        if r >= rows - 1:
            break
        start = max(0, (cols - len(line)) // 2)
        for i, ch in enumerate(line):
            c = start + i
            if c < cols:
                if lo <= idx < hi and ch != " ":
                    chars[r][c] = ch
                    colors[r][c] = ink[(idx + shift) % len(ink)]
                elif idx == hi and typing:
                    chars[r][c] = "_"
                    colors[r][c] = 211 if daylight <= 0.5 else ink[0]
            idx += 1

    sig = SIGNATURE
    sstart = max(0, (cols - len(sig)) // 2)
    pulse = 238 + int(2 * (0.5 + 0.5 * math.sin(t * 1.5)))
    for i, ch in enumerate(sig):
        if sstart + i < cols:
            chars[rows - 1][sstart + i] = ch
            colors[rows - 1][sstart + i] = pulse

   
    if paint is None:
        paint = {}
    draw_song_button(paused, daylight, chars, colors, paint)
    return compose(chars, colors, rows, cols, daylight, paint)



def update_particles(hearts, petals, dt):
    while len(hearts) < NUM_HEARTS:
        hearts.append([random.random(), random.uniform(0.0, 1.25), random.uniform(0.03, 0.08),
                       random.uniform(0, 6.28), random.choice(HEART_COLORS)])
    while len(petals) < NUM_PETALS:
        petals.append([random.random(), random.uniform(0.0, 1.25), random.uniform(0.05, 0.11),
                       random.uniform(0, 6.28), random.choice(PETAL_COLORS)])
    for group in (hearts, petals):
        for h in group:
            h[1] -= h[2] * dt
            if h[1] < 0:
                h[0], h[1] = random.random(), 1.0
                h[4] = random.choice(HEART_COLORS if group is hearts else PETAL_COLORS)


def msg_phase(n, tt):
    """Which characters [lo, hi) of a message are visible tt seconds after it starts typing."""
    type_d = n / TYPE_CPS
    hold = 2.6 + 0.03 * n
    erase_d = 0.9
    if tt < 0:
        return 0, 0, False
    if tt < type_d:
        return 0, int(tt * TYPE_CPS), False
    if tt < type_d + hold:
        return 0, n, False
    if tt < type_d + hold + erase_d:
        return int((tt - type_d - hold) / erase_d * n), n, False
    return n, n, tt > type_d + hold + erase_d + 0.5


def parse_lyrics(text):
    """Split LYRICS into timed lines [(seconds, text)] and lines without a time."""
    import re
    stamp = r"(\d{1,2}):(\d{2}(?:[.,]\d+)?)"
    timed, plain = [], []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or re.match(r"\[[A-Za-z]+:.*\]$", line):  # blank, or an .lrc header
            continue
        times = []
        found = re.match(r"\[?" + stamp + r"\]?\s*", line)
        while found:
            times.append(int(found.group(1)) * 60 + float(found.group(2).replace(",", ".")))
            line = line[found.end():]
            found = re.match(r"\[" + stamp + r"\]\s*", line)
        if times:
            timed.extend((seconds, line) for seconds in times)
        else:
            plain.append(line)
    return sorted(timed, key=lambda item: item[0]), plain


def lyric_now(timed, wrapped, song_t):
    """The lyric line for this moment of the song, typed out as it starts."""
    i = -1
    while i + 1 < len(timed) and timed[i + 1][0] <= song_t:
        i += 1
    if i < 0:
        return [""], 0, 0
    lines = wrapped[i][:3]
    total = sum(len(s) for s in lines)
    gap = timed[i + 1][0] - timed[i][0] if i + 1 < len(timed) else 5.0
    typing = max(0.1, min(total / TYPE_CPS, gap * 0.5))
    shown = min(total, int(total * (song_t - timed[i][0]) / typing) + 1)
    return lines, 0, shown
