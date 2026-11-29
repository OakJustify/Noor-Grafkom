import cairo
import math
import random

# ============================================================
#  MODULAR FLOATING SOIL ISLAND — TOP PIECE × 6 VARIANTS
#  - Semua varian: 640 × 210, join di CX ± 165 pada y = 210
#  - Warna = grayscale (luminance template) untuk procedural tint
#  - Komentar "# orig:" = warna asli (referensi tint)
# ============================================================

def lerp(a, b, t): return a + (b - a) * t
def clamp(v, a, b): return max(a, min(b, v))

def pnoise(x, seed):
    return (math.sin(x * 1.7 + seed) * 0.5 +
            math.sin(x * 3.9 + seed * 2.1) * 0.3 +
            math.sin(x * 7.3 + seed * 3.7) * 0.15 +
            math.sin(x * 13.1 + seed * 5.3) * 0.05)

def path_from_pts(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()

# ---------------- GLOBAL CONFIG ----------------
W = 640
CX = W / 2
GRASS_Y = 45
TOP_H = 210
JOIN_Y = TOP_H
MID_HALF_W = 165

# ============ GRAYSCALE PALETTE (TINTING TEMPLATE) ============
# Semua nilai = LUMINANCE (R=G=B).
# Untuk procedural tint: final_rgb = target_hue_rgb * luminance
#
# Referensi warna asli (untuk akurasi tint):

# GRASS (bright yellow-green → deep shadow green)
C_GRASS_HI    = (0.86, 0.86, 0.86)  # orig: #BDD66B  (yellow-green highlight)
C_GRASS_MID   = (0.66, 0.66, 0.66)  # orig: #6BB848  (vibrant mid green)
C_GRASS_LO    = (0.44, 0.44, 0.44)  # orig: #388030  (dark green shadow)
C_GRASS_UNDER = (0.30, 0.30, 0.30)  # orig: #24451C  (deep shadow under grass)

# SOIL (warm browns: tan/ochre → dark earth)
C_SOIL_LIGHT = (0.60, 0.60, 0.60)   # orig: #B8854C  (tan / ochre topsoil)
C_SOIL_MID   = (0.44, 0.44, 0.44)   # orig: #704F2E  (warm brown)
C_SOIL_DARK  = (0.26, 0.26, 0.26)   # orig: #422914  (dark brown)
C_SOIL_DEEP  = (0.10, 0.10, 0.10)   # orig: #221107  (near-black earth)

# ROCK (warm granite, slight iron tone)
C_ROCK_HI  = (0.72, 0.72, 0.72)     # orig: #9E8E80
C_ROCK_MID = (0.50, 0.50, 0.50)     # orig: #6B6157
C_ROCK_LO  = (0.30, 0.30, 0.30)     # orig: #3D3230

# LINE / DETAIL
C_OUTLINE = (0.08, 0.08, 0.08)      # orig: #1F0F08
C_ROOT    = (0.22, 0.22, 0.22)      # orig: #52331A

# ---------------- VARIANTS ----------------
VARIANTS = [
    {"name": "classic",  "half_w": 210, "grass_base": 32, "seed": 11},
    {"name": "plateau",  "half_w": 200, "grass_base": 26, "seed": 22},
    {"name": "terraced", "half_w": 215, "grass_base": 30, "seed": 33},
    {"name": "rounded",  "half_w": 205, "grass_base": 22, "seed": 44},
    {"name": "rugged",   "half_w": 200, "grass_base": 34, "seed": 55},
    {"name": "hilly",    "half_w": 210, "grass_base": 28, "seed": 66},
]

VARIANT_INFO = {
    "classic":  "Bumpy multi-frequency grass, asymmetric natural tilt",
    "plateau":  "Nearly flat grass with a single soft central bump",
    "terraced": "Two-level grass with a smooth step at t≈0.55",
    "rounded":  "Gentle convex dome, thin grass cap",
    "rugged":   "Jagged peaks, thicker grass, chunkier feel",
    "hilly":    "Asymmetric slope — higher right, lower left",
}

# ---------------- PER-VARIANT SHAPES ----------------
def make_top_grass_y(variant):
    hw, name = variant["half_w"], variant["name"]
    if name == "classic":
        def fn(x):
            t = clamp((x - (CX - hw)) / (2*hw), 0, 1)
            b1 = math.sin(t*math.pi*4 + 0.2) ** 2 * 14
            b2 = math.sin(t*math.pi*9 + 1.7) ** 2 * 6
            b3 = math.sin(t*math.pi*18 + 3.4) ** 2 * 2.5
            return GRASS_Y - b1 - b2 - b3 + (t - 0.5) * 8
        return fn
    if name == "plateau":
        def fn(x):
            t = clamp((x - (CX - hw)) / (2*hw), 0, 1)
            bump = math.sin(t * math.pi * 1.2) ** 6 * 6
            return GRASS_Y - bump + (t - 0.5) * 4
        return fn
    if name == "terraced":
        def fn(x):
            t = clamp((x - (CX - hw)) / (2*hw), 0, 1)
            step = 1 / (1 + math.exp(-(t - 0.55) * 30))
            base = lerp(GRASS_Y - 14, GRASS_Y, step)
            wobble = math.sin(t * math.pi * 8 + 0.3) ** 2 * 2
            return base - wobble
        return fn
    if name == "rounded":
        def fn(x):
            t = clamp((x - (CX - hw)) / (2*hw), 0, 1)
            dome = math.sin(t * math.pi) ** 1.1 * 18
            wobble = math.sin(t * math.pi * 5 + 0.5) ** 2 * 3
            return GRASS_Y - dome - wobble
        return fn
    if name == "rugged":
        def fn(x):
            t = clamp((x - (CX - hw)) / (2*hw), 0, 1)
            peaks = (math.sin(t*math.pi*7 + 0.3) ** 2 * 10
                     + math.sin(t*math.pi*13 + 1.2) ** 2 * 6
                     + math.sin(t*math.pi*21 + 2.8) ** 2 * 3)
            return GRASS_Y - peaks + (t - 0.5) * 3
        return fn
    if name == "hilly":
        def fn(x):
            t = clamp((x - (CX - hw)) / (2*hw), 0, 1)
            tilt = -(t - 0.5) * 20
            b1 = math.sin(t * math.pi * 3) ** 2 * 8
            b2 = math.sin(t * math.pi * 6 + 1.5) ** 2 * 3
            return GRASS_Y - tilt - b1 - b2
        return fn

def make_grass_bottom_y(variant, top_fn):
    hw = variant["half_w"]
    base = variant["grass_base"]
    def fn(x):
        t = clamp((x - (CX - hw)) / (2*hw), 0, 1)
        b1 = math.sin(t * math.pi * 5 + 0.5) ** 2 * 10
        b2 = math.sin(t * math.pi * 11 + 2.1) ** 2 * 5
        return top_fn(x) + max(12, base + b1 + b2)
    return fn

def make_shoulder_x(variant):
    hw_top = variant["half_w"]
    def fn(t, sign=1):
        ease = 1 - (1 - t) ** 0.75
        base = hw_top + (MID_HALF_W - hw_top) * ease
        wob = math.sin(t * math.pi * 3) * 4 * math.sin(t * math.pi)
        return CX + sign * (base + wob)
    return fn

def build_top_outline(top_fn, sh_fn, hw):
    pts = []
    N_TOP, N_SIDE = 90, 40
    for i in range(N_TOP + 1):
        t = i / N_TOP
        x = lerp(CX - hw, CX + hw, t)
        pts.append((x, top_fn(x)))
    y_rt = top_fn(CX + hw)
    for i in range(1, N_SIDE + 1):
        t = i / N_SIDE
        pts.append((sh_fn(t, sign=+1), lerp(y_rt, JOIN_Y, t)))
    y_lt = top_fn(CX - hw)
    for i in range(N_SIDE, -1, -1):
        t = i / N_SIDE
        pts.append((sh_fn(t, sign=-1), lerp(y_lt, JOIN_Y, t)))
    return pts

# ---------------- DRAW HELPERS ----------------
def draw_strata_line(ctx, y, amp, alpha, seed_val, hw):
    ctx.new_path()
    N = 70
    for j in range(N + 1):
        u = j / N
        x = lerp(CX - hw - 20, CX + hw + 20, u)
        yy = (y + pnoise(u * 5 + seed_val, seed_val * 1.3) * amp
                + math.sin(u * math.pi * 3 + seed_val * 0.7) * (amp * 0.8))
        if j == 0: ctx.move_to(x, yy)
        else:      ctx.line_to(x, yy)
    ctx.set_source_rgba(*C_SOIL_DEEP, alpha)
    ctx.set_line_width(1.8); ctx.stroke()

def draw_rock(ctx, rx, ry, r):
    N = 10
    pts = []
    for j in range(N):
        a = j / N * 2 * math.pi
        rr = r * (0.75 + pnoise(j * 1.7 + rx * 0.05 + ry * 0.03, 4.2) * 0.35)
        pts.append((rx + math.cos(a) * rr, ry + math.sin(a) * rr))
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()
    grad = cairo.RadialGradient(rx - r * 0.35, ry - r * 0.35, 0, rx, ry, r * 1.2)
    grad.add_color_stop_rgb(0.0, *C_ROCK_HI)
    grad.add_color_stop_rgb(0.6, *C_ROCK_MID)
    grad.add_color_stop_rgb(1.0, *C_ROCK_LO)
    ctx.set_source(grad); ctx.fill()

def _band_path(ctx, y_top_fn, y_bot_fn, hw, N=90):
    ctx.new_path()
    for i in range(N + 1):
        t = i / N
        x = lerp(CX - hw, CX + hw, t)
        if i == 0: ctx.move_to(x, y_top_fn(x))
        else:      ctx.line_to(x, y_top_fn(x))
    for i in range(N, -1, -1):
        t = i / N
        x = lerp(CX - hw, CX + hw, t)
        ctx.line_to(x, y_bot_fn(x))
    ctx.close_path()

def draw_grass(ctx, top_fn, bot_fn, hw):
    _band_path(ctx, top_fn, bot_fn, hw)
    ctx.set_source_rgb(*C_GRASS_MID); ctx.fill()
    _band_path(ctx, top_fn, lambda x: top_fn(x) + 10, hw)
    ctx.set_source_rgb(*C_GRASS_HI); ctx.fill()
    _band_path(ctx, lambda x: bot_fn(x) - 14, bot_fn, hw)
    ctx.set_source_rgb(*C_GRASS_LO); ctx.fill()
    _band_path(ctx, lambda x: bot_fn(x) - 2, lambda x: bot_fn(x) + 10, hw)
    ctx.set_source_rgba(*C_GRASS_UNDER, 0.65); ctx.fill()

def side_shading(ctx, outline, y0, y1, hw):
    ctx.save()
    path_from_pts(ctx, outline); ctx.clip()
    grad = cairo.LinearGradient(CX - hw, 0, CX + hw, 0)
    grad.add_color_stop_rgba(0.00, 1, 1, 1, 0.07)
    grad.add_color_stop_rgba(0.45, 0, 0, 0, 0.00)
    grad.add_color_stop_rgba(1.00, 0, 0, 0, 0.13)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.set_source(grad); ctx.fill()
    ctx.restore()

def stroke_polyline(ctx, pts, alpha=0.80, width=2.5):
    if not pts: return
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.set_source_rgba(*C_OUTLINE, alpha)
    ctx.set_line_width(width)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()

# ---------------- RENDER ONE VARIANT ----------------
def render_variant_top(variant):
    hw = variant["half_w"]
    top_fn = make_top_grass_y(variant)
    bot_fn = make_grass_bottom_y(variant, top_fn)
    sh_fn  = make_shoulder_x(variant)

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, TOP_H)
    ctx = cairo.Context(surface)
    ctx.set_source_rgba(0, 0, 0, 0); ctx.paint()

    outline = build_top_outline(top_fn, sh_fn, hw)

    # 1) Dirt body
    path_from_pts(ctx, outline)
    grad = cairo.LinearGradient(0, GRASS_Y - 20, 0, JOIN_Y)
    grad.add_color_stop_rgb(0.0, *C_SOIL_LIGHT)
    grad.add_color_stop_rgb(1.0, *C_SOIL_MID)
    ctx.set_source(grad); ctx.fill()

    # 2) Interior (clipped)
    ctx.save()
    path_from_pts(ctx, outline); ctx.clip()
    for k, f in enumerate([0.55, 0.82]):
        draw_strata_line(ctx, lerp(GRASS_Y + 70, JOIN_Y, f), 4, 0.30, k + 2.1, hw)
    random.seed(variant["seed"] + 1)
    for _ in range(4):
        rx = CX + random.uniform(-MID_HALF_W * 0.65, MID_HALF_W * 0.65)
        ry = random.uniform(GRASS_Y + 80, JOIN_Y - 20)
        draw_rock(ctx, rx, ry, random.uniform(7, 16))
    side_shading(ctx, outline, 0, TOP_H, hw)
    ctx.restore()

    # 3) Grass cap (clipped)
    ctx.save()
    path_from_pts(ctx, outline); ctx.clip()
    draw_grass(ctx, top_fn, bot_fn, hw)
    ctx.restore()

    # 4) Outline: top + 2 sides (BOTTOM = join, jangan di-stroke)
    N_TOP, N_SIDE = 90, 40
    top_pts = [(lerp(CX - hw, CX + hw, i / N_TOP),
                top_fn(lerp(CX - hw, CX + hw, i / N_TOP)))
               for i in range(N_TOP + 1)]
    stroke_polyline(ctx, top_pts)

    right_pts = [(sh_fn(i / N_SIDE, sign=+1),
                  lerp(top_fn(CX + hw), JOIN_Y, i / N_SIDE))
                 for i in range(N_SIDE + 1)]
    stroke_polyline(ctx, right_pts)

    left_pts = [(sh_fn(i / N_SIDE, sign=-1),
                 lerp(top_fn(CX - hw), JOIN_Y, i / N_SIDE))
                for i in range(N_SIDE, -1, -1)]
    stroke_polyline(ctx, left_pts)

    filename = f"island_top_{variant['name']}.png"
    surface.write_to_png(filename)
    print(f"✅ {filename:<32} ({W}×{TOP_H})  half_w={hw}  — {VARIANT_INFO[variant['name']]}")

# ---------------- MAIN ----------------
def main():
    for v in VARIANTS:
        render_variant_top(v)
    print(f"\n🎉 6 varian top-piece siap. Join tetap di CX ± {MID_HALF_W} (y={JOIN_Y}).")

if __name__ == "__main__":
    main()
