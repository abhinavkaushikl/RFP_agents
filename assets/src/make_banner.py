#!/usr/bin/env python3
"""Builds banner-dark.svg / banner-light.svg for the RFP Proposal Platform README.

Depicts the real architecture: an RFP comes in, the supervisor (fast model) plans
the run, work fans out across three agent tiers (fast / frontier / retrieval-only),
and a scored proposal comes out the other side. Colors and type match the app's
own design tokens (web/src/styles/index.css): deep-space canvas, periwinkle "ion"
accent, and the three chart colors used for tiers.

Edit AGENTS / TIERS below and run `python3 make_banner.py` (optionally with an output
dir argument) to regenerate.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgtext import Font, GlyphSheet

W, H = 1200, 320

FS = os.environ.get(
    "FONTSOURCE_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "node_modules", "@fontsource"),
)

FONT_FILES = {
    "display_600": f"{FS}/space-grotesk/files/space-grotesk-latin-600-normal.woff2",
    "display_500": f"{FS}/space-grotesk/files/space-grotesk-latin-500-normal.woff2",
    "display_400": f"{FS}/space-grotesk/files/space-grotesk-latin-400-normal.woff2",
    "mono_500": f"{FS}/jetbrains-mono/files/jetbrains-mono-latin-500-normal.woff2",
    "mono_400": f"{FS}/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2",
}

# Three tiers, left to right fan-out lanes, top to bottom.
# (key, label, color_key, agents)
TIERS = [
    ("fast", "fast model", "t_fast", ["intent_detection", "problem_framing", "market_research"]),
    (
        "frontier",
        "frontier model",
        "t_frontier",
        [
            "request_structuring",
            "solution_comparison",
            "generation",
            "revision",
            "scoring",
            "buyer_intelligence",
            "product_fit",
        ],
    ),
    ("retrieval", "no LLM call", "t_retrieval", ["retrieval", "validation"]),
]

DARK = dict(
    bg0="#0d0f16", bg1="#121522", bg2="#161921",
    nebula1="rgb(55,30,190)", nebula2="rgb(10,65,200)", nebula3="rgb(80,15,160)",
    grid="rgb(255,255,255,0.05)",
    title="#eceef3", sub="#a9afbc", muted="#8b92a1",
    line="rgb(255,255,255,0.14)", line_soft="rgb(255,255,255,0.08)",
    ion="#7b8cff", ion_strong="#9aa7ff", on_ion="#0e1018",
    t_fast="#6c7ff2", t_frontier="#d95926", t_retrieval="#199e70",
    node_fill="#1e2230", node_stroke="rgb(255,255,255,0.18)",
    doc_fill="#1e2230", doc_stroke="rgb(255,255,255,0.22)",
    glow_strong="rgb(123,140,255,0.55)",
)
LIGHT = dict(
    bg0="#f4f5f8", bg1="#eef0f4", bg2="#e7e9ef",
    nebula1="rgb(68,87,217)", nebula2="rgb(140,100,255)", nebula3="rgb(0,100,180)",
    grid="rgb(20,24,40,0.05)",
    title="#151821", sub="#4a5262", muted="#646c7c",
    line="rgb(20,24,40,0.18)", line_soft="rgb(20,24,40,0.1)",
    ion="#4457d9", ion_strong="#3a4bc4", on_ion="#ffffff",
    t_fast="#4b5fe0", t_frontier="#eb6834", t_retrieval="#1baf7a",
    node_fill="#ffffff", node_stroke="rgb(20,24,40,0.16)",
    doc_fill="#ffffff", doc_stroke="rgb(20,24,40,0.22)",
    glow_strong="rgb(68,87,217,0.4)",
)

# ---- layout -----------------------------------------------------------
IN_X, SUP_X, LANE_X0, LANE_X1, OUT_X = 86, 244, 372, 890, 1034
LANE_Y = {"fast": 146, "frontier": 207, "retrieval": 268}
CY = 207

# ---- timeline (single CSS animation, looped) ---------------------------
T = 9.0  # total loop seconds
T_START = 0.35          # pulse leaves input
T_SUP = 1.35             # pulse reaches supervisor, lanes begin
T_LANES = 4.55           # lanes finish, convergence begins
T_OUT = 5.55             # pulse reaches output, output flashes
T_HOLD = 8.0             # everything stays lit
T_FADE = 8.6             # fade back to rest
# note: 8.6/9.0 ~ a short dark pause before the loop restarts


def pct(t):
    return f"{(t / T) * 100:.2f}%"


def _num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def doc_icon(x, y, p, scale=1.0, kind="in"):
    """A little rounded document with a folded corner; 'out' adds a check mark."""
    w, h = 34 * scale, 42 * scale
    x0, y0 = x - w / 2, y - h / 2
    fold = 10 * scale
    path = (
        f"M {_num(x0)} {_num(y0)} H {_num(x0+w-fold)} L {_num(x0+w)} {_num(y0+fold)} "
        f"V {_num(y0+h)} H {_num(x0)} Z"
    )
    out = [
        f'<path d="{path}" fill="{p["doc_fill"]}" stroke="{p["doc_stroke"]}" stroke-width="1.4"/>',
        f'<path d="M {_num(x0+w-fold)} {_num(y0)} L {_num(x0+w-fold)} {_num(y0+fold)} L {_num(x0+w)} {_num(y0+fold)} Z" fill="{p["line_soft"]}"/>',
    ]
    lw = w * 0.56
    for i, dy in enumerate((0.40, 0.56, 0.72)):
        yy = y0 + h * dy
        ww = lw if i < 2 else lw * 0.62
        out.append(
            f'<line x1="{_num(x0+w*0.22)}" y1="{_num(yy)}" x2="{_num(x0+w*0.22+ww)}" y2="{_num(yy)}" '
            f'stroke="{p["muted"]}" stroke-width="2" stroke-linecap="round"/>'
        )
    if kind == "out":
        cx, cy = x, y + h * 0.02
        out.append(
            f'<circle cx="{_num(cx)}" cy="{_num(cy)}" r="{_num(9*scale)}" fill="none" stroke="{p["t_retrieval"]}" stroke-width="2"/>'
        )
        out.append(
            f'<path d="M {_num(cx-4*scale)} {_num(cy)} L {_num(cx-1*scale)} {_num(cy+3*scale)} L {_num(cx+4.5*scale)} {_num(cy-4*scale)}" '
            f'fill="none" stroke="{p["t_retrieval"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    return "".join(out)


def build(p, mode):
    gs = GlyphSheet()
    fonts = {k: Font(v, f"{mode}-{k}") for k, v in FONT_FILES.items()}

    parts = []
    parts.append(
        f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'role="img" aria-labelledby="t d">'
        f'<title id="t">RFP Proposal Platform</title>'
        f'<desc id="d">An RFP enters at the left; a supervisor model plans the run and dispatches it across '
        f"fast, frontier, and retrieval-only agents; a scored proposal, with a token and cost report, comes out the right.</desc>"
    )

    # ---------------- defs: gradients, filters ----------------
    parts.append("<defs>")
    parts.append(
        f'<linearGradient id="{mode}-bgv" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["bg1"]}"/><stop offset="1" stop-color="{p["bg0"]}"/></linearGradient>'
    )
    parts.append(
        f'<radialGradient id="{mode}-neb1" cx="8%" cy="-10%" r="65%">'
        f'<stop offset="0" stop-color="{p["nebula1"].replace(")", ",0.20)").replace("rgb(", "rgba(")}"/>'
        f'<stop offset="1" stop-color="{p["nebula1"].replace(")", ",0)").replace("rgb(", "rgba(")}"/></radialGradient>'
    )
    parts.append(
        f'<radialGradient id="{mode}-neb2" cx="96%" cy="115%" r="60%">'
        f'<stop offset="0" stop-color="{p["nebula2"].replace(")", ",0.16)").replace("rgb(", "rgba(")}"/>'
        f'<stop offset="1" stop-color="{p["nebula2"].replace(")", ",0)").replace("rgb(", "rgba(")}"/></radialGradient>'
    )
    parts.append(
        f'<radialGradient id="{mode}-neb3" cx="55%" cy="40%" r="50%">'
        f'<stop offset="0" stop-color="{p["nebula3"].replace(")", ",0.10)").replace("rgb(", "rgba(")}"/>'
        f'<stop offset="1" stop-color="{p["nebula3"].replace(")", ",0)").replace("rgb(", "rgba(")}"/></radialGradient>'
    )
    parts.append(
        f'<radialGradient id="{mode}-glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{p["glow_strong"]}"/>'
        f'<stop offset="1" stop-color="{p["glow_strong"].rsplit(",",1)[0]}, 0)"/></radialGradient>'
    )
    parts.append(
        f'<filter id="{mode}-soft" x="-60%" y="-60%" width="220%" height="220%">'
        f'<feGaussianBlur stdDeviation="4"/></filter>'
    )
    parts.append("</defs>")

    # ---------------- background ----------------
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#{mode}-bgv)"/>')
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#{mode}-neb1)"/>')
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#{mode}-neb2)"/>')
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#{mode}-neb3)"/>')
    # faint grid dots
    dots = []
    for gx in range(30, W, 34):
        for gy in range(30, H - 10, 34):
            dots.append(f'<circle cx="{gx}" cy="{gy}" r="1" fill="{p["grid"]}"/>')
    parts.append(f'<g>{"".join(dots)}</g>')
    if mode == "dark":
        import random

        random.seed(7)
        stars = []
        for _ in range(70):
            sx, sy = random.uniform(0, W), random.uniform(0, H)
            if sx < 760 and sy < 100:
                continue
            r = random.choice([0.6, 0.9, 1.3])
            o = random.uniform(0.25, 0.85)
            stars.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r}" fill="#ffffff" opacity="{o:.2f}"/>')
        parts.append(f'<g>{"".join(stars)}</g>')
    parts.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{p["line"]}"/>')

    # ---------------- title ----------------
    title_g, _ = gs.text(fonts["display_600"], "RFP Proposal Platform", 30, 44, 48, attrs=f'fill="{p["title"]}"')
    parts.append(title_g)
    sub_g, _ = gs.text(
        fonts["display_400"],
        "A supervisor model plans the run; specialist agents draft, check, and score the response",
        14.5,
        44,
        73,
        attrs=f'fill="{p["sub"]}"',
    )
    parts.append(sub_g)

    # ---------------- flow lines (static base) ----------------
    base_lines = []
    # input -> supervisor
    base_lines.append(f'M {IN_X+22} {CY} H {SUP_X-30}')
    # supervisor -> lane starts (three diagonals)
    for key, *_ in TIERS:
        base_lines.append(f'M {SUP_X+30} {CY} L {LANE_X0} {LANE_Y[key]}')
    # lane spans
    for key, *_ in TIERS:
        base_lines.append(f'M {LANE_X0} {LANE_Y[key]} H {LANE_X1}')
    # lane ends -> output
    for key, *_ in TIERS:
        base_lines.append(f'M {LANE_X1} {LANE_Y[key]} L {OUT_X-26} {CY}')
    base_d = " ".join(base_lines)
    parts.append(f'<path d="{base_d}" fill="none" stroke="{p["line"]}" stroke-width="2"/>')

    # ---------------- animated "lit" overlays ----------------
    kf_blocks = []

    def lit_path(d, key, start, end, color, width=2.6):
        name = f"draw-{mode}-{key}"
        s0, s1, s2, s3 = pct(start), pct(end), pct(T_HOLD), pct(T_FADE)
        kf_blocks.append(
            f"@keyframes {name} {{"
            f"0%,{s0} {{ opacity: 0; stroke-dashoffset: 100; }}"
            f"{s1} {{ opacity: 1; stroke-dashoffset: 0; }}"
            f"{s2} {{ opacity: 1; stroke-dashoffset: 0; }}"
            f"{s3},100% {{ opacity: 0; stroke-dashoffset: 0; }}"
            f"}}"
        )
        return (
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
            f'pathLength="100" stroke-dasharray="100" style="animation: {name} {T}s linear infinite;" class="lit"/>'
        )

    parts.append(lit_path(f'M {IN_X+22} {CY} H {SUP_X-30}', "a", T_START, T_SUP, p["ion"]))
    for key, label, ckey, agents in TIERS:
        parts.append(
            lit_path(f'M {SUP_X+30} {CY} L {LANE_X0} {LANE_Y[key]}', f"b-{key}", T_SUP, T_SUP + 0.45, p[ckey])
        )
    for key, label, ckey, agents in TIERS:
        parts.append(lit_path(f'M {LANE_X0} {LANE_Y[key]} H {LANE_X1}', f"c-{key}", T_SUP + 0.45, T_LANES, p[ckey], width=3))
    for key, label, ckey, agents in TIERS:
        parts.append(lit_path(f'M {LANE_X1} {LANE_Y[key]} L {OUT_X-26} {CY}', f"d-{key}", T_LANES, T_OUT, p[ckey]))

    # ---------------- generic "flash on, hold, fade" helper ----------------
    flash_n = [0]

    def flash_style(t_on, quick=False):
        flash_n[0] += 1
        name = f"flash-{mode}-{flash_n[0]}"
        s0 = pct(t_on)
        if quick:
            s1 = pct(min(t_on + 0.55, T_HOLD))
            kf_blocks.append(
                f"@keyframes {name} {{0%,{s0} {{ opacity: 0; }} {s1} {{ opacity: 1; }} 100% {{ opacity: 0; }} }}"
            )
        else:
            s2, s3 = pct(T_HOLD), pct(T_FADE)
            kf_blocks.append(
                f"@keyframes {name} {{0%,{s0} {{ opacity: 0; }} "
                f"{pct(min(t_on+0.35, T_HOLD))} {{ opacity: 1; }} {s2} {{ opacity: 1; }} {s3},100% {{ opacity: 0; }} }}"
            )
        return f"animation: {name} {T}s linear infinite;"

    # ---------------- input doc ----------------
    parts.append(doc_icon(IN_X, CY, p, kind="in"))
    in_lab, _ = gs.text(fonts["mono_400"], "RFP in", 11.5, IN_X, CY + 38, anchor="middle", attrs=f'fill="{p["muted"]}"')
    parts.append(in_lab)

    # ---------------- supervisor diamond ----------------
    sv = 30
    diamond = (
        f'<g transform="translate({SUP_X} {CY}) rotate(45)">'
        f'<rect x="{-sv}" y="{-sv}" width="{2*sv}" height="{2*sv}" rx="7" '
        f'fill="{p["node_fill"]}" stroke="{p["ion"]}" stroke-width="1.6"/>'
        f'<rect x="{-sv}" y="{-sv}" width="{2*sv}" height="{2*sv}" rx="7" fill="url(#{mode}-glow)" '
        f'style="{flash_style(T_SUP, quick=True)}"/>'
        f"</g>"
    )
    parts.append(diamond)
    # small inner dot cluster to read as "plan/dispatch"
    parts.append(
        f'<circle cx="{SUP_X}" cy="{CY}" r="4.5" fill="{p["ion_strong"]}"/>'
    )
    for ang in (-28, 28, 90, -90, 150, -150):
        import math

        rx = SUP_X + 15 * math.cos(math.radians(ang))
        ry = CY + 15 * math.sin(math.radians(ang))
        parts.append(f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="1.6" fill="{p["ion_strong"]}" opacity="0.7"/>')
    sup_lab, _ = gs.text(fonts["mono_500"], "supervisor", 11.5, SUP_X, CY + 54, anchor="middle", attrs=f'fill="{p["sub"]}"')
    parts.append(sup_lab)

    # ---------------- lanes: label, bracket, agent nodes ----------------
    for key, label, ckey, agents in TIERS:
        y = LANE_Y[key]
        color = p[ckey]
        n = len(agents)
        xs = [LANE_X0 + (LANE_X1 - LANE_X0) * (i + 0.5) / n for i in range(n)]
        # lane tag to the left of the lane
        tag_g, tag_w = gs.text(fonts["mono_500"], key, 12, LANE_X0 - 14, y + 4, anchor="end", attrs=f'fill="{color}"')
        parts.append(tag_g)
        # agent nodes
        node_delays_total = T_LANES - (T_SUP + 0.45)
        for i, (ax, agent) in enumerate(zip(xs, agents)):
            d = (T_SUP + 0.45) + node_delays_total * ((i + 0.65) / n)
            r = 7
            parts.append(
                f'<circle cx="{_num(ax)}" cy="{y}" r="{r}" fill="{p["node_fill"]}" stroke="{color}" stroke-width="1.6"/>'
            )
            parts.append(
                f'<circle cx="{_num(ax)}" cy="{y}" r="{r}" fill="{color}" style="{flash_style(d)}"/>'
            )
        # model-tier caption under the lane (right side)
        cap_g, _ = gs.text(fonts["display_400"], label, 10.5, LANE_X1 + 2, y + 4, attrs=f'fill="{p["muted"]}"')
        # keep caption subtle & short; placed just past lane end but before output node gap
        # (visually fine given spacing to OUT_X)
        parts.append(cap_g)

    # ---------------- output doc ----------------
    parts.append(doc_icon(OUT_X, CY, p, kind="out"))
    out_lab, _ = gs.text(fonts["mono_400"], "scored proposal", 11.5, OUT_X, CY + 38, anchor="middle", attrs=f'fill="{p["muted"]}"')
    parts.append(out_lab)
    parts.append(
        f'<circle cx="{OUT_X}" cy="{CY}" r="26" fill="url(#{mode}-glow)" style="{flash_style(T_OUT)}"/>'
    )

    # ---------------- legend (bottom) ----------------
    lx = 44
    ly = H - 26
    legend_items = [("fast", "t_fast"), ("frontier", "t_frontier"), ("retrieval-only", "t_retrieval")]
    for name, ckey in legend_items:
        parts.append(f'<circle cx="{lx}" cy="{ly-4}" r="4" fill="{p[ckey]}"/>')
        lab, w = gs.text(fonts["display_400"], name, 11.5, lx + 12, ly, attrs=f'fill="{p["muted"]}"')
        parts.append(lab)
        lx += 12 + w + 28
    right_lab = "Groq  ·  Redis cache  ·  Postgres + pgvector"
    rg, rw = gs.text(fonts["mono_400"], right_lab, 11.5, W - 40, ly, anchor="end", attrs=f'fill="{p["muted"]}"')
    parts.append(rg)

    # ---------------- defs for glyphs ----------------
    defs_xml = f"<defs>{gs.defs_xml()}</defs>"
    parts.insert(1, defs_xml)  # after opening svg/title/desc tag position 1 is fine (before our other defs)

    # ---------------- style block ----------------
    style = (
        "<style>.lit{opacity:0;}"
        + "".join(kf_blocks)
        + "@media (prefers-reduced-motion: reduce){.lit,[style*='animation']{animation:none !important;opacity:1 !important;}}"
        + "</style>"
    )
    parts.insert(2, style)

    parts.append("</svg>")
    return "".join(parts)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(out, exist_ok=True)
    for mode, p in (("dark", DARK), ("light", LIGHT)):
        svg = build(p, mode)
        with open(os.path.join(out, f"banner-{mode}.svg"), "w") as f:
            f.write(svg)
        print(f"wrote banner-{mode}.svg ({len(svg)} bytes)")
