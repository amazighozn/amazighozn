"""Génère les visuels animés du README :  python scripts/build.py"""
import random
from pathlib import Path
from svgkit import *

OUT = Path(__file__).resolve().parent.parent / "assets"

FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "M": "10001 11011 10101 10101 10001 10001 10001",
    "Z": "11111 00001 00010 00100 01000 10000 11111", "I": "11111 00100 00100 00100 00100 00100 11111",
    "G": "01110 10001 10000 10111 10001 10001 01110", "H": "10001 10001 10001 11111 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "U": "10001 10001 10001 10001 10001 10001 01110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "N": "10001 11001 10101 10101 10011 10001 10001",
}


def hero():
    """Des données brutes en vrac se rangent, colonne par colonne, pour former le nom."""
    rnd = random.Random(7)
    W, H, P, C = 900, 424, 18, 15
    s = Svg(W, H, "Amazigh Ouazene, Data Engineer, BI et IA appliquée")
    s.css.append(
        f"@keyframes fly{{0%{{transform:translate(var(--x),var(--y)) rotate(var(--r)) scale(.5);fill:{BRONZE};opacity:0}}"
        f"12%{{opacity:.85}}30%{{transform:translate(calc(var(--x)*.9),calc(var(--y)*.94)) rotate(var(--r)) scale(.5);fill:{BRONZE};opacity:.85}}"
        f"70%{{fill:{SILVER};opacity:1}}100%{{transform:none}}}}"
        ".p{transform-box:fill-box;transform-origin:center;animation:fly 2.6s cubic-bezier(.6,0,.15,1) both}"
        "@keyframes glint{0%,8%,100%{opacity:1}4%{opacity:.45}}.s{animation:glint 7s ease-in-out infinite}"
        "@keyframes in{from{opacity:0}}.t{animation:in .01s both}"
        "@keyframes blink{50%{opacity:0}}.c{animation:blink 1.1s steps(1) infinite}"
        "@keyframes dust{0%{opacity:0}15%{opacity:.7}55%{opacity:.5}100%{opacity:0;transform:translateX(120px)}}.d{opacity:0;animation:dust 3.4s ease-in both}")
    for _ in range(110):
        z = rnd.choice((3, 4, 6))
        s.rect(round(rnd.uniform(15, W - 25)), round(rnd.uniform(15, H - 25)), z, z, BRONZE, 1, f'class="d fx" style="animation-delay:{rnd.uniform(0, .8):.2f}s"')
    cols = 41
    x0 = (W - cols * P + (P - C)) / 2
    for col in range(cols):
        cells = []
        for line, word in enumerate(("AMAZIGH", "OUAZENE")):
            letter, sub = divmod(col, 6)
            if sub == 5:
                continue
            for row, bits in enumerate(FONT[word[letter]].split()):
                if bits[sub] == "1":
                    x, y = x0 + col * P, 46 + line * (7 * P + 26) + row * P
                    dx, dy = rnd.uniform(15, W - 30) - x, rnd.uniform(15, H - 30) - y
                    delay = .15 + col / cols * 1.3 + rnd.uniform(0, .25)
                    cells.append(f'<rect class="p" x="{x:g}" y="{y:g}" width="{C}" height="{C}" rx="2" '
                                 f'style="--x:{dx:.0f}px;--y:{dy:.0f}px;--r:{rnd.randint(-160, 160)}deg;animation-delay:{delay:.2f}s"/>')
        if cells:
            s.add(f'<g class="s" fill="{medal(col / (cols - 1))}" style="animation-delay:{5 + col * .03:.2f}s">' + "".join(cells) + "</g>")
    line, size = "Data Engineer · BI · IA appliquée", 22
    x, y = x0, 382
    s.text(x, y, "$", size, 700, BRONZE)
    s.text(x + 26, y, line, size, 400, TEXT, per_char=lambda i: f'class="t" style="animation-delay:{3.7 + i * .045:.2f}s"')
    s.rect(x + 26 + len(line) * size * .6 + 5, y - 18, 11, 23, GOLD, 0, 'class="c"')
    s.save(OUT / "hero.svg")


