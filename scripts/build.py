import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from pixfont import text_path, text_cells, runs_path, fmt

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"

BG, BORDER = "#060913", "#141c33"
WHITE, MUTED, DIM = "#f1f5f9", "#7c879e", "#2a3550"
NAVY, BLUE, BLUE2, SKY, ICE = "#1e3a8a", "#2563eb", "#3b82f6", "#38bdf8", "#bae6fd"

def save(name, body):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(body)
    print(name, len(body)//1024, "KB")

def frame(w, h):
    return (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{BORDER}"/>')

def stars(rng, w, h, n, avoid=None):
    out = []
    for _ in range(n):
        x, y = rng.randrange(8, w-8), rng.randrange(8, h-8)
        s = rng.choice([2, 2, 2, 3, 3, 4])
        col = rng.choice([WHITE, ICE, SKY, BLUE2, BLUE2])
        lo = rng.choice([0.08, 0.15, 0.25])
        dur = rng.uniform(1.8, 5.0); beg = rng.uniform(0, 4)
        out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{col}" opacity="{lo}">'
                   f'<animate attributeName="opacity" values="{lo};1;{lo}" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/></rect>')
    return "".join(out)

def segs(parts, s, ox, oy, gap=None):
    """Render [(text, color), ...] sequentially. Returns svg + total width."""
    out, x = [], ox
    for t, col in parts:
        d, w, _ = text_path(t, s, x, oy)
        if d:
            out.append(f'<path d="{d}" fill="{col}"/>')
        x += w + (gap if gap is not None else s)
    return "".join(out), x - ox

# ---------------------------------------------------------------- icosahedron
def icosa_frames(cx, cy, R, cell, nframes, tilt=(0.42, 0.18)):
    p = (1 + 5 ** 0.5) / 2
    V = []
    for a in (-1, 1):
        for b in (-1, 1):
            V += [(0, a, b * p), (a, b * p, 0), (b * p, 0, a)]
    E = [(i, j) for i in range(12) for j in range(i+1, 12)
         if abs(math.dist(V[i], V[j]) - 2) < 1e-6]
    norm = math.sqrt(1 + p * p)
    back_frames, front_frames, vert_frames = [], [], []
    for f in range(nframes):
        ang = 2 * math.pi * f / nframes
        P = []
        for (x, y, z) in V:
            x, y, z = x / norm, y / norm, z / norm
            # spin around Y
            x, z = x * math.cos(ang) + z * math.sin(ang), -x * math.sin(ang) + z * math.cos(ang)
            # tilt around X then Z
            tx, tz = tilt
            y, z = y * math.cos(tx) - z * math.sin(tx), y * math.sin(tx) + z * math.cos(tx)
            x, y = x * math.cos(tz) - y * math.sin(tz), x * math.sin(tz) + y * math.cos(tz)
            P.append((x * R, y * R, z))
        back, front = set(), set()
        for i, j in E:
            zf = (P[i][2] + P[j][2]) / 2
            tgt = front if zf > -0.05 else back
            x0, y0 = round(P[i][0]), round(P[i][1]); x1, y1 = round(P[j][0]), round(P[j][1])
            dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
            err = dx + dy
            while True:
                tgt.add((x0, y0))
                if x0 == x1 and y0 == y1: break
                e2 = 2 * err
                if e2 >= dy: err += dy; x0 += sx
                if e2 <= dx: err += dx; y0 += sy
        back -= front
        verts = set()
        for (x, y, z) in P:
            if z > -0.05:
                bx, by = round(x), round(y)
                verts |= {(bx, by), (bx+1, by), (bx, by+1), (bx+1, by+1), (bx-1, by), (bx, by-1)}
        front -= verts
        ox, oy = cx, cy
        back_frames.append(runs_path(back, cell, ox, oy))
        front_frames.append(runs_path(front, cell, ox, oy))
        vert_frames.append(runs_path(verts, cell, ox, oy))
    return back_frames, front_frames, vert_frames

def icosa_svg(cx, cy, R_cells, cell, nframes, dur, opacity=1.0, float_px=6):
    b, fr, v = icosa_frames(cx, cy, R_cells, cell, nframes)
    def anim(frames):
        return (f'<animate attributeName="d" values="{";".join(frames)}" dur="{dur}s" '
                f'calcMode="discrete" repeatCount="indefinite"/>')
    return (f'<g opacity="{opacity}"><g>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -{float_px};0 0" '
            f'dur="7s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
            f'<path d="{b[0]}" fill="{NAVY}">{anim(b)}</path>'
            f'<path d="{fr[0]}" fill="{BLUE2}">{anim(fr)}</path>'
            f'<path d="{v[0]}" fill="{ICE}">{anim(v)}</path>'
            f'</g></g>')

# ---------------------------------------------------------------- hero
def hero(lang):
    W, H = 960, 280
    rng = random.Random(7)
    L = {
        "id": dict(hello="HALO, SAYA AHSANI", sub=[("AHSANI FADHLI ILAHI", MUTED), ("/", BLUE2), ("D4 TRPL UGM", MUTED), ("/", BLUE2), ("IPK 3,63", MUTED)],
                   status="SIAP MAGANG · JAN 2027"),
        "en": dict(hello="HELLO, I'M AHSANI", sub=[("AHSANI FADHLI ILAHI", MUTED), ("/", BLUE2), ("D4 SOFTWARE ENG. UGM", MUTED), ("/", BLUE2), ("GPA 3.63", MUTED)],
                   status="OPEN TO INTERN · JAN 2027"),
    }[lang]
    roles = ["FULLSTACK WEB & APP DEVELOPER", "IT PROJECT MANAGER"]
    s, X0, Y0 = 5, 48, 118
    # typing timeline
    T_TYPE, T_HOLD, T_DEL, T_PAUSE = 0.075, 2.4, 0.028, 0.45
    events, t = [(0.0, 0, 0)], 0.0
    ends = [text_path(r, s, X0, Y0)[2] for r in roles]
    for ri, r in enumerate(roles):
        for n in range(1, len(r) + 1):
            t += T_TYPE; events.append((t, ri, n))
        t += T_HOLD
        for n in range(len(r) - 1, -1, -1):
            t += T_DEL; events.append((t, ri, n))
        t += T_PAUSE
    T = t
    def discrete(vals):
        kt, vs, last = [], [], None
        for (tt, _, _), v in zip(events, vals):
            if v != last:
                kt.append(f"{tt/T:.4f}"); vs.append(fmt(v)); last = v
        return f'values="{";".join(vs)}" keyTimes="{";".join(kt)}" dur="{T:.2f}s" calcMode="discrete" repeatCount="indefinite"'
    parts = []
    for ri, r in enumerate(roles):
        widths = [(ends[ri][n-1] if (er == ri and n > 0) else 0) for (_, er, n) in events]
        d, _, _ = text_path(r, s, X0, Y0)
        dsh, _, _ = text_path(r, s, X0 + s, Y0 + s)
        parts.append(
            f'<clipPath id="c{ri}"><rect x="{X0-2}" y="{Y0-2}" height="{7*s+s+4}" width="0">'
            f'<animate attributeName="width" {discrete([w + (s+2 if w else 0) for w in widths])}/></rect></clipPath>'
            f'<g clip-path="url(#c{ri})"><path d="{dsh}" fill="{BLUE}"/><path d="{d}" fill="{WHITE}"/></g>')
    cur_x = [X0 + (ends[er][n-1] + s if n > 0 else 0) for (_, er, n) in events]
    cursor = (f'<rect x="{X0}" y="{Y0}" width="{3*s}" height="{7*s}" fill="{SKY}">'
              f'<animate attributeName="x" {discrete(cur_x)}/>'
              f'<animate attributeName="opacity" values="1;0" dur="0.9s" calcMode="discrete" repeatCount="indefinite"/></rect>')

    logo, lw = segs([("AHSANIFADHLII", WHITE)], 2, 48, 26)
    logo += text_path(".", 2, 48 + lw, 26)[0].join(['<path d="', f'" fill="{SKY}"/>'])
    right, rw = segs([("ID", WHITE), ("/", DIM), ("EN", MUTED)], 2, 0, 26, gap=8)
    right_svg = f'<g transform="translate({W-48-rw} 0)">{right}</g>'

    hd, hw, _ = text_path(L["hello"], 2, 62, 72)
    pill = (f'<rect x="48.5" y="64.5" width="{hw+28}" height="29" rx="14.5" fill="#0b1224" stroke="#1f2a44"/>'
            f'<path d="{hd}" fill="#cbd5e1"/>')
    sub, _ = segs(L["sub"], 2, 48, 182, gap=10)
    sd, _, _ = text_path(L["status"], 2, 70, 226)
    status = (f'<rect x="48" y="226" width="14" height="14" fill="{SKY}">'
              f'<animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></rect>'
              f'<rect x="52" y="230" width="6" height="6" fill="{ICE}"/>'
              f'<path d="{sd}" fill="{WHITE}"/>')
    ico = icosa_svg(830, 150, 24, 4, 36, 14, opacity=0.75)
    grid = ('<defs><pattern id="g" width="12" height="12" patternUnits="userSpaceOnUse">'
            f'<rect width="1.5" height="1.5" fill="#0f1730"/></pattern></defs>'
            f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="11" fill="url(#g)"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">'
           f'<title>Ahsani Fadhli Ilahi</title>{frame(W, H)}{grid}{stars(rng, W, H, 60)}{ico}'
           f'{logo}{pill}{"".join(parts)}{cursor}{sub}{status}</svg>')
    save(f"hero-{lang}.svg", svg)

# ---------------------------------------------------------------- ticker
def ticker():
    W, H, s = 960, 46, 2
    items = ["JAVASCRIPT", "TYPESCRIPT", "REACT", "NEXT.JS", "TAILWIND CSS", "PHP", "LARAVEL", "NODE.JS",
             "EXPRESS.JS", "PYTHON", "KOTLIN", "MYSQL", "DOCKER", "GITHUB ACTIONS", "TENSORFLOW.JS"]
    parts = []
    for it in items:
        parts += [(it, MUTED), ("/", BLUE2)]
    body, w = segs(parts, s, 0, 0, gap=16)
    dur = w / 40
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">'
           '<title>Tech stack</title>'
           '<defs><linearGradient id="f" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset=".08" stop-color="#fff"/>'
           '<stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
           f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#f)"/></mask></defs>'
           f'{frame(W, H)}<g mask="url(#m)"><g transform="translate(0 16)"><g>'
           f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-{w} 0" dur="{dur:.1f}s" repeatCount="indefinite"/>'
           f'<g>{body}</g><g transform="translate({w} 0)">{body}</g><g transform="translate({2*w} 0)">{body}</g></g></g></g></svg>')
    save("ticker.svg", svg)

