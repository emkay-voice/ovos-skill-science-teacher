"""Drawing the board for circuits and electromagnets.

* Circuits: the battery and two lamps (or resistors, when there are numbers)
  in one loop – in series – or on two branches side by side – in parallel.
  A broken lamp is crossed out; when the answer is given the lamps that are
  still on light up. With numbers, R₁ and R₂ are written by the parts, and
  the total (or the current) under the circuit, "?" until it is worked out.
* Electromagnets: a nail with turns of wire round it and a battery, and the
  paper clips it holds when the answer is given – two side by side to
  compare, or one with the switch off and the clips fallen.
"""
from ovos_teacher_core import board as plain

from .drawing import _current, _frame, _part, _text
from .drawing_forces import RED, _done, _title, _words
from .drawing_little import YELLOW
from .units import written

GREY = "#5b6472"


def _finish(out, board, title, y=540):
    _current(out, board, title, y)
    out.append("</svg>")
    return "".join(out)


def _battery(out, x, top, bottom):
    mid = (top + bottom) / 2
    wire = f'stroke="{plain.DIM}" stroke-width="4"'
    out.append(f'<line x1="{x}" y1="{top}" x2="{x}" y2="{mid - 10}" {wire}/>')
    out.append(f'<line x1="{x}" y1="{mid + 10}" x2="{x}" y2="{bottom}" {wire}/>')
    out.append(f'<line x1="{x - 34}" y1="{mid - 10}" x2="{x + 34}" y2="{mid - 10}" stroke="{plain.TEXT}" stroke-width="5"/>')
    out.append(f'<line x1="{x - 18}" y1="{mid + 10}" x2="{x + 18}" y2="{mid + 10}" stroke="{plain.TEXT}" stroke-width="11"/>')


def _lamp(out, x, y, state):
    """A lamp on a wire: "on" (lit), "off" or "broken" (crossed out in red)."""
    if state == "on":
        out.append(f'<circle cx="{x}" cy="{y}" r="44" fill="{YELLOW}" opacity="0.35"/>')
    _part(out, "lamp", x, y)
    if state == "broken":
        out.append(f'<line x1="{x - 34}" y1="{y - 34}" x2="{x + 34}" y2="{y + 34}" stroke="{RED}" stroke-width="7"/>')


def circuits_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    numbers = "r1" in d
    left, right, top, bottom = 170, 720, 170, 430
    wire = f'stroke="{plain.DIM}" stroke-width="4" fill="none"'
    _battery(out, left, top, bottom)
    if numbers and d.get("u"):
        out.append(_text(left - 46, (top + bottom) / 2 + 10, f"{written(d['u'], lang)} V", 28, plain.TEXT, "end"))
    first = "broken" if d.get("broken") else ("on" if done else "off")
    second = ("off" if d["layout"] == "series" else "on") if d.get("broken") and done else (
        "off" if d.get("broken") else ("on" if done else "off"))
    if d["layout"] == "series":
        out.append(f'<polyline points="{left},{top} {right},{top} {right},{bottom} {left},{bottom}" {wire}/>')
        spots = [(370, top), (590, top)]
    else:
        mid = (top + bottom) / 2
        out.append(f'<polyline points="{left},{top} {right},{top} {right},{bottom} {left},{bottom}" {wire}/>')
        out.append(f'<line x1="445" y1="{top}" x2="445" y2="{bottom}" stroke="{plain.DIM}" stroke-width="4"/>')
        spots = [(445, mid), (right, mid)]
    for k, (x, y) in enumerate(spots):
        if numbers:
            label = f"R{'₁₂'[k]} = {written(d['r' + str(k + 1)], lang)} Ω"
            if d["layout"] == "series":
                _part(out, "resistor", x, y)
                out.append(_text(x, y - 36, label, 26, plain.TEXT, bold=True))
            else:                       # standing on its branch, the value beside it
                out.append(f'<g transform="rotate(90 {x} {y})">')
                _part(out, "resistor", x, y)
                out.append("</g>")
                out.append(_text(x + 34, y + 9, label, 26, plain.TEXT, "start", bold=True))
        else:
            _lamp(out, x, y, first if k == 0 else second)
    if numbers:
        name = "I" if d["unit"] == "A" else "R"
        value = f"{written(d['answer'], lang)} {d['unit']}" if done else f"? {d['unit']}"
        out.append(_text(480, bottom + 50, f"{name} = {value}", 32, plain.ACCENT if done else plain.AMBER, bold=True))
    elif not done:
        out.append(_text(spots[1][0] + (60 if d["layout"] == "series" else -60), spots[1][1] - 50, "?", 50,
                         plain.AMBER, bold=True))
    return _finish(out, board, title, 545)


def _magnet(out, cx, turns, clips, label, switch_on=True, core=True):
    """A nail (or no core) with ``turns`` loops of wire, a battery under it, and ``clips`` paper clips at its tip."""
    if core:
        out.append(f'<rect x="{cx - 110}" y="180" width="220" height="24" rx="6" fill="{GREY}"/>')
        out.append(f'<polygon points="{cx + 110},180 {cx + 140},192 {cx + 110},204" fill="{GREY}"/>')
    step = 180 / max(turns, 1)
    for k in range(turns):
        x = cx - 90 + k * step
        out.append(f'<ellipse cx="{x:.0f}" cy="192" rx="5" ry="20" fill="none" stroke="#d9822b" stroke-width="3"/>')
    out.append(f'<polyline points="{cx - 95},212 {cx - 95},300 {cx - 30},300" fill="none" stroke="#d9822b" stroke-width="3"/>')
    out.append(f'<polyline points="{cx + 85},212 {cx + 85},300 {cx + 30},300" fill="none" stroke="#d9822b" stroke-width="3"/>')
    out.append(f'<rect x="{cx - 30}" y="285" width="60" height="30" rx="4" fill="{plain.CARD}" stroke="{plain.TEXT}" stroke-width="3"/>')
    if not switch_on:
        out.append(f'<line x1="{cx + 40}" y1="300" x2="{cx + 62}" y2="280" stroke="{plain.TEXT}" stroke-width="4"/>')
    for k in range(clips):
        y = 222 + k * 30
        out.append(f'<rect x="{cx + 128}" y="{y}" width="14" height="26" rx="7" fill="none" stroke="{plain.TEXT}" stroke-width="3"/>')
    if label:
        out.append(_text(cx, 370, label, 26, plain.TEXT, bold=True))


def electromagnet_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    words = words or (lambda key: key)
    if d["prop"] == "off":
        _magnet(out, 420, 10, 0 if done else 4, "", switch_on=False)
        if done:
            for k in range(4):
                out.append(f'<rect x="{530 + k * 26}" y="430" width="26" height="14" rx="7" fill="none" '
                           f'stroke="{plain.TEXT}" stroke-width="3"/>')
        else:
            out.append(_text(720, 300, "?", 60, plain.AMBER, bold=True))
        return _finish(out, board, title)
    strong, weak = {"turns": ("more_turns", "fewer_turns"), "current": ("more_current", "less_current"),
                    "core": ("iron_core", "no_core")}[d["prop"]]
    for cx, which in ((250, strong), (690, weak)):
        turns = 14 if which == "more_turns" else 5 if which == "fewer_turns" else 10
        clips = (4 if which == strong else 1) if done else 0
        _magnet(out, cx, turns, clips, _words(words, "word_" + which, which), core=which != "no_core")
    if not done:
        out.append(_text(480, 250, "?", 60, plain.AMBER, bold=True))
    return _finish(out, board, title)


DRAW = {"circuits": circuits_svg, "electromagnet": electromagnet_svg}
