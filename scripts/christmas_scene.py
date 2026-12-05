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


# ── Tile illustrations (64x64) ───────────────────────────────────────────────────────────────────
# Used as mushroom `picture:` on the tiles. In the YAML, a comment line `# xmas-icon: <name> [entity]`
# sits right above each `picture:` line; with an entity (or the word `entity` for the card's own entity)
# the picture is a template that shows the lit drawing while the entity is on and the unlit one otherwise.

TW = "<animate attributeName='opacity' values='1;.4;1' dur='{d}s' begin='{b}s' repeatCount='indefinite'/>"


def _bulb(x, y, r, c, lit, i=0):
    anim = TW.format(d=1.3 + (i % 3) * 0.4, b=(i % 4) * 0.25) if lit else ""
    glow = f"<circle cx='{x}' cy='{y}' r='{r * 1.8}' fill='{c}' opacity='.22'/>" if lit else ""
    return f"<g>{glow}<circle cx='{x}' cy='{y}' r='{r}' fill='{c}'/>{anim}</g>"


def icon_tree(lit, warm=False):
    g1, g2 = ("#2e7d32", "#43a047") if lit else ("#1e3a24", "#2b4a31")
    body = (f"<polygon points='32,8 16,30 48,30' fill='{g2}'/>"
            f"<polygon points='32,18 11,44 53,44' fill='{g1}'/>"
            f"<polygon points='32,30 7,56 57,56' fill='{g2}'/>"
            "<polygon points='32,30 7,56 20,56' fill='#000' opacity='.12'/>"
            "<rect x='28' y='56' width='8' height='6' rx='1' fill='#6d4c41'/>")
    garland = ("<path d='M20,26 Q32,32 44,24 M15,40 Q32,48 49,38 M11,52 Q32,60 53,50' fill='none' "
               f"stroke='{'#ffd54f' if lit else '#5f6a6e'}' stroke-width='1.6' opacity='.85'/>")
    pal = (["#fff3c4", "#ffe082"] if warm else ["#ff5252", "#ffd54f", "#40c4ff", "#e040fb"]) if lit else ["#546e7a"]
    pts = [(24, 26), (38, 27), (20, 41), (31, 44), (44, 40), (14, 53), (26, 56), (38, 56), (50, 51)]
    bulbs = "".join(_bulb(x, y, 2.6, pal[i % len(pal)], lit, i) for i, (x, y) in enumerate(pts))
    star = ("<polygon points='32,1 34.4,6.6 40.4,6.9 35.7,10.6 37.3,16.4 32,13 26.7,16.4 28.3,10.6 23.6,6.9 29.6,6.6' "
            f"fill='{'#ffd54f' if lit else '#6b6b4a'}'>" + (TW.format(d=2.2, b=0) if lit else "") + "</polygon>")
    halo = "<circle cx='32' cy='9' r='9' fill='#ffd54f' opacity='.25'/>" if lit else ""
    return halo + body + garland + bulbs + star


def icon_c9(lit):
    wire = "<path d='M2,14 Q17,30 32,14 Q47,30 62,14' fill='none' stroke='#2e7d32' stroke-width='2.4'/>"
    out = [wire]
    for i, (x, y) in enumerate([(9, 21), (24, 23), (40, 23), (55, 21)]):
        c = (["#ff1744", "#fff3c4"][i % 2]) if lit else "#546e7a"
        if lit:
            out.append(f"<ellipse cx='{x}' cy='{y + 14}' rx='7' ry='10' fill='{c}' opacity='.18'/>")
        out.append(f"<rect x='{x - 3}' y='{y}' width='6' height='5' rx='1' fill='#8d9a9f'/>")
        out.append(f"<path d='M{x - 5},{y + 6} Q{x},{y + 30} {x + 5},{y + 6} Z' fill='{c}'>"
                   + (TW.format(d=1.5 + i * 0.35, b=i * 0.3) if lit else "") + "</path>")
        if lit:
            out.append(f"<ellipse cx='{x - 1.6}' cy='{y + 12}' rx='1.3' ry='4' fill='#fff' opacity='.6'/>")
    return "<g transform='translate(0 10)'>" + "".join(out) + "</g>"


