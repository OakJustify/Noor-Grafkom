"""Terrain asset loader and renderer for Layer 2 floating islands."""

import json
import os
import random

import pygame
from PIL import Image

import noor.config as C


class TerrainAssets:
    """Loads and manages Layer 2 terrain assets from the manifest."""

    def __init__(self, manifest_path: str, export_root: str):
        self.manifest_path = manifest_path
        self.export_root = export_root
        self.assets = {}
        self.variants = {}
        self._load_manifest()

    def _load_manifest(self):
        with open(self.manifest_path, "r") as f:
            manifest = json.load(f)

        terrain_assets = manifest.get("assets", {}).get("terrain", [])
        for asset in terrain_assets:
            asset_id = asset["id"]
            self.assets[asset_id] = asset

            # Pre-load variants if specified
            variants = asset.get("variants", [])
            if variants:
                self.variants[asset_id] = variants

    def get_asset(self, asset_id: str) -> dict:
        return self.assets.get(asset_id)

    def get_variants(self, asset_id: str) -> list:
        return self.variants.get(asset_id, [])

    def load_sprite(self, asset_id: str, variant: str, stage: int = 0) -> pygame.Surface:
        """Load a specific variant and sanity stage sprite."""
        asset = self.assets.get(asset_id)
        if not asset:
            return None

        # Build sprite filename based on asset_id + variant + stage
        if variant:
            sprite_base = f"{asset_id}_{variant}"
        else:
            sprite_base = asset_id

        # Determine stage suffix
        if stage == 0:
            stage_suffix = ""
        elif stage == 1:
            stage_suffix = "_s1"
        elif stage == 2:
            stage_suffix = "_s2"
        elif stage == 3:
            stage_suffix = "_s3"
        else:
            stage_suffix = ""

        filename = f"{sprite_base}{stage_suffix}.png"
        filepath = os.path.join(self.export_root, "terrain", filename)

        if os.path.exists(filepath):
            return self._load_png_via_pil(filepath)

        # Fallback: try without variant
        fallback_name = f"{asset_id}{stage_suffix}.png"
        fallback_path = os.path.join(self.export_root, "terrain", fallback_name)
        if os.path.exists(fallback_path):
            return self._load_png_via_pil(fallback_path)

        return None

    def _load_png_via_pil(self, filepath: str) -> pygame.Surface:
        """Load PNG via PIL and convert to pygame Surface."""
        pil_img = Image.open(filepath).convert("RGBA")
        data = pil_img.tobytes()
        return pygame.image.frombytes(data, pil_img.size, "RGBA")


