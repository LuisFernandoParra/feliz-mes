"""Version para celular: usa el mismo dibujo de ramo.py y reemplaza solo el bucle de la terminal."""
import math
from itertools import chain

import ramo as R

SIGNATURE = R.SIGNATURE
R.SIGNATURE = ""                          # la firma y los mensajes se escriben en la pagina
R.draw_song_button = lambda *args: None   # el boton de musica tambien
TOP0 = R.TOP_Y
portrait = True

# medidas del ramo (en unidades del dibujo), para centrarlo
MID_Y = 0.355            # centro del ramo
BELOW = 1.33             # espacio bajo el centro (ramo y abejas)

# arcoiris en vertical: un arco amplio por encima del ramo, de lado a lado
ARC_RADIUS, ARC_CENTER, ARC_WIDTH = 1.90, -0.10, 0.42

# lugar de cada animal en vertical: (horizontal desde el centro, altura)
BUTTERFLY_HOMES = [(-0.84, 1.10), (0.86, 0.98), (-0.78, -0.30), (0.80, -0.42)]
BEE_HOMES = [(-0.96, 0.36), (0.96, 0.24), (-0.40, -0.80), (0.42, -0.74)]

landscape_rainbow = R.paint_rainbow


def paint_rainbow(paint, zbuf, zone, grown, cols, view_rows, scale):
    if not portrait:
        return landscape_rainbow(paint, zbuf, zone, grown, cols, view_rows, scale)
    band = ARC_WIDTH / len(R.RAINBOW)
    shown = int(cols * grown)             # aparece de izquierda a derecha
    for r in range(view_rows):
        up = R.TOP_Y - (r + 0.5 - 1) / scale - ARC_CENTER
        if up <= 0:
            continue
        for c in range(shown):
            wx = (c + 0.5 - cols / 2) / (2.0 * scale)
            i = int((ARC_RADIUS - math.hypot(wx, up)) // band)
            if 0 <= i < len(R.RAINBOW) and (zbuf[r][c] < -1e8 or zbuf[r][c] == -50):
                paint[(r, c)] = R.RAINBOW[i]


R.paint_rainbow = paint_rainbow


def float_around(group, homes, make, t, dt, cols, view_rows, scale, bee):
    """Cada animal entra volando y se queda revoloteando en su lugar, sin tapar el ramo."""
    while len(group) < len(homes):
        group.append(make(len(group)))
    for i, (b, (hx, hy)) in enumerate(zip(group, homes)):
        side = -1 if hx < 0 else 1
        arrive = min(1.0, max(0.0, (t - (3.0 + i * 0.3 if bee else b.delay)) / 2.5))
        arrive = 1.0 - (1.0 - arrive) ** 3
        fast = 1.7 if bee else 1.0
        wx = hx + 0.07 * math.sin(t * 0.8 * fast + b.phase) + side * 1.0 * (1.0 - arrive)
        wy = hy + 0.07 * math.sin(t * 1.3 * fast + b.phase * 2)
        if bee:                           # zumbido
            wx += 0.012 * math.sin(t * 9.0 + b.phase)
            wy += 0.016 * math.sin(t * 11.0 + b.phase)
        x = 0.5 + wx * 2.0 * scale / cols
        y = (1 + (R.TOP_Y - wy) * scale) / view_rows
        b.vx = (x - b.x) / dt if dt > 0 and arrive >= 1.0 else 0.0
        b.x, b.y = x, y
        if bee:
            b.face = -side                # mirando hacia las flores


def compose(chars, colors, rows, cols, daylight, paint=None):
    """En vez de texto para la terminal, devuelve la cuadricula: letras, color y fondo."""
    text = "".join(map("".join, chars)).encode("utf-16-le")
    ink = bytes(chain.from_iterable(colors))
    back = bytearray()
    for r in range(rows):
        back += bytes([R.sky_color(daylight, r, rows) or 0]) * cols
    for (r, c), color in (paint or {}).items():
        if color is not None:
            back[r * cols + c] = color
    return text, ink, bytes(back)


R.compose = compose

timed, plain = R.parse_lyrics(R.LYRICS)
cut = next((i + 1 for i, m in enumerate(R.MESSAGES) if "sin amor" in m), len(R.MESSAGES))
if timed:
    messages = R.MESSAGES[:cut] + [text for _, text in timed]
else:
    messages = R.MESSAGES[:cut] + plain + R.MESSAGES[cut:]


class State:
    scene, density = None, None
    hearts, petals, bugs, bees = [], [], [], []
    tall_bugs, tall_bees = [], []
    is_day, daylight, rainbow, ang = False, 0.0, 0.0, 0.0
    msg_i, msg_t0 = 0, (0.9 if R.INTRO else 0.3)
    buttons = {}


S = State()


def tap(col, row):
    """Tocar el sol o la luna cambia entre dia y noche (con margen para el dedo)."""
    left, top, right, bottom = S.buttons.get("d", (-99, -99, -99, -99))
    if left - 4 <= col <= right + 4 and top - 3 <= row <= bottom + 3:
        S.is_day = not S.is_day


def step(t, dt, cols, rows, msg_rows, song_t, paused):
    global portrait
    portrait = rows * 2 > cols
    view_rows = max(6, rows - msg_rows)
    if portrait:
        scale = max(1.0, min((view_rows - 2) / 2.85, (cols - 2) / 4.6))
        # el centro del ramo queda en el centro de la pantalla (sin chocar con el texto)
        middle = min(0.49 * rows, view_rows - BELOW * scale)
        R.TOP_Y = MID_Y + (middle - 1) / scale
    else:
        scale = max(1.0, min((view_rows - 2) / 2.05, (cols - 2) / 6.6))
        R.TOP_Y = TOP0 + max(0.0, (view_rows - 2 - 1.80 * scale) / 2) / scale
    S.buttons = R.sky_buttons(cols, view_rows, scale)

    density = round(max(0.6, min(1.6, scale / 24.0)) * 4) / 4
    if S.scene is None or density != S.density:
        S.scene, S.density = R.build_scene(density), density

    S.ang += R.SPIN_SPEED * dt
    R.update_particles(S.hearts, S.petals, dt)
    amount = dt / R.DAWN_SECONDS
    S.daylight = min(1.0, S.daylight + amount) if S.is_day else max(0.0, S.daylight - amount)
    if portrait:
        bugs, bees = S.tall_bugs, S.tall_bees
        float_around(bugs, BUTTERFLY_HOMES, R.new_butterfly, t, dt, cols, view_rows, scale, False)
        float_around(bees, BEE_HOMES, R.new_bee, t, dt, cols, view_rows, scale, True)
    else:
        bugs, bees = S.bugs, S.bees
        zone = R.Zone(cols, view_rows, scale)
        R.update_butterflies(bugs, t, dt, (cols / 2) / view_rows, zone)
        R.update_bees(bees, t, dt, (cols / 2) / view_rows, zone)
    if S.daylight >= 0.99:
        S.rainbow = min(1.0, S.rainbow + dt / R.RAINBOW_SECONDS)
    else:
        S.rainbow = max(0.0, S.rainbow - dt)

    if timed and S.msg_i >= cut:   # la letra, siguiendo la cancion
        lines, lo, hi = R.lyric_now(timed, [[m] for m in messages[cut:]], song_t)
        message = lines[0]
    else:
        message = messages[S.msg_i]
        lo, hi, done = R.msg_phase(len(message), t - S.msg_t0)
        if done:
            S.msg_i, S.msg_t0 = (S.msg_i + 1) % len(messages), t

    text, ink, back = R.render(S.scene, t, S.ang, cols, rows, view_rows, scale, S.hearts, S.petals,
                               ([""], 0, 0), paused, bugs, bees, S.daylight, S.rainbow)
    day = S.daylight > 0.5
    typing = lo == 0 and hi < len(message) and int(t * 3) % 2 == 0
    pulse = 238 + int(2 * (0.5 + 0.5 * math.sin(t * 1.5)))
    return (text, ink, back, message, lo, hi, typing,
            list(R.DAY_INK if day else R.MSG_COLORS), int(t * 8), pulse, day)
