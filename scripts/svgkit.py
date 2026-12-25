"""Mini boîte à outils SVG (bibliothèque standard uniquement).

Le texte est converti en tracés : le rendu est identique partout, sans police externe.
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text("utf-8"))

INK, PANEL, LINE = "#10141C", "#171D28", "#2B3444"
MUTED, TEXT = "#93A0B4", "#E8ECF2"
BRONZE, SILVER, GOLD = "#D08649", "#C3CDDA", "#F6C445"


def mix(a, b, t):
    pa, pb = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def medal(t):
    """0 = bronze, 0.5 = argent, 1 = or."""
    return mix(BRONZE, SILVER, t * 2) if t < .5 else mix(SILVER, GOLD, t * 2 - 1)


class Svg:
    def __init__(self, w, h, title, bg=INK, radius=14):
        self.w, self.h, self.title = w, h, title
        self.defs, self.css, self.body = {}, [], []
        self.n = 0
        if bg:
            self.add(f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{radius}" fill="{bg}" stroke="{LINE}"/>')

    def add(self, s):
        self.body.append(s)

    def rect(self, x, y, w, h, fill, rx=0, extra=""):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" {extra}/>')

    def anim(self, period, frames, ease="ease-in-out"):
        """frames = [(seconde, css), ...] ; renvoie le nom de classe."""
        self.n += 1
        k = f"a{self.n}"
        body = "".join(f"{t / period * 100:.2f}%{{{css}}}" for t, css in frames)
        self.css.append(f"@keyframes {k}{{{body}}}.{k}{{animation:{k} {period}s {ease} infinite}}")
        return k

    def show(self, period, start, end=None, fade=.25):
        """Apparaît à `start`, disparaît à `end` (par défaut : fin de boucle)."""
        end = end or period - .5
        return self.anim(period, [(0, "opacity:0"), (start, "opacity:0"), (start + fade, "opacity:1"),
                                  (end, "opacity:1"), (min(end + .3, period), "opacity:0"), (period, "opacity:0")])

    def text(self, x, y, s, size=16, weight=400, fill=TEXT, anchor="start", per_char=None):
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * size * .6 * len(s)
        k = size / 1000
        out = []
        for i, c in enumerate(s):
            if c == " ":
                continue
            gid = f"g{weight}_{ord(c)}"
            self.defs[gid] = GLYPHS[str(weight)][c]
            out.append(f'<use href="#{gid}" x="{i * 600}" {per_char(i) if per_char else ""}/>')
        self.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({k:g} {-k:g})" fill="{fill}">' + "".join(out) + "</g>")

    def typed(self, x, y, s, period, start, cps=22, **kw):
        """Texte tapé lettre par lettre, en boucle."""
        self.text(x, y, s, per_char=lambda i: f'class="{self.show(period, start + i / cps, fade=.01)}"', **kw)

    def save(self, path):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items())
        css = "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}.fx{display:none}}"
        t = escape(self.title, {'"': "&quot;"})
        Path(path).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-label="{t}"><title>{t}</title><style>{css}</style><defs>{defs}</defs>'
            + "".join(self.body) + "</svg>\n", "utf-8")
