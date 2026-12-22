"""Draw the README artwork. Change the words here, then run: python scripts/build.py"""
import base64, datetime, json, math, pathlib
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = pathlib.Path(__file__).parent.parent
DATA = json.loads((ROOT / "data" / "profile.json").read_text())
SAGE, INK, PANEL, CREAM, QUIET = "#A9CB8E", "#0B0F0B", "#0E130E", "#F3EBDA", "#9AA391"
BLUE, CORAL, MAROON = "#2B49B8", "#FF7D52", "#8C1D3C"
num = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


class Face:
    def __init__(self, name):
        self.f = TTFont(ROOT / "fonts" / f"poppins-{name}.ttf")
        self.glyphs, self.cmap, self.upm = self.f.getGlyphSet(), self.f.getBestCmap(), self.f["head"].unitsPerEm

    def width(self, s, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in s) * size / self.upm

    def d(self, s, x, y, size):
        k, pen = size / self.upm, SVGPathPen(self.glyphs, ntos=num)
        for c in s:
            g = self.glyphs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += g.width * k
        return pen.getCommands()

    def draw(self, s, x, y, size, fill, right=False, room=None):
        """Text as outlines, so it looks the same everywhere. room = the width it must fit."""
        w = self.width(s, size)
        assert room is None or w <= room, f"too long by {w-room:.0f}: {s}"
        return f'<path fill="{fill}" d="{self.d(s, x - w if right else x, y, size)}"/>'


REG, MED, SEMI, BOLD = map(Face, ("regular", "medium", "semibold", "bold"))


def svg(w, h, body, label, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
            f'<style>{style}</style><defs><clipPath id="card"><rect width="{w}" height="{h}" rx="24"/></clipPath></defs>'
            f'<g clip-path="url(#card)">{body}</g></svg>')


def photo(name, x, y, w, h, r, cid):
    data = base64.b64encode((ROOT / "media" / f"{name}.jpg").read_bytes()).decode()
    return (f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
            f'<image clip-path="url(#{cid})" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMinYMin slice" href="data:image/jpeg;base64,{data}"/>')


def portrait(x0, y0, step):
    im = Image.open(ROOT / "media" / "portrait.png")
    out = []
    for y in range(im.height):
        for x in range(im.width):
            v, a = im.getpixel((x, y))
            r = (1 - v / 255) ** .85 * step * .60 * min(1, (x + 1) / 16)   # fades out behind the window
            if a and r > .5:
                out.append(f'<circle cx="{num(x0+x*step)}" cy="{num(y0+y*step)}" r="{num(r)}"/>')
    return f'<g fill="{INK}">{"".join(out)}</g>'


# ---- the search bar -------------------------------------------------------------------------
LOOP = 21.0                                    # seconds for all three questions
SCENE = LOOP / 3
X, Y, W, H = 44, 52, 716, 496                  # the search window


def row(y, tile, letter, name, note, right):
    return (f'<rect x="{X+34}" y="{y}" width="56" height="56" rx="14" fill="{tile}"/>'
            + BOLD.draw(letter, X + 62 - BOLD.width(letter, 30) / 2, y + 39, 30, CREAM if tile in (BLUE, MAROON) else INK)
            + SEMI.draw(name, X + 110, y + 24, 25, CREAM)
            + REG.draw(note, X + 110, y + 52, 20, QUIET, room=W - 144)
            + REG.draw(right, X + W - 34, y + 24, 19, QUIET, right=True))


def who():
    a = "Rohith"
    return (SEMI.draw(a, X + 32, 246, 66, SAGE)
            + SEMI.draw("Subramanian Nithyadevi", X + 34, 300, 37, CREAM, room=W - 60)
            + REG.draw("I build desktop software, exam and", X + 34, 376, 28, CREAM, room=W - 60)
            + REG.draw("learning platforms, and vision AI.", X + 34, 416, 28, CREAM)
            + REG.draw("B.Tech CSE, Amrita Chennai", X + 34, 490, 23, QUIET))


