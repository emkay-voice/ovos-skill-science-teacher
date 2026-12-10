"""Drawing the board for waves, motion, levers, Newton and half-life.

* Thunder: the cloud and the flash on the left, an ear on the right, and a
  dot for every second the sound travels – a kilometre for every three.
* Waves: a wave with one wavelength marked, and the v-f-λ triangle.
* Motion: a road with a car, the distance along it and the time over it, and
  the s-v-t triangle; or a speedometer for km/h into m/s.
* Lever: the beam on its pivot with a weight on each side at its distance,
  tipping until it balances.
* Newton: a box with its mass and the push as an arrow, and the F-m-a
  triangle; or a ball falling, marked every second.
* Half-life: a bar halved once for every half-life.
"""
from math import cos, pi, sin

from ovos_teacher_core import board as plain

from .drawing import _current, _frame, _text, position, triangle
from .drawing_forces import RED, _done, _title
from .units import written


def _div(lang):
    return "÷" if lang.startswith("en") else ":"


def _answer(out, x, y, text, done, size=34):
    out.append(_text(x, y, text, size, plain.ACCENT if done else plain.AMBER, bold=True))


def _finish(out, board, title, y=540):
    _current(out, board, title, y)
    out.append("</svg>")
    return "".join(out)


# ---- waves -------------------------------------------------------------------------

def thunder_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    # the cloud and the flash
    for cx, r in ((130, 40), (175, 52), (225, 40)):
        out.append(f'<circle cx="{cx}" cy="190" r="{r}" fill="{plain.DIM}"/>')
    out.append(f'<polygon points="180,225 150,300 178,300 158,370 215,275 186,275 205,225" fill="{plain.AMBER}"/>')
    # the ear
    out.append(f'<path d="M 820 220 C 880 220 890 300 845 320 C 820 335 840 370 810 370" fill="none" '
               f'stroke="{plain.TEXT}" stroke-width="8" stroke-linecap="round"/>')
    t = d["t"]
    x0, x1 = 260, 780
    for k in range(t + 1):
        x = x0 + (x1 - x0) * k / t
        big = k % 3 == 0
        out.append(f'<circle cx="{x:.0f}" cy="300" r="{9 if big else 5}" fill="{plain.ACCENT if big else plain.DIM}"/>')
        if big and k:
            out.append(_text(x, 345, f"{k // 3} km", 22, plain.DIM))
    out.append(_text((x0 + x1) / 2, 260, f"{t} s", 32, plain.TEXT, bold=True))
    _answer(out, (x0 + x1) / 2, 430, f"≈ {written(d['answer'], lang)} km" if done else "? km", done, 44)
    return _finish(out, board, title)


def wave_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    calc = d.get("calc") or {}
    done = _done(board, d)
    x0, x1, mid, amp = 70, 560, 290, 70
    points = " ".join(f"{x0 + k:.0f},{mid - amp * sin(k / (x1 - x0) * 2 * pi * 2.5):.0f}" for k in range(0, x1 - x0 + 1, 6))
    out.append(f'<polyline points="{points}" fill="none" stroke="{plain.ACCENT}" stroke-width="5"/>')
    lam = (x1 - x0) / 2.5
    a, b = x0 + lam / 4, x0 + lam * 5 / 4
    for x in (a, b):
        out.append(f'<line x1="{x:.0f}" y1="{mid - amp - 30}" x2="{x:.0f}" y2="{mid - amp}" stroke="{plain.TEXT}" stroke-width="3"/>')
    out.append(f'<line x1="{a:.0f}" y1="{mid - amp - 20}" x2="{b:.0f}" y2="{mid - amp - 20}" stroke="{plain.TEXT}" stroke-width="3"/>')
    find = d["find"]
    shown = {"v": f"{written(d['v'], lang)} m/s", "f": f"{written(d['f'], lang)} Hz", "l": f"{written(d['l'], lang)} m"}
    label = {"v": "v", "f": "f", "l": "λ"}

    def value(k):
        return f"{label[k]} = {shown[k]}" if k != find or done else f"{label[k]} = ?"
    out.append(_text((a + b) / 2, mid - amp - 34, value("l"), 26, plain.TEXT, bold=True))
    out.append(_text(315, 430, value("f"), 28, plain.TEXT, bold=True))
    out.append(_text(315, 470, value("v"), 28, plain.TEXT, bold=True))
    covering = position(board) >= calc.get("rule", 99)
    formula = {"v": "v = f · λ", "f": f"f = v {_div(lang)} λ", "l": f"λ = v {_div(lang)} f"}[find]
    triangle(out, "v", "f", "λ", cover=label[find] if covering else None, formula=formula if covering else None,
             cx=760)
    return _finish(out, board, title, 548)


