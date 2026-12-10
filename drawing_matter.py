"""Drawing the board for matter: the periodic table, the atom, a glass of water and the pH scale.

* An element is its square – number, symbol, name and mass – beside the whole
  periodic table, where its place lights up. Metals, nonmetals and metalloids
  have their own colour. For protons, neutrons and electrons the atom is
  drawn instead: the nucleus, and the electrons in their shells.
* Floating or sinking: a glass of water with the thing in it – at the top or
  on the bottom – and the m-ρ-V triangle beside it.
* The pH scale in the red cabbage's colours, 0 to 14, with the things on it.

What is still to be found is a "?" until the step that finds it has been said.
"""
from math import cos, pi, sin

from ovos_teacher_core import board as plain

from .drawing import W, _current, _frame, _text, position, revealed, triangle
from .tables import elements, name, place
from .units import written

KIND_COLOUR = {"metal": "#4a7fd0", "nonmetal": "#3aa877", "metalloid": "#d1a83a"}
#: the red cabbage's colours along the pH scale, 0 to 14
CABBAGE = ["#c8102e", "#d7263d", "#e0405a", "#e75a9c", "#d36ac0", "#b05ac9", "#9a55c9", "#7b4fc9",
           "#4f6fd9", "#2f8fd0", "#2bb39a", "#4cbf63", "#7cc843", "#c8cf3b", "#e3c93b"]
SHELLS = [2, 8, 8, 2]


def _words(words, key, default=""):
    try:
        return words(key)
    except KeyError:
        return default


# ---- the periodic table -----------------------------------------------------------

def _tile(out, e, eid, lang, x, y, hide):
    """The element's square: atomic number, symbol, name and mass ("?" where hidden)."""
    colour = KIND_COLOUR[e["kind"]]
    out.append(f'<rect x="{x}" y="{y}" width="230" height="250" rx="18" fill="{colour}" opacity="0.18"/>')
    out.append(f'<rect x="{x}" y="{y}" width="230" height="250" rx="18" fill="none" stroke="{colour}" '
               f'stroke-width="5"/>')
    z = "?" if "z" in hide else str(e["z"])
    symbol = "?" if "symbol" in hide else e["symbol"]
    label = "?" if "name" in hide else name(eid, lang)
    out.append(_text(x + 22, y + 46, z, 36, plain.AMBER if z == "?" else plain.TEXT, "start", bold=True))
    out.append(_text(x + 115, y + 150, symbol, 92, plain.AMBER if symbol == "?" else plain.TEXT, bold=True))
    out.append(_text(x + 115, y + 196, label, 28 if len(label) < 13 else 22,
                     plain.AMBER if label == "?" else plain.TEXT))
    out.append(_text(x + 115, y + 234, written(round(e["mass"], 2), lang), 22, plain.DIM))


def _table(out, z_here, x0=340, y0=118, show_kind=True):
    """The whole periodic table, small, with the element's square lit up."""
    cw, ch = 31, 27
    for eid, e in elements().items():
        period, group, fcol = place(e["z"])
        if group:
            x, y = x0 + (group - 1) * (cw + 1), y0 + (period - 1) * (ch + 1)
        else:
            x, y = x0 + (fcol + 3) * (cw + 1), y0 + (period + 1) * (ch + 1) + 14
        here = e["z"] == z_here
        colour = KIND_COLOUR[e["kind"]] if show_kind else plain.DIM
        out.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="4" fill="{colour}" '
                   f'opacity="{1 if here else 0.32}"/>')
        if here:
            out.append(f'<rect x="{x - 3}" y="{y - 3}" width="{cw + 6}" height="{ch + 6}" rx="6" fill="none" '
                       f'stroke="{plain.ACCENT}" stroke-width="4"/>')
            out.append(_text(x + cw / 2, y + 19, e["symbol"], 15, "#fff", bold=True))


def _legend(out, words, y=440):
    x = 360
    for kind in ("metal", "nonmetal", "metalloid"):
        out.append(f'<rect x="{x}" y="{y - 18}" width="22" height="22" rx="4" fill="{KIND_COLOUR[kind]}"/>')
        label = _words(words, "board_" + kind, kind)
        out.append(_text(x + 30, y, label, 22, plain.TEXT, "start"))
        x += 30 + 13 * len(label) + 40


def _atom(out, e, d, done, cx=650, cy=280):
    """The nucleus with its protons and neutrons, and the electrons in shells."""
    z = e["z"]
    form = d.get("form")
    asked = {"protons": "p", "electrons": "e", "neutrons": "n"}.get(form)
    out.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="#e0405a" opacity="0.25" stroke="#e0405a" '
               f'stroke-width="3"/>')
    p = str(z) if asked != "p" or done else "?"
    out.append(_text(cx, cy - 6, f"p⁺ {p}", 26, plain.AMBER if p == "?" else plain.TEXT, bold=True))
    if d.get("a"):
        n = str(d["a"] - z) if asked != "n" or done else "?"
        out.append(_text(cx, cy + 26, f"n {n}", 26, plain.AMBER if n == "?" else plain.TEXT, bold=True))
    if z <= 20:
        left, r = z, 92
        for size in SHELLS:
            if left <= 0:
                break
            count = min(size, left)
            left -= count
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{plain.DIM}" stroke-width="2"/>')
            for k in range(count):
                a = 2 * pi * k / count - pi / 2
                colour = plain.AMBER if asked == "e" and not done else plain.ACCENT
                out.append(f'<circle cx="{cx + r * cos(a):.1f}" cy="{cy + r * sin(a):.1f}" r="8" fill="{colour}"/>')
            r += 38
    e_text = str(z) if asked not in ("e", "p") or done else "?"      # as many electrons as protons
    out.append(_text(cx + 220, cy - 160 if z <= 20 else cy + 110, f"e⁻ {e_text}", 28,
                     plain.AMBER if e_text == "?" else plain.ACCENT, "end", bold=True))


def element_svg(board: dict, lang: str = "en-US", words=None) -> str:
    d = board["drawing"]
    words = words or (lambda key: key)
    eid = d["element"]
    e = elements()[eid]
    out = _frame()
    title = board.get("title") or ""
    out.append(_text(W / 2, 72, title, 34 if len(title) <= 40 else 26, plain.DIM))
    done = revealed(board, "value") or position(board) >= (d.get("calc") or {}).get("value", 99)
    form = d.get("form")
    hide = set()
    if not done:
        hide = {"name": {"symbol", "name"}, "number": {"z"}, "symbol": {"name"},
                "protons": {"z"}, "electrons": {"z"}}.get(form, set())
    _tile(out, e, eid, lang, 70, 110, hide)
    if form in ("protons", "electrons", "neutrons"):
        _atom(out, e, d, done)
    else:
        _table(out, e["z"] if done or form not in ("name", "symbol") else None)
        _legend(out, words)
        if form in ("kind", "state") and done:
            key = "board_" + (e["kind"] if form == "kind" else (e["state"] or "solid"))
            out.append(_text(185, 400, _words(words, key), 28, plain.ACCENT, bold=True))
        if form == "state":
            out.append(_text(185, 440, "20 °C", 24, plain.DIM))
    _current(out, board, title, 520)
    out.append("</svg>")
    return "".join(out)


# ---- a glass of water ------------------------------------------------------------------

def glass_svg(board: dict, lang: str = "en-US", words=None) -> str:
    d = board["drawing"]
    words = words or (lambda key: key)
    out = _frame()
    title = board.get("title") or ""
    out.append(_text(W / 2, 72, title, 34 if len(title) <= 40 else 26, plain.DIM))
    calc = d.get("calc") or {}
    pos = position(board)
    done = board.get("step", -1) >= calc.get("value", 99)
    # the glass, and the water in it
    gx, top, bottom, width = 110, 150, 440, 300
    water = top + 80
    out.append(f'<rect x="{gx + 4}" y="{water}" width="{width - 8}" height="{bottom - water - 4}" '
               f'fill="{plain.ACCENT}" opacity="0.35"/>')
    out.append(f'<polyline points="{gx},{top} {gx},{bottom} {gx + width},{bottom} {gx + width},{top}" '
               f'fill="none" stroke="{plain.TEXT}" stroke-width="5" stroke-linejoin="round"/>')
    out.append(_text(gx + width - 14, water + 30, "ρ = 1 g/cm³", 22, plain.TEXT, "end"))
    # the thing: above the glass until we know, then floating or on the bottom
    cx = gx + width / 2
    size = 64
    if not done:
        cy = top - 20
        out.append(_text(cx + 60, cy + 10, "?", 44, plain.AMBER, bold=True))
    elif d["floats"]:
        cy = water - size * 0.35
    else:
        cy = bottom - size / 2 - 6
    colour = "#c9a26b" if d["floats"] else "#8a8f99"
    if d.get("material") in ("ice",):
        colour = "#cfefff"
    out.append(f'<rect x="{cx - size / 2}" y="{cy - size / 2}" width="{size}" height="{size}" rx="10" '
               f'fill="{colour}" stroke="{plain.TEXT}" stroke-width="3"/>')
    if d.get("material"):
        label = _words(words, "board_material_" + d["material"], d["material"])
        out.append(_text(gx + width + 70, 200, label, 34, plain.TEXT, "start", bold=True))
        rho = f"ρ = {written(d['rho'], lang)} g/cm³" if done else "ρ = ?"
        out.append(_text(gx + width + 70, 250, rho, 30, plain.ACCENT if done else plain.AMBER, "start"))
    else:
        div = ":" if not lang.startswith("en") else "÷"
        covering = pos >= calc.get("rule", 99)
        triangle(out, "m", "ρ", "V", cover="ρ" if covering else None,
                 formula=f"ρ = m {div} V" if covering else None, cx=730)
        known = f"m = {written(d['m'], lang)} g    V = {written(d['v'], lang)} cm³"
        out.append(_text(gx + width / 2, bottom + 40, known, 26, plain.TEXT))
        rho = f"ρ = {written(d['rho'], lang)} g/cm³" if board.get("step", -1) >= calc.get("value", 99) else "ρ = ?"
        out.append(_text(730, 500, rho, 30, plain.ACCENT if "?" not in rho else plain.AMBER, bold=True))
    _current(out, board, title, 540)
    out.append("</svg>")
    return "".join(out)


# ---- the pH scale ------------------------------------------------------------------------

def ph_svg(board: dict, lang: str = "en-US", words=None) -> str:
    d = board["drawing"]
    words = words or (lambda key: key)
    out = _frame()
    title = board.get("title") or ""
    out.append(_text(W / 2, 72, title, 34 if len(title) <= 40 else 26, plain.DIM))
    done = board.get("step", -1) >= (d.get("calc") or {}).get("value", 99)
    x0, x1, y = 90, 870, 250
    seg = (x1 - x0) / 15
    for n in range(15):
        out.append(f'<rect x="{x0 + n * seg:.1f}" y="{y}" width="{seg + 0.5:.1f}" height="64" fill="{CABBAGE[n]}"/>')
        out.append(_text(x0 + (n + 0.5) * seg, y + 100, n, 24, plain.TEXT))
    out.append(f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="64" rx="8" fill="none" stroke="{plain.TEXT}" '
               f'stroke-width="3"/>')
    out.append(_text(x0, y + 140, _words(words, "board_acid", "acid"), 24, CABBAGE[1], "start", bold=True))
    out.append(_text(x0 + 7.5 * seg, y + 140, _words(words, "board_neutral", "neutral"), 24, CABBAGE[7], bold=True))
    out.append(_text(x1, y + 140, _words(words, "board_base", "base"), 24, CABBAGE[11], "end", bold=True))
    things = [m for m in d.get("marks", []) if m[0]]
    for k, (thing, value) in enumerate(d.get("marks", [])):
        shown = done or not thing             # a pH number is known; a thing's pH is found
        x = x0 + (value + 0.5) * seg
        top = y - 18 - 52 * (k % 2)
        label = _words(words, "phthing_" + thing, thing) if thing else f"pH {written(value, lang)}"
        if not shown:
            label += " ?"
        out.append(f'<polygon points="{x - 12},{top - 14} {x + 12},{top - 14} {x},{top + 4}" '
                   f'fill="{plain.ACCENT if shown else plain.AMBER}"/>')
        out.append(_text(x, top - 22, label + (f" ({written(value, lang)})" if shown and thing else ""), 22,
                         plain.TEXT, bold=True))
    if d.get("marks") and len(d["marks"]) == 2 and not things and done:
        a, b = d["marks"][0][1], d["marks"][1][1]
        out.append(_text(W / 2, y + 190, f"× {10 ** abs(b - a):,}".replace(",", "."), 40, plain.ACCENT, bold=True))
    _current(out, board, title, 530)
    out.append("</svg>")
    return "".join(out)


# ---- pictures in your head ---------------------------------------------------------------

def atom_picture(out, words):
    """A carbon atom: the nucleus with its protons and neutrons, the electrons in two shells."""
    cx, cy = 480, 260
    for k in range(12):
        a = 2 * pi * k / 12
        r = 0 if k == 0 else 18 + 8 * (k % 2)
        colour = "#e0405a" if k % 2 == 0 else plain.DIM
        out.append(f'<circle cx="{cx + r * cos(a):.1f}" cy="{cy + r * sin(a):.1f}" r="11" fill="{colour}"/>')
    for r, count in ((90, 2), (150, 4)):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{plain.DIM}" stroke-width="2"/>')
        for k in range(count):
            a = 2 * pi * k / count + 0.6
            out.append(f'<circle cx="{cx + r * cos(a):.1f}" cy="{cy + r * sin(a):.1f}" r="9" fill="{plain.ACCENT}"/>')
    out.append(_text(cx - 200, cy + 6, _words(words, "pic_nucleus"), 22, "#e0405a", "end"))
    out.append(f'<line x1="{cx - 195}" y1="{cy - 2}" x2="{cx - 40}" y2="{cy - 2}" stroke="#e0405a" stroke-width="2"/>')
    out.append(_text(cx + 170, cy - 140, _words(words, "pic_electron"), 22, plain.ACCENT, "start"))


def ph_scale_picture(out, words):
    """The pH scale in the red cabbage's colours, with acidic, neutral and basic."""
    x0, x1, y = 90, 870, 220
    seg = (x1 - x0) / 15
    for n in range(15):
        out.append(f'<rect x="{x0 + n * seg:.1f}" y="{y}" width="{seg + 0.5:.1f}" height="70" fill="{CABBAGE[n]}"/>')
        out.append(_text(x0 + (n + 0.5) * seg, y + 104, n, 24, plain.TEXT))
    out.append(_text(x0, y - 20, _words(words, "board_acid", "acid"), 26, CABBAGE[1], "start", bold=True))
    out.append(_text(x0 + 7.5 * seg, y - 20, _words(words, "board_neutral", "neutral"), 26, CABBAGE[7], bold=True))
    out.append(_text(x1, y - 20, _words(words, "board_base", "base"), 26, CABBAGE[11], "end", bold=True))


MATTER_PICTURES = {"atom": atom_picture, "ph_scale": ph_scale_picture}
