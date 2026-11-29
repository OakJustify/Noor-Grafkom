import cairo
import math
import random

# ============================================================
#  MODULAR FLOATING SOIL ISLAND — MIDDLE PIECE × 6 VARIANTS
#  - Semua varian: 640 × 130, join di CX ± 165 pada y=0 & y=130
#  - Vertically tileable: bisa di-stack N kali, urutan bebas
#  - Warna = grayscale (luminance template) untuk procedural tint
#  - Komentar "# orig:" = warna asli untuk referensi tint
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
MID_H = 130
MID_HALF_W = 165   # HARUS sama dengan join top & bottom

# ============ GRAYSCALE PALETTE (TINTING TEMPLATE) ============
# Semua nilai = LUMINANCE (R=G=B). final_rgb = target_hue * luminance
# Warna asli (untuk akurasi tint):

# SOIL (warm browns — sama dengan top & bottom piece)
C_SOIL_LIGHT = (0.60, 0.60, 0.60)   # orig: #B8854C  (tan / ochre topsoil)
C_SOIL_MID   = (0.44, 0.44, 0.44)   # orig: #704F2E  (warm brown) ← FLAT untuk seam
C_SOIL_DARK  = (0.26, 0.26, 0.26)   # orig: #422914  (dark brown)
C_SOIL_DEEP  = (0.10, 0.10, 0.10)   # orig: #221107  (near-black earth)

# ROCK (warm granite, slight iron tone)
C_ROCK_HI  = (0.72, 0.72, 0.72)     # orig: #9E8E80
C_ROCK_MID = (0.50, 0.50, 0.50)     # orig: #6B6157
C_ROCK_LO  = (0.30, 0.30, 0.30)     # orig: #3D3230

# LINE / DETAIL
C_OUTLINE = (0.08, 0.08, 0.08)      # orig: #1F0F08
C_CRACK   = (0.06, 0.06, 0.06)      # orig: #1A0D05  (deep crack)

# ---------------- VARIANTS ----------------
VARIANTS = [
    {"name": "straight", "seed": 101, "n_rocks": 3},
    {"name": "barrel",   "seed": 202, "n_rocks": 3},
    {"name": "waisted",  "seed": 303, "n_rocks": 2},
    {"name": "curved",   "seed": 404, "n_rocks": 3},
    {"name": "stepped",  "seed": 505, "n_rocks": 3},
    {"name": "cracked",  "seed": 606, "n_rocks": 2},
]

VARIANT_INFO = {
    "straight": "Near-flat column, subtle outward bulge — baseline",
    "barrel":   "Pronounced outward bulge in center",
    "waisted":  "Pinched inward at middle (hourglass-ish)",
    "curved":   "S-drift: whole column sways right then returns",
    "stepped":  "Flat ends with a smooth bulge in the middle section",
    "cracked":  "V-notch on right + interior hairline cracks",
}

# ---------------- SIDE PROFILES ----------------
def make_side_profile(variant):
    """(t, sign) -> half-width at local y=t*MID_H. WAJIB = MID_HALF_W di t=0 dan t=1."""
    name = variant["name"]
    if name == "straight":
        return lambda t, sign=1: MID_HALF_W + 6 * math.sin(math.pi * t)
    if name == "barrel":
        return lambda t, sign=1: MID_HALF_W + 24 * math.sin(math.pi * t) ** 0.7
    if name == "waisted":
        return lambda t, sign=1: MID_HALF_W - 16 * math.sin(math.pi * t)
    if name == "curved":
        # Both sides shift by same drift → column sways right in middle
        return lambda t, sign=1: MID_HALF_W + 14 * math.sin(math.pi * t) ** 1.2 * sign
    if name == "stepped":
        def fn(t, sign=1):
            s = clamp((t - 0.30) / 0.40, 0, 1)
            return MID_HALF_W + 16 * math.sin(math.pi * s) ** 1.5
        return fn
    if name == "cracked":
        def fn(t, sign=1):
            base = MID_HALF_W + 4 * math.sin(math.pi * t)
            if sign > 0:
                notch = max(0.0, 1 - abs(t - 0.5) * 6)
                base -= notch * 14
            return base
        return fn

