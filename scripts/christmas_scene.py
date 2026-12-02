#!/usr/bin/env python3
"""Draw the Christmas dashboard's header scene and write it into ../dashboards/christmas.yaml.

The scene is an inline SVG (data URI) used as the header card's CSS background, so nothing has to be
uploaded to HA's /config/www. It mirrors the real displays: card-mod renders the Jinja variables
set at the top of the header's style (lr, hr, hw, gl, gr, and the tw_* twinkle values), so each
drawn display lights up only while its plug is on.

    ./christmas-scene.py          # rewrite the url(...) between /* scene:begin */ and /* scene:end */

Then paste dashboards/christmas.yaml into the dashboard's raw configuration editor.
"""
import math
import os
import re
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
YAML = os.path.normpath(os.path.join(HERE, "..", "dashboards", "christmas.yaml"))


def bulbs(points, colors, r, tw):
    out = []
    for i, (x, y) in enumerate(points):
        c = colors[i % len(colors)]
        out.append(
            f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{c}'>"
            f"<animate attributeName='opacity' values='{tw}' dur='{1.4 + (i % 3) * 0.5:.1f}s' "
            f"begin='{(i % 4) * 0.3:.1f}s' repeatCount='indefinite'/></circle>"
        )
    return "".join(out)


def line(a, b, n):
    return [(a[0] + (b[0] - a[0]) * t / (n - 1), a[1] + (b[1] - a[1]) * t / (n - 1)) for t in range(n)]


def tree(cx, base, h, w, lights, tw, star=False):
    """A three-tier pine with a garland of bulbs; `lights` is a color placeholder."""
    tiers = []
    for k, (top, bot, half) in enumerate([(0.0, 0.45, 0.55), (0.25, 0.75, 0.78), (0.5, 1.0, 1.0)]):
        y0, y1, hw = base - h + top * h, base - h + bot * h, w / 2 * half
        tiers.append(f"<polygon points='{cx},{y0:.1f} {cx - hw:.1f},{y1:.1f} {cx + hw:.1f},{y1:.1f}' fill='#1b5e20'/>")
        tiers.append(f"<polygon points='{cx},{y0:.1f} {cx - hw:.1f},{y1:.1f} {cx - hw * 0.2:.1f},{y1:.1f}' fill='#2e7d32'/>")
    pts = []
    for y_frac, half in [(0.38, 0.42), (0.66, 0.66), (0.93, 0.88)]:
        y = base - h + y_frac * h
        hw = w / 2 * half
        pts += [(cx - hw + 2 * hw * t / 4, y + 2.5 * math.sin(t * 1.3)) for t in range(5)]
    trunk = f"<rect x='{cx - w * 0.07:.1f}' y='{base:.1f}' width='{w * 0.14:.1f}' height='{h * 0.1:.1f}' fill='#4e342e'/>"
    s = ""
    if star:
        sx, sy, R = cx, base - h - 2, 7
        p = " ".join(
            f"{sx + (R if i % 2 == 0 else R * 0.45) * math.sin(i * math.pi / 5):.1f},"
            f"{sy - (R if i % 2 == 0 else R * 0.45) * math.cos(i * math.pi / 5):.1f}"
            for i in range(10)
        )
        s = (f"<polygon points='{p}' fill='#ffd54f' filter='url(#g)'>"
             "<animate attributeName='opacity' values='1;.7;1' dur='2.2s' repeatCount='indefinite'/></polygon>")
    return trunk + "".join(tiers) + bulbs(pts, [lights], 2.1, tw) + s


