#!/usr/bin/env python3
"""Render real-geometry top-level layout and annotated floorplan of dcdl_7bit_specB.mag.

Reads Magic .mag files directly (recursively expanding all subcell transforms)
and renders two high-resolution PNG illustrations via PyCairo:
  1. layout/images/dcdl_7bit_specB_toplevel_layout.png  (real layer geometry + callouts)
  2. layout/images/dcdl_7bit_specB_floorplan.png        (exact-scale annotated floorplan)
"""
import math
import os
import cairo

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LAYOUT_DIR = os.path.dirname(SCRIPT_DIR)
MAG_DIR = os.path.join(LAYOUT_DIR, "mag")
OUT_DIR = os.path.join(LAYOUT_DIR, "images")
os.makedirs(OUT_DIR, exist_ok=True)


def parse_mag(name, cache=None):
    if cache is None:
        cache = {}
    if name in cache:
        return cache[name]
    path = os.path.join(MAG_DIR, name + ".mag")
    if not os.path.exists(path):
        return None
    scale_num, scale_den = 1, 2
    rects = []
    uses = []
    cur_layer = None
    with open(path) as fp:
        lines = fp.readlines()
    i = 0
    while i < len(lines):
        l = lines[i].strip()
        if l.startswith("magscale "):
            p = l.split()
            scale_num, scale_den = int(p[1]), int(p[2])
        elif l.startswith("<< ") and l.endswith(" >>"):
            cur_layer = l[3:-3]
        elif l.startswith("rect ") and cur_layer and cur_layer not in ("labels", "properties", "end"):
            x1, y1, x2, y2 = map(int, l.split()[1:5])
            rects.append((cur_layer, x1, y1, x2, y2))
        elif l.startswith("use "):
            parts = l.split()
            sub = parts[1]
            inst = parts[2] if len(parts) > 2 else sub
            j = i + 1
            tr = (1, 0, 0, 0, 1, 0)
            while j < len(lines) and not lines[j].startswith(("use ", "<< ")):
                if lines[j].startswith("transform "):
                    tr = tuple(map(int, lines[j].split()[1:7]))
                j += 1
            uses.append((sub, inst, tr))
        i += 1
    res = {"rects": rects, "uses": uses, "scale": (scale_num, scale_den)}
    cache[name] = res
    return res


def compose(t1, t2):
    a1, b1, c1, d1, e1, f1 = t1
    a2, b2, c2, d2, e2, f2 = t2
    return (
        a1 * a2 + b1 * d2,
        a1 * b2 + b1 * e2,
        a1 * c2 + b1 * f2 + c1,
        d1 * a2 + e1 * d2,
        d1 * b2 + e1 * e2,
        d1 * c2 + e1 * f2 + f1,
    )


def apply_tr(tr, x, y):
    a, b, c, d, e, f = tr
    return a * x + b * y + c, d * x + e * y + f


def flatten_rects(name, tr=(1, 0, 0, 0, 1, 0), cache=None, out=None):
    if cache is None:
        cache = {}
    if out is None:
        out = {}
    data = parse_mag(name, cache)
    if not data:
        return out
    for layer, x1, y1, x2, y2 in data["rects"]:
        px1, py1 = apply_tr(tr, x1, y1)
        px2, py2 = apply_tr(tr, x2, y2)
        rx1, rx2 = (px1, px2) if px1 < px2 else (px2, px1)
        ry1, ry2 = (py1, py2) if py1 < py2 else (py2, py1)
        out.setdefault(layer, []).append((rx1, ry1, rx2, ry2))
    for sub, _inst, str_ in data["uses"]:
        flatten_rects(sub, compose(tr, str_), cache, out)
    return out


def get_bbox_from_rects(layer_rects):
    xs, ys = [], []
    for rects in layer_rects.values():
        for x1, y1, x2, y2 in rects:
            xs.append(x1); xs.append(x2)
            ys.append(y1); ys.append(y2)
    return min(xs), min(ys), max(xs), max(ys)


def get_cell_bbox(name, cache):
    lr = flatten_rects(name, cache=cache)
    return get_bbox_from_rects(lr)


def draw_rounded_rect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def draw_arrow(ctx, x1, y1, x2, y2, color=(0.12, 0.15, 0.22, 1.0), lw=2.2, head=9):
    ctx.save()
    ctx.set_source_rgba(*color)
    ctx.set_line_width(lw)
    ctx.move_to(x1, y1)
    ctx.line_to(x2, y2)
    ctx.stroke()
    ang = math.atan2(y2 - y1, x2 - x1)
    ctx.move_to(x2, y2)
    ctx.line_to(x2 - head * math.cos(ang - 0.42), y2 - head * math.sin(ang - 0.42))
    ctx.line_to(x2 - head * math.cos(ang + 0.42), y2 - head * math.sin(ang + 0.42))
    ctx.close_path()
    ctx.fill()
    ctx.restore()