# ---------------------------------------------------------------- stats
def stats(lang):
    W, H = 960, 150
    rng = random.Random(3)
    data = {"id": [("3,63", "IPK / 4,00"), ("5+", "PROYEK & PERAN"), ("JAN 2027", "SIAP MAGANG")],
            "en": [("3.63", "GPA / 4.00"), ("5+", "PROJECTS & ROLES"), ("JAN 2027", "OPEN TO INTERN")]}[lang]
    s = 6
    cols = [W * (i + 0.5) / 3 for i in range(3)]
    cells_svg, clip_d, labels = [], [], []
    for i, (num, lab) in enumerate(data):
        cells, w, _ = text_cells(num)
        ox = round(cols[i] - w * s / 2); oy = 34
        for (c, r) in cells:
            k = rng.randrange(8)
            cells_svg.append(f'<rect class="p d{k}" x="{ox+c*s}" y="{oy+r*s}" width="{s}" height="{s}"/>')
        clip_d.append(runs_path(cells, s, ox, oy))
        ld, lw, _ = text_path(lab, 2, 0, 0)
        labels.append(f'<path transform="translate({round(cols[i]-lw/2)} 100)" d="{ld}" fill="{MUTED}"/>')
    seps = "".join(
        "".join(f'<rect x="{round(W*k/3)}" y="{y}" width="2" height="4" fill="{DIM}"/>' for y in range(30, 122, 8))
        for k in (1, 2))
    delays = "".join(f'.d{k}{{animation-delay:{0.15 + k*0.12:.2f}s}}' for k in range(8))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">'
           f'<title>Stats</title><style>.p{{fill:{WHITE};opacity:0;animation:on .2s steps(1) forwards}}{delays}'
           '@keyframes on{to{opacity:1}}</style>'
           f'<defs><clipPath id="n"><path d="{"".join(clip_d)}"/></clipPath>'
           f'<linearGradient id="b" x1="0" x2="1"><stop offset="0" stop-color="{SKY}" stop-opacity="0"/>'
           f'<stop offset=".5" stop-color="{SKY}"/><stop offset="1" stop-color="{SKY}" stop-opacity="0"/></linearGradient></defs>'
           f'{frame(W, H)}{seps}{"".join(cells_svg)}'
           f'<g clip-path="url(#n)"><rect y="0" width="120" height="{H}" fill="url(#b)" x="-160">'
           f'<animate attributeName="x" values="-160;{W+40};{W+40}" keyTimes="0;.55;1" dur="5s" begin="1.4s" repeatCount="indefinite"/></rect></g>'
           f'{"".join(labels)}</svg>')
    save(f"stats-{lang}.svg", svg)

