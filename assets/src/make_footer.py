#!/usr/bin/env python3
"""Builds footer-dark.svg / footer-light.svg: a small static strip of the same
pipeline, fully lit, with a one-line tagline. Reuses the banner's layout/palette."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgtext import Font, GlyphSheet
import make_banner as mb

W, H = 1200, 150


def build(p, mode):
    gs = GlyphSheet()
    fonts = {k: Font(v, f"f{mode}-{k}") for k, v in mb.FONT_FILES.items()}
    IN_X, SUP_X, LANE_X0, LANE_X1, OUT_X = 86, 230, 350, 900, 1034
    CY = 78
    LANE_Y = {"fast": 50, "frontier": 78, "retrieval": 106}

    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-labelledby="ft">',
             f'<title id="ft">RFP Proposal Platform — supervisor, tiered agents, scored proposal</title>']
    parts.append("<defs>")
    parts.append(
        f'<linearGradient id="f{mode}-bgv" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["bg1"]}"/><stop offset="1" stop-color="{p["bg0"]}"/></linearGradient>'
    )
    parts.append("</defs>")
    parts.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#f{mode}-bgv)"/>')
    parts.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{p["line"]}"/>')

    lines = [f'M {IN_X+22} {CY} H {SUP_X-30}']
    for key in LANE_Y:
        lines.append(f'M {SUP_X+30} {CY} L {LANE_X0} {LANE_Y[key]}')
    for key in LANE_Y:
        lines.append(f'M {LANE_X0} {LANE_Y[key]} H {LANE_X1}')
    for key in LANE_Y:
        lines.append(f'M {LANE_X1} {LANE_Y[key]} L {OUT_X-26} {CY}')
    colors = {"fast": p["t_fast"], "frontier": p["t_frontier"], "retrieval": p["t_retrieval"]}
    parts.append(f'<path d="M {IN_X+22} {CY} H {SUP_X-30}" fill="none" stroke="{p["ion"]}" stroke-width="2.4"/>')
    for key in LANE_Y:
        parts.append(
            f'<path d="M {SUP_X+30} {CY} L {LANE_X0} {LANE_Y[key]} H {LANE_X1} L {OUT_X-26} {CY}" '
            f'fill="none" stroke="{colors[key]}" stroke-width="2.4"/>'
        )

    parts.append(mb.doc_icon(IN_X, CY, p, scale=0.8, kind="in"))
    sv = 22
    parts.append(
        f'<g transform="translate({SUP_X} {CY}) rotate(45)">'
        f'<rect x="{-sv}" y="{-sv}" width="{2*sv}" height="{2*sv}" rx="6" fill="{p["node_fill"]}" '
        f'stroke="{p["ion"]}" stroke-width="1.4"/></g>'
        f'<circle cx="{SUP_X}" cy="{CY}" r="3.5" fill="{p["ion_strong"]}"/>'
    )
    for key, y in LANE_Y.items():
        n = {"fast": 3, "frontier": 7, "retrieval": 2}[key]
        for i in range(n):
            x = LANE_X0 + (LANE_X1 - LANE_X0) * (i + 0.5) / n
            parts.append(f'<circle cx="{x:.1f}" cy="{y}" r="5.5" fill="{p["node_fill"]}" stroke="{colors[key]}" stroke-width="1.4"/>')
    parts.append(mb.doc_icon(OUT_X, CY, p, scale=0.8, kind="out"))

    tagline_g, _ = gs.text(
        fonts["display_500"],
        "From a vague RFP to a scored, source-grounded proposal",
        15,
        W / 2,
        H - 18,
        anchor="middle",
        attrs=f'fill="{p["sub"]}"',
    )
    parts.append(tagline_g)
    parts.insert(1, f"<defs>{gs.defs_xml()}</defs>")
    parts.append("</svg>")
    return "".join(parts)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(out, exist_ok=True)
    for mode, p in (("dark", mb.DARK), ("light", mb.LIGHT)):
        svg = build(p, mode)
        with open(os.path.join(out, f"footer-{mode}.svg"), "w") as f:
            f.write(svg)
        print(f"wrote footer-{mode}.svg ({len(svg)} bytes)")
