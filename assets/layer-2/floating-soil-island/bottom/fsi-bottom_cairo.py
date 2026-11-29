import cairo
import math
import random

# ============================================================
#  MODULAR FLOATING SOIL ISLAND — BOTTOM PIECE × 6 VARIANTS
#  - Semua varian: 640 × 270, join di CX ± 165 pada y=0
#  - Tip berbeda per varian (Y posisi, bentuk, gaya akar)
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

def gauss_bump(t, center, width, height):
    d = (t - center) / width
    return height * math.exp(-d * d)

def path_from_pts(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()

# ---------------- GLOBAL CONFIG ----------------
W = 640
CX = W / 2
BOT_H = 270
MID_HALF_W = 165

# ============ GRAYSCALE PALETTE (TINTING TEMPLATE) ============
# final_rgb = target_hue * luminance. Semua R=G=B (grayscale).
# Warna asli (untuk akurasi tint):

# SOIL — sama dengan top & middle (untuk blend seamless di join)
C_SOIL_LIGHT = (0.60, 0.60, 0.60)   # orig: #B8854C  (tan / ochre topsoil)
C_SOIL_MID   = (0.44, 0.44, 0.44)   # orig: #704F2E  (warm brown) ← FLAT untuk seam
C_SOIL_DARK  = (0.26, 0.26, 0.26)   # orig: #422914  (dark brown)
C_SOIL_DEEP  = (0.10, 0.10, 0.10)   # orig: #221107  (near-black earth)

# ROCK — warm granite, slight iron tone
C_ROCK_HI  = (0.72, 0.72, 0.72)     # orig: #9E8E80
C_ROCK_MID = (0.50, 0.50, 0.50)     # orig: #6B6157
C_ROCK_LO  = (0.30, 0.30, 0.30)     # orig: #3D3230

# LINE / ROOT
C_OUTLINE = (0.08, 0.08, 0.08)      # orig: #1F0F08
C_ROOT    = (0.22, 0.22, 0.22)      # orig: #52331A

# ---------------- VARIANTS ----------------
VARIANTS = [
    {"name": "classic",    "tip_y": 200, "shape": "point",
     "profile": "classic",    "root_count": 18, "root_len": (20, 60),
     "root_w": (1.5, 3.0), "seed": 301},
    {"name": "blunt",      "tip_y": 155, "shape": "point",
     "profile": "blunt",      "root_count": 14, "root_len": (15, 40),
     "root_w": (2.0, 4.0), "seed": 302},
    {"name": "split",      "tip_y": 200, "shape": "split",
     "profile": None,         "root_count": 22, "root_len": (25, 70),
     "root_w": (1.5, 3.0), "seed": 303},
    {"name": "spike",      "tip_y": 220, "shape": "point",
     "profile": "spike",      "root_count": 16, "root_len": (20, 55),
     "root_w": (1.2, 2.6), "seed": 304},
    {"name": "chunk",      "tip_y": 205, "shape": "point",
     "profile": "chunk",      "root_count": 20, "root_len": (18, 55),
     "root_w": (1.8, 3.5), "seed": 305},
    {"name": "stalactite", "tip_y": 240, "shape": "point",
     "profile": "stalactite", "root_count": 26, "root_len": (35, 95),
     "root_w": (1.2, 2.8), "seed": 306},
]

VARIANT_INFO = {
    "classic":    "Smooth organic taper, medium tip, medium roots",
    "blunt":      "Rounded chunky end, tip sits high, short thick roots",
    "split":      "Forked double-lobe tip with central notch, drippy roots",
    "spike":      "Fast aggressive taper to a narrow point",
    "chunk":      "Asymmetric bulge (right-biased), uneven lumpy silhouette",
    "stalactite": "Long narrow drip with long hanging roots",
}

# ---------------- SIDE PROFILES ----------------
def profile_classic(t, sign=1):
    base = MID_HALF_W * (1 - t) ** 0.62
    wob = pnoise(t * 5, 11.3 + sign * 3.1) * 5 * math.sin(t * math.pi)
    return max(0, base + wob)

def profile_blunt(t, sign=1):
    return MID_HALF_W * (1 - t * t) ** 0.55

def profile_spike(t, sign=1):
    base = MID_HALF_W * (1 - t) ** 0.50
    lumps = 6 * math.sin(t * math.pi * 3 + sign * 0.4) * math.sin(t * math.pi)
    return max(0, base + lumps)

def profile_chunk(t, sign=1):
    base = MID_HALF_W * (1 - t) ** 0.65
    if sign > 0:
        bulge = gauss_bump(t, 0.70, 0.12, 22)
    else:
        bulge = gauss_bump(t, 0.50, 0.15, 12)
    wob = pnoise(t * 4 + sign * 2.3, 7.7) * 4 * math.sin(t * math.pi)
    return max(0, base + bulge + wob)

def profile_stalactite(t, sign=1):
    # stays wide, then tapers fast near bottom
    base = MID_HALF_W * (1 - t ** 3) ** 0.55
    wob = pnoise(t * 6, 13.1 + sign * 1.7) * 4 * math.sin(t * math.pi)
    return max(0, base + wob)

PROFILES = {
    "classic": profile_classic,
    "blunt": profile_blunt,
    "spike": profile_spike,
    "chunk": profile_chunk,
    "stalactite": profile_stalactite,
}

# ---------------- OUTLINE BUILDERS ----------------
def build_point_outline(profile_fn, tip_y):
    """Standard taper: sides → single tip at CX."""
    N = 45
    pts = [(CX - MID_HALF_W, 0), (CX + MID_HALF_W, 0)]
    for i in range(1, N + 1):
        t = i / N
        pts.append((CX + profile_fn(t, sign=+1), t * tip_y))
    for i in range(N - 1, 0, -1):
        t = i / N
        pts.append((CX - profile_fn(t, sign=-1), t * tip_y))
    return pts

def build_split_outline(tip_y):
    """Forked bottom: two lobes with a central notch."""
    fork_y = tip_y * 0.70
    side_w_at_fork = MID_HALF_W * (1 - fork_y / tip_y) ** 0.62  # ~82
    lobe_half_w = side_w_at_fork * 0.36
    notch_y = fork_y + (tip_y - fork_y) * 0.38
    N = 35

    pts = [(CX - MID_HALF_W, 0), (CX + MID_HALF_W, 0)]

    # Right side down to fork
    for i in range(1, N + 1):
        t = i / N
        y = t * fork_y
        x_off = MID_HALF_W * (1 - y / tip_y) ** 0.62
        wob = pnoise(t * 4, 11.3) * 3
        pts.append((CX + x_off + wob, y))

    # Right lobe (down)
    pts.append((CX + side_w_at_fork * 0.90, fork_y + 4))
    pts.append((CX + lobe_half_w * 1.15, fork_y + (tip_y - fork_y) * 0.42))
    pts.append((CX + lobe_half_w * 0.65, tip_y))
    pts.append((CX + lobe_half_w * 0.30, tip_y - (tip_y - fork_y) * 0.12))

    # Notch (center peak of the W)
    pts.append((CX, notch_y))

    # Left lobe (down)
    pts.append((CX - lobe_half_w * 0.30, tip_y - (tip_y - fork_y) * 0.12))
    pts.append((CX - lobe_half_w * 0.65, tip_y))
    pts.append((CX - lobe_half_w * 1.15, fork_y + (tip_y - fork_y) * 0.42))
    pts.append((CX - side_w_at_fork * 0.90, fork_y + 4))

    # Left side back up
    for i in range(N, 0, -1):
        t = i / N
        y = t * fork_y
        x_off = MID_HALF_W * (1 - y / tip_y) ** 0.62
        wob = pnoise(t * 4, 23.1) * 3
        pts.append((CX - x_off + wob, y))
    return pts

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

# ---------------- ROOTS ----------------
def get_root_anchors(outline, tip_y):
    """Titik di bottom 20% outline sebagai kandidat akar."""
    pts = [(x, y) for (x, y) in outline if y > tip_y * 0.82]
    return pts if pts else outline[-5:]

def draw_roots(ctx, anchors, count, len_range, width_range, seed):
    if not anchors: return
    random.seed(seed)
    for _ in range(count):
        x, y = random.choice(anchors)
        x += random.uniform(-3, 3)
        length = random.uniform(*len_range)
        sway   = random.uniform(-12, 12)
        ctx.set_line_width(random.uniform(*width_range))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path(); ctx.move_to(x, y)
        ctx.curve_to(x + sway * 0.3, y + length * 0.4,
                     x + sway * 0.8, y + length * 0.7,
                     x + sway, y + length)
        ctx.set_source_rgba(*C_ROOT, random.uniform(0.70, 0.90))
        ctx.stroke()

# ---------------- RENDER ONE VARIANT ----------------
def render_bot_variant(variant):
    name = variant["name"]
    tip_y = variant["tip_y"]

    # Build outline
    if variant["shape"] == "split":
        outline = build_split_outline(tip_y)
    else:
        outline = build_point_outline(PROFILES[variant["profile"]], tip_y)

    # Max half-width across silhouette (untuk shading gradient)
    xs = [x for (x, _) in outline]
    max_hw = max(abs(x - CX) for x in xs)
    max_hw = max(max_hw, MID_HALF_W)

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, BOT_H)
    ctx = cairo.Context(surface)
    ctx.set_source_rgba(0, 0, 0, 0); ctx.paint()

    # 1) Dirt body — atas = C_SOIL_MID (blend dengan middle) → turun ke deep
    path_from_pts(ctx, outline)
    grad = cairo.LinearGradient(0, 0, 0, tip_y)
    grad.add_color_stop_rgb(0.00, *C_SOIL_MID)     # match middle
    grad.add_color_stop_rgb(0.55, *C_SOIL_DARK)
    grad.add_color_stop_rgb(1.00, *C_SOIL_DEEP)
    ctx.set_source(grad); ctx.fill()

    # 2) Interior (clipped)
    ctx.save()
    path_from_pts(ctx, outline); ctx.clip()

    # strata — hindari y=0 (join) dan area dekat tip
    for k, f in enumerate([0.15, 0.32, 0.50, 0.68, 0.84]):
        y = f * tip_y
        if y < 20: continue
        draw_strata_line(ctx, y, 5, 0.30,
                         k + 8.3 + variant["seed"] * 0.01, MID_HALF_W)

    # rocks — posisi aman di dalam silhouette
    random.seed(variant["seed"] + 3)
    n_rocks = 5 if name != "stalactite" else 4
    for _ in range(n_rocks):
        t = random.uniform(0.10, 0.80)
        y = t * tip_y
        # cari half-width lokal
        if variant["shape"] == "split":
            local_hw = MID_HALF_W * (1 - y / tip_y) ** 0.62 if y < tip_y * 0.70 else 25
        else:
            local_hw = PROFILES[variant["profile"]](t, sign=+1)
        max_x = max(15, local_hw * 0.60)
        rx = CX + random.uniform(-max_x, max_x)
        draw_rock(ctx, rx, y, random.uniform(7, 15))

    # Extra darkening menuju tip
    g2 = cairo.LinearGradient(0, tip_y * 0.45, 0, tip_y)
    g2.add_color_stop_rgba(0, 0, 0, 0, 0)
    g2.add_color_stop_rgba(1, *C_SOIL_DEEP, 0.55)
    ctx.rectangle(0, 0, W, BOT_H)
    ctx.set_source(g2); ctx.fill()

    side_shading(ctx, outline, 0, tip_y, max_hw)
    ctx.restore()

    # 3) Outline: sisi + tip (top edge = join, JANGAN di-stroke)
    stroke_polyline(ctx, outline[1:])

    # 4) Akar
    anchors = get_root_anchors(outline, tip_y)
    draw_roots(ctx, anchors,
               variant["root_count"],
               variant["root_len"],
               variant["root_w"],
               variant["seed"] + 4)

    filename = f"island_bottom_{name}.png"
    surface.write_to_png(filename)
    print(f"✅ {filename:<34} ({W}×{BOT_H})  tip_y={tip_y}  — {VARIANT_INFO[name]}")

# ---------------- MAIN ----------------
def main():
    for v in VARIANTS:
        render_bot_variant(v)
    print(f"\n🎉 6 varian bottom-piece siap.")
    print(f"   Join di CX ± {MID_HALF_W} pada y=0 (semua varian, blend dengan middle).")
    print(f"   Tip position & style berbeda per varian — semua tetap 640×270.")

if __name__ == "__main__":
    main()