def draw_text_box(ctx, x, y, lines, align="left", bg=(1, 1, 1, 0.94),
                  border=(0.25, 0.30, 0.38, 0.85), title_color=(0.08, 0.11, 0.17, 1.0),
                  sub_color=(0.30, 0.35, 0.42, 1.0), font_size=15):
    ctx.save()
    pad_x, pad_y = 10, 7
    widths, heights = [], []
    for idx, line in enumerate(lines):
        ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL,
                             cairo.FONT_WEIGHT_BOLD if idx == 0 else cairo.FONT_WEIGHT_NORMAL)
        fs = font_size if idx == 0 else font_size - 2.5
        ctx.set_font_size(fs)
        ext = ctx.text_extents(line)
        widths.append(ext.width)
        heights.append(fs * 1.28)
    bw = max(widths) + 2 * pad_x
    bh = sum(heights) + 2 * pad_y
    bx = x if align == "left" else (x - bw if align == "right" else x - bw / 2)
    by = y - bh / 2
    draw_rounded_rect(ctx, bx, by, bw, bh, 6)
    ctx.set_source_rgba(*bg)
    ctx.fill_preserve()
    ctx.set_source_rgba(*border)
    ctx.set_line_width(1.6)
    ctx.stroke()

    cy = by + pad_y
    for idx, line in enumerate(lines):
        fs = font_size if idx == 0 else font_size - 2.5
        ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL,
                             cairo.FONT_WEIGHT_BOLD if idx == 0 else cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(fs)
        ctx.set_source_rgba(*(title_color if idx == 0 else sub_color))
        cy += fs * 1.02
        ctx.move_to(bx + pad_x, cy)
        ctx.show_text(line)
        cy += fs * 0.26
    ctx.restore()
    return bx, by, bw, bh