def builds():
    return (row(178, SAGE, "B", "Begone", "Cleans Windows and tells you why. Has this search bar", f'{DATA["stars"]} stars')
            + row(268, MAROON, "C", "CIRA", "Placement prep and locked exams for Amrita", "team build")
            + row(358, BLUE, "R", "ResQVision", "CCTV that notices when someone needs help", "vision AI")
            + row(448, CORAL, "Q", "Qrious", "Learn quantum by building the computer", "team build"))


def level(n):
    return 0 if not n else 1 if n < 4 else 2 if n < 12 else 3 if n < 30 else 4


def ships():
    first = datetime.date.fromisoformat(DATA["days"][0][0])
    first -= datetime.timedelta((first.weekday() + 1) % 7)
    days = [(divmod((datetime.date.fromisoformat(i) - first).days, 7), n) for i, n in DATA["days"]]
    weeks = days[-1][0][0] + 1
    p = (W - 68) / weeks
    shade = ["#1D241C", "#3D4F35", "#64834F", "#86A96C", "#C9EDAA"]
    cells = "".join(f'<rect x="{num(X+34+w*p)}" y="{num(328+d*p)}" width="{num(p*.8)}" height="{num(p*.8)}" rx="2.4" fill="{shade[level(n)]}"/>'
                    for (w, d), n in days)
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    big = f'{DATA["total"]:,}'
    return (SEMI.draw(big, X + 32, 262, 78, SAGE)
            + REG.draw("contributions", X + 46 + SEMI.width(big, 78), 228, 25, CREAM)
            + REG.draw("in the last year", X + 46 + SEMI.width(big, 78), 260, 25, CREAM)
            + cells + REG.draw(f"Longest run: {best} days", X + 34, 490, 23, QUIET))


def hero():
    questions = [("who is rohith", who()), ("what does he build", builds()), ("does he ship", ships())]
    css, body = [], ""
    pct = lambda t: f"{max(0, min(100, t / LOOP * 100)):.2f}%"
    for s, (q, result) in enumerate(questions):
        t0, x, stops = s * SCENE, X + 86, []
        typed = t0 + .35 + .055 * len(q)
        for i, c in enumerate(q):
            on, off = t0 + .35 + .055 * i, t0 + SCENE - .15
            k = f"c{s}_{i}"
            if c != " ":
                # At rest (no animation support, or reduced motion) only the first question shows.
                body += f'<path class="a {k}" fill="{CREAM}" opacity="{int(s == 0)}" d="{MED.d(c, x, Y + 64, 33)}"/>'
                css.append(f"@keyframes {k}{{0%{{opacity:0}}{pct(on)}{{opacity:1}}{pct(off)},to{{opacity:0}}}}.{k}{{animation-name:{k};animation-timing-function:step-end}}")
            x += MED.width(c, 33)
        k = f"r{s}"
        body += f'<g class="a {k}" opacity="{int(s == 0)}">{result}</g>'
        off = t0 + SCENE - .3
        css.append(f"@keyframes {k}{{0%,{pct(typed+.1)}{{opacity:0;transform:translateY(12px)}}{pct(typed+.45)},{pct(off)}{{opacity:1;transform:none}}{pct(off+.2)},to{{opacity:0;transform:none}}}}.{k}{{animation-name:{k}}}")
    glass = (f'<circle cx="{X+48}" cy="{Y+50}" r="11" fill="none" stroke="{SAGE}" stroke-width="3.4"/>'
             f'<path d="M{X+56} {Y+58}l9 9" stroke="{SAGE}" stroke-width="3.4" stroke-linecap="round"/>')
    key = (f'<rect x="{X+W-154}" y="{Y+32}" width="122" height="38" rx="9" fill="none" stroke="#3A4437" stroke-width="1.6"/>'
           + REG.draw("Ctrl Space", X + W - 93 - REG.width("Ctrl Space", 18) / 2, Y + 57, 18, QUIET))
    panel = (f'<rect x="{X}" y="{Y}" width="{W}" height="{H}" rx="22" fill="{PANEL}"/>'
             f'<path d="M{X} {Y+100}h{W}" stroke="#262E24" stroke-width="1.6"/>{glass}{key}')
    style = f".a{{animation:{LOOP}s linear infinite both}}" + "".join(css) + "@media (prefers-reduced-motion:reduce){.a{animation:none}}"
    return svg(1200, 600, f'<rect width="1200" height="600" fill="{SAGE}"/>' + portrait(664, 10, 8.0) + panel + body,
               "A search bar answering: who is Rohith, what does he build, does he ship", style)


