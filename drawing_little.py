"""Drawing the board for the youngest: hot and cold, solid-liquid-gas, light and sound.

* Hot and cold: two thermometers with the two things under them, filled when
  the answer is given.
* Solid, liquid or gas: three boxes with their little particles – tight,
  tumbling, far apart – and the answer's box lit up.
* Light: a lamp, the thing and a wall – the light on the wall bright, dim or
  gone. A shadow: the lamp on one side, the thing in the middle, its shadow
  on the floor on the other side.
* Sound: the two things, big and small, and the slow wave of the deep one and
  the quick wave of the high one.

Nothing gives the answer away before it is given: the thermometers are
empty, no box is lit, the wall and the floor wait with a "?".
"""
from math import pi, sin

from ovos_teacher_core import board as plain

from .drawing import _current, _frame, _text
from .drawing_forces import BLUE, RED, _done, _thermometer, _title, _words

YELLOW = "#f2c94c"
SHADOW = "#05070a"
PARTICLES = {"solid": [(x, y) for y in range(3) for x in range(4)],
             "liquid": [(0.2, 1.4), (1.3, 1.9), (2.4, 1.3), (3.1, 2.1), (0.7, 2.6), (1.9, 2.7), (2.9, 2.9),
                        (0.1, 2.0), (3.4, 1.5), (1.4, 1.2)],
             "gas": [(0.1, 0.2), (2.8, 0.5), (1.5, 1.6), (0.4, 2.8), (3.3, 2.5), (2.1, 2.9)]}


def _finish(out, board, title, y=540):
    _current(out, board, title, y)
    out.append("</svg>")
    return "".join(out)


def _item(words, item):
    return _words(words, "item_" + item, item)


def warmth_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    for cx, item, c in ((300, d["a"], d["ca"]), (660, d["b"], d["cb"])):
        _thermometer(out, cx, "°C", c, done, c, lang)
        out.append(_text(cx + 80, 300, _item(words, item), 26, plain.TEXT, "start", bold=True))
    return _finish(out, board, title, 560)


def states_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    out.append(_text(480, 120, _item(words, d["item"]), 30, plain.TEXT, bold=True))
    for k, state in enumerate(("solid", "liquid", "gas")):
        x, y = 130 + k * 250, 170
        lit = done and d["answer"] == state
        start = d.get("from") == state
        stroke = plain.ACCENT if lit else BLUE if start else plain.LINE
        out.append(f'<rect x="{x}" y="{y}" width="200" height="200" rx="18" fill="{plain.CARD}" '
                   f'stroke="{stroke}" stroke-width="{8 if lit or start else 3}"/>')
        for px, py in PARTICLES[state]:
            out.append(f'<circle cx="{x + 30 + px * 46:.0f}" cy="{y + 40 + py * 50:.0f}" r="17" '
                       f'fill="{BLUE if state != "solid" else plain.DIM}"/>')
        out.append(_text(x + 100, y + 240, _words(words, "word_" + state, state), 28,
                         plain.ACCENT if lit else plain.TEXT, bold=lit))
    if not done:
        out.append(_text(480, 155, "?", 40, plain.AMBER, bold=True))
    return _finish(out, board, title, 520)


def _lamp(out, x, y):
    out.append(f'<circle cx="{x}" cy="{y}" r="40" fill="{YELLOW}" stroke="{plain.TEXT}" stroke-width="3"/>')
    for k in range(8):
        a = k * pi / 4
        out.append(f'<line x1="{x + 50 * sin(a):.0f}" y1="{y + 50 * sin(a + pi / 2):.0f}" '
                   f'x2="{x + 66 * sin(a):.0f}" y2="{y + 66 * sin(a + pi / 2):.0f}" stroke="{YELLOW}" stroke-width="5"/>')