def pipeline():
    rnd = random.Random(3)
    W, H, T, mid = 900, 370, 7, 185
    s = Svg(W, H, "Architecture : sources, ingestion Kafka et Python, couches bronze, silver et gold avec dbt et Spark, puis Power BI, Dash et IA")
    lanes = (85, 185, 285)
    xs = dict(src=78, ing=228, b=378, s=528, g=678, out=822)
    for y in lanes:
        for a, b in ((f"{xs['src']} {y}", f"{xs['ing']} {mid}"), (f"{xs['g']} {mid}", f"{xs['out']} {y}")):
            s.add(f'<path d="M{a}L{b}" stroke="{LINE}" stroke-width="2"/>')
    s.add(f'<path d="M{xs["ing"]} {mid}H{xs["g"]}" stroke="{LINE}" stroke-width="2"/>')

    def at(x, y, r, c):
        return f"transform:translate({x}px,{y}px) rotate({r}deg);fill:{c}"
    N = 18
    for i in range(N):
        a, b, rot = lanes[i % 3], lanes[(i * 2 + i // 3) % 3], rnd.randint(20, 70)
        k = s.anim(T, [(0, at(xs["src"], a, rot, BRONZE)), (1.4, at(xs["ing"], mid, rot, BRONZE)), (2.8, at(xs["b"], mid, rot, BRONZE)),
                       (2.81, at(xs["b"], mid, 0, SILVER)), (4.2, at(xs["s"], mid, 0, SILVER)), (4.21, at(xs["s"], mid, 0, GOLD)),
                       (5.6, at(xs["g"], mid, 0, GOLD)), (7, at(xs["out"], b, 0, GOLD))], "linear")
        s.add(f'<rect class="{k} fx" x="-5" y="-5" width="10" height="10" rx="1.5" style="animation-delay:-{i * T / N:.2f}s"/>')

    def box(cx, cy, label, w=104, h=50, line2=None):
        s.rect(cx - w / 2, cy - h / 2, w, h, PANEL, 8, f'stroke="{LINE}" stroke-width="1.5"')
        s.text(cx, cy + (-5 if line2 else 6), label, 16, 700, TEXT, "middle")
        if line2:
            s.text(cx, cy + 18, line2, 16, 700, TEXT, "middle")
    for y, l in zip(lanes, ("APIs", "ERP", "Fichiers")):
        box(xs["src"], y, l)
    box(xs["ing"], mid, "Kafka", 96, 74, "Python")
    for y, l in zip(lanes, ("Power BI", "Dash", "IA · RAG")):
        box(xs["out"], y, l)

    for key, col, step in (("b", BRONZE, "brut"), ("s", SILVER, "nettoyé"), ("g", GOLD, "modélisé")):
        name = {"b": "bronze", "s": "silver", "g": "gold"}[key]
        cx, w, top, bot, r = xs[key], 104, 122, 248, 13
        l = cx - w / 2
        s.add(f'<path d="M{l} {top}v{bot-top}a{w/2} {r} 0 0 0 {w} 0v-{bot-top}" fill="{PANEL}" stroke="{col}" stroke-width="2"/>'
              f'<ellipse cx="{cx}" cy="{top}" rx="{w/2}" ry="{r}" fill="{mix(INK, col, .28)}" stroke="{col}" stroke-width="2"/>')
        for j in range(20):
            gx, gy, rot, z = l + 17 + (j % 5) * 15, 156 + (j // 5) * 18, 0, 10
            if key == "b":
                gx, gy, rot, z = round(l + rnd.uniform(12, 82)), round(rnd.uniform(148, 226)), rnd.randint(0, 90), rnd.choice((6, 8, 10))
            elif key == "s" and j in (3, 11, 12, 18):
                continue
            pulse = s.anim(4, [(0, "opacity:1"), (rnd.uniform(.8, 3), "opacity:.45"), (4, "opacity:1")])
            s.rect(gx, gy, z, z, col, 1.5, f'class="{pulse}" transform="rotate({rot} {gx + z/2:g} {gy + z/2:g})"')
        s.text(cx, 296, name, 18, 700, col, "middle")
        s.text(cx, 319, step, 15, 400, MUTED, "middle")
    for cx, l in ((453, "dbt"), (603, "Spark")):
        s.text(cx, 88, l, 16, 700, TEXT, "middle")
        s.add(f'<path d="M{cx} 98V174" stroke="{MUTED}" stroke-dasharray="2 5"/>')
    for x, l in ((xs["src"], "sources"), (528, "entrepôt de données"), (xs["out"], "usages")):
        s.text(x, 40, l, 15, 400, MUTED, "middle")
    s.save(OUT / "pipeline.svg")


CW, CH = 440, 300


def card(title, l1, l2, alt):
    s = Svg(CW, CH, alt)
    s.rect(14, 14, CW - 28, 180, PANEL, 8)
    s.text(22, 228, title, 19, 700, TEXT)
    s.text(22, 254, l1, 14.5, 400, MUTED)
    s.text(22, 276, l2, 14.5, 400, MUTED)
    return s


def card_data():
    T = 9
    s = card("Data Engineering", "ETL/ELT, couches bronze/silver/gold,", "DWH SQL Server et PostgreSQL",
             "Data Engineering : ETL/ELT, modélisation bronze/silver/gold, entrepôts SQL Server et PostgreSQL")
    rows = [("'  alger '", "Alger"), ("12/3/26", "2026-03-12"), ("'1 250,5'", "1250.50"), ("N/A", "NULL")]
    s.text(34, 44, "brut", 14, 400, MUTED)
    s.text(250, 44, "propre", 14, 400, MUTED)
    for i, (a, b) in enumerate(rows):
        y, t = 78 + i * 31, 1 + i * 1.2
        s.text(34, y, a, 18, 400, BRONZE)
        s.add(f'<path d="M160 {y-6}H226M220 {y-11}l6 5-6 5" fill="none" stroke="{MUTED}" stroke-opacity=".5" stroke-width="2"/>')
        m = s.anim(T, [(0, "transform:none;opacity:0"), (t, "transform:none;opacity:0"), (t + .1, "transform:none;opacity:1"),
                       (t + .7, f"transform:translateX(62px);fill:{GOLD};opacity:1"), (t + .8, "transform:translateX(62px);opacity:0"), (T, "transform:translateX(62px);opacity:0")])
        s.rect(158, y - 11, 10, 10, BRONZE, 1.5, f'class="{m} fx"')
        s.typed(250, y, b, T, t + .7, 26, size=18, weight=700, fill=GOLD)
    s.save(OUT / "card-data.svg")


def card_bi():
    T = 9
    s = card("BI et reporting", "Modèles sémantiques, dashboards", "Power BI, applications Dash/Plotly",
             "BI et reporting : modèles sémantiques et dashboards Power BI, applications Dash et Plotly")
    base, hs = 178, [(48, 70, 58), (62, 52, 84), (55, 88, 72), (80, 66, 98), (72, 100, 86), (96, 84, 112), (88, 118, 126)]
    for g in (58, 98, 138, base):
        s.add(f'<path d="M34 {g}H406" stroke="{LINE}"/>')
    pts = []
    for i, (a, b, c) in enumerate(hs):
        x, d = 46 + i * 52, i * .09
        sy = lambda v: f"transform:scaleY({v / c:.2f})"
        k = s.anim(T, [(0, sy(0)), (.3 + d, sy(0)), (1.1 + d, sy(a)), (2.9 + d, sy(a)), (3.6 + d, sy(b)), (5 + d, sy(b)),
                       (5.7 + d, sy(c)), (8.3, sy(c)), (T, sy(0))])
        s.rect(x, base - c, 34, c, medal(i / 6), 2, f'class="{k}" style="transform-origin:0 {base}px"')
        pts.append((x + 17, base - c - 14))
    L = round(sum(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5 for (x1, y1), (x2, y2) in zip(pts, pts[1:])) + 1)
    k = s.anim(T, [(0, f"stroke-dashoffset:{L};opacity:0"), (6.2, f"stroke-dashoffset:{L};opacity:0"), (6.25, f"stroke-dashoffset:{L};opacity:1"),
                   (7.3, "stroke-dashoffset:0;opacity:1"), (8.3, "stroke-dashoffset:0;opacity:1"), (8.6, "stroke-dashoffset:0;opacity:0"), (T, "stroke-dashoffset:0;opacity:0")])
    s.add(f'<polyline class="{k}" points="' + " ".join(f"{x},{y}" for x, y in pts) + f'" fill="none" stroke="{TEXT}" stroke-width="3" stroke-linejoin="round" stroke-dasharray="{L}"/>')
    s.add(f'<circle class="{s.show(T, 7.2, 8.3)}" cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="6" fill="{TEXT}"/>')
    s.save(OUT / "card-bi.svg")


def card_vision():
    T = 8
    s = card("Vision par ordinateur", "OCR, détection, extraction de", "données structurées depuis des photos",
             "Vision par ordinateur : OCR, détection et extraction de données structurées depuis des photos")
    vin, x0, sz = "1HGCM82633A004352", 50, 33.3
    adv = sz * .6
    s.add('<g transform="rotate(-1.5 220 78)">')
    s.rect(32, 42, 376, 72, "#A9B2BE", 6)
    for cx in (41, 399):
        s.add(f'<circle cx="{cx}" cy="78" r="3.5" fill="#5D6673"/>')
    s.text(x0, 90, vin, sz, 700, "#232A35")
    for i in range(17):
        k = s.show(T, .7 + i * .13, fade=.08)
        s.rect(round(x0 + i * adv + 1, 1), 60, round(adv - 2, 1), 38, "none", 2, f'class="{k}" stroke="#8A4B12" stroke-width="2"')
    s.add("</g>")
    k = s.anim(T, [(0, "transform:none;opacity:0"), (.5, "transform:none;opacity:1"), (3, "transform:translateX(352px);opacity:1"),
                   (3.2, "transform:translateX(352px);opacity:0"), (T, "transform:translateX(352px);opacity:0")], "linear")
    s.add(f'<g class="{k} fx"><rect x="42" y="30" width="4" height="96" fill="{GOLD}"/><rect x="22" y="30" width="20" height="96" fill="{GOLD}" opacity=".18"/></g>')
    s.typed(34, 150, "vin", T, 3.2, size=16, fill=MUTED)
    s.typed(136, 150, vin, T, 3.4, 30, size=16, weight=700, fill=GOLD)
    s.typed(34, 176, "confiance", T, 4.3, 30, size=16, fill=MUTED)
    k = s.anim(T, [(0, "transform:scaleX(0)"), (4.7, "transform:scaleX(0)"), (5.7, "transform:none;opacity:1"), (7.5, "transform:none;opacity:1"),
                   (7.8, "transform:none;opacity:0"), (T, "transform:scaleX(0);opacity:0")])
    s.rect(136, 166, 230, 10, LINE, 5)
    s.rect(136, 166, 222, 10, GOLD, 5, f'class="{k}" style="transform-origin:136px 0"')
    s.save(OUT / "card-vision.svg")


def card_llm():
    T = 11
    s = card("LLM sur vos données", "Text-to-SQL, RAG et pipelines", "LLM structurés",
             "LLM sur vos données : text-to-SQL, RAG et pipelines LLM structurés")
    s.typed(34, 46, "Top 3 des sites en production ?", T, .4, 24, size=17, weight=700, fill=TEXT)
    for i, (kw, rest) in enumerate((("SELECT", "TOP 3 site, SUM(qte) AS total"), ("FROM", "gold.production"), ("GROUP BY", "site ORDER BY total DESC"))):
        t, y = 2.2 + i * .75, 74 + i * 20
        s.typed(34, y, kw, T, t, 40, size=14.5, weight=700, fill=BRONZE)
        s.typed(34 + (len(kw) + 1) * 8.7, y, rest, T, t + .2, 40, size=14.5, fill=SILVER)
    for i, w in enumerate((340, 248, 176)):
        t, y = 4.9 + i * .2, 134 + i * 18
        k = s.anim(T, [(0, "transform:scaleX(0)"), (t, "transform:scaleX(0)"), (t + .8, "transform:none;opacity:1"), (10.4, "transform:none;opacity:1"),
                       (10.7, "transform:none;opacity:0"), (T, "transform:scaleX(0);opacity:0")])
        s.rect(34, y, w, 12, mix(GOLD, PANEL, i * .22), 2, f'class="{k}" style="transform-origin:34px 0"')
    s.save(OUT / "card-llm.svg")


def button(name, label, fill, fg):
    w = round(len(label) * 10.2 + 48)
    s = Svg(w, 46, label, bg=None)
    s.rect(1, 1, w - 2, 44, fill, 8, f'stroke="{GOLD}" stroke-width="1.5"')
    s.text(w / 2, 29, label, 17, 700, fg, "middle")
    s.save(OUT / f"btn-{name}.svg")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero(); pipeline(); card_data(); card_bi(); card_vision(); card_llm()
    button("projet", "Parler de votre projet", GOLD, INK)
    button("email", "Email", INK, GOLD)
