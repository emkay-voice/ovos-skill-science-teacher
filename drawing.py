"""Drawing the board: the circuit, and the triangle that helps you remember.

An Ohm's-law problem is drawn the way it is in a physics book: a battery
(U), the thing in the circuit – a lamp, a resistor, a heater or a motor (R) –
and an ammeter (I), with the current going round. What is known is written
by each part, what we are looking for is a "?" – and it is filled in when it
has been worked out.

Beside it is the URI triangle: U at the top, R and I side by side at the
bottom. When the teacher says "cover I", I is covered, and what is left –
U over R – is written under it: I = U : R. For power it is the P triangle:
P over U and I.

The engine's ``drawing`` says what to draw (``{"kind": "circuit", "u", "r",
"i", "p", "find", "known", "calc": {"rule": 1, "i": 2}}``); the board from
ovos-teacher-core says how far the working has come.
"""
from html import escape
from textwrap import wrap

from ovos_teacher_core import board as plain

from .units import written

FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'
W, H = 960, 600
NAMES = {"u": "U", "r": "R", "i": "I", "p": "P"}
UNIT = {"u": "V", "r": "Ω", "i": "A", "p": "W"}
DIV = {"en": "÷"}            # the sign for divide as written in school; ":" everywhere else


def _frame():
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">',
            f'<rect width="{W}" height="{H}" fill="{plain.BACKGROUND}"/>',
            f'<rect x="16" y="16" width="{W - 32}" height="{H - 32}" rx="28" fill="{plain.CARD}" '
            f'stroke="{plain.LINE}" stroke-width="3"/>']


def _text(x, y, text, size=30, fill=None, anchor="middle", bold=False, extra=""):
    weight = ' font-weight="bold"' if bold else ""
    return (f'<text x="{x:.0f}" y="{y:.0f}" {FONT} font-size="{size}" fill="{fill or plain.TEXT}" '
            f'text-anchor="{anchor}"{weight}{extra}>{escape(str(text))}</text>')


def _current(out, board, title, y):
    """The line being said, under the picture – as on every Emkay board."""
    current = board.get("current")
    if current is None:
        current = (board.get("lines") or [""])[-1]
    if current and current != title:
        colour = plain.AMBER if board.get("asking") else plain.ACCENT
        for part in wrap(current, 52)[:2]:
            out.append(_text(W / 2, y, part, 30, colour))
            y += 38


# ---- how far the working has come ---------------------------------------------

def position(board: dict) -> int:
    """The step being said or asked now (-1: the question is being read)."""
    ask = board.get("ask_step")
    return ask if ask is not None else board.get("step", -1)


def revealed(board: dict, key: str) -> bool:
    """Has ``key`` been worked out yet? The step that says it has been said."""
    calc = (board.get("drawing") or {}).get("calc") or {}
    return key in calc and board.get("step", -1) >= calc[key]


# ---- the circuit ---------------------------------------------------------------

def _value(d, key, lang, board):
    """"9 V", or "?" while it is still to be found."""
    known = key in d["known"]
    if key == "i" and d.get("milli") and known:
        text = f"{written(d['i'] * 1000, lang)} mA"
        if revealed(board, "ma"):
            text += f" = {written(d['i'], lang)} A"
        return text, True
    if known or revealed(board, key):
        return f"{written(d[key], lang)} {UNIT[key]}", known
    return "?", None


def _part(out, kind, x, y):
    """The thing in the circuit, centred on (x, y) on the top wire."""
    line = plain.TEXT
    if kind == "lamp":
        out.append(f'<circle cx="{x}" cy="{y}" r="28" fill="{plain.CARD}" stroke="{line}" stroke-width="4"/>')
        out.append(f'<line x1="{x - 20}" y1="{y - 20}" x2="{x + 20}" y2="{y + 20}" stroke="{line}" stroke-width="4"/>')
        out.append(f'<line x1="{x - 20}" y1="{y + 20}" x2="{x + 20}" y2="{y - 20}" stroke="{line}" stroke-width="4"/>')
    elif kind == "motor":
        out.append(f'<circle cx="{x}" cy="{y}" r="28" fill="{plain.CARD}" stroke="{line}" stroke-width="4"/>')
        out.append(_text(x, y + 11, "M", 32, line, bold=True))
    else:
        out.append(f'<rect x="{x - 55}" y="{y - 20}" width="110" height="40" fill="{plain.CARD}" '
                   f'stroke="{line}" stroke-width="4"/>')
        if kind == "heater":   # a heating element: the box with its wire inside
            out.append(f'<polyline points="{x - 40},{y + 8} {x - 25},{y - 8} {x - 10},{y + 8} {x + 5},{y - 8} '
                       f'{x + 20},{y + 8} {x + 35},{y - 8}" fill="none" stroke="{plain.AMBER}" stroke-width="3"/>')