def scene():
    stars = "".join(
        f"<circle cx='{x}' cy='{y}' r='{r}' fill='#fff'><animate attributeName='opacity' values='1;.3;1' "
        f"dur='{d}s' repeatCount='indefinite'/></circle>"
        for x, y, r, d in [(30, 18, 1, 3), (95, 34, .8, 4), (150, 14, 1.1, 2.6), (200, 30, .7, 3.4), (255, 12, 1, 4.2),
                           (300, 40, .8, 2.9), (380, 22, 1, 3.7), (120, 52, .6, 5), (225, 48, .7, 3.1), (365, 56, .6, 4.4)]
    )
    roof_l, peak, roof_r = (148, 96), (215, 58), (282, 96)
    roof_pts = line(roof_l, peak, 9) + line(peak, roof_r, 9)[1:]
    house = (
        "<rect x='156' y='94' width='118' height='52' fill='#3e2723'/>"
        f"<polygon points='{roof_l[0]},{roof_l[1]} {peak[0]},{peak[1]} {roof_r[0]},{roof_r[1]}' fill='#263238'/>"
        f"<polyline points='{roof_l[0]},{roof_l[1] - 2} {peak[0]},{peak[1] - 2} {roof_r[0]},{roof_r[1] - 2}' "
        "fill='none' stroke='#eef4f8' stroke-width='4' stroke-linejoin='round'/>"
        # living-room window: warm glow + little tree when the living room tree is on
        "<rect x='172' y='104' width='34' height='26' fill='{{ win }}' stroke='#6d4c41' stroke-width='2'/>"
        "<polygon points='189,108 181,127 197,127' fill='#2e7d32' opacity='{{ lr_op }}'/>"
        + bulbs([(186, 115), (192, 119), (185, 123), (193, 125), (189, 111)], ["{{ lr }}"], 1.3, "{{ tw_lr }}")
        + "<rect x='226' y='112' width='18' height='34' fill='#5d4037'/>"
        "<circle cx='240' cy='130' r='1.3' fill='#ffd54f'/>"
        # wreath on the door
        "<circle cx='235' cy='121' r='5' fill='none' stroke='#2e7d32' stroke-width='2.5'/>"
        "<circle cx='235' cy='126' r='1.4' fill='#c62828'/>"
        # chimney
        "<rect x='245' y='64' width='12' height='22' fill='#5d4037'/><rect x='243' y='62' width='16' height='4' fill='#eef4f8'/>"
        + bulbs(roof_pts, ["{{ hr }}", "{{ hw }}"], 2.6, "{{ tw_h }}")
    )
    garage = (
        "<rect x='274' y='108' width='62' height='38' fill='#4e342e'/>"
        "<polygon points='270,110 305,90 340,110' fill='#263238'/>"
        "<polyline points='270,108 305,88 340,108' fill='none' stroke='#eef4f8' stroke-width='3.5' stroke-linejoin='round'/>"
        "<rect x='284' y='118' width='42' height='28' fill='#795548'/>"
        + "".join(f"<line x1='284' y1='{y}' x2='326' y2='{y}' stroke='#6d4c41' stroke-width='1'/>" for y in (125, 132, 139))
    )
    ground = (
        "<path d='M0,140 C60,128 120,150 200,142 C280,134 330,150 400,138 L400,170 L0,170 Z' fill='#e8f1f8'/>"
        "<path d='M0,152 C80,146 150,160 240,154 C320,148 360,160 400,152 L400,170 L0,170 Z' fill='#f7fbff'/>"
    )
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 170' preserveAspectRatio='xMidYMax slice'>"
        "<defs><linearGradient id='s' x1='0' y1='0' x2='0' y2='1'>"
        "<stop offset='0' stop-color='#06122b'/><stop offset='.7' stop-color='#173a63'/><stop offset='1' stop-color='#2b5680'/>"
        "</linearGradient><filter id='g' x='-50%' y='-50%' width='200%' height='200%'>"
        "<feGaussianBlur stdDeviation='1.6' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge>"
        "</filter></defs>"
        "<rect width='400' height='170' fill='url(%23s)'/>"
        + stars
        + "<circle cx='352' cy='30' r='13' fill='#fff8e1'/><circle cx='347' cy='27' r='3' fill='#f3e5c0' opacity='.6'/>"
        + ground
        + tree(62, 146, 88, 56, "#ffd54f", "1;.45;1", star=True)  # decorative yard tree, always lit
        + tree(110, 148, 40, 26, "#ff5252", "1;.45;1")
        + f"<g filter='url(%23g)'>{house}</g>"
        + garage
        + tree(266, 146, 30, 18, "{{ gl }}", "{{ tw_gl }}")
        + tree(346, 146, 30, 18, "{{ gr }}", "{{ tw_gr }}")
        + "</svg>"
    )
    return svg


def encode(svg):
    # Keep Jinja braces and the pre-encoded %23 intact; encode the rest for a CSS url("data:...").
    enc = quote(svg, safe="/:=;,.'-_ {}()%~!*")
    return enc.replace("#", "%23")


def main():
    uri = "url(\"data:image/svg+xml," + encode(scene()) + "\")"
    src = open(YAML).read()
    new, n = re.subn(r"/\* scene:begin \*/.*?/\* scene:end \*/",
                     lambda _: "/* scene:begin */ " + uri + " /* scene:end */", src, flags=re.S)
    if n != 1:
        raise SystemExit(f"christmas-scene: expected one scene marker pair in {YAML}, found {n}")
    open(YAML, "w").write(new)
    print(f"christmas-scene: wrote {len(uri):,} chars into {os.path.relpath(YAML)}")


if __name__ == "__main__":
    main()