# ---------------------------------------------------------------- divider
def divider():
    W, H = 960, 14
    out, N = [], 0
    xs = list(range(0, W, 12))
    N = len(xs)
    for i, x in enumerate(xs):
        out.append(f'<rect x="{x}" y="5" width="4" height="4" fill="{DIM}"/>')
        out.append(f'<rect x="{x}" y="5" width="4" height="4" fill="{SKY}" opacity="0">'
                   f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.04;.22;1" dur="4s" '
                   f'begin="{i / N * 1.8:.2f}s" repeatCount="indefinite"/></rect>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">'
           f'<title>divider</title>{"".join(out)}</svg>')
    save("divider.svg", svg)

# ---------------------------------------------------------------- footer
def footer():
    W, H = 960, 130
    rng = random.Random(11)
    d, w, _ = text_path("AHSANIFADHLII", 4, 0, 0)
    dot, _, _ = text_path(".", 4, w + 4, 0)
    x0 = round((W - (w + 8)) / 2)
    c, cw, _ = text_path("© 2026 · ALL RIGHTS RESERVED".replace("©", "").strip(), 2, 0, 0)
    ico = icosa_svg(W - 90, 66, 9, 3, 24, 10, opacity=0.8, float_px=3) + icosa_svg(80, 70, 7, 3, 24, 12, opacity=0.5, float_px=4)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">'
           f'<title>footer</title>{frame(W, H)}{stars(rng, W, H, 40)}{ico}'
           f'<g transform="translate({x0} 42)"><path d="{d}" fill="{WHITE}"/><path d="{dot}" fill="{SKY}"/></g>'
           f'<path transform="translate({round((W-cw)/2)} 86)" d="{c}" fill="{MUTED}"/></svg>')
    save("footer.svg", svg)

def button(name, label, solid):
    s, H = 2, 40
    d, w, _ = text_path(label, s, 0, 0)
    W = w + 44
    bg = WHITE if solid else "#0b1224"
    fg = BG if solid else WHITE
    stroke = WHITE if solid else "#2b3a5c"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">'
           f'<title>{label}</title><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="19" fill="{bg}" stroke="{stroke}"/>'
           f'<path transform="translate(22 13)" d="{d}" fill="{fg}"/></svg>')
    save(name, svg)

for lg, hire, work, cv in (("id", "REKRUT SAYA >", "LIHAT KARYA", "UNDUH CV"), ("en", "HIRE ME >", "VIEW PORTFOLIO", "DOWNLOAD CV")):
    button(f"btn-hire-{lg}.svg", hire, True)
    button(f"btn-work-{lg}.svg", work, False)
    button(f"btn-cv-{lg}.svg", cv, False)

for lg in ("id", "en"):
    hero(lg); stats(lg)
ticker(); divider(); footer()
