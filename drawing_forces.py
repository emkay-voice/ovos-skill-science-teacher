"""Drawing the board for heat, energy, pressure and magnets.

* Temperature: two thermometers side by side, the known one filled to its
  value, the other with a "?" until it is worked out – with 0 °C / 273 K /
  32 °F and 100 °C / 373 K / 212 °F marked on both.
* Energy: a rectangle – the power up, the time along – whose area is the
  energy.
* Pressure: a diver going down, with a bar for every 10 metres; or a box
  pressing on its area, with the p-F-A triangle.
* Magnets: a horseshoe magnet and the thing beside it, pulled in or not; two
  bar magnets with their poles and arrows; a compass.
"""
from math import cos, pi, sin

from ovos_teacher_core import board as plain

from .drawing import W, _current, _frame, _text, position, triangle
from .units import written

RED, BLUE, ICE = "#e0405a", "#4a7fd0", "#9fd8f0"
#: where the scales' fixed points are: freezing and boiling water
FIXED = {"°C": (0, 100), "K": (273, 373), "°F": (32, 212)}


def _words(words, key, default=""):
    try:
        return words(key)
    except KeyError:
        return default


def _done(board, d):
    return board.get("step", -1) >= (d.get("calc") or {}).get("value", 99)


def _title(out, board):
    title = board.get("title") or ""
    out.append(_text(W / 2, 72, title, 34 if len(title) <= 40 else 26, plain.DIM))
    return title


# ---- temperature -------------------------------------------------------------------

def _thermometer(out, cx, unit, c, shown, value, lang):
    """A thermometer from −50 °C to 120 °C (in its own unit's numbers), filled to ``c``."""
    top, bottom = 140, 420
    lo, hi = -50, 120

    def y(cc):
        cc = max(lo - 20, min(hi, cc))
        return bottom - (cc - lo) / (hi - lo) * (bottom - top)
    out.append(f'<rect x="{cx - 16}" y="{top - 10}" width="32" height="{bottom - top + 20}" rx="16" '
               f'fill="{plain.CARD}" stroke="{plain.TEXT}" stroke-width="3"/>')
    out.append(f'<circle cx="{cx}" cy="{bottom + 30}" r="30" fill="{RED}" stroke="{plain.TEXT}" stroke-width="3"/>')
    if shown:
        out.append(f'<rect x="{cx - 8}" y="{y(c):.0f}" width="16" height="{bottom + 10 - y(c):.0f}" fill="{RED}"/>')
    for k, cc in enumerate((0, 100)):
        yy = y(cc)
        out.append(f'<line x1="{cx + 18}" y1="{yy:.0f}" x2="{cx + 34}" y2="{yy:.0f}" stroke="{plain.DIM}" stroke-width="3"/>')
        out.append(_text(cx + 40, yy + 8, f"{FIXED[unit][k]}", 20, plain.DIM, "start"))
    out.append(_text(cx, top - 30, unit, 30, plain.TEXT, bold=True))
    label = f"{written(value, lang)} {unit}" if shown else f"? {unit}"
    out.append(_text(cx, bottom + 100, label, 32, plain.ACCENT if shown else plain.AMBER, bold=True))


def thermometers_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    c = d["c"]
    values = {"°C": c, "K": c + 273, "°F": c * 9 / 5 + 32}
    _thermometer(out, 300, d["from"], c, True, values[d["from"]], lang)
    _thermometer(out, 640, d["to"], c, _done(board, d), values[d["to"]], lang)
    out.append(_text(470, 300, "→", 60, plain.DIM))
    _current(out, board, title, 570)
    out.append("</svg>")
    return "".join(out)


# ---- energy ------------------------------------------------------------------------

def energy_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    x0, y0 = 160, 420
    width = 560
    height = 240
    out.append(f'<line x1="{x0}" y1="{y0}" x2="{x0 + width + 40}" y2="{y0}" stroke="{plain.TEXT}" stroke-width="3"/>')
    out.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 - height - 40}" stroke="{plain.TEXT}" stroke-width="3"/>')
    fill = plain.ACCENT if done else plain.DIM
    out.append(f'<rect x="{x0}" y="{y0 - height}" width="{width}" height="{height}" fill="{fill}" opacity="0.35" '
               f'stroke="{fill}" stroke-width="3"/>')
    power = f"{written(d['w'], lang)} W"
    time = f"{written(d['hours'], lang)} {'s' if d.get('seconds') else 'h'}"
    out.append(_text(x0 - 14, y0 - height / 2 + 10, power, 28, plain.TEXT, "end", bold=True))
    out.append(_text(x0 + width / 2, y0 + 40, time, 28, plain.TEXT, bold=True))
    middle = f"{written(d['answer'], lang)} {d['unit']}" if done else f"? {d['unit']}"
    out.append(_text(x0 + width / 2, y0 - height / 2 + 14, middle, 44, plain.ACCENT if done else plain.AMBER,
                     bold=True))
    _current(out, board, title, 540)
    out.append("</svg>")
    return "".join(out)