def _arrow(out, x, y, direction):
    """A small arrow on a wire: the way the current goes."""
    s = 11
    pts = {"right": f"{x - s},{y - s} {x + s},{y} {x - s},{y + s}",
           "left": f"{x + s},{y - s} {x - s},{y} {x + s},{y + s}",
           "down": f"{x - s},{y - s} {x},{y + s} {x + s},{y - s}",
           "up": f"{x - s},{y + s} {x},{y - s} {x + s},{y + s}"}[direction]
    out.append(f'<polygon points="{pts}" fill="{plain.ACCENT}"/>')


def circuit(out, d, lang, board, focus=None):
    """The circuit in the left half of the board."""
    left, right, top, bottom = 110, 440, 190, 410
    mid = (top + bottom) / 2
    wire = f'stroke="{plain.DIM}" stroke-width="4" fill="none"'
    # the wires, with gaps for the battery (left), the part (top) and the ammeter (right)
    out.append(f'<polyline points="{left},{mid - 22} {left},{top} {right},{top} {right},{mid - 26}" {wire}/>')
    out.append(f'<polyline points="{right},{mid + 26} {right},{bottom} {left},{bottom} {left},{mid + 22}" {wire}/>')
    # the battery: the long plate is plus
    out.append(f'<line x1="{left - 34}" y1="{mid - 10}" x2="{left + 34}" y2="{mid - 10}" stroke="{plain.TEXT}" stroke-width="5"/>')
    out.append(f'<line x1="{left - 18}" y1="{mid + 10}" x2="{left + 18}" y2="{mid + 10}" stroke="{plain.TEXT}" stroke-width="11"/>')
    out.append(_text(left + 44, mid - 22, "+", 24, plain.DIM, "start"))
    # the part, and the ammeter
    _part(out, d.get("thing", "resistor"), (left + right) / 2, top)
    out.append(f'<circle cx="{right}" cy="{mid}" r="26" fill="{plain.CARD}" stroke="{plain.TEXT}" stroke-width="4"/>')
    out.append(_text(right, mid + 11, "A", 30, plain.TEXT, bold=True))
    # the current goes round: out of plus, up and to the right
    _arrow(out, left + 70, top, "right")
    _arrow(out, right - 70, bottom, "left")
    _arrow(out, left, bottom - 28, "up")

    def label(key, x, y, anchor):
        text, known = _value(d, key, lang, board)
        colour = plain.AMBER if text == "?" else (plain.ACCENT if key == focus or known is False else plain.TEXT)
        found = known is False         # worked out just now, or earlier in the working
        out.append(_text(x, y, f"{NAMES[key]} = {text}", 30, colour, anchor,
                         bold=key == focus or text == "?" or found))

    label("u", left + 46, mid + 46, "start")
    label("r", (left + right) / 2, top - 44, "middle")
    label("i", right - 40, mid + 46, "end")
    if d.get("form") in ("power", "power_from_ur"):
        label("p", (left + right) / 2, top + 72, "middle")


# ---- the triangle ----------------------------------------------------------------

def triangle(out, top_letter, left_letter, right_letter, cover=None, formula=None, cx=725):
    """The triangle with ``top_letter`` over the two others; ``cover`` is covered,
    and ``formula`` – what is left – is written under it."""
    apex, base, half = 150, 400, 150
    mid_y = 290
    half_mid = half * (mid_y - apex) / (base - apex)
    out.append(f'<polygon points="{cx},{apex} {cx - half},{base} {cx + half},{base}" fill="none" '
               f'stroke="{plain.TEXT}" stroke-width="4" stroke-linejoin="round"/>')
    out.append(f'<line x1="{cx - half_mid:.0f}" y1="{mid_y}" x2="{cx + half_mid:.0f}" y2="{mid_y}" '
               f'stroke="{plain.TEXT}" stroke-width="4"/>')
    out.append(f'<line x1="{cx}" y1="{mid_y}" x2="{cx}" y2="{base}" stroke="{plain.TEXT}" stroke-width="4"/>')
    spots = {top_letter: (cx, 265, 64), left_letter: (cx - 58, 370, 58), right_letter: (cx + 58, 370, 58)}
    for letter, (x, y, size) in spots.items():
        if letter == cover:
            # covered, like a finger or a sticky note over it
            out.append(f'<rect x="{x - 38}" y="{y - size + 4}" width="76" height="{size + 8}" rx="14" '
                       f'fill="{plain.AMBER}" transform="rotate(-6 {x} {y - size / 2})"/>')
        else:
            out.append(_text(x, y, letter, size, plain.ACCENT if cover else plain.TEXT, bold=True))
    if formula:
        out.append(_text(cx, 462, formula, 44, plain.ACCENT, bold=True))