def render_real_layout(cache):
    layer_rects = flatten_rects("dcdl_7bit_specB", cache=cache)
    minx, miny, maxx, maxy = get_bbox_from_rects(layer_rects)
    u = 0.005  # um per internal unit (magscale 1 2)
    w_um = (maxx - minx) * u
    h_um = (maxy - miny) * u

    # Canvas geometry
    px_per_um = 15.0
    lay_w = w_um * px_per_um
    lay_h = h_um * px_per_um
    left_m, right_m = 310, 320
    top_m, bot_m = 135, 130
    W = int(round(lay_w + left_m + right_m))
    H = int(round(lay_h + top_m + bot_m))

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    # Background
    ctx.set_source_rgb(0.965, 0.970, 0.980)
    ctx.paint()

    # Layout frame backdrop (soft Magic XR gray)
    ctx.save()
    draw_rounded_rect(ctx, left_m - 18, top_m - 18, lay_w + 36, lay_h + 36, 10)
    ctx.set_source_rgb(0.84, 0.85, 0.86)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.55, 0.58, 0.63)
    ctx.set_line_width(1.6)
    ctx.stroke()
    ctx.restore()

    def to_px(x_int, y_int):
        px = left_m + (x_int - minx) * u * px_per_um
        py = top_m + (maxy - y_int) * u * px_per_um
        return px, py

    # Authentic Magic SKY130 layer draw order & RGBA palette
    layer_styles = [
        (["nwell"], (0.35, 0.78, 0.35, 0.28)),
        (["pdiff", "pfet", "ptransistor"], (0.76, 0.42, 0.24, 0.72)),
        (["ndiff", "nfet", "ntransistor"], (0.20, 0.62, 0.22, 0.72)),
        (["psubdiff", "psubdiffcont", "pdiffusion"], (0.14, 0.32, 0.78, 0.85)),
        (["nsubdiff", "nsubdiffcont"], (0.12, 0.56, 0.54, 0.82)),
        (["poly", "polysilicon", "polycont"], (0.82, 0.25, 0.22, 0.80)),
        (["locali", "viali"], (0.45, 0.58, 0.84, 0.62)),
        (["metal1", "m1"], (0.52, 0.38, 0.82, 0.65)),
        (["via1", "m2contact"], (0.22, 0.22, 0.28, 0.85)),
        (["metal2", "m2"], (0.88, 0.40, 0.64, 0.66)),
        (["via2", "m3contact"], (0.85, 0.68, 0.08, 0.90)),
        (["metal3", "m3"], (0.42, 0.44, 0.47, 0.72)),
        (["via3", "m4contact"], (0.10, 0.35, 0.18, 0.90)),
        (["metal4", "m4"], (0.06, 0.54, 0.54, 0.66)),
    ]

    for names, rgba in layer_styles:
        ctx.set_source_rgba(*rgba)
        for lname in names:
            for x1, y1, x2, y2 in layer_rects.get(lname, []):
                px1, py1 = to_px(x1, y2)
                px2, py2 = to_px(x2, y1)
                rw = max(px2 - px1, 0.65)
                rh = max(py2 - py1, 0.65)
                ctx.rectangle(px1, py1, rw, rh)
        ctx.fill()

    # Title banner
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(25)
    ctx.set_source_rgb(0.08, 0.12, 0.20)
    title = "SKY130A 7-bit DCDL (Spec B) — Top-Level Full-Custom Layout"
    tw = ctx.text_extents(title).width
    ctx.move_to((W - tw) / 2, 42)
    ctx.show_text(title)

    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(15.5)
    ctx.set_source_rgb(0.30, 0.36, 0.44)
    sub = (
        f"Die area: {w_um:.3f} \u00b5m \u00d7 {h_um:.3f} \u00b5m = {w_um * h_um:,.1f} \u00b5m\u00b2 (0.0072 mm\u00b2)  |  "
        "24 Verified Subcells (Full DRC = 0, Netgen LVS PASS)  |  Top-Level Routing WIP (T3\u2013T15)"
    )
    sw = ctx.text_extents(sub).width
    ctx.move_to((W - sw) / 2, 68)
    ctx.show_text(sub)

    # Dimension rulers
    ctx.save()
    ctx.set_source_rgb(0.18, 0.24, 0.34)
    ctx.set_line_width(1.6)
    # Top width ruler
    ry = top_m - 34
    ctx.move_to(left_m, ry); ctx.line_to(left_m + lay_w, ry); ctx.stroke()
    ctx.move_to(left_m, ry - 6); ctx.line_to(left_m, ry + 6); ctx.stroke()
    ctx.move_to(left_m + lay_w, ry - 6); ctx.line_to(left_m + lay_w, ry + 6); ctx.stroke()
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(14.5)
    lbl_w = f"{w_um:.3f} \u00b5m"
    lw_t = ctx.text_extents(lbl_w).width
    ctx.set_source_rgb(0.965, 0.970, 0.980)
    ctx.rectangle(left_m + lay_w / 2 - lw_t / 2 - 8, ry - 11, lw_t + 16, 20)
    ctx.fill()
    ctx.set_source_rgb(0.12, 0.18, 0.28)
    ctx.move_to(left_m + lay_w / 2 - lw_t / 2, ry + 5)
    ctx.show_text(lbl_w)
    ctx.restore()

    # Exact key coordinates for clean callouts (from real subcell positions)
    top_data = parse_mag("dcdl_7bit_specB", cache)
    inst_boxes = {}
    for sub, inst, tr in top_data["uses"]:
        sx1, sy1, sx2, sy2 = get_cell_bbox(sub, cache)
        pts = [apply_tr(tr, px, py) for px in (sx1, sx2) for py in (sy1, sy2)]
        bx1 = min(p[0] for p in pts); bx2 = max(p[0] for p in pts)
        by1 = min(p[1] for p in pts); by2 = max(p[1] for p in pts)
        inst_boxes[inst] = (sub, bx1, by1, bx2, by2)

    # Helper to get pixel box of an instance
    def inst_px(inst):
        _, bx1, by1, bx2, by2 = inst_boxes[inst]
        p1x, p1y = to_px(bx1, by2)
        p2x, p2y = to_px(bx2, by1)
        return p1x, p1y, p2x, p2y

    # LEFT CALLOUTS
    lx = left_m - 36
    # 1. Metal4 Power Ring
    draw_text_box(ctx, lx, top_m + 55, [
        "Metal4 Power Ring",
        "Outer VDD / Inner VSS",
        "Full-chip low-IR distribution"
    ], align="right", border=(0.06, 0.50, 0.50, 0.9))
    draw_arrow(ctx, lx + 4, top_m + 55, left_m + 88, top_m + 55, color=(0.06, 0.48, 0.48, 1))

    # 2. decoder_4to15
    dx1, dy1, dx2, dy2 = inst_px("decoder_4to15_0")
    dec_cy = (dy1 + dy2) / 2
    draw_text_box(ctx, lx, dec_cy, [
        "decoder_4to15",
        "67.3 \u00d7 38.4 \u00b5m (66 gates)",
        "DRC = 0, Netgen LVS PASS"
    ], align="right", border=(0.24, 0.36, 0.68, 0.9))
    draw_arrow(ctx, lx + 4, dec_cy, dx1 + 8, dec_cy, color=(0.20, 0.32, 0.62, 1))

    # 3. ptap Guard Bar
    guard_y = dy2 + 30
    draw_text_box(ctx, lx, guard_y, [
        "ptap Guard Bar (VSS)",
        "~4 \u00b5m Digital / Analog",
        "substrate noise isolation"
    ], align="right", border=(0.14, 0.32, 0.78, 0.95))
    draw_arrow(ctx, lx + 4, guard_y, left_m + 140, guard_y, color=(0.14, 0.32, 0.78, 1))

    # 4. Inv_drv0 (Stage 1 input driver)
    ix1, iy1, ix2, iy2 = inst_px("inv_drv_0")
    iyc = (iy1 + iy2) / 2
    draw_text_box(ctx, lx, iyc, [
        "Inv_drv0 (Stage 1)",
        "P 50 \u00b5m / N 20 \u00b5m (nf=20)",
        "IN -> MID0 (m4 clock ring)"
    ], align="right", border=(0.75, 0.25, 0.22, 0.9))
    draw_arrow(ctx, lx + 4, iyc, ix1 + 6, iyc, color=(0.72, 0.22, 0.20, 1))

    # 5. Inv_buf1 (Stage 2 output buffer — instance inv_buf_0 at bottom-left)
    bx1, by1, bx2, by2 = inst_px("inv_buf_0")
    byc = (by1 + by2) / 2
    draw_text_box(ctx, lx, byc, [
        "Inv_buf1 (Stage 2 Out)",
        "P 45 \u00b5m / N 18 \u00b5m (nf=18)",
        "MID1 -> OUT (U-turn output)"
    ], align="right", border=(0.75, 0.25, 0.22, 0.9))
    draw_arrow(ctx, lx + 4, byc, bx1 + 6, byc, color=(0.72, 0.22, 0.20, 1))

    # RIGHT CALLOUTS
    rx = left_m + lay_w + 36
    # 1. Height ruler on right edge just inside callouts
    ctx.save()
    rx_dim = left_m + lay_w + 18
    ctx.set_source_rgb(0.18, 0.24, 0.34)
    ctx.set_line_width(1.6)
    ctx.move_to(rx_dim, top_m); ctx.line_to(rx_dim, top_m + lay_h); ctx.stroke()
    ctx.move_to(rx_dim - 5, top_m); ctx.line_to(rx_dim + 5, top_m); ctx.stroke()
    ctx.move_to(rx_dim - 5, top_m + lay_h); ctx.line_to(rx_dim + 5, top_m + lay_h); ctx.stroke()
    ctx.restore()

    # Right 1: 3 x buf_2x
    bf1x1, bf1y1, bf1x2, bf1y2 = inst_px("buf_2x_0")
    bf3x1, bf3y1, bf3x2, bf3y2 = inst_px("buf_2x_2")
    bf_cy = (bf1y1 + bf3y2) / 2
    draw_text_box(ctx, rx, bf_cy, [
        "3 \u00d7 buf_2x (LSB Buffers)",
        "Inward-facing Y -> m3 drops",
        "Drives A2, A1, A0 (B8/B16)"
    ], align="left", border=(0.24, 0.36, 0.68, 0.9))
    draw_arrow(ctx, rx - 4, bf_cy, bf1x2 - 6, bf_cy, color=(0.20, 0.32, 0.62, 1))

    # Right 2: Stage 1 Cap Array + Inv_buf0 (instance inv_buf_1 at top-right)
    ib1x1, ib1y1, ib1x2, ib1y2 = inst_px("inv_buf_1")
    ib1c = (ib1y1 + ib1y2) / 2
    draw_text_box(ctx, rx, ib1c - 22, [
        "Stage 1 Core + Inv_buf0",
        "7\u00d7 cap_bank_8x + 1\u00d7 LSB",
        "Symmetric m4 MID0 ring"
    ], align="left", border=(0.06, 0.50, 0.50, 0.9))
    draw_arrow(ctx, rx - 4, ib1c - 10, ib1x2 - 6, ib1c, color=(0.06, 0.48, 0.48, 1))

    # Right 3: STG1 U-turn link
    id1x1, id1y1, id1x2, id1y2 = inst_px("inv_drv_1")
    stg_cy = (ib1y2 + id1y1) / 2
    draw_text_box(ctx, rx, stg_cy + 14, [
        "STG1 Inter-Stage Link",
        "Short m1 U-turn bridge",
        "Inv_buf0 (Y) -> Inv_drv1 (A)"
    ], align="left", border=(0.50, 0.30, 0.78, 0.9))
    draw_arrow(ctx, rx - 4, stg_cy + 10, ib1x2 + 12, stg_cy, color=(0.48, 0.28, 0.76, 1))

    # Right 4: Stage 2 Core + Inv_drv1
    id1c = (id1y1 + id1y2) / 2
    draw_text_box(ctx, rx, id1c + 55, [
        "Stage 2 Core + Inv_drv1",
        "Mirrored 2\u00d74 Cap Array",
        "Symmetric m4 MID1 ring"
    ], align="left", border=(0.06, 0.50, 0.50, 0.9))
    draw_arrow(ctx, rx - 4, id1c + 45, id1x2 - 6, id1c + 10, color=(0.06, 0.48, 0.48, 1))

    # Height badge on right top
    draw_text_box(ctx, rx, top_m + 34, [
        f"Total Height: {h_um:.3f} \u00b5m",
        f"Aspect Ratio: {w_um / h_um:.2f} : 1"
    ], align="left", bg=(0.93, 0.95, 0.98, 0.96), border=(0.35, 0.42, 0.52, 0.85), font_size=14)

    # Bottom layer legend strip
    legend_items = [
        ("nwell", (0.35, 0.78, 0.35, 0.55)),
        ("pdiff / ndiff", (0.76, 0.42, 0.24, 0.85)),
        ("ptap (VSS)", (0.14, 0.32, 0.78, 0.90)),
        ("poly", (0.82, 0.25, 0.22, 0.88)),
        ("li1", (0.45, 0.58, 0.84, 0.85)),
        ("metal1", (0.52, 0.38, 0.82, 0.85)),
        ("metal2", (0.88, 0.40, 0.64, 0.85)),
        ("metal3 (ctrl V)", (0.42, 0.44, 0.47, 0.88)),
        ("metal4 (VDD/VSS & MID)", (0.06, 0.54, 0.54, 0.88)),
    ]
    ly = top_m + lay_h + 62
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(14)
    # compute total legend width
    total_lw = 0
    for name, _ in legend_items:
        total_lw += 22 + ctx.text_extents(name).width + 26
    cx = (W - total_lw) / 2
    for name, rgba in legend_items:
        ctx.set_source_rgba(*rgba)
        draw_rounded_rect(ctx, cx, ly - 13, 16, 16, 3)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.25, 0.28, 0.34, 0.7)
        ctx.set_line_width(1.0)
        ctx.stroke()
        ctx.set_source_rgb(0.15, 0.20, 0.28)
        ctx.move_to(cx + 22, ly)
        ctx.show_text(name)
        cx += 22 + ctx.text_extents(name).width + 26

    # Footer note
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(13)
    ctx.set_source_rgb(0.38, 0.42, 0.50)
    foot = "Rendered directly from layout/mag/dcdl_7bit_specB.mag (SkyWater sky130A, grid = 0.05 \u00b5m)."
    fw = ctx.text_extents(foot).width
    ctx.move_to((W - fw) / 2, H - 24)
    ctx.show_text(foot)

    out_path = os.path.join(OUT_DIR, "dcdl_7bit_specB_toplevel_layout.png")
    surf.write_to_png(out_path)
    print(f"Saved: {out_path} ({W}x{H})")