# ---- project windows ------------------------------------------------------------------------
def begone():
    x = 520
    return svg(1200, 470, f'<rect width="1200" height="470" fill="{CREAM}"/>'
               + SEMI.draw("Begone", 50, 116, 76, INK)
               + "".join(REG.draw(l, 54, 184 + 40 * i, 28, "#2B3327", room=440) for i, l in enumerate(
                   ("Finds what is eating your", "Windows drive, explains why", "it can go, and keeps an", "undo for everything.")))
               + SEMI.draw(f'{DATA["stars"]} stars', 54, 412, 25, INK)
               + REG.draw("Rust and Tauri", 54 + SEMI.width(f'{DATA["stars"]} stars', 25) + 24, 412, 25, "#5E6757")
               + photo("begone", x, 54, 760, 554, 16, "s"), "Begone")


def cira():
    x = 706
    return svg(1200, 470, f'<rect width="1200" height="470" fill="{MAROON}"/>' + photo("cira", 50, 54, 600, 437, 16, "s")
               + SEMI.draw("CIRA", x, 116, 76, CREAM)
               + "".join(REG.draw(l, x + 4, 184 + 40 * i, 28, CREAM, room=440) for i, l in enumerate(
                   ("Placement prep for Amrita", "Chennai: quizzes in a locked", "exam app, and results that", "show each student's level.")))
               + SEMI.draw("Team build", x + 4, 412, 25, CREAM)
               + REG.draw("React, Express, Electron", x + 4 + SEMI.width("Team build", 25) + 22, 412, 25, "#EDBFCB", room=290), "CIRA")


def resqvision():
    """A drawn camera view: someone has fallen, and the detector has boxed them."""
    x, y, w, h = 40, 262, 510, 322
    corner = "".join(f'<path d="M{px} {py+sy*24}V{py}H{px+sx*24}"/>' for px, py, sx, sy in
                     ((212, 412, 1, 1), (424, 412, -1, 1), (212, 510, 1, -1), (424, 510, -1, -1)))
    scene = (f'<clipPath id="cam"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16"/></clipPath><g clip-path="url(#cam)">'
             f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PANEL}"/>'
             f'<g stroke="#34402F" stroke-width="2.4" fill="none"><path d="M40 446H550M40 446L-60 584M550 446L650 584M212 446L150 584M380 446L440 584"/>'
             f'<path d="M96 446V330H170V446M420 372h84v-44h-84z"/></g>'
             f'<g fill="none" stroke="{CREAM}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round">'
             f'<path d="M276 482L342 478L372 452L404 484M298 481L318 498L346 498"/></g><circle cx="248" cy="478" r="16" fill="{CREAM}"/>'
             f'<g class="box"><g fill="none" stroke="{CORAL}" stroke-width="5" stroke-linecap="round">{corner}</g>'
             f'<rect x="212" y="366" width="74" height="34" rx="8" fill="{CORAL}"/>' + SEMI.draw("Fall", 226, 391, 23, INK) + "</g>"
             + f'<circle class="rec" cx="68" cy="292" r="8" fill="{CORAL}"/>' + REG.draw("CAM 2", 86, 300, 21, QUIET) + "</g>")
    style = ("@keyframes box{0%,18%{opacity:0;transform:scale(1.14)}26%,92%{opacity:1;transform:none}to{opacity:0;transform:none}}"
             ".box{transform-origin:318px 460px;animation:box 5s ease-out infinite}"
             "@keyframes rec{50%{opacity:.15}}.rec{animation:rec 1.6s step-end infinite}"
             "@media (prefers-reduced-motion:reduce){.box,.rec{animation:none}}")
    return svg(590, 560, f'<rect width="590" height="560" fill="{BLUE}"/>' + scene
               + SEMI.draw("ResQVision", 40, 92, 54, CREAM)
               + REG.draw("CCTV that spots fire, falls, fights", 42, 142, 27, CREAM, room=510)
               + REG.draw("and crashes, and listens for", 42, 178, 27, CREAM, room=510)
               + REG.draw("someone calling for help.", 42, 214, 27, CREAM, room=510), "ResQVision", style)