def icon_star():
    star = ("<polygon points='34,6 39.6,20 54.6,20.8 42.9,30.2 46.9,44.7 34,36.6 21.1,44.7 25.1,30.2 13.4,20.8 28.4,20' "
            "fill='#ffd54f' stroke='#ffb300' stroke-width='1.5' stroke-linejoin='round'>"
            + TW.format(d=2, b=0) + "</polygon>")
    trail = ("<path d='M6,52 L20,40 M10,58 L24,46 M2,44 L14,34' stroke='#ffe082' stroke-width='3' "
             "stroke-linecap='round' opacity='.8'/>")
    sparkles = "".join(f"<circle cx='{x}' cy='{y}' r='1.8' fill='#fff'>{TW.format(d=d, b=0)}</circle>"
                       for x, y, d in [(54, 8, 1.4), (58, 40, 1.9), (12, 14, 1.6)])
    return "<circle cx='34' cy='26' r='20' fill='#ffd54f' opacity='.18'/>" + trail + star + sparkles


def icon_moon():
    return ("<mask id='cm'><rect width='64' height='64' fill='#fff'/><circle cx='40' cy='24' r='17' fill='#000'/></mask>"
            "<circle cx='29' cy='33' r='21' fill='#fff8e1' mask='url(#cm)'/>"
            "<circle cx='29' cy='33' r='21' fill='#ffe082' opacity='.25' mask='url(#cm)'/>"
            "<text x='40' y='50' font-family='Georgia,serif' font-size='13' font-weight='700' fill='#b0bec5'>z</text>"
            "<text x='49' y='40' font-family='Georgia,serif' font-size='9' font-weight='700' fill='#b0bec5'>z</text>"
            "<polygon points='50,8 51.4,11.6 55,12 52.2,14.3 53.1,18 50,16 46.9,18 47.8,14.3 45,12 48.6,11.6' fill='#ffd54f'/>"
            "<circle cx='58' cy='26' r='1.4' fill='#fff'/><circle cx='42' cy='6' r='1.1' fill='#fff'/>")


def icon_gift():
    return ("<rect x='8' y='26' width='48' height='32' rx='3' fill='#c62828'/>"
            "<rect x='5' y='18' width='54' height='11' rx='3' fill='#e53935'/>"
            "<rect x='28' y='18' width='8' height='40' fill='#ffd54f'/>"
            "<path d='M32,18 C22,4 10,10 18,17 Z M32,18 C42,4 54,10 46,17 Z' fill='#ffd54f' stroke='#ffb300' stroke-width='1.2'/>"
            "<circle cx='32' cy='18' r='3.5' fill='#ffb300'/>"
            "<rect x='8' y='29' width='48' height='3' fill='#000' opacity='.12'/>")


ICONS = {
    "tree": lambda lit: icon_tree(lit),
    "tree_warm": lambda lit: icon_tree(lit, warm=True),
    "c9": icon_c9,
    "star": lambda lit: icon_star(),
    "moon": lambda lit: icon_moon(),
    "gift": lambda lit: icon_gift(),
}


def icon_uri(name, lit):
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
           f"<g transform='translate(7 7) scale(.78)'>{ICONS[name](lit)}</g></svg>")
    # Fully encoded (quotes too) so the URI can sit inside a Jinja '...' string.
    return "data:image/svg+xml," + quote(svg, safe="/:=;,.-_ ()~!*").replace("'", "%27")


def write_icons(src):
    pat = re.compile(r"^(?P<ind>[ \t]*)# xmas-icon: (?P<name>\w+)(?: (?P<ent>[\w.]+))?\n(?P=ind)picture: .*$", re.M)

    def sub(m):
        name, ent, ind = m.group("name"), m.group("ent"), m.group("ind")
        if ent:
            # "entity" means the card's own entity (the tile's switch), so a tile needs one edit to rename.
            test = "entity" if ent == "entity" else f"'{ent}'"
            pic = f"\"{{{{ '{icon_uri(name, True)}' if is_state({test}, 'on') else '{icon_uri(name, False)}' }}}}\""
        else:
            pic = f"\"{icon_uri(name, True)}\""
        return f"{ind}# xmas-icon: {name}{' ' + ent if ent else ''}\n{ind}picture: {pic}"

    new, n = pat.subn(sub, src)
    return new, n


def main():
    uri = "url(\"data:image/svg+xml," + encode(scene()) + "\")"
    src = open(YAML).read()
    new, n = re.subn(r"/\* scene:begin \*/.*?/\* scene:end \*/",
                     lambda _: "/* scene:begin */ " + uri + " /* scene:end */", src, flags=re.S)
    if n != 1:
        raise SystemExit(f"christmas-scene: expected one scene marker pair in {YAML}, found {n}")
    new, k = write_icons(new)
    open(YAML, "w").write(new)
    print(f"christmas-scene: wrote the scene ({len(uri):,} chars) and {k} tile pictures into {os.path.relpath(YAML)}")


if __name__ == "__main__":
    main()