def render_floorplan(cache):
    """Exact-scale annotated architectural floorplan showing all 24 subcells & U-turn signal flow."""
    top_data = parse_mag("dcdl_7bit_specB", cache)
    layer_rects = flatten_rects("dcdl_7bit_specB", cache=cache)
    minx, miny, maxx, maxy = get_bbox_from_rects(layer_rects)
    u = 0.005
    w_um = (maxx - minx) * u
    h_um = (maxy - miny) * u

    px_per_um = 14.5
    lay_w = w_um * px_per_um
    lay_h = h_um * px_per_um
    left_m, right_m = 135, 135
    top_m, bot_m = 115, 110
    W = int(round(lay_w + left_m + right_m))
    H = int(round(lay_h + top_m + bot_m))

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    ctx.set_source_rgb(0.985, 0.988, 0.994)
    ctx.paint()

    def to_px(x_int, y_int):
        return left_m + (x_int - minx) * u * px_per_um, top_m + (maxy - y_int) * u * px_per_um

    # Title
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(24)
    ctx.set_source_rgb(0.08, 0.12, 0.20)
    t = "7-bit DCDL (Spec B) — Exact-Scale Floorplan & Folded U-Turn Clock Path"
    ctx.move_to((W - ctx.text_extents(t).width) / 2, 42)
    ctx.show_text(t)

    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(15)
    ctx.set_source_rgb(0.32, 0.37, 0.45)
    s = f"Exact subcell coordinates from dcdl_7bit_specB.mag ({w_um:.3f} \u00d7 {h_um:.3f} \u00b5m = {w_um * h_um:,.1f} \u00b5m\u00b2)"
    ctx.move_to((W - ctx.text_extents(s).width) / 2, 68)
    ctx.show_text(s)

    # Draw outer Metal4 Power Ring (real m4 rects on outer frame)
    ctx.save()
    ctx.set_source_rgba(0.06, 0.56, 0.56, 0.22)
    for x1, y1, x2, y2 in layer_rects.get("metal4", []):
        px1, py1 = to_px(x1, y2)
        px2, py2 = to_px(x2, y1)
        ctx.rectangle(px1, py1, px2 - px1, py2 - py1)
    ctx.fill()
    ctx.restore()

    # Collect subcell boxes
    inst_list = []
    for sub, inst, tr in top_data["uses"]:
        sx1, sy1, sx2, sy2 = get_cell_bbox(sub, cache)
        pts = [apply_tr(tr, px, py) for px in (sx1, sx2) for py in (sy1, sy2)]
        bx1 = min(p[0] for p in pts); bx2 = max(p[0] for p in pts)
        by1 = min(p[1] for p in pts); by2 = max(p[1] for p in pts)
        inst_list.append((sub, inst, bx1, by1, bx2, by2))

    # Classify cap_bank_8x by Stage & Column (sorted by Y desc then X asc)
    cap_banks = [x for x in inst_list if x[0] in ("cap_bank_8x", "cap_bank_8x_lsb")]
    # Group into 4 horizontal rows by y-center (top to bottom)
    cap_banks.sort(key=lambda x: (-(x[3] + x[5]) / 2, (x[2] + x[4]) / 2))
    # Map row_idx (0=Stg1 top, 1=Stg1 bot, 2=Stg2 top, 3=Stg2 bot) and col (0..3)
    row_centers = []
    for item in cap_banks:
        yc = (item[3] + item[5]) / 2
        if not row_centers or abs(yc - row_centers[-1]) > 400:
            row_centers.append(yc)
    col_labels_top = ["T1, T2", "T5, T6", "T9, T10", "T13, T14"]
    col_labels_bot = ["T3, T4", "T7, T8", "T11, T12", "T15 + LSB"]

    bank_meta = {}
    for item in cap_banks:
        sub, inst, bx1, by1, bx2, by2 = item
        yc = (by1 + by2) / 2
        ridx = min(range(len(row_centers)), key=lambda k: abs(yc - row_centers[k]))
        row_items = sorted(
            [it for it in cap_banks if min(range(len(row_centers)), key=lambda k: abs((it[3] + it[5]) / 2 - row_centers[k])) == ridx],
            key=lambda it: it[2],
        )
        cidx = [it[1] for it in row_items].index(inst)
        stg = "S1" if ridx < 2 else "S2"
        lbl = col_labels_top[cidx] if (ridx % 2 == 0) else col_labels_bot[cidx]
        if sub == "cap_bank_8x_lsb":
            lbl = "T15 | A2,A1" + (" (A0=VSS)" if stg == "S1" else ",A0")
        bank_meta[inst] = (stg, lbl, sub == "cap_bank_8x_lsb")

    # Draw subcell blocks
    for sub, inst, bx1, by1, bx2, by2 in inst_list:
        px1, py1 = to_px(bx1, by2)
        px2, py2 = to_px(bx2, by1)
        bw, bh = px2 - px1, py2 - py1

        if sub == "decoder_4to15":
            fill = (0.85, 0.90, 0.99, 0.92); stroke = (0.20, 0.35, 0.72, 1.0)
            lines = ["4-to-15 Thermometer Decoder (decoder_4to15)", "66 Gates  |  67.30 \u00d7 38.43 \u00b5m  |  DRC=0, LVS PASS", "Inputs: A6..A3 (B3..B0)  ->  Outputs: T1..T15"]
            fs = 18
        elif sub == "buf_2x":
            fill = (0.88, 0.94, 0.99, 0.95); stroke = (0.18, 0.44, 0.75, 1.0)
            bnum = {"buf_2x_0": "A2", "buf_2x_1": "A1", "buf_2x_2": "A0"}.get(inst, "LSB")
            lines = [f"buf_2x ({bnum})", "Y <- | -> A"]
            fs = 13.5
        elif sub == "inv_drv":
            fill = (0.99, 0.87, 0.85, 0.95); stroke = (0.78, 0.22, 0.18, 1.0)
            tag = "Inv_drv0" if inst == "inv_drv_0" else "Inv_drv1"
            lines = [tag, "P50/N20", "nf=20"]
            fs = 13.5
        elif sub == "inv_buf":
            fill = (0.99, 0.92, 0.82, 0.95); stroke = (0.82, 0.44, 0.12, 1.0)
            tag = "Inv_buf0" if inst == "inv_buf_1" else "Inv_buf1"
            lines = [tag, "P45/N18", "nf=18"]
            fs = 13.5
        else:
            stg, lbl, is_lsb = bank_meta[inst]
            if is_lsb:
                fill = (0.94, 0.88, 0.99, 0.94); stroke = (0.50, 0.24, 0.76, 1.0)
                lines = [f"{stg} cap_bank_8x_lsb", lbl]
            else:
                fill = (0.86, 0.96, 0.89, 0.93); stroke = (0.16, 0.56, 0.30, 1.0)
                lines = [f"{stg} cap_bank_8x", lbl]
            fs = 13

        ctx.save()
        draw_rounded_rect(ctx, px1 + 1.5, py1 + 1.5, bw - 3, bh - 3, 5)
        ctx.set_source_rgba(*fill)
        ctx.fill_preserve()
        ctx.set_source_rgba(*stroke)
        ctx.set_line_width(2.0)
        ctx.stroke()

        # Centered text inside block
        total_th = sum((fs if idx == 0 else fs - 2) * 1.28 for idx in range(len(lines)))
        cy = py1 + (bh - total_th) / 2
        for idx, line in enumerate(lines):
            cfs = fs if idx == 0 else fs - 2
            ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL,
                                 cairo.FONT_WEIGHT_BOLD if idx == 0 else cairo.FONT_WEIGHT_NORMAL)
            ctx.set_font_size(cfs)
            ctx.set_source_rgb(0.10, 0.14, 0.22) if idx == 0 else ctx.set_source_rgb(0.24, 0.30, 0.38)
            ext = ctx.text_extents(line)
            cy += cfs * 1.04
            ctx.move_to(px1 + (bw - ext.width) / 2, cy)
            ctx.show_text(line)
            cy += cfs * 0.24
        ctx.restore()

    # Draw ptap guard bar highlight
    dec = [x for x in inst_list if x[0] == "decoder_4to15"][0]
    dx1, dy1 = to_px(dec[2], dec[3])  # bottom-left of decoder
    dx2, _ = to_px(dec[4], dec[3])
    bf_right = max(to_px(x[4], x[3])[0] for x in inst_list if x[0] == "buf_2x")
    gy = dy1 + 26
    ctx.save()
    draw_rounded_rect(ctx, dx1, gy - 10, bf_right - dx1, 20, 4)
    ctx.set_source_rgba(0.14, 0.34, 0.80, 0.85)
    ctx.fill()
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(12.5)
    ctx.set_source_rgb(1, 1, 1)
    glbl = "ptap Guard Bar (VSS) — Digital / Analog Substrate Isolation Corridor (~4 \u00b5m)"
    ctx.move_to(dx1 + (bf_right - dx1 - ctx.text_extents(glbl).width) / 2, gy + 4.5)
    ctx.show_text(glbl)
    ctx.restore()

    # Overlay U-turn high-speed clock flow arrows (IN -> Inv_drv0 -> MID0 -> Inv_buf0 -> STG1 -> Inv_drv1 -> MID1 -> Inv_buf1 -> OUT)
    ib_map = {x[1]: to_px((x[2] + x[4]) / 2, (x[3] + x[5]) / 2) for x in inst_list}
    d0 = [x for x in inst_list if x[1] == "inv_drv_0"][0]
    b0 = [x for x in inst_list if x[1] == "inv_buf_1"][0]
    d1 = [x for x in inst_list if x[1] == "inv_drv_1"][0]
    b1 = [x for x in inst_list if x[1] == "inv_buf_0"][0]

    d0_lx, d0_cy = to_px(d0[2], (d0[3] + d0[5]) / 2)
    d0_rx, _ = to_px(d0[4], (d0[3] + d0[5]) / 2)
    b0_lx, b0_cy = to_px(b0[2], (b0[3] + b0[5]) / 2)
    b0_rx, _ = to_px(b0[4], (b0[3] + b0[5]) / 2)
    d1_lx, d1_cy = to_px(d1[2], (d1[3] + d1[5]) / 2)
    d1_rx, _ = to_px(d1[4], (d1[3] + d1[5]) / 2)
    b1_lx, b1_cy = to_px(b1[2], (b1[3] + b1[5]) / 2)
    b1_rx, _ = to_px(b1[4], (b1[3] + b1[5]) / 2)

    # Place MID0 & MID1 dashed lines cleanly along the exact seam between Top & Bottom rows of Stage 1 and Stage 2
    s1_mid_y = to_px(0, (row_centers[0] + row_centers[1]) / 2)[1]
    s2_mid_y = to_px(0, (row_centers[2] + row_centers[3]) / 2)[1]

    clk_col = (0.85, 0.14, 0.14, 0.92)
    # IN -> Inv_drv0
    draw_arrow(ctx, d0_lx - 72, d0_cy, d0_lx - 3, d0_cy, color=clk_col, lw=3.2, head=11)
    draw_text_box(ctx, d0_lx - 76, d0_cy, ["IN"], align="right", bg=(1, 0.94, 0.94, 0.98), border=clk_col, title_color=clk_col, font_size=15)

    # Inv_drv0 -> MID0 -> Inv_buf0 (cleanly on Stage 1 seam)
    ctx.save()
    ctx.set_source_rgba(*clk_col)
    ctx.set_line_width(3.2)
    ctx.set_dash([10, 6])
    ctx.move_to(d0_rx + 2, s1_mid_y)
    ctx.line_to(b0_lx - 10, s1_mid_y)
    ctx.stroke()
    ctx.restore()
    draw_arrow(ctx, b0_lx - 26, s1_mid_y, b0_lx - 2, s1_mid_y, color=clk_col, lw=3.2, head=11)
    draw_text_box(ctx, (d0_rx + b0_lx) / 2, s1_mid_y, ["MID0 (Symmetric m4 Clock Ring \u2014 Stage 1)"], align="center",
                  bg=(1, 0.97, 0.95, 0.96), border=clk_col, title_color=(0.72, 0.12, 0.12, 1), font_size=13.5)

    # STG1 U-turn on right
    ux = max(b0_rx, d1_rx) + 26
    ctx.save()
    ctx.set_source_rgba(*clk_col)
    ctx.set_line_width(3.2)
    ctx.move_to(b0_rx + 2, b0_cy)
    ctx.line_to(ux, b0_cy)
    ctx.line_to(ux, d1_cy)
    ctx.stroke()
    ctx.restore()
    draw_arrow(ctx, ux, d1_cy, d1_rx + 3, d1_cy, color=clk_col, lw=3.2, head=11)
    draw_text_box(ctx, ux + 10, (b0_cy + d1_cy) / 2, ["STG1", "(U-turn)"], align="left",
                  bg=(1, 0.94, 0.94, 0.98), border=clk_col, title_color=clk_col, font_size=13.5)

    # Inv_drv1 -> MID1 -> Inv_buf1 (cleanly on Stage 2 seam, right to left!)
    ctx.save()
    ctx.set_source_rgba(*clk_col)
    ctx.set_line_width(3.2)
    ctx.set_dash([10, 6])
    ctx.move_to(d1_lx - 2, s2_mid_y)
    ctx.line_to(b1_rx + 10, s2_mid_y)
    ctx.stroke()
    ctx.restore()
    draw_arrow(ctx, b1_rx + 26, s2_mid_y, b1_rx + 2, s2_mid_y, color=clk_col, lw=3.2, head=11)
    draw_text_box(ctx, (b1_rx + d1_lx) / 2, s2_mid_y, ["MID1 (Symmetric m4 Clock Ring \u2014 Stage 2)"], align="center",
                  bg=(1, 0.97, 0.95, 0.96), border=clk_col, title_color=(0.72, 0.12, 0.12, 1), font_size=13.5)

    # Inv_buf1 -> OUT
    draw_arrow(ctx, b1_lx - 2, b1_cy, b1_lx - 72, b1_cy, color=clk_col, lw=3.2, head=11)
    draw_text_box(ctx, b1_lx - 76, b1_cy, ["OUT"], align="right", bg=(1, 0.94, 0.94, 0.98), border=clk_col, title_color=clk_col, font_size=15)

    # Power ring badge at top
    draw_text_box(ctx, W / 2, top_m + 14, ["Metal4 Power Ring (Outer VDD / Inner VSS — surrounds entire die)"],
                  align="center", bg=(0.90, 0.98, 0.98, 0.96), border=(0.06, 0.50, 0.50, 0.9),
                  title_color=(0.04, 0.36, 0.36, 1), font_size=13)

    # Bottom summary strip
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(14)
    ctx.set_source_rgb(0.24, 0.29, 0.37)
    foot = (
        "Routing Discipline: m1/m2 = Horizontal & Local  |  m3 = Vertical Control Bus (T1..T15, A2..A0)  |  "
        "m4 = Power Ring (VDD/VSS) & Symmetric Clock Rings (MID0/MID1)"
    )
    ctx.move_to((W - ctx.text_extents(foot).width) / 2, H - 36)
    ctx.show_text(foot)

    out_path = os.path.join(OUT_DIR, "dcdl_7bit_specB_floorplan.png")
    surf.write_to_png(out_path)
    print(f"Saved: {out_path} ({W}x{H})")


if __name__ == "__main__":
    cache = {}
    render_real_layout(cache)
    render_floorplan(cache)