# ---------------- DRAW HELPERS ----------------
def draw_strata_line(ctx, y, amp, alpha, seed_val, half_w):
    ctx.new_path()
    N = 70
    for j in range(N + 1):
        u = j / N
        x = lerp(CX - half_w - 20, CX + half_w + 20, u)
        yy = (y + pnoise(u * 5 + seed_val, seed_val * 1.3) * amp
                + math.sin(u * math.pi * 3 + seed_val * 0.7) * (amp * 0.8))
        if j == 0: ctx.move_to(x, yy)
        else:      ctx.line_to(x, yy)
    ctx.set_source_rgba(*C_SOIL_DEEP, alpha)
    ctx.set_line_width(1.8)
    ctx.stroke()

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

def draw_crack(ctx, x0, y0, x1, y1, seed_val, width=1.5, alpha=0.55):
    random.seed(seed_val)
    ctx.new_path()
    ctx.move_to(x0, y0)
    y = y0
    x = x0
    while y < y1:
        y += random.uniform(8, 15)
        x += random.uniform(-4, 4)
        ctx.line_to(x, min(y, y1))
    ctx.set_source_rgba(*C_CRACK, alpha)
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()

def side_shading(ctx, outline, y0, y1, half_w):
    ctx.save()
    path_from_pts(ctx, outline); ctx.clip()
    grad = cairo.LinearGradient(CX - half_w, 0, CX + half_w, 0)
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
def render_mid_variant(variant):
    profile = make_side_profile(variant)
    N = 40

    # Build outline (left top→bottom, right bottom→top)
    outline = []
    for i in range(N + 1):
        t = i / N
        outline.append((CX - profile(t, sign=-1), t * MID_H))
    for i in range(N, -1, -1):
        t = i / N
        outline.append((CX + profile(t, sign=+1), t * MID_H))

    # Shade width = max half-width (supaya gradient selalu mencapai tepi silhouette)
    shade_w = max([MID_HALF_W]
                  + [profile(i / 20, sign=s) for i in range(21) for s in (-1, 1)])

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, MID_H)
    ctx = cairo.Context(surface)
    ctx.set_source_rgba(0, 0, 0, 0); ctx.paint()

    # 1) Dirt body — FLAT C_SOIL_MID (seamless stack di semua sisi)
    path_from_pts(ctx, outline)
    ctx.set_source_rgb(*C_SOIL_MID); ctx.fill()

    # 2) Interior detail (clipped)
    ctx.save()
    path_from_pts(ctx, outline); ctx.clip()

    # strata — hindari y=0 dan y=MID_H
    for k, f in enumerate([0.30, 0.62, 0.88]):
        y = f * MID_H
        if y < 20 or y > MID_H - 20: continue
        draw_strata_line(ctx, y, 4, 0.30, k + 5.5 + variant["seed"] * 0.01, MID_HALF_W)

    # rocks — posisi dibatasi ke dalam silhouette
    random.seed(variant["seed"] + 2)
    for _ in range(variant["n_rocks"]):
        y = random.uniform(30, MID_H - 30)
        local_side = min(profile(y / MID_H, sign=-1),
                         profile(y / MID_H, sign=+1))
        max_x = max(20, local_side * 0.55)
        rx = CX + random.uniform(-max_x, max_x)
        draw_rock(ctx, rx, y, random.uniform(7, 14))

    # crack interior — hanya untuk varian cracked
    if variant["name"] == "cracked":
        draw_crack(ctx, CX - 25, 22, CX - 18, MID_H - 22, variant["seed"] + 7)
        draw_crack(ctx, CX + 30, 35, CX + 22, MID_H - 30, variant["seed"] + 8,
                   width=1.2, alpha=0.45)

    side_shading(ctx, outline, 0, MID_H, shade_w)
    ctx.restore()

    # 3) Outline: sisi kiri & kanan saja (top & bottom = join, JANGAN di-stroke)
    left_pts  = [(CX - profile(i / N, sign=-1), i / N * MID_H) for i in range(N + 1)]
    right_pts = [(CX + profile(i / N, sign=+1), i / N * MID_H) for i in range(N + 1)]
    stroke_polyline(ctx, left_pts)
    stroke_polyline(ctx, right_pts)

    filename = f"island_middle_{variant['name']}.png"
    surface.write_to_png(filename)
    print(f"✅ {filename:<34} ({W}×{MID_H})  — {VARIANT_INFO[variant['name']]}")

# ---------------- MAIN ----------------
def main():
    for v in VARIANTS:
        render_mid_variant(v)
    print(f"\n🎉 6 varian middle-piece siap.")
    print(f"   Join di CX ± {MID_HALF_W} pada y=0 dan y={MID_H} (semua varian).")
    print(f"   Bisa di-stack N kali & dikombinasikan bebas antar varian.")

if __name__ == "__main__":
    main()