def ohm_svg(board: dict, lang: str = "en-US") -> str:
    d = board["drawing"]
    calc = d.get("calc") or {}
    pos = position(board)
    out = _frame()
    title = board.get("title") or ""
    out.append(_text(W / 2, 72, title, 36 if len(title) <= 40 else 28, plain.DIM))
    div = DIV.get(lang.split("-")[0], ":")
    form, find = d["form"], d["find"]
    # which value is being worked out now
    focus = None
    for key in ("ma", "i", "u", "r", "p"):
        if key in calc and pos == calc[key]:
            focus = "i" if key == "ma" else key
    rule = calc.get("rule")
    power_now = form == "power" or (form == "power_from_ur" and pos >= calc.get("p", 99) - 1)
    covering = rule is not None and pos >= rule
    if power_now:
        formula = "P = U · I" if covering else None
        triangle(out, "P", "U", "I", cover="P" if covering else None, formula=formula)
    else:
        target = "i" if form == "power_from_ur" else find
        formulas = {"i": f"I = U {div} R", "u": "U = R · I", "r": f"R = U {div} I"}
        triangle(out, "U", "R", "I", cover=NAMES[target] if covering else None,
                 formula=formulas[target] if covering else None)
    circuit(out, d, lang, board, focus)
    _current(out, board, title, 530)
    out.append("</svg>")
    return "".join(out)


# ---- weight on other worlds ---------------------------------------------------------

COLOURS = {"mercury": "#9a9a9a", "venus": "#e8c27a", "earth": "#3d8fd9", "moon": "#c9c9c9",
           "mars": "#d2603a", "jupiter": "#d9a066", "saturn": "#e3cf8f", "uranus": "#8fd3e0",
           "neptune": "#4a6fd8", "pluto": "#c7a98a"}


def _world(out, cx, body, name, g, mass, reading, colour_reading, ask, lang="en-US", g_max=23.1):
    """One world: its ground, someone on a scale, the scale's reading, and an
    arrow for how hard the world pulls (longer is harder)."""
    ground = 390
    colour = COLOURS.get(body, plain.DIM)
    # the world's ground, curving away
    out.append(f'<path d="M {cx - 190} {ground + 60} Q {cx} {ground - 88} {cx + 190} {ground + 60} Z" '
               f'fill="{colour}" opacity="0.85"/>')
    out.append(_text(cx, 140, name, 34, plain.TEXT, bold=True))
    # the scale, and its display
    out.append(f'<rect x="{cx - 70}" y="{ground - 44}" width="140" height="30" rx="10" fill="{plain.BACKGROUND}" '
               f'stroke="{plain.TEXT}" stroke-width="3"/>')
    out.append(_text(cx, ground - 21, reading, 22, colour_reading, bold=True))
    # someone standing on it
    head, feet = ground - 150, ground - 46
    stroke = f'stroke="{plain.TEXT}" stroke-width="5" stroke-linecap="round" fill="none"'
    out.append(f'<circle cx="{cx}" cy="{head}" r="16" {stroke}/>')
    out.append(f'<line x1="{cx}" y1="{head + 16}" x2="{cx}" y2="{feet - 44}" {stroke}/>')
    out.append(f'<polyline points="{cx - 24},{head + 50} {cx},{head + 32} {cx + 24},{head + 50}" {stroke}/>')
    out.append(f'<polyline points="{cx - 18},{feet} {cx},{feet - 44} {cx + 18},{feet}" {stroke}/>')
    # how hard the world pulls
    length = 18 + 90 * (g / g_max) ** 0.5
    x = cx + 110
    out.append(f'<line x1="{x}" y1="{head}" x2="{x}" y2="{head + length}" stroke="{plain.AMBER}" stroke-width="6"/>')
    out.append(f'<polygon points="{x - 12},{head + length} {x + 12},{head + length} {x},{head + length + 18}" '
               f'fill="{plain.AMBER}"/>')
    out.append(_text(x, head - 14, f"g = {written(g, lang)}", 22, plain.AMBER))


def planet_svg(board: dict, lang: str = "en-US", words=None) -> str:
    d = board["drawing"]
    words = words or (lambda key: key)
    out = _frame()
    title = board.get("title") or ""
    out.append(_text(W / 2, 72, title, 34 if len(title) <= 40 else 28, plain.DIM))
    done = revealed(board, "value")
    g_earth = 9.8
    if d["ask"] == "kg":
        _world(out, 250, "earth", words("board_body_earth"), g_earth, d["m"], f"{d['m']} kg", plain.TEXT, "kg", lang)
        shown = f"{written(d['shown'], lang)} kg" if done else "? kg"
        _world(out, 710, d["body"], words("board_body_" + d["body"]), d["g"], d["m"], shown,
               plain.ACCENT if done else plain.AMBER, "kg", lang)
        out.append(_text(W / 2, 300, "→", 60, plain.DIM))
    else:
        shown = f"F = {written(d['shown'], lang)} N" if done else "F = ? N"
        _world(out, W / 2, d["body"], words("board_body_" + d["body"]), d["g"], d["m"], f"{d['m']} kg", plain.TEXT, "newton", lang)
        out.append(_text(W / 2 + 140, 330, shown, 34, plain.ACCENT if done else plain.AMBER, "start", bold=True))
    _current(out, board, title, 520)
    out.append("</svg>")
    return "".join(out)