# ---- pressure ----------------------------------------------------------------------

def diver_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    top, bottom = 130, 470
    out.append(f'<rect x="100" y="{top}" width="460" height="{bottom - top}" fill="{plain.ACCENT}" opacity="0.25"/>')
    out.append(f'<line x1="100" y1="{top}" x2="560" y2="{top}" stroke="{plain.ACCENT}" stroke-width="4"/>')
    h = d["h"]
    deepest = max(50, h)
    for m in range(10, deepest + 1, 10):
        yy = top + m / deepest * (bottom - top)
        out.append(f'<line x1="100" y1="{yy:.0f}" x2="560" y2="{yy:.0f}" stroke="{plain.DIM}" stroke-width="1" '
                   f'stroke-dasharray="6 6"/>')
        out.append(_text(90, yy + 7, f"{m} m", 20, plain.DIM, "end"))
        if m <= h:
            out.append(_text(570, yy + 7, "+1 bar", 20, plain.TEXT, "start"))
    out.append(_text(570, top + 7, "1 bar (air)", 20, plain.DIM, "start"))
    # the diver: a round head with a mask, and a body
    yy = top + h / deepest * (bottom - top)
    out.append(f'<ellipse cx="330" cy="{yy:.0f}" rx="44" ry="16" fill="{plain.AMBER}"/>')
    out.append(f'<circle cx="290" cy="{yy - 4:.0f}" r="14" fill="{plain.TEXT}"/>')
    answer = f"{written(d['answer'], lang)} bar" if done else "? bar"
    out.append(_text(780, 300, answer, 48, plain.ACCENT if done else plain.AMBER, bold=True))
    out.append(_text(780, 350, f"{h} m", 30, plain.TEXT))
    _current(out, board, title, 540)
    out.append("</svg>")
    return "".join(out)


def press_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    calc = d.get("calc") or {}
    pos = position(board)
    done = _done(board, d)
    # a box on the floor, an arrow pressing down, the area shaded under it
    out.append(f'<line x1="80" y1="420" x2="520" y2="420" stroke="{plain.TEXT}" stroke-width="4"/>')
    out.append(f'<rect x="190" y="300" width="220" height="120" fill="{plain.CARD}" stroke="{plain.TEXT}" stroke-width="4"/>')
    out.append(f'<rect x="190" y="420" width="220" height="12" fill="{plain.AMBER}"/>')
    out.append(f'<line x1="300" y1="160" x2="300" y2="280" stroke="{RED}" stroke-width="8"/>')
    out.append(f'<polygon points="284,276 316,276 300,300" fill="{RED}"/>')
    out.append(_text(320, 200, f"F = {written(d['f'], lang)} N", 28, plain.TEXT, "start", bold=True))
    out.append(_text(300, 470, f"A = {written(d['a'], lang)} m²", 28, plain.AMBER, bold=True))
    div = "÷" if lang.startswith("en") else ":"
    covering = pos >= calc.get("rule", 99)
    triangle(out, "F", "p", "A", cover="p" if covering else None, formula=f"p = F {div} A" if covering else None,
             cx=740)
    answer = f"p = {written(d['answer'], lang)} Pa" if done else "p = ?"
    out.append(_text(740, 505, answer, 30, plain.ACCENT if done else plain.AMBER, bold=True))
    _current(out, board, title, 548)
    out.append("</svg>")
    return "".join(out)


# ---- magnets -----------------------------------------------------------------------

def _horseshoe(out, cx, cy):
    out.append(f'<path d="M {cx - 70} {cy - 90} L {cx - 70} {cy + 10} A 70 70 0 0 0 {cx + 70} {cy + 10} '
               f'L {cx + 70} {cy - 90}" fill="none" stroke="{RED}" stroke-width="40"/>')
    out.append(f'<rect x="{cx - 90}" y="{cy - 130}" width="40" height="40" fill="{plain.TEXT}"/>')
    out.append(f'<rect x="{cx + 50}" y="{cy - 130}" width="40" height="40" fill="{plain.TEXT}"/>')
    out.append(_text(cx - 70, cy - 102, "N", 26, plain.CARD, bold=True))
    out.append(_text(cx + 70, cy - 102, "S", 26, plain.CARD, bold=True))