class TerrainRenderer:
    """Renders terrain platforms using Layer 2 modular assets."""

    def __init__(self, terrain_assets: TerrainAssets, rng_seed: int = 42):
        self.assets = terrain_assets
        self.rng = random.Random(rng_seed)
        self._sprite_cache = {}
        self._modular_cache = {}
        self._tile_cache = {}
        self._skin_cache = {}
        self.material = "wood"

    def _get_sprite(self, asset_id: str, variant: str, stage: int) -> pygame.Surface:
        """Get cached sprite or load it."""
        key = (asset_id, variant, stage)
        if key not in self._sprite_cache:
            sprite = self.assets.load_sprite(asset_id, variant, stage)
            if sprite:
                self._sprite_cache[key] = sprite
        return self._sprite_cache.get(key)

    _TOP_VARS = ("classic", "plateau", "terraced", "rounded", "rugged", "hilly")
    _MID_VARS = ("straight", "barrel", "waisted", "curved", "stepped", "cracked")
    _BOT_VARS = ("classic", "blunt", "split", "spike", "chunk", "stalactite")

    # Grayscale pieces are tinted per part: grass stays green, soil brown.
    _TINTS = {
        "top":    [(107, 184, 72), (150, 140, 90), (110, 90, 140), (60, 50, 80)],
        "middle": [(112, 79, 46),  (140, 120, 80), (100, 80, 120), (50, 40, 70)],
        "bottom": [(90, 65, 40),   (120, 100, 70), (85, 70, 110),  (40, 32, 60)],
    }

    def _tinted_piece(self, part, variant, stage):
        """Load a grayscale piece and multiply it with its part colour."""
        key = (part, variant, stage)
        if key in self._modular_cache:
            return self._modular_cache[key]
        path = os.path.join(
            os.path.dirname(self.assets.manifest_path),
            "floating-soil-island",
            part,
            f"island_{part}_{variant}.png",
        )
        if not os.path.exists(path):
            self._modular_cache[key] = None
            return None
        img = Image.open(path).convert("RGBA")
        surf = pygame.image.frombytes(img.tobytes(), img.size, "RGBA")
        color = self._TINTS[part][min(stage, 3)]
        tint = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        tint.fill((*color, 255))
        surf.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        self._modular_cache[key] = surf
        return surf

    def _get_modular_island(self, top_idx, mid_idx, bot_idx, flip, stage):
        """Assemble a full island from the three modular pieces."""
        key = (top_idx, mid_idx, bot_idx, flip, stage)
        if key in self._sprite_cache:
            return self._sprite_cache[key]

        top_surf = self._tinted_piece("top", self._TOP_VARS[top_idx % 6], stage)
        mid_surf = self._tinted_piece("middle", self._MID_VARS[mid_idx % 6], stage)
        bot_surf = self._tinted_piece("bottom", self._BOT_VARS[bot_idx % 6], stage)
        if not top_surf or not mid_surf or not bot_surf:
            return None

        # Crop transparent padding so tiles join without visible seams.
        rects = [s.get_bounding_rect() for s in (top_surf, mid_surf, bot_surf)]
        left = min(r.left for r in rects)
        right = max(r.right for r in rects)
        crop_w = right - left

        # 640x210 (top) + 640x130 (middle) + 640x270 (bottom) = 640x610
        full = pygame.Surface((crop_w, 610), pygame.SRCALPHA)
        full.blit(top_surf, (-left, 0))
        full.blit(mid_surf, (-left, 210))
        full.blit(bot_surf, (-left, 340))
        if flip:
            full = pygame.transform.flip(full, True, False)
        self._sprite_cache[key] = full
        return full

    def draw_platform(
        self,
        surface: pygame.Surface,
        camera,
        x: int,
        y: int,
        w: int,
        h: int,
        ptype: str,
        stage: int = 1,
        sanity: float = 0.0,
        island=None,
    ):
        """Draw a platform as a row of modular floating-soil islands."""
        rx, ry = camera.apply((x, y))
        visual_stage = 0 if sanity >= 75 else 1 if sanity >= 50 else 2 if sanity >= 25 else 3

        if island is None:
            base = int(x) // 100
            island = {"top": base % 6, "middle": base % 6, "bottom": base % 6,
                      "flip": base % 2 == 1}

        # Tile islands along wide platforms instead of stretching one.
        piece_target = 460
        n_pieces = max(1, int(round(w / piece_target)))
        seg_w = w / n_pieces
        visual_offset_y = 45  # grass line inside the 210px top piece

        for i in range(n_pieces):
            flip = island["flip"] ^ (i % 2 == 1)
            sprite = self._get_modular_island(
                island["top"], island["middle"], island["bottom"], flip, visual_stage
            )
            if sprite is None:
                pygame.draw.rect(surface, (90, 80, 70), (rx, ry, w, h))
                return
            sw, sh = sprite.get_size()
            scale = (seg_w * 1.04) / sw  # tiny overlap hides seams
            scaled = pygame.transform.smoothscale(sprite, (int(sw * scale), int(sh * scale)))
            sx = rx + int(i * seg_w) - int((seg_w * 0.04) / 2)
            sy = ry - int(visual_offset_y * scale)
            surface.blit(scaled, (sx, sy))

    # Stylized vector-art palette: flat, slightly dark, desaturated.
    _CAP_COLORS = {
        "grass":  (74, 112, 58),
        "soil":   (96, 70, 48),
        "sand":   (168, 146, 100),
        "gravel": (108, 102, 96),
        "rock":   (88, 84, 90),
        "water":  (52, 108, 162),
    }
    _CAP_EDGE = {
        "grass":  (128, 164, 82),
        "soil":   (140, 104, 72),
        "sand":   (206, 184, 132),
        "gravel": (146, 138, 128),
        "rock":   (126, 122, 130),
    }
    _SOIL_BANDS = ((86, 64, 48), (58, 44, 36))  # near surface, deeper
    _ROCK = (40, 37, 44)
    _OUTLINE = (16, 14, 16)
    _WATER = (44, 88, 132)
    _WATER_EDGE = (96, 148, 184)
    _STAGE_MULT = ((1.0, 1.0, 1.0), (0.92, 0.90, 0.78),
                   (0.80, 0.72, 0.92), (0.55, 0.50, 0.62))

    @classmethod
    def _mul(cls, color, stage, alpha=255):
        mr, mg, mb = cls._STAGE_MULT[min(stage, 3)]
        return (int(color[0] * mr), int(color[1] * mg), int(color[2] * mb), alpha)

    @staticmethod
    def _smooth_surface(ys, ts):
        """Round the quantised steps so hills read as smooth vector curves.

        Deviation from the collision surface is clamped to half a tile.
        """
        out = list(ys)
        for i in range(1, len(ys) - 1):
            avg = (ys[i - 1] + ys[i] * 2 + ys[i + 1]) / 4.0
            out[i] = min(max(avg, ys[i] - ts * 0.5), ys[i] + ts * 0.5)
        return out

    def _build_tile_surface(self, tiles, stage):
        """Render the material map as stylized vector terrain (once)."""
        ts = int(tiles["tile_size"])
        materials = tiles["materials"]
        rows = len(materials[0]) if materials else 0
        ys = self._smooth_surface(tiles["surface_y"], ts)
        top = min(ys)
        n = len(ys)
        height = int(max(ys) - top) + rows * ts
        surf = pygame.Surface((n * ts, height), pygame.SRCALPHA)

        # Surface polyline (column centres) and closed silhouette.
        pts = [(c * ts + ts // 2, ys[c] - top) for c in range(n)]
        bottom = height

        def band(offset, color):
            b = [(x, y + offset) for (x, y) in pts]
            pygame.draw.polygon(surf, color, b + [(n * ts, bottom), (0, bottom)])

        # Layered strips follow the contour: soil near surface, rock below.
        def strip(off_a, off_b, color):
            a = [(x, y + off_a) for (x, y) in pts]
            b = [(x, y + off_b) for (x, y) in reversed(pts)]
            pygame.draw.polygon(surf, color, a + b)

        strip(ts * 4, bottom, self._mul(self._ROCK, stage))
        strip(ts * 1.5, ts * 4, self._mul(self._SOIL_BANDS[1], stage))
        strip(0, ts * 1.5, self._mul(self._SOIL_BANDS[0], stage))

        # Cap strip per material run (grass / sand / rock / water).
        cap_t = ts * 0.55
        run_start = 0
        for c in range(1, n + 1):
            if c < n and materials[c][0] == materials[run_start][0]:
                continue
            mat = materials[run_start][0]
            a, b = run_start, c - 1
            top_pts = [(a * ts, ys[a] - top)]
            top_pts += [(i * ts + ts // 2, ys[i] - top) for i in range(a, b + 1)]
            top_pts += [((b + 1) * ts, ys[b] - top)]
            if mat == "water":
                poly = top_pts + [(x, y + ts) for (x, y) in reversed(top_pts)]
                pygame.draw.polygon(surf, self._mul(self._WATER, stage, 190), poly)
                pygame.draw.lines(surf, self._mul(self._WATER_EDGE, stage),
                                  False, top_pts, 2)
            else:
                poly = top_pts + [(x, y + cap_t) for (x, y) in reversed(top_pts)]
                pygame.draw.polygon(surf, self._mul(self._CAP_COLORS[mat], stage), poly)
                edge = self._CAP_EDGE.get(mat)
                if edge:
                    pygame.draw.lines(surf, self._mul(edge, stage), False, top_pts, 2)
            run_start = c

        # Dark outline along the whole silhouette.
        pygame.draw.lines(surf, self._mul(self._OUTLINE, stage), False, pts, 2)
        return surf, top

    def draw_tiles(self, surface, camera, tiles, sanity: float = 0.0):
        """Draw a RimWorld-style material tile grid (level["tiles"])."""
        stage = 0 if sanity >= 75 else 1 if sanity >= 50 else 2 if sanity >= 25 else 3
        key = (id(tiles), stage)
        if key not in self._tile_cache:
            self._tile_cache[key] = self._build_tile_surface(tiles, stage)
        surf, top = self._tile_cache[key]
        rx, ry = camera.apply((tiles["x0"], top))
        surface.blit(surf, (int(rx), int(ry)))

    def draw_skin_terrain(self, surface, camera, tiles):
        """Draw terrain with v7.1 material skins (tile grid + platform sprites).

        Runs are grouped by surface height AND surface material so moss, stone
        and wood do not overwrite each other. The bright rim sits exactly on
        the collision surface.
        """
        from .materials import MATERIALS, material_tile, tile_skin

        ts = int(tiles["tile_size"])
        surface_y = tiles["surface_y"]
        mats = tiles["materials"]
        x0 = float(tiles["x0"])

        # Build (x, y, w, material) runs from the tile surface.
        runs = []
        start = 0
        for i in range(1, len(surface_y) + 1):
            same = (i < len(surface_y)
                    and surface_y[i] == surface_y[start]
                    and mats[i][0] == mats[start][0])
            if same:
                continue
            runs.append((x0 + start * ts, surface_y[start],
                         (i - start) * ts, mats[start][0]))
            start = i

        tiles_by_material = {}
        depth = len(mats[0]) * ts if mats else ts * 8
        for (rx, ry, rw, mat) in runs:
            rw = int(rw)
            sx, sy = camera.apply((rx, ry))
            if sx > surface.get_width() or sx + rw < 0:
                continue
            material = tile_skin(mat, self.material)
            tile = tiles_by_material.get(material)
            if tile is None:
                tile = material_tile(material, 42)
                tiles_by_material[material] = tile
            area = pygame.Rect(int(sx), int(sy), rw, depth)
            previous = surface.get_clip()
            surface.set_clip(previous.clip(area))
            # World-aligned tiling keeps the pattern continuous across steps.
            phase_x = int(rx) % 128
            phase_y = int(ry) % 96
            for tx in range(int(sx) - phase_x, int(sx) + rw + 128, 128):
                for ty in range(int(sy) - phase_y, int(sy) + depth + 96, 96):
                    surface.blit(tile, (tx, ty))
            surface.set_clip(previous)
            base, _face, edge = MATERIALS[material]
            pygame.draw.rect(surface, base, (int(sx), int(sy), rw, 5))
            pygame.draw.line(surface, edge, (int(sx), int(sy)),
                             (int(sx) + rw - 1, int(sy)), 2)

    def draw_world_terrain(self, surface, camera, tiles):
        """Draw the ported v7.1 island terrain from the worldgen tile surface.

        Wide runs use the authored floating-soil floor strip, narrow steps use
        the hanging ledge sprites. The strip is scaled by 4/3 because the v7.1
        stage is 960x540 while the v7 canvas is 1280x720.
        """
        from .world import islands

        strip_w, strip_h = 469, 197  # authored 352x148 at 960x540, scaled 4/3
        if islands.floor_sprite(False, (strip_w, strip_h)) is None:
            # Cairo pack missing: keep the material-tile skin as the fallback.
            return self.draw_skin_terrain(surface, camera, tiles)

        ts = int(tiles["tile_size"])
        surface_y = tiles["surface_y"]
        mats = tiles["materials"]
        x0 = float(tiles["x0"])

        runs = []
        start = 0
        for i in range(1, len(surface_y) + 1):
            if i < len(surface_y) and surface_y[i] == surface_y[start]:
                continue
            top = mats[start][0] if mats else ""
            runs.append((x0 + start * ts, surface_y[start], (i - start) * ts, top))
            start = i

        for (rx, ry, rw, top) in runs:
            rw = int(rw)
            sx, sy = camera.apply((rx, ry))
            if sx > surface.get_width() or sx + rw < 0:
                continue
            if rw >= strip_w:
                art = islands.floor_sprite(False, (strip_w, strip_h))
                if art is None:
                    continue
                area = pygame.Rect(int(sx), int(sy), rw, strip_h)
                previous = surface.get_clip()
                surface.set_clip(previous.clip(area))
                pygame.draw.rect(surface, islands.ROCK, area)
                stride = art.get_width()
                first = max(0, -int(sx) // stride)
                for cell, col in enumerate(range(int(sx) + first * stride,
                                                 int(sx) + rw, stride), first):
                    strip = islands.floor_sprite(bool(cell % 2), (strip_w, strip_h))
                    if strip is not None:
                        surface.blit(strip, (col, int(sy)),
                                     (0, 0, min(stride, int(sx) + rw - col), strip_h))
                surface.set_clip(previous)
            else:
                art = islands.ledge_sprite(rw, ts, int(rx) // 80 % 2)
                if art is None:
                    continue
                pygame.draw.rect(surface, islands.ROCK,
                                 (int(sx), int(sy), rw, ts))
                surface.blit(art, (int(sx), int(sy)))
            pygame.draw.line(surface, islands.RIM, (int(sx), int(sy)),
                             (int(sx) + rw - 1, int(sy)), 3)
            if top == "water":
                # v7.1's island pack has no water skin; keep the v7 cue readable.
                pygame.draw.rect(surface, (52, 108, 162), (int(sx), int(sy), rw, 14))
                pygame.draw.line(surface, (120, 190, 230), (int(sx), int(sy)),
                                 (int(sx) + rw - 1, int(sy)), 2)

    def draw_floating_island(
        self,
        surface: pygame.Surface,
        camera,
        x: int,
        y: int,
        variant: str = "medium",
        stage: int = 0,
    ):
        """Draw a decorative floating island (background element)."""
        rx, ry = camera.apply((x, y))
        base = (int(x) + int(y)) // 200
        sprite = self._get_modular_island(base % 6, base % 6, base % 6, base % 2 == 1, stage)
        if sprite:
            sw, sh = sprite.get_size()
            scale = 0.4
            scaled = pygame.transform.smoothscale(sprite, (int(sw * scale), int(sh * scale)))
            surface.blit(scaled, (rx - int(sw * scale) // 2, ry - int(sh * scale) // 2))

    def draw_broken_edge(
        self,
        surface: pygame.Surface,
        camera,
        x: int,
        y: int,
        variant: str = "left",
        stage: int = 0,
    ):
        """Draw a broken edge piece."""
        asset_id = "l2_terrain_broken_edge"
        sprite = self._get_sprite(asset_id, variant, stage)
        if sprite:
            rx, ry = camera.apply((x, y))
            surface.blit(sprite, (rx, ry))

    def draw_jagged_rock(
        self,
        surface: pygame.Surface,
        camera,
        x: int,
        y: int,
        variant: str = "shape_a",
        stage: int = 0,
    ):
        """Draw a jagged rock obstacle."""
        asset_id = "l2_terrain_jagged_rock"
        sprite = self._get_sprite(asset_id, variant, stage)
        if sprite:
            rx, ry = camera.apply((x, y))
            sw, sh = sprite.get_size()
            surface.blit(sprite, (rx - sw // 2, ry - sh))

    def draw_suspended_pebble(
        self,
        surface: pygame.Surface,
        camera,
        x: int,
        y: int,
        variant: str = "pebble_1",
        stage: int = 0,
    ):
        """Draw a small suspended pebble (stepping stone)."""
        asset_id = "l2_terrain_suspended_pebble"
        sprite = self._get_sprite(asset_id, variant, stage)
        if sprite:
            rx, ry = camera.apply((x, y))
            surface.blit(sprite, (rx, ry))

    def draw_hanging_cliff(
        self,
        surface: pygame.Surface,
        camera,
        x: int,
        y: int,
        variant: str = "left",
        stage: int = 0,
    ):
        """Draw a hanging cliff wall piece."""
        asset_id = "l2_terrain_hanging_cliff"
        sprite = self._get_sprite(asset_id, variant, stage)
        if sprite:
            rx, ry = camera.apply((x, y))
            surface.blit(sprite, (rx, ry - sprite.get_height()))

    def draw_cracked_ground(
        self,
        surface: pygame.Surface,
        camera,
        x: int,
        y: int,
        w: int,
        stage: int = 0,
    ):
        """Draw tileable cracked ground."""
        asset_id = "l2_terrain_cracked_ground"
        variants = self.assets.get_variants(asset_id)
        if not variants:
            return
        sw = 32  # tile width from manifest
        tiles_x = max(1, (w + sw - 1) // sw)
        for i in range(tiles_x):
            variant = self.rng.choice(variants)
            sprite = self._get_sprite(asset_id, variant, stage)
            if sprite:
                rx, ry = camera.apply((x + i * sw, y))
                surface.blit(sprite, (rx, ry - sprite.get_height()))


def create_terrain_renderer(rng_seed: int = 42) -> TerrainRenderer:
    """Factory to create a TerrainRenderer with default paths."""
    base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    manifest_path = os.path.join(base, "assets", "layer-2", "manifest.json")
    export_root = os.path.join(base, "assets", "layer-2", "export")

    assets = TerrainAssets(manifest_path, export_root)
    return TerrainRenderer(assets, rng_seed)