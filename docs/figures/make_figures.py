#!/usr/bin/env python3
"""
Generate the concept illustrations for the mini-car course.

    python docs/figures/make_figures.py

Writes one .svg per figure into docs/figures/. Everything is drawn as real
vector shapes — no ASCII art, no text-in-a-box pretending to be a diagram.
One script so that all the figures share a palette, a type scale and a set
of conventions.
"""

from __future__ import annotations

import math
from pathlib import Path

OUT = Path(__file__).resolve().parent

# ---------------------------------------------------------------- palette
INK      = "#1a1d23"
SOFT     = "#4a5260"
FAINT    = "#7b8491"
RULE     = "#d8dde4"
PANEL    = "#f6f8fa"
TEAL     = "#0f766e"
TEAL_BG  = "#e4f1ef"
AMBER    = "#b45309"
AMBER_BG = "#fff6e9"
RED      = "#c0392b"
RED_BG   = "#fdecea"
GREEN    = "#2f7d32"
GREEN_BG = "#eaf4ea"
BLUE     = "#1565c0"
BLUE_BG  = "#e8f0fb"
COPPER   = "#b87333"

FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
MONO = "'SF Mono', Consolas, 'Liberation Mono', monospace"


# ---------------------------------------------------------------- helpers
def doc(w: int, h: int, body: str, *, title: str = "") -> str:
    """Wrap body in an <svg> with shared defs (arrowheads, subtle shadow)."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"
     width="{w}" height="{h}" font-family="{FONT}" role="img"
     aria-label="{esc(title)}">
<defs>
  <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6"
          markerHeight="6" orient="auto-start-reverse">
    <path d="M0 0 L10 5 L0 10 z" fill="context-stroke"/>
  </marker>
  <marker id="dot" viewBox="0 0 6 6" refX="3" refY="3"
          markerWidth="6" markerHeight="6">
    <circle cx="3" cy="3" r="3" fill="context-stroke"/>
  </marker>
</defs>
<rect width="{w}" height="{h}" fill="#ffffff"/>
{body}
</svg>
"""


def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def txt(x, y, s, *, size=13, weight=400, anchor="start", fill=INK,
        mono=False, style="") -> str:
    fam = f' font-family="{MONO}"' if mono else ""
    st = f' font-style="{style}"' if style else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}"{fam}{st}>{esc(s)}</text>')


def rect(x, y, w, h, *, fill="none", stroke="none", sw=1.5, r=0, dash="") -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def line(x1, y1, x2, y2, *, stroke=INK, sw=2, dash="", arrow=False,
         cap="round") -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = ' marker-end="url(#a)"' if arrow else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="{cap}"{d}{m}/>')


def path(d, *, stroke=INK, sw=2, fill="none", dash="", arrow=False) -> str:
    da = f' stroke-dasharray="{dash}"' if dash else ""
    m = ' marker-end="url(#a)"' if arrow else ""
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"{da}{m}/>')


def circ(cx, cy, r, *, fill="none", stroke=INK, sw=2) -> str:
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"/>')


def heading(x, y, s, sub="") -> str:
    out = txt(x, y, s, size=17, weight=700)
    if sub:
        out += txt(x, y + 19, sub, size=12.5, fill=FAINT)
    return out


def panel(x, y, w, h, *, fill=PANEL, stroke=RULE) -> str:
    return rect(x, y, w, h, fill=fill, stroke=stroke, r=10, sw=1)


def badge(x, y, s, *, fg=AMBER, bg=AMBER_BG) -> str:
    """A small rounded label. Width is estimated from the text length."""
    w = 9 + len(s) * 6.6
    return (rect(x, y - 12, w, 20, fill=bg, stroke="none", r=6)
            + txt(x + w / 2, y + 2, s, size=11.5, weight=650, anchor="middle",
                  fill=fg))


# =========================================================================
# 1. Water analogy: voltage, current, resistance
# =========================================================================
def fig_water() -> str:
    b = [heading(24, 32, "Voltage, current and resistance",
                 "The water picture. Pressure pushes, the narrow part resists, "
                 "and what flows is the current.")]

    # --- tank (voltage = pressure) ---
    b += [rect(40, 92, 112, 150, fill="#dceaf6", stroke=BLUE, sw=2, r=6)]
    # water surface ripple
    b += [path("M40 112 q14 -7 28 0 t28 0 t28 0 t28 0", stroke=BLUE, sw=2)]
    for i, yy in enumerate(range(128, 236, 18)):
        b += [line(52, yy, 140, yy, stroke="#b7d4ea", sw=1.2)]
    b += [line(96, 112, 96, 244, stroke=BLUE, sw=1.6, dash="5 5")]
    b += [path("M96 236 L96 120", stroke=BLUE, sw=2.4, arrow=True)]
    b += [txt(96, 268, "VOLTAGE", size=12, weight=700, anchor="middle", fill=BLUE)]
    b += [txt(96, 285, "how hard it pushes", size=11.5, anchor="middle", fill=FAINT)]
    b += [txt(96, 302, "volts (V)", size=11.5, anchor="middle", fill=FAINT, mono=True)]

    # --- pipe with a narrow section (resistance) ---
    #   wide ... narrow ... wide
    top = "M152 150 L300 150 L336 168 L404 168 L440 150 L600 150"
    bot = "M152 208 L300 208 L336 190 L404 190 L440 208 L600 208"
    b += [f'<path d="{top} L600 208 L440 208 L404 190 L336 190 L300 208 '
          f'L152 208 Z" fill="#eaf3fa" stroke="none"/>']
    b += [path(top, stroke=SOFT, sw=2.4), path(bot, stroke=SOFT, sw=2.4)]

    # flow arrows inside the pipe
    for x in (200, 250, 500, 550):
        b += [path(f"M{x} 179 l26 0", stroke=BLUE, sw=3, arrow=True)]
    b += [path("M348 179 l44 0", stroke=BLUE, sw=3, arrow=True)]

    b += [rect(318, 214, 104, 0, stroke="none")]
    b += [line(370, 196, 370, 236, stroke=AMBER, sw=1.4, dash="4 4")]
    b += [txt(370, 254, "RESISTANCE", size=12, weight=700, anchor="middle",
              fill=AMBER)]
    b += [txt(370, 271, "the pinch in the pipe", size=11.5, anchor="middle",
              fill=FAINT)]
    b += [txt(370, 288, "ohms (Ω)", size=11.5, anchor="middle", fill=FAINT,
              mono=True)]

    b += [txt(612, 173, "CURRENT", size=12, weight=700, fill=TEAL)]
    b += [txt(612, 190, "what actually flows", size=11.5, fill=FAINT)]
    b += [txt(612, 207, "amps (A)", size=11.5, fill=FAINT, mono=True)]

    # --- the law, and the sentence that matters ---
    b += [panel(40, 318, 700, 74)]
    b += [txt(64, 348, "V = I × R", size=22, weight=700, fill=INK, mono=True)]
    b += [line(196, 330, 196, 378, stroke=RULE, sw=1.4)]
    b += [txt(220, 342, "You supply the voltage. The load decides the current.",
              size=14, weight=650)]
    b += [txt(220, 365, "A 6 V battery does not push amps in. It holds 6 V, and "
              "the motor takes what it needs.", size=12.5, fill=SOFT)]

    return doc(780, 412, "\n".join(b), title="Voltage, current and resistance")


# =========================================================================
# 2. Circuits are loops, and what ground means
# =========================================================================
def fig_ground() -> str:
    b = [heading(24, 32, "Why everything needs a shared ground",
                 "Current has to get back, and every voltage is measured "
                 "against something.")]

    # ---------- panel A: the loop ----------
    b += [panel(24, 60, 332, 208, fill="#ffffff")]
    b += [badge(42, 86, "1. A circuit is a loop")]

    # battery symbol
    bx, by = 74, 156
    b += [line(bx, by - 26, bx, by + 26, stroke=INK, sw=3)]        # long plate +
    b += [line(bx + 12, by - 14, bx + 12, by + 14, stroke=INK, sw=6)]  # short -
    b += [txt(bx - 9, by - 30, "+", size=15, weight=700, anchor="middle")]
    b += [txt(bx + 21, by + 44, "−", size=15, weight=700, anchor="middle")]

    # loop wire: out of +, through the motor, back into -
    b += [path(f"M{bx} {by-26} L{bx} 112 L250 112", stroke=RED, sw=2.6)]
    b += [path(f"M250 200 L{bx+12} 200 L{bx+12} {by+26}", stroke=INK, sw=2.6)]
    # the load
    b += [rect(214, 134, 72, 44, fill=PANEL, stroke=INK, sw=2, r=6)]
    b += [txt(250, 161, "motor", size=12.5, anchor="middle", weight=600)]
    b += [line(250, 112, 250, 134, stroke=RED, sw=2.6)]
    b += [line(250, 178, 250, 200, stroke=INK, sw=2.6)]

    # current direction arrows
    b += [path("M152 112 l34 0", stroke=RED, sw=2.6, arrow=True)]
    b += [path("M186 200 l-34 0", stroke=INK, sw=2.6, arrow=True)]
    b += [txt(169, 104, "out", size=11, anchor="middle", fill=RED, weight=600)]
    b += [txt(169, 220, "and back", size=11, anchor="middle", fill=SOFT,
              weight=600)]
    b += [txt(190, 250, "A wire that goes somewhere and stops does nothing.",
              size=12, anchor="middle", fill=FAINT)]

    # ---------- panel B: shared vs separate reference ----------
    b += [panel(376, 60, 380, 208, fill="#ffffff")]
    b += [badge(394, 92, "2. Ground is the zero everything is measured from")]

    def board(x, y, label, col):
        out = [rect(x, y, 96, 42, fill=col, stroke="none", r=7)]
        out += [txt(x + 48, y + 26, label, size=12.5, anchor="middle",
                    weight=650, fill="#ffffff")]
        return out

    # good case
    b += board(400, 120, "Arduino", BLUE)
    b += board(596, 120, "ESP32", TEAL)
    b += [path("M496 141 L596 141", stroke=COPPER, sw=2.4)]
    b += [txt(546, 134, "3.3 V", size=11, anchor="middle", fill=COPPER,
              weight=650)]
    # shared ground rail
    b += [path("M448 162 L448 186 L644 186 L644 162", stroke=INK, sw=2.6)]
    for i, dx in enumerate((-10, -5, 0)):
        w = 22 - i * 7
        b += [line(546 - w / 2, 192 + i * 5, 546 + w / 2, 192 + i * 5,
                   stroke=INK, sw=2.4)]
    b += [txt(546, 224, "Same ground → both agree what 0 V is.",
              size=12, anchor="middle", fill=GREEN, weight=600)]
    b += [txt(546, 241, "3.3 V means 3.3 V on both boards.",
              size=11.5, anchor="middle", fill=FAINT)]

    # ---------- panel C: the failure ----------
    b += [panel(24, 286, 732, 140, fill=RED_BG, stroke="#f0c8c2")]
    b += [txt(48, 316, "Forget it, and this happens", size=14, weight=700,
              fill=RED)]
    b += board(48, 334, "Arduino", BLUE)
    b += board(244, 334, "ESP32", TEAL)
    b += [path("M144 355 L244 355", stroke=COPPER, sw=2.4)]
    # two separate, drifting grounds
    for cx, lbl in ((96, "0 V here"), (292, "0 V… but where?")):
        b += [line(cx, 376, cx, 386, stroke=INK, sw=2.2)]
        b += [line(cx - 11, 386, cx + 11, 386, stroke=INK, sw=2.2)]
        b += [line(cx - 6, 391, cx + 6, 391, stroke=INK, sw=2.2)]
        b += [txt(cx, 408, lbl, size=10.5, anchor="middle", fill=FAINT)]
    b += [txt(176, 394, "✕", size=20, anchor="middle", fill=RED, weight=700)]
    for i, ln in enumerate([
            "Two different zeros. The ESP32 sends a clean",
            "HIGH, and the Arduino reads noise.",
            "",
            "Same bug as two services swapping timestamps",
            "without agreeing on a timezone: both numbers",
            "right on their own, meaningless together."]):
        if ln:
            b += [txt(400, 334 + i * 17, ln, size=12.5, fill=SOFT)]

    return doc(780, 446, "\n".join(b), title="Shared ground")


# =========================================================================
# 3. Why a pin cannot drive a motor — drawn to scale
# =========================================================================
def fig_current_scale() -> str:
    b = [heading(24, 32, "Why an Arduino pin cannot drive a motor",
                 "Drawn to scale. That is the whole point of the picture.")]

    x0, top, bh, gap = 220, 78, 34, 22
    full = 470          # px for 1000 mA
    rows = [
        ("Arduino pin, safe limit", 20, BLUE, "20 mA"),
        ("Arduino pin, absolute max", 40, BLUE, "40 mA"),
        ("One TT motor, spinning free", 150, AMBER, "150 mA"),
        ("One TT motor, stalled", 1000, RED, "1000 mA"),
    ]

    # scale ticks
    for mA in (0, 250, 500, 750, 1000):
        x = x0 + full * mA / 1000
        b += [line(x, top - 10, x, top + len(rows) * (bh + gap) - gap + 6,
                   stroke=RULE, sw=1, dash="3 5")]
        b += [txt(x, top - 18, f"{mA}", size=10.5, anchor="middle", fill=FAINT)]
    b += [txt(x0 + full / 2, top - 38, "milliamps", size=11, anchor="middle",
              fill=FAINT, weight=600)]

    for i, (label, mA, col, note) in enumerate(rows):
        y = top + i * (bh + gap)
        w = max(full * mA / 1000, 2.2)
        b += [txt(x0 - 16, y + bh / 2 + 5, label, size=13, anchor="end",
                  fill=INK, weight=600 if mA >= 150 else 400)]
        b += [rect(x0, y, w, bh, fill=col, stroke="none", r=3)]
        lx = x0 + w + 10
        b += [txt(lx, y + bh / 2 + 5, note, size=12.5, fill=col, weight=650)]

    # the 20 mA bar is ~9 px: call that out rather than let it look like a bug
    b += [path(f"M{x0 + 126} {top + 19} q -40 7 -56 -1", stroke=FAINT, sw=1.4,
               arrow=True)]
    b += [txt(x0 + 134, top + 23, "yes — that sliver is the pin's whole budget",
              size=11.5, fill=FAINT, style="italic")]

    y = top + len(rows) * (bh + gap) + 14
    b += [panel(24, y, 732, 78, fill=TEAL_BG, stroke="#bcded9")]
    b += [txt(48, y + 31, "A motor wants about 50× more current than a pin can "
              "give.", size=14.5, weight=700, fill=TEAL)]
    b += [txt(48, y + 56, "So the Arduino decides and the driver does. "
              "The battery's current never goes near the Arduino.",
              size=13, fill=SOFT)]

    return doc(780, y + 118, "\n".join(b), title="Pin current versus motor current")


# =========================================================================
# 4. The H-bridge, in three states
# =========================================================================
def fig_hbridge() -> str:
    b = [heading(24, 32, "Inside the driver: the H-bridge",
                 "Four switches. Which pair you close decides which way the "
                 "motor turns.")]

    def bridge(ox, oy, closed, pathcol, caption, sub, danger=False):
        """One H diagram. `closed` is a set like {'S1','S4'}."""
        g = []
        w, h = 180, 168
        left, right = ox + 34, ox + w - 34
        ytop, ymid, ybot = oy + 26, oy + 84, oy + 142

        g += [panel(ox, oy - 4, w, h + 30,
                    fill=RED_BG if danger else "#ffffff",
                    stroke="#f0c8c2" if danger else RULE)]

        # supply rail and ground rail
        g += [line(left, ytop, right, ytop, stroke=INK, sw=2)]
        g += [line(left, ybot, right, ybot, stroke=INK, sw=2)]
        g += [txt(ox + w / 2, ytop - 11, "+V", size=11.5, anchor="middle",
                  weight=700, fill=RED)]
        # ground symbol
        gx, gy = ox + w / 2, ybot + 8
        g += [line(gx, ybot, gx, gy, stroke=INK, sw=2)]
        for i in range(3):
            ww = 20 - i * 7
            g += [line(gx - ww / 2, gy + i * 5, gx + ww / 2, gy + i * 5,
                       stroke=INK, sw=2)]

        # the four switches
        sw_pos = {"S1": (left, ytop, ymid), "S3": (right, ytop, ymid),
                  "S2": (left, ymid, ybot), "S4": (right, ymid, ybot)}
        for name, (x, ya, yb) in sw_pos.items():
            on = name in closed
            col = (RED if danger else TEAL) if on else "#b9c0ca"
            g += [line(x, ya, x, ya + 14, stroke=INK, sw=2)]
            g += [line(x, yb - 14, x, yb, stroke=INK, sw=2)]
            if on:                                   # closed: straight through
                g += [line(x, ya + 14, x, yb - 14, stroke=col, sw=3.4)]
            else:                                    # open: hinged gap
                g += [line(x, ya + 14, x + 13, yb - 18, stroke=col, sw=2.6)]
            g += [circ(x, ya + 14, 2.6, fill=INK, stroke="none")]
            g += [circ(x, yb - 14, 2.6, fill=INK, stroke="none")]
            lx = x - 30 if x == left else x + 10
            g += [txt(lx, (ya + yb) / 2 + 4, name, size=11.5,
                      weight=700 if on else 400, fill=col if on else FAINT)]

        # motor across the middle
        g += [line(left, ymid, ox + w / 2 - 17, ymid, stroke=INK, sw=2)]
        g += [line(ox + w / 2 + 17, ymid, right, ymid, stroke=INK, sw=2)]
        g += [circ(ox + w / 2, ymid, 17, fill="#ffffff", stroke=INK, sw=2)]
        g += [txt(ox + w / 2, ymid + 5, "M", size=14, anchor="middle",
                  weight=700)]

        # current path highlight
        if pathcol and not danger:
            if closed == {"S1", "S4"}:
                d = (f"M{left} {ytop} L{left} {ymid} L{ox+w/2-17} {ymid} "
                     f"M{ox+w/2+17} {ymid} L{right} {ymid} L{right} {ybot}")
                arrow_at = (ox + w / 2 + 26, ymid)
            else:
                d = (f"M{right} {ytop} L{right} {ymid} L{ox+w/2+17} {ymid} "
                     f"M{ox+w/2-17} {ymid} L{left} {ymid} L{left} {ybot}")
                arrow_at = (ox + w / 2 - 26, ymid)
            g += [path(d, stroke=pathcol, sw=3.4)]
            ax, ay = arrow_at
            direction = 20 if closed == {"S1", "S4"} else -20
            g += [path(f"M{ax} {ay - 26} l{direction} 0", stroke=pathcol,
                       sw=2.6, arrow=True)]
        if danger:
            d = f"M{left} {ytop} L{left} {ybot}"
            g += [path(d, stroke=RED, sw=4)]
            g += [txt(ox + w / 2, ymid - 34, "⚡", size=19, anchor="middle")]

        g += [txt(ox + w / 2, oy + h + 42, caption, size=13.5, weight=700,
                  anchor="middle", fill=RED if danger else INK)]
        g += [txt(ox + w / 2, oy + h + 60, sub, size=11.5, anchor="middle",
                  fill=FAINT)]
        return g

    b += bridge(30, 92, {"S1", "S4"}, TEAL, "Forward", "close S1 + S4")
    b += bridge(248, 92, {"S2", "S3"}, TEAL, "Reverse", "close S2 + S3")
    b += bridge(466, 92, {"S1", "S2"}, None, "Shoot-through",
                "+V straight to ground", danger=True)

    y = 92 + 168 + 76
    b += [panel(30, y, 616, 64, fill=PANEL)]
    b += [txt(52, y + 27, "To reverse a motor you reverse the polarity across "
              "it. An H-bridge does that with switches.", size=12.5, fill=SOFT)]
    b += [txt(52, y + 49, "You never drive the four separately: the L298N takes "
              "IN1/IN2 and refuses to short itself.", size=12.5, fill=SOFT)]

    return doc(690, y + 92, "\n".join(b), title="H-bridge states")


# =========================================================================
# 5. PWM
# =========================================================================
def fig_pwm() -> str:
    b = [heading(24, 32, "PWM: faking a voltage in between",
                 "A pin can only be 5 V or 0 V. Switch fast, and the motor "
                 "feels the average.")]

    x0, w = 160, 470
    rows = [(25, "analogWrite(pin, 64)", "barely turns — this is the deadband"),
            (50, "analogWrite(pin, 128)", "about half speed"),
            (100, "analogWrite(pin, 255)", "full speed")]
    top = 96
    rh = 104

    for i, (duty, code, note) in enumerate(rows):
        y = top + i * rh
        base, high = y + 56, y + 10
        cycles = 5
        cw = w / cycles
        on = cw * duty / 100

        # axes
        b += [line(x0, base, x0 + w, base, stroke=RULE, sw=1.4)]
        b += [line(x0, high - 6, x0, base + 6, stroke=RULE, sw=1.4)]
        b += [txt(x0 - 9, high + 5, "5 V", size=10.5, anchor="end", fill=FAINT)]
        b += [txt(x0 - 9, base + 4, "0 V", size=10.5, anchor="end", fill=FAINT)]

        # the square wave, filled under the curve
        d = f"M{x0} {base}"
        for c in range(cycles):
            cx = x0 + c * cw
            d += (f" L{cx} {high} L{cx + on} {high} L{cx + on} {base}"
                  f" L{cx + cw} {base}")
        b += [f'<path d="{d} Z" fill="{TEAL}" fill-opacity="0.16" stroke="none"/>']
        b += [path(d, stroke=TEAL, sw=2.4)]

        # the average the motor actually feels
        avg = base - (base - high) * duty / 100
        b += [line(x0, avg, x0 + w, avg, stroke=AMBER, sw=2, dash="7 5")]
        b += [txt(x0 + w + 10, avg + 4, f"avg {duty}%", size=11.5, fill=AMBER,
                  weight=650)]

        b += [txt(x0 - 9, y + 80, code, size=11.5, anchor="end", fill=INK,
                  mono=True)]
        b += [txt(x0, y + 80, f"   {duty}% duty cycle — {note}", size=11.5,
                  fill=FAINT)]

    y = top + len(rows) * rh + 4
    b += [panel(24, y, 732, 64, fill=PANEL)]
    b += [txt(48, y + 27, "The motor cannot start and stop 490 times a second. "
              "Its inertia smooths the pulses into steady motion.",
              size=13, fill=SOFT)]
    b += [txt(48, y + 49, "Only pins 3, 5, 6, 9, 10 and 11 can do this on an "
              "Uno — they are marked ~ on the board.", size=13, fill=SOFT)]

    return doc(780, y + 92, "\n".join(b), title="PWM duty cycle")


# =========================================================================
# 6. Voltage drop across the L298N
# =========================================================================
def fig_voltage_drop() -> str:
    b = [heading(24, 32, "Where your battery voltage goes",
                 "The L298N is an old bipolar design. It keeps about 2 V for "
                 "itself, as heat.")]

    x0, y0, w, h = 48, 96, 660, 52
    per_volt = w / 6.0

    b += [txt(x0, y0 - 14, "6 V from four AA cells", size=12.5, weight=650,
              fill=FAINT)]
    # lost part
    lost = per_volt * 2
    b += [rect(x0, y0, lost, h, fill=RED, stroke="none", r=0)]
    b += [rect(x0, y0, lost, h, fill="none", stroke="none")]
    b += [txt(x0 + lost / 2, y0 + 24, "2 V", size=16, weight=700,
              anchor="middle", fill="#ffffff")]
    b += [txt(x0 + lost / 2, y0 + 42, "lost in the driver", size=11,
              anchor="middle", fill="#ffd9d3")]
    # useful part
    b += [rect(x0 + lost, y0, w - lost, h, fill=GREEN, stroke="none")]
    b += [txt(x0 + lost + (w - lost) / 2, y0 + 24, "4 V", size=16, weight=700,
              anchor="middle", fill="#ffffff")]
    b += [txt(x0 + lost + (w - lost) / 2, y0 + 42, "reaches the motors",
              size=11, anchor="middle", fill="#d6ead6")]
    b += [rect(x0, y0, w, h, fill="none", stroke=INK, sw=1.6, r=4)]

    # scale underneath
    for v in range(7):
        x = x0 + per_volt * v
        b += [line(x, y0 + h + 4, x, y0 + h + 11, stroke=RULE, sw=1.4)]
        b += [txt(x, y0 + h + 26, f"{v} V", size=10.5, anchor="middle",
                  fill=FAINT)]

    # heat callout
    yy = y0 + h + 54
    b += [panel(48, yy, 320, 92, fill=AMBER_BG, stroke="#f0d9b5")]
    b += [txt(70, yy + 28, "That 2 V becomes heat", size=14, weight=700,
              fill=AMBER)]
    b += [txt(70, yy + 51, "2 V × 2 A ≈ 4 watts, in the black", size=12.5,
              fill="#6b4a14")]
    b += [txt(70, yy + 70, "heatsink. Keep it on. Give it air.", size=12.5,
              fill="#6b4a14")]

    b += [panel(388, yy, 320, 92, fill=TEAL_BG, stroke="#bcded9")]
    b += [txt(410, yy + 28, "The best upgrade", size=14, weight=700, fill=TEAL)]
    b += [txt(410, yy + 51, "A MOSFET driver (TB6612FNG) drops a", size=12.5,
              fill="#17514c")]
    b += [txt(410, yy + 70, "fraction of this. More speed, less heat.",
              size=12.5, fill="#17514c")]

    return doc(760, yy + 124, "\n".join(b), title="Voltage drop")


# =========================================================================
# 7. Brownout
# =========================================================================
def fig_brownout() -> str:
    b = [heading(24, 32, "Brownout: the reset that looks like a crash",
                 "Motors yank current, the supply dips, and the Arduino "
                 "reboots mid-drive.")]

    x0, y0, w, h = 72, 96, 620, 180
    vmax, vmin = 6.0, 0.0

    def vy(v):
        return y0 + h - (v - vmin) / (vmax - vmin) * h

    # grid + axis
    for v in (0, 1, 2, 3, 4, 5, 6):
        b += [line(x0, vy(v), x0 + w, vy(v), stroke="#eef1f5", sw=1)]
        b += [txt(x0 - 10, vy(v) + 4, f"{v} V", size=10.5, anchor="end",
                  fill=FAINT)]
    b += [line(x0, y0, x0, y0 + h, stroke=RULE, sw=1.4)]
    b += [line(x0, y0 + h, x0 + w, y0 + h, stroke=RULE, sw=1.4)]
    b += [txt(x0 + w / 2, y0 + h + 34, "time", size=11.5, anchor="middle",
              fill=FAINT)]

    # brownout threshold
    b += [line(x0, vy(2.7), x0 + w, vy(2.7), stroke=RED, sw=1.8, dash="7 5")]
    b += [txt(x0 + w - 4, vy(2.7) - 9, "brownout threshold — below this the "
              "chip resets", size=11.5, anchor="end", fill=RED, weight=600)]

    # the trace: steady 5 V, big dip when motors start, recovery
    pts = [(0, 5.0), (0.26, 5.0), (0.29, 2.1), (0.34, 2.4), (0.40, 3.4),
           (0.47, 4.2), (0.56, 4.6), (0.68, 4.75), (0.8, 4.8), (1.0, 4.8)]
    d = "M" + " L".join(f"{x0 + px * w} {vy(pv)}" for px, pv in pts)
    b += [path(d, stroke=BLUE, sw=2.8)]

    # markers
    mx = x0 + 0.275 * w
    b += [line(mx, y0 + 6, mx, y0 + h, stroke=AMBER, sw=1.6, dash="4 4")]
    b += [txt(mx - 8, y0 + 22, "motors start", size=12, anchor="end",
              fill=AMBER, weight=650)]

    dx, dv = x0 + 0.29 * w, 2.1
    b += [circ(dx, vy(dv), 5.5, fill=RED, stroke="#ffffff", sw=2)]
    b += [txt(dx + 14, vy(dv) + 16, "Arduino reboots here", size=12,
              fill=RED, weight=650)]

    y = y0 + h + 54
    b += [panel(24, y, 712, 92, fill=PANEL)]
    b += [txt(48, y + 28, "The symptom: the car restarts every time it tries "
              "to move. It looks exactly like a software bug.",
              size=13.5, weight=650)]
    b += [txt(48, y + 52, "It is not. Fixes: a stronger battery, separate "
              "supplies for logic and motors, and a", size=12.5, fill=SOFT)]
    b += [txt(48, y + 71, "0.1 µF capacitor across each motor to absorb the "
              "brush noise.", size=12.5, fill=SOFT)]

    return doc(760, y + 124, "\n".join(b), title="Brownout")


# =========================================================================
# 8. Junction dot versus crossing
# =========================================================================
def fig_junction() -> str:
    b = [heading(24, 32, "The one convention that flips a circuit's meaning",
                 "A dot where wires cross means joined. No dot means they just "
                 "pass over.")]

    def crossing(ox, oy, joined):
        g = [panel(ox, oy, 230, 150, fill="#ffffff")]
        cx, cy = ox + 115, oy + 70
        g += [line(cx - 70, cy, cx + 70, cy, stroke=INK, sw=2.4)]
        if joined:
            g += [line(cx, cy - 52, cx, cy + 52, stroke=INK, sw=2.4)]
            g += [circ(cx, cy, 6, fill=INK, stroke="none")]
        else:
            # hop over, the unambiguous way to draw "not connected"
            g += [line(cx, cy - 52, cx, cy - 9, stroke=INK, sw=2.4)]
            g += [line(cx, cy + 9, cx, cy + 52, stroke=INK, sw=2.4)]
        g += [txt(cx, oy + 178, "JOINED" if joined else "NOT joined", size=14,
                  weight=700, anchor="middle", fill=GREEN if joined else SOFT)]
        g += [txt(cx, oy + 198,
                  "current can turn the corner" if joined
                  else "two separate wires, one on top",
                  size=11.5, anchor="middle", fill=FAINT)]
        return g

    b += crossing(60, 80, True)
    b += crossing(330, 80, False)
    b += [txt(295, 155, "vs", size=15, anchor="middle", fill=FAINT,
              weight=650)]

    b += [panel(60, 298, 500, 56, fill=AMBER_BG, stroke="#f0d9b5")]
    b += [txt(84, 331, "Miss this and you will read a circuit backwards.",
              size=13.5, weight=650, fill=AMBER)]

    return doc(620, 380, "\n".join(b), title="Junction dot convention")


# =========================================================================
# 9. The resistor divider for 5 V -> 3.3 V
# =========================================================================
def fig_divider() -> str:
    b = [heading(24, 32, "Dropping 5 V to 3.3 V with two resistors",
                 "Only the Uno → ESP32 direction needs this. The other way "
                 "connects directly.")]

    x = 190
    ytop, y1, y2, ybot = 100, 160, 240, 310

    # source
    b += [rect(x - 150, ytop - 20, 120, 40, fill=BLUE, stroke="none", r=7)]
    b += [txt(x - 90, ytop + 6, "Uno TX", size=13, anchor="middle",
              weight=650, fill="#ffffff")]
    b += [txt(x - 90, ytop - 30, "5 V logic", size=11.5, anchor="middle",
              fill=FAINT)]
    b += [line(x - 30, ytop, x, ytop, stroke=COPPER, sw=2.4)]
    b += [line(x, ytop, x, y1, stroke=COPPER, sw=2.4)]

    def resistor(cx, cy, label, sub):
        g = [rect(cx - 17, cy - 26, 34, 52, fill="#ffffff", stroke=INK,
                  sw=2.2, r=4)]
        g += [txt(cx + 32, cy - 2, label, size=14, weight=700, fill=INK)]
        g += [txt(cx + 32, cy + 16, sub, size=11, fill=FAINT)]
        return g

    b += resistor(x, (ytop + y1) / 2 + 30, "1 kΩ", "high side")
    b += [line(x, y1 + 26, x, y2, stroke=COPPER, sw=2.4)]

    # tap point
    b += [circ(x, y2, 6, fill=COPPER, stroke="none")]
    b += [line(x, y2, x + 134, y2, stroke=COPPER, sw=2.4)]
    b += [rect(x + 134, y2 - 20, 124, 40, fill=TEAL, stroke="none", r=7)]
    b += [txt(x + 196, y2 + 6, "ESP32 RX", size=13, anchor="middle",
              weight=650, fill="#ffffff")]
    b += [badge(x + 22, y2 - 15, "3.33 V — safe", fg=GREEN, bg=GREEN_BG)]

    b += resistor(x, (y2 + ybot) / 2 + 10, "2 kΩ", "low side")
    b += [line(x, y2, x, (y2 + ybot) / 2 - 16, stroke=COPPER, sw=2.4)]
    b += [line(x, (y2 + ybot) / 2 + 36, x, ybot, stroke=COPPER, sw=2.4)]

    # ground
    for i in range(3):
        w = 26 - i * 9
        b += [line(x - w / 2, ybot + i * 6, x + w / 2, ybot + i * 6,
                   stroke=INK, sw=2.4)]
    b += [txt(x, ybot + 36, "GND", size=11.5, anchor="middle", fill=FAINT,
              weight=600)]

    # the maths — kept clear of the circuit on the right-hand side
    px = 520
    b += [panel(px, 92, 286, 120, fill=PANEL)]
    b += [txt(px + 24, 122, "The sum that matters", size=13.5, weight=700)]
    b += [txt(px + 24, 150, "5 × 2 / (1 + 2) = 3.33 V", size=13.5, mono=True,
              fill=TEAL, weight=650)]
    b += [txt(px + 24, 176, "The lower resistor's share of", size=12, fill=SOFT)]
    b += [txt(px + 24, 194, "the total is the fraction kept.", size=12, fill=SOFT)]

    b += [panel(px, 228, 286, 120, fill=TEAL_BG, stroke="#bcded9")]
    b += [txt(px + 24, 258, "Or skip the maths", size=13.5, weight=700, fill=TEAL)]
    b += [txt(px + 24, 284, "A 4-channel level-converter", size=12, fill="#17514c")]
    b += [txt(px + 24, 302, "module costs about the same", size=12, fill="#17514c")]
    b += [txt(px + 24, 320, "as the two resistors, works", size=12, fill="#17514c")]
    b += [txt(px + 24, 338, "both ways, more margin.", size=12, fill="#17514c")]

    return doc(830, 392, "\n".join(b), title="Resistor divider")


# =========================================================================
# 10. Back-EMF and the flyback diode
# =========================================================================
def fig_flyback() -> str:
    b = [heading(24, 32, "Back-EMF: the spike you are already protected from",
                 "A motor is a coil. Switch it off and the collapsing field "
                 "kicks back, hard.")]

    # --- left: what happens ---
    b += [panel(24, 76, 340, 212, fill="#ffffff")]
    b += [badge(44, 106, "Switch opens")]

    x0, y0, w, h = 60, 130, 270, 120
    b += [line(x0, y0 + h, x0 + w, y0 + h, stroke=RULE, sw=1.4)]
    b += [line(x0, y0, x0, y0 + h, stroke=RULE, sw=1.4)]
    b += [txt(x0 - 6, y0 + h + 4, "0", size=10.5, anchor="end", fill=FAINT)]
    b += [txt(x0 - 6, y0 + 50, "6 V", size=10.5, anchor="end", fill=FAINT)]

    # steady, then huge spike, then settle
    b += [path(f"M{x0} {y0+54} L{x0+110} {y0+54} L{x0+118} {y0+4} "
               f"L{x0+128} {y0+h-6} L{x0+140} {y0+72} L{x0+160} {y0+h-2} "
               f"L{x0+w} {y0+h-2}", stroke=RED, sw=2.6)]
    b += [txt(x0 + 126, y0 - 6, "hundreds of volts", size=11.5,
              anchor="middle", fill=RED, weight=650)]
    b += [txt(x0 + 55, y0 + 46, "6 V", size=11, anchor="middle", fill=FAINT)]
    b += [txt(x0 + w / 2, y0 + h + 28, "from a 6 V supply", size=11.5,
              anchor="middle", fill=FAINT)]

    # --- right: the diode's job ---
    b += [panel(388, 76, 348, 212, fill="#ffffff")]
    b += [badge(408, 106, "The flyback diode gives it a way out", fg=GREEN,
                bg=GREEN_BG)]

    mx, my = 500, 200
    # motor coil
    b += [circ(mx, my, 26, fill="#ffffff", stroke=INK, sw=2.2)]
    b += [txt(mx, my + 6, "M", size=15, anchor="middle", weight=700)]
    b += [line(mx, my - 26, mx, 148, stroke=INK, sw=2.2)]
    b += [line(mx, my + 26, mx, 252, stroke=INK, sw=2.2)]
    b += [line(mx, 148, 620, 148, stroke=INK, sw=2.2)]
    b += [line(mx, 252, 620, 252, stroke=INK, sw=2.2)]
    b += [line(620, 148, 620, 176, stroke=INK, sw=2.2)]
    b += [line(620, 224, 620, 252, stroke=INK, sw=2.2)]

    # diode symbol, pointing up (conducts the spike back round)
    b += [f'<path d="M608 224 L632 224 L620 200 Z" fill="{GREEN}" '
          f'stroke="{GREEN}" stroke-width="2" stroke-linejoin="round"/>']
    b += [line(608, 198, 632, 198, stroke=GREEN, sw=3)]
    b += [txt(648, 206, "diode", size=12, fill=GREEN, weight=650)]

    # the recirculating current
    b += [path("M560 148 l-28 0", stroke=GREEN, sw=2.4, arrow=True)]
    b += [path("M532 252 l28 0", stroke=GREEN, sw=2.4, arrow=True)]
    b += [txt(562, 290, "the spike loops round harmlessly", size=11.5,
              anchor="middle", fill=GREEN)]

    y = 306
    b += [panel(24, y, 712, 70, fill=TEAL_BG, stroke="#bcded9")]
    b += [txt(48, y + 29, "Good news: your L298N board already has these.",
              size=14, weight=700, fill=TEAL)]
    b += [txt(48, y + 52, "That little array of diodes on the board is exactly "
              "this. Nothing for you to add.", size=12.5, fill="#17514c")]

    return doc(760, y + 102, "\n".join(b), title="Back-EMF and flyback diode")


# =========================================================================
# 11. Schematic symbols you will actually meet
# =========================================================================
def fig_symbols() -> str:
    b = [heading(24, 32, "The symbols you will actually meet",
                 "Not the whole alphabet — just the ones in this project's "
                 "circuits.")]

    CW, CH = 152, 124          # cell size
    COLS, X0, Y0 = 5, 30, 86   # Y0 leaves room for the two-line heading

    def cell(i):
        return X0 + (i % COLS) * CW, Y0 + (i // COLS) * CH

    def label(cx, cy, name, note=""):
        g = [txt(cx, cy + 40, name, size=12.5, weight=650, anchor="middle")]
        if note:
            g += [txt(cx, cy + 56, note, size=10.5, anchor="middle", fill=FAINT)]
        return g

    def leads(cx, cy, half=30):
        return [line(cx - half - 16, cy, cx - half, cy, stroke=INK, sw=2),
                line(cx + half, cy, cx + half + 16, cy, stroke=INK, sw=2)]

    items = []

    # --- resistor: zigzag ---
    def sym_resistor(cx, cy):
        pts, n, w, a = [], 6, 44, 11
        x = cx - w / 2
        d = f"M{cx - w/2 - 0} {cy}"
        for k in range(n):
            d += f" L{x + w*(k+0.5)/n} {cy + (-a if k % 2 == 0 else a)}"
        d += f" L{cx + w/2} {cy}"
        return leads(cx, cy, 22) + [path(d, stroke=INK, sw=2.2)]

    # --- capacitor: two plates ---
    def sym_cap(cx, cy):
        return [line(cx - 44, cy, cx - 6, cy, stroke=INK, sw=2),
                line(cx + 6, cy, cx + 44, cy, stroke=INK, sw=2),
                line(cx - 6, cy - 17, cx - 6, cy + 17, stroke=INK, sw=2.6),
                line(cx + 6, cy - 17, cx + 6, cy + 17, stroke=INK, sw=2.6)]

    # --- polarised capacitor: flat + curved plate ---
    def sym_pcap(cx, cy):
        return [line(cx - 44, cy, cx - 7, cy, stroke=INK, sw=2),
                line(cx + 9, cy, cx + 44, cy, stroke=INK, sw=2),
                line(cx - 7, cy - 17, cx - 7, cy + 17, stroke=INK, sw=2.6),
                path(f"M{cx+16} {cy-17} q -14 17 0 34", stroke=INK, sw=2.6),
                txt(cx - 18, cy - 22, "+", size=14, weight=700,
                    anchor="middle", fill=RED)]

    # --- diode: triangle into a bar ---
    def sym_diode(cx, cy, led=False):
        g = leads(cx, cy, 16)
        g += [f'<path d="M{cx-14} {cy-15} L{cx+12} {cy} L{cx-14} {cy+15} Z" '
              f'fill="{INK}" stroke="{INK}" stroke-width="2" '
              f'stroke-linejoin="round"/>']
        g += [line(cx + 12, cy - 16, cx + 12, cy + 16, stroke=INK, sw=2.8)]
        if led:
            for dx in (0, 11):
                g += [path(f"M{cx - 6 + dx} {cy - 20} l12 -13", stroke=TEAL,
                           sw=1.8, arrow=True)]
        return g

    # --- battery: alternating plates ---
    def sym_battery(cx, cy):
        g = [line(cx - 44, cy, cx - 17, cy, stroke=INK, sw=2),
             line(cx + 17, cy, cx + 44, cy, stroke=INK, sw=2)]
        for i, (dx, h, w) in enumerate([(-17, 18, 2.4), (-7, 9, 5),
                                        (3, 18, 2.4), (13, 9, 5)]):
            g += [line(cx + dx, cy - h, cx + dx, cy + h, stroke=INK, sw=w)]
        g += [txt(cx - 22, cy - 24, "+", size=13, weight=700, anchor="middle")]
        g += [txt(cx + 20, cy - 24, "−", size=13, weight=700, anchor="middle")]
        return g

    # --- motor ---
    def sym_motor(cx, cy):
        return (leads(cx, cy, 19) +
                [circ(cx, cy, 19, fill="#ffffff", stroke=INK, sw=2.2),
                 txt(cx, cy + 6, "M", size=15, weight=700, anchor="middle")])

    # --- switch ---
    def sym_switch(cx, cy):
        return [line(cx - 44, cy, cx - 17, cy, stroke=INK, sw=2),
                line(cx + 17, cy, cx + 44, cy, stroke=INK, sw=2),
                circ(cx - 17, cy, 3.4, fill=INK, stroke="none"),
                circ(cx + 17, cy, 3.4, fill=INK, stroke="none"),
                line(cx - 17, cy, cx + 14, cy - 19, stroke=INK, sw=2.4)]

    # --- ground ---
    def sym_ground(cx, cy):
        g = [line(cx, cy - 22, cx, cy + 2, stroke=INK, sw=2.2)]
        for i in range(3):
            w = 32 - i * 11
            g += [line(cx - w / 2, cy + 2 + i * 7, cx + w / 2, cy + 2 + i * 7,
                       stroke=INK, sw=2.4)]
        return g

    # --- net label ---
    def sym_net(cx, cy):
        return [line(cx - 44, cy, cx - 2, cy, stroke=COPPER, sw=2.2),
                rect(cx - 2, cy - 12, 50, 24, fill=TEAL_BG, stroke=TEAL,
                     sw=1.4, r=5),
                txt(cx + 23, cy + 5, "+5V", size=12, weight=650,
                    anchor="middle", fill=TEAL, mono=True)]

    spec = [
        (sym_resistor, "Resistor", "limits current"),
        (sym_cap, "Capacitor", "stores a little charge"),
        (sym_pcap, "Polarised cap", "+ leg matters"),
        (lambda cx, cy: sym_diode(cx, cy), "Diode", "one-way valve"),
        (lambda cx, cy: sym_diode(cx, cy, led=True), "LED", "diode that glows"),
        (sym_battery, "Battery", "long plate is +"),
        (sym_motor, "Motor", ""),
        (sym_switch, "Switch", "drawn open"),
        (sym_ground, "Ground", "the shared 0 V"),
        (sym_net, "Net label", "same name = joined"),
    ]

    for i, (fn, name, note) in enumerate(spec):
        cx, cy = cell(i)
        cx += CW / 2 - 10
        cy += 28
        b += [panel(cx - CW / 2 + 12, cy - 44, CW - 14, CH - 14,
                    fill="#ffffff")]
        b += fn(cx, cy)
        b += label(cx, cy, name, note)

    y = Y0 + 2 * CH + 12
    b += [panel(30, y, 740, 96, fill=PANEL)]
    b += [txt(54, y + 28, "Two conventions that confuse everyone at first",
              size=13.5, weight=700)]
    b += [txt(54, y + 52, "• Every ground symbol on a page is the same net, "
              "even with no wire drawn between them.", size=12.5, fill=SOFT)]
    b += [txt(54, y + 74, "• A wire ending in a name, going nowhere, is not a "
              "mistake. The name is the connection.", size=12.5, fill=SOFT)]

    return doc(800, y + 124, "\n".join(b), title="Schematic symbols")


# =========================================================================
FIGURES = {
    "water-analogy": fig_water,
    "schematic-symbols": fig_symbols,
    "shared-ground": fig_ground,
    "current-scale": fig_current_scale,
    "h-bridge": fig_hbridge,
    "pwm": fig_pwm,
    "voltage-drop": fig_voltage_drop,
    "brownout": fig_brownout,
    "junction-dot": fig_junction,
    "resistor-divider": fig_divider,
    "flyback": fig_flyback,
}


def main() -> None:
    for name, fn in FIGURES.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print(f"  {name}.svg")
    print(f"{len(FIGURES)} figures written to {OUT}")


if __name__ == "__main__":
    main()