# ---- motion ------------------------------------------------------------------------

def trip_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    calc = d.get("calc") or {}
    done = _done(board, d)
    find = d["find"]
    out.append(f'<rect x="60" y="300" width="500" height="60" fill="{plain.DIM}" opacity="0.5"/>')
    out.append(f'<line x1="60" y1="330" x2="560" y2="330" stroke="{plain.TEXT}" stroke-width="3" stroke-dasharray="20 16"/>')
    # the car
    out.append(f'<rect x="80" y="262" width="90" height="34" rx="10" fill="{RED}"/>')
    out.append(f'<rect x="100" y="244" width="50" height="24" rx="8" fill="{RED}"/>')
    for x in (100, 150):
        out.append(f'<circle cx="{x}" cy="298" r="11" fill="{plain.TEXT}"/>')
    out.append(f'<line x1="70" y1="400" x2="550" y2="400" stroke="{plain.TEXT}" stroke-width="3"/>')
    out.append(f'<polygon points="550,390 550,410 566,400" fill="{plain.TEXT}"/>')
    shown = {"s": f"{written(d['s'], lang)} km", "t": f"{written(d['t'], lang)} h", "v": f"{written(d['v'], lang)} km/h"}
    key = {"speed": "v", "time": "t", "distance": "s"}[find]

    def value(k):
        return f"{k} = {shown[k]}" if k != key or done else f"{k} = ?"
    out.append(_text(310, 440, value("s"), 30, plain.TEXT, bold=True))
    out.append(_text(310, 200, value("t"), 30, plain.TEXT, bold=True))
    out.append(_text(310, 150, value("v"), 30, plain.ACCENT if key == "v" and done else plain.TEXT, bold=True))
    covering = position(board) >= calc.get("rule", 99)
    formula = {"v": f"v = s {_div(lang)} t", "t": f"t = s {_div(lang)} v", "s": "s = v · t"}[key]
    triangle(out, "s", "v", "t", cover=key if covering else None, formula=formula if covering else None, cx=760)
    return _finish(out, board, title, 548)


def speedometer_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    cx, cy, r = 300, 360, 170
    out.append(f'<path d="M {cx - r} {cy} A {r} {r} 0 0 1 {cx + r} {cy}" fill="none" stroke="{plain.TEXT}" stroke-width="8"/>')
    angle = pi - min(d["kmh"], 160) / 160 * pi
    out.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + (r - 30) * cos(angle):.0f}" y2="{cy - (r - 30) * sin(angle):.0f}" '
               f'stroke="{RED}" stroke-width="8" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{plain.TEXT}"/>')
    out.append(_text(cx, cy + 60, f"{written(d['kmh'], lang)} km/h", 34, plain.TEXT, bold=True))
    out.append(_text(700, 250, f"{_div(lang)} 3,6" if not lang.startswith("en") else "÷ 3.6", 44, plain.DIM, bold=True))
    _answer(out, 700, 340, f"{written(d['answer'], lang)} m/s" if done else "? m/s", done, 48)
    return _finish(out, board, title)


# ---- the lever ---------------------------------------------------------------------

def _weight(out, x, y, label, colour):
    out.append(f'<rect x="{x - 46}" y="{y - 70}" width="92" height="70" rx="10" fill="{colour}"/>')
    out.append(_text(x, y - 26, label, 24, "#fff", bold=True))


def lever_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    cx, beam_y = 480, 340
    crowbar = "f1" in d
    if crowbar:
        a1, a2 = d["long"], d["short"]
        left = f"{written(d['f1'], lang)} N"
        right = f"{written(d['answer'], lang)} N" if done else "? N"
        tilt, x_unknown = 0, None
    else:
        a1, a2 = d["a1"], d["a2"]
        left, right = f"{written(d['m1'], lang)} kg", f"{written(d['m2'], lang)} kg"
        # until it is worked out the right weight waits at the end, and the beam tips
        tilt = 0 if done else (12 if d["m2"] * 3.5 > d["m1"] * a1 else -12)
        x_unknown = 3.5
    scale = min(110, 380 / max(a1, a2, x_unknown or 0))
    xl = cx - a1 * scale
    xr = cx + (a2 if done or crowbar else x_unknown) * scale
    out.append(f'<polygon points="{cx},{beam_y} {cx - 36},{beam_y + 70} {cx + 36},{beam_y + 70}" fill="{plain.DIM}"/>')
    out.append(f'<g transform="rotate({tilt} {cx} {beam_y})">')
    out.append(f'<rect x="{cx - 430}" y="{beam_y - 12}" width="860" height="14" rx="6" fill="{plain.TEXT}"/>')
    _weight(out, xl, beam_y - 12, left, plain.ACCENT)
    _weight(out, xr, beam_y - 12, right, RED)
    out.append("</g>")
    if d.get("choice"):                          # closer or further out – no numbers
        return _finish(out, board, title)
    out.append(_text(xl, beam_y + 110, f"{written(a1, lang)} m", 26, plain.TEXT))
    known = done or crowbar
    out.append(_text(xr, beam_y + 110, f"{written(a2, lang)} m" if known else "? m", 26,
                     plain.TEXT if crowbar else plain.ACCENT if done else plain.AMBER))
    return _finish(out, board, title)