def light_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    _lamp(out, 160, 290)
    out.append(f'<polygon points="215,270 460,220 460,360 215,310" fill="{YELLOW}" opacity="0.45"/>')
    through = {"through": 0.45, "a_little": 0.15, "not_through": 0}[d["light"]]
    out.append(f'<rect x="460" y="190" width="30" height="200" rx="6" fill="{plain.DIM}" opacity="0.8"/>')
    out.append(_text(475, 430, _item(words, d["item"]), 26, plain.TEXT, bold=True))
    out.append(f'<rect x="800" y="150" width="24" height="280" fill="{plain.TEXT}"/>')
    if done:
        if through:
            out.append(f'<polygon points="490,220 800,180 800,400 490,360" fill="{YELLOW}" opacity="{through}"/>')
        else:
            out.append(f'<rect x="800" y="220" width="24" height="140" fill="{SHADOW}"/>')
    else:
        out.append(_text(650, 305, "?", 60, plain.AMBER, bold=True))
    return _finish(out, board, title)


def shadow_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    floor = 400
    out.append(f'<line x1="60" y1="{floor}" x2="900" y2="{floor}" stroke="{plain.TEXT}" stroke-width="4"/>')
    lamp_x = 150 if d["side"] == "left" else 810
    _lamp(out, lamp_x, 200)
    out.append(f'<rect x="430" y="{floor - 110}" width="100" height="110" rx="12" fill="{RED}"/>')
    out.append(_text(480, floor + 50, _item(words, d["item"]), 26, plain.TEXT, bold=True))
    away = 1 if d["side"] == "left" else -1
    if done:
        edge = 530 if away > 0 else 430
        out.append(f'<polygon points="{edge},{floor} {edge + away * 260},{floor} {edge + away * 200},{floor - 22} '
                   f'{edge},{floor - 22}" fill="{SHADOW}" opacity="0.8"/>')
    else:
        for x in (230, 730):
            out.append(_text(x, floor - 20, "?", 44, plain.AMBER, bold=True))
    return _finish(out, board, title)


def _wave(out, x, y, width, waves, colour):
    pts = " ".join(f"{x + i * width / 120:.0f},{y + 26 * sin(i / 120 * waves * 2 * pi):.0f}" for i in range(121))
    out.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="5"/>')


def sound_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    for cx, item in ((260, d["a"]), (700, d["b"])):
        deep = item == d["deep"]
        r = 90 if deep else 50
        out.append(f'<circle cx="{cx}" cy="230" r="{r}" fill="{plain.CARD}" stroke="{plain.TEXT}" stroke-width="5"/>')
        out.append(_text(cx, 360, _item(words, item), 26, plain.TEXT, bold=True))
        if done:
            _wave(out, cx - 150, 420, 300, 1.5 if deep else 6, BLUE if deep else RED)
    if not done:
        out.append(_text(480, 250, "?", 60, plain.AMBER, bold=True))
    return _finish(out, board, title)


DRAW = {"warmth": warmth_svg, "states": states_svg, "light": light_svg, "shadow": shadow_svg, "sound": sound_svg}


def _molecules(out, x, y, pairs, colours):
    for k, (a, b) in enumerate(pairs):
        px, py = x + (k % 3) * 70, y + (k // 3) * 70
        out.append(f'<circle cx="{px}" cy="{py}" r="18" fill="{colours[a]}"/>')
        out.append(f'<circle cx="{px + 26}" cy="{py}" r="14" fill="{colours[b]}"/>')


def reaction_svg(board, lang="en-US", words=None):
    """Before and after: the same molecules moved about, or new ones made."""
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    out.append(_text(480, 120, _item(words, d["item"]), 30, plain.TEXT, bold=True))
    colours = {"a": BLUE, "b": RED, "c": YELLOW, "d": plain.DIM}
    before = [("a", "a"), ("b", "b"), ("a", "a"), ("b", "b"), ("a", "a"), ("b", "b")]
    for x in (120, 600):
        out.append(f'<rect x="{x}" y="160" width="240" height="190" rx="18" fill="{plain.CARD}" '
                   f'stroke="{plain.LINE}" stroke-width="3"/>')
    _molecules(out, 160, 210, before, colours)
    out.append(_text(480, 270, "→", 60, plain.DIM))
    if done:
        after = [("a", "b"), ("c", "d"), ("a", "b"), ("c", "d"), ("a", "b"), ("c", "d")] if d["reaction"] else before
        _molecules(out, 640, 210, after, colours)
    else:
        out.append(_text(720, 280, "?", 60, plain.AMBER, bold=True))
    return _finish(out, board, title, 520)


DRAW["reaction"] = reaction_svg