def magnet_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    words = words or (lambda key: key)
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    _horseshoe(out, 300, 330)
    pulled = done and d["pulled"]
    x = 300 if pulled else 640
    y = 170 if pulled else 260
    out.append(f'<rect x="{x - 60}" y="{y - 22}" width="120" height="44" rx="12" fill="{plain.DIM}" '
               f'stroke="{plain.TEXT}" stroke-width="3"/>')
    out.append(_text(x, y + 70 if not pulled else y - 34, _words(words, "board_material_m_" + d["thing"], d["thing"]),
                     26, plain.TEXT, bold=True))
    if not done:
        out.append(_text(470, 270, "?", 60, plain.AMBER, bold=True))
    _current(out, board, title, 540)
    out.append("</svg>")
    return "".join(out)


def _bar(out, x, y, left, right):
    colours = {"n": RED, "s": BLUE}
    out.append(f'<rect x="{x}" y="{y}" width="120" height="60" fill="{colours[left]}"/>')
    out.append(f'<rect x="{x + 120}" y="{y}" width="120" height="60" fill="{colours[right]}"/>')
    out.append(_text(x + 60, y + 42, left.upper(), 34, "#fff", bold=True))
    out.append(_text(x + 180, y + 42, right.upper(), 34, "#fff", bold=True))


def poles_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    words = words or (lambda key: key)
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    a, b = d["a"], d["b"]
    other = {"n": "s", "s": "n"}
    _bar(out, 110, 250, other[a], a)
    _bar(out, 610, 250, b, other[b])
    mid = 480
    if done:
        if d["attract"]:
            arrows = [(mid - 90, mid - 30), (mid + 90, mid + 30)]
        else:
            arrows = [(mid - 30, mid - 90), (mid + 30, mid + 90)]
        for x1, x2 in arrows:
            out.append(f'<line x1="{x1}" y1="280" x2="{x2}" y2="280" stroke="{plain.ACCENT}" stroke-width="6"/>')
            s = 1 if x2 > x1 else -1
            out.append(f'<polygon points="{x2},{268} {x2},{292} {x2 + 16 * s},280" fill="{plain.ACCENT}"/>')
        word = _words(words, "board_" + ("attract" if d["attract"] else "repel"))
        out.append(_text(mid, 400, word, 34, plain.ACCENT, bold=True))
    else:
        out.append(_text(mid, 295, "?", 60, plain.AMBER, bold=True))
    _current(out, board, title, 540)
    out.append("</svg>")
    return "".join(out)


def compass_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    cx, cy, r = 480, 290, 150
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{plain.CARD}" stroke="{plain.TEXT}" stroke-width="5"/>')
    for k, letter in enumerate("NESW"):
        a = k * pi / 2 - pi / 2
        out.append(_text(cx + (r - 30) * cos(a), cy + (r - 30) * sin(a) + 12, letter, 30, plain.DIM, bold=True))
    angle = -pi / 2 if done else -pi / 2 + 0.9
    tip = (cx + (r - 60) * cos(angle), cy + (r - 60) * sin(angle))
    tail = (cx - (r - 60) * cos(angle), cy - (r - 60) * sin(angle))
    side = (cos(angle + pi / 2) * 14, sin(angle + pi / 2) * 14)
    out.append(f'<polygon points="{tip[0]:.0f},{tip[1]:.0f} {cx + side[0]:.0f},{cy + side[1]:.0f} '
               f'{cx - side[0]:.0f},{cy - side[1]:.0f}" fill="{RED if done else plain.DIM}"/>')
    out.append(f'<polygon points="{tail[0]:.0f},{tail[1]:.0f} {cx + side[0]:.0f},{cy + side[1]:.0f} '
               f'{cx - side[0]:.0f},{cy - side[1]:.0f}" fill="{plain.DIM}"/>')
    if not done:
        out.append(_text(cx + r + 50, cy, "?", 60, plain.AMBER, bold=True))
    _current(out, board, title, 540)
    out.append("</svg>")
    return "".join(out)


DRAW = {"thermometers": thermometers_svg, "energy": energy_svg, "diver": diver_svg, "press": press_svg,
        "magnet": magnet_svg, "poles": poles_svg, "compass": compass_svg}