def qrious():
    cx, cy, R = 295, 372, 146
    t = math.radians(38)
    tip = (cx + R * math.sin(t), cy - R * math.cos(t))
    ell = lambda ry, dash="": f'<ellipse cx="{cx}" cy="{cy}" rx="{R}" ry="{ry}" {dash}/>'
    ball = (f'<g fill="none" stroke="{INK}" stroke-width="3">{ell(R)}'
            f'<path d="M{cx-R} {cy}a{R} 44 0 0 0 {2*R} 0"/><path stroke-dasharray="3 9" stroke-linecap="round" d="M{cx-R} {cy}a{R} 44 0 0 1 {2*R} 0"/>'
            f'<path stroke-dasharray="3 9" stroke-linecap="round" d="M{cx} {cy-R}V{cy+R}"/></g>'
            f'<g class="spin"><path d="M{cx} {cy}L{num(tip[0])} {num(tip[1])}" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
            f'<circle cx="{num(tip[0])}" cy="{num(tip[1])}" r="15" fill="{CREAM}" stroke="{INK}" stroke-width="6"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="8" fill="{INK}"/>')
    style = (f".spin{{transform-origin:{cx}px {cy}px;animation:gate 9s cubic-bezier(.6,0,.2,1) infinite}}"
             "@keyframes gate{0%,20%{transform:rotate(0)}33%,53%{transform:rotate(142deg)}66%,86%{transform:rotate(232deg)}to{transform:rotate(360deg)}}"
             "@media (prefers-reduced-motion:reduce){.spin{animation:none}}")
    return svg(590, 560, f'<rect width="590" height="560" fill="{CORAL}"/>' + ball
               + SEMI.draw("Qrious", 40, 92, 54, INK) + REG.draw("Team build", 548, 88, 22, "#4A1D0C", right=True)
               + REG.draw("Learn quantum computing by", 42, 142, 27, INK, room=510)
               + REG.draw("building the computer.", 42, 178, 27, INK, room=510), "Qrious", style)


def link(name, value, ground, ink):
    arrow = f'<path d="M322 40l22 -22M326 18h18v18" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" transform="translate(0 14)"/>'
    return svg(384, 130, f'<rect width="384" height="130" fill="{ground}"/>' + SEMI.draw(name, 28, 60, 32, ink)
               + REG.draw(value, 29, 98, 20, ink, room=330) + arrow, name)


for name, art in {"hero": hero(), "begone": begone(), "cira": cira(), "resqvision": resqvision(), "qrious": qrious(),
                  "linkedin": link("LinkedIn", "rohith-subramanian-nithyadevi", SAGE, INK),
                  "gmail": link("Gmail", "rohithsn18@gmail.com", CREAM, INK),
                  "leetcode": link("LeetCode", "rohithsn", "#1A2218", CREAM)}.items():
    (ROOT / "assets" / f"{name}.svg").write_text(art)
    print(name, len(art) // 1024, "KB")