# ---- Newton ------------------------------------------------------------------------

def push_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    calc = d.get("calc") or {}
    done = _done(board, d)
    find = d["find"]
    out.append(f'<line x1="60" y1="400" x2="560" y2="400" stroke="{plain.TEXT}" stroke-width="4"/>')
    out.append(f'<rect x="240" y="270" width="160" height="130" fill="{plain.CARD}" stroke="{plain.TEXT}" stroke-width="4"/>')
    out.append(_text(320, 345, f"{written(d['m'], lang)} kg", 30, plain.TEXT, bold=True))
    out.append(f'<line x1="90" y1="335" x2="222" y2="335" stroke="{RED}" stroke-width="8"/>')
    out.append(f'<polygon points="218,320 218,350 240,335" fill="{RED}"/>')
    force = f"F = {written(d['f'], lang)} N" if find != "force" or done else "F = ?"
    out.append(_text(150, 310, force, 26, plain.TEXT, bold=True))
    accel = f"a = {written(d['a'], lang)} m/s²" if find != "acceleration" or done else "a = ?"
    out.append(f'<line x1="420" y1="250" x2="540" y2="250" stroke="{plain.ACCENT}" stroke-width="5"/>')
    out.append(f'<polygon points="536,240 536,260 552,250" fill="{plain.ACCENT}"/>')
    out.append(_text(480, 230, accel, 26, plain.TEXT, bold=True))
    covering = position(board) >= calc.get("rule", 99)
    key = "F" if find == "force" else "a"
    formula = "F = m · a" if key == "F" else f"a = F {_div(lang)} m"
    triangle(out, "F", "m", "a", cover=key if covering else None, formula=formula if covering else None, cx=760)
    return _finish(out, board, title, 548)


def fall_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    done = _done(board, d)
    t, g = d["t"], d["g"]
    top, bottom = 120, 480
    total = g * t * t / 2
    for k in range(t + 1):
        y = top + (g * k * k / 2) / total * (bottom - top)
        out.append(f'<circle cx="300" cy="{y:.0f}" r="{16 if k == t else 10}" fill="{RED if k == t else plain.DIM}"/>')
        label = f"{k} s"
        if k and (done or k < t):
            label += f" · {written(g * k, lang)} m/s" if not d["distance"] else f" · {written(g * k * k / 2, lang)} m"
        out.append(_text(330, y + 8, label, 22, plain.TEXT, "start"))
    unit = "m" if d["distance"] else "m/s"
    _answer(out, 760, 300, f"{written(d['answer'], lang)} {unit}" if done else f"? {unit}", done, 48)
    out.append(_text(760, 350, f"g ≈ {written(g, lang)} m/s²", 26, plain.DIM))
    return _finish(out, board, title, 548)


# ---- half-life ---------------------------------------------------------------------

def decay_svg(board, lang="en-US", words=None):
    d = board["drawing"]
    out = _frame()
    title = _title(out, board)
    pos = position(board)
    done = _done(board, d)
    n, start = d["n"], d["start"]
    x0, width = 140, 680
    shown = n if done else max(0, min(n, pos))
    for k in range(n + 1):
        y = 130 + k * 75
        w = width / 2 ** k
        visible = k <= shown
        out.append(f'<rect x="{x0}" y="{y}" width="{w:.0f}" height="46" rx="8" '
                   f'fill="{plain.ACCENT if visible else plain.LINE}" opacity="{0.8 if visible else 0.4}"/>')
        amount = f"{written(start / 2 ** k, lang)} g" if visible and (k < n or done) else "? g"
        out.append(_text(x0 - 14, y + 33, amount if k <= n else "", 24, plain.TEXT, "end", bold=True))
        if d.get("half_life") and k:
            out.append(_text(x0 + w + 14, y + 33, f"t = {written(d['half_life'] * k, lang)}", 22, plain.DIM, "start"))
    return _finish(out, board, title, 548)


DRAW = {"thunder": thunder_svg, "wave": wave_svg, "trip": trip_svg, "speedometer": speedometer_svg,
        "lever": lever_svg, "push": push_svg, "fall": fall_svg, "decay": decay_svg}