# ---- pictures in your head ---------------------------------------------------------

def water_pipe(out, words):
    """Current as water in a pipe: the tank's pressure is the voltage, the water
    that flows is the current, and the narrow bit of pipe is the resistance."""
    water = f'fill="{plain.ACCENT}" opacity="0.55"'
    # the tank, full of water pressing down
    out.append(f'<rect x="80" y="130" width="130" height="210" rx="10" fill="none" stroke="{plain.TEXT}" stroke-width="4"/>')
    out.append(f'<rect x="84" y="160" width="122" height="176" rx="6" {water}/>')
    for x in (115, 175):
        out.append(f'<line x1="{x}" y1="180" x2="{x}" y2="240" stroke="{plain.AMBER}" stroke-width="5"/>')
        out.append(f'<polygon points="{x - 10},{240} {x + 10},{240} {x},{256}" fill="{plain.AMBER}"/>')
    # the pipe: wide, then narrow, then wide again
    top, bottom, n_top, n_bottom = 296, 334, 308, 322
    out.append(f'<path d="M 210 {top} L 470 {top} L 490 {n_top} L 630 {n_top} L 650 {top} L 880 {top} '
               f'L 880 {bottom} L 650 {bottom} L 630 {n_bottom} L 490 {n_bottom} L 470 {bottom} L 210 {bottom} Z" '
               f'{water} stroke="{plain.TEXT}" stroke-width="4"/>')
    for x in (300, 400, 560, 740, 830):
        _arrow(out, x, (top + bottom) / 2, "right")
    out.append(_text(145, 116, words("pic_pressure"), 24, plain.AMBER))
    out.append(_text(560, 282, words("pic_narrow"), 24, plain.TEXT))
    out.append(_text(700, 378, words("pic_flow"), 24, plain.ACCENT))


PICTURES = {"water_pipe": water_pipe}


def picture_svg(board: dict, lang: str = "en-US", words=None) -> str:
    """An explanation: its picture at the top, the sentence being said under it."""
    d = board.get("drawing") or {}
    words = words or (lambda key: key)
    out = _frame()
    title = board.get("title") or ""
    out.append(_text(W / 2, 72, title, 36, plain.DIM))
    PICTURES[d["name"]](out, words)
    current = board.get("current") or (board.get("lines") or [""])[-1]
    y = 450
    for part in wrap(current or "", 56)[:3]:
        out.append(_text(W / 2, y, part, 28, plain.ACCENT))
        y += 36
    out.append("</svg>")
    return "".join(out)


def draw(board: dict, lang: str = "en-US", words=None) -> str:
    """The board as an SVG picture – the teacher's own pictures, else the plain board.
    ``words(key)`` gives a word from the teacher's dialogs (a planet's name)."""
    kind = (board.get("drawing") or {}).get("kind")
    if kind == "circuit":
        return ohm_svg(board, lang)
    if kind == "planet":
        return planet_svg(board, lang, words)
    if kind in _forces.DRAW:
        return _forces.DRAW[kind](board, lang, words)
    if kind in _motion.DRAW:
        return _motion.DRAW[kind](board, lang, words)
    if kind in _little.DRAW:
        return _little.DRAW[kind](board, lang, words)
    if kind in _electric.DRAW:
        return _electric.DRAW[kind](board, lang, words)
    if kind in ("element", "glass", "ph"):
        return {"element": _matter.element_svg, "glass": _matter.glass_svg, "ph": _matter.ph_svg}[kind](board, lang, words)
    if kind == "picture" and (board.get("drawing") or {}).get("name") in PICTURES:
        return picture_svg(board, lang, words)
    return plain.svg(board)


from . import drawing_forces as _forces  # noqa: E402
from . import drawing_motion as _motion  # noqa: E402
from . import drawing_little as _little  # noqa: E402
from . import drawing_electric as _electric  # noqa: E402
from . import drawing_matter as _matter  # noqa: E402
from .drawing_matter import MATTER_PICTURES  # noqa: E402 – the pictures for matter, drawn with the helpers above

PICTURES.update(MATTER_PICTURES)
