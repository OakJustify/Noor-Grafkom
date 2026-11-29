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

    # Flat colours per material; stage 1-3 desaturate toward the void palette.
    _MATERIAL_COLORS = {
        "grass":  (96, 152, 64),
        "soil":   (112, 80, 50),
        "sand":   (198, 180, 122),
        "gravel": (132, 124, 112),
        "rock":   (88, 84, 90),
        "water":  (52, 108, 162),
    }
    _GRASS_TOP = (128, 184, 84)
    _STAGE_MULT = ((1.0, 1.0, 1.0), (0.92, 0.90, 0.78),
                   (0.80, 0.72, 0.92), (0.55, 0.50, 0.62))

    def _build_tile_surface(self, tiles, stage):
        """Render the whole material map once into an offscreen surface."""
        ts = int(tiles["tile_size"])
        surface_y = tiles["surface_y"]
        materials = tiles["materials"]
        rows = len(materials[0]) if materials else 0
        top = min(surface_y)
        height = int(max(surface_y) - top) + rows * ts
        surf = pygame.Surface((len(surface_y) * ts, height), pygame.SRCALPHA)
        mr, mg, mb = self._STAGE_MULT[min(stage, 3)]

        for col, sy in enumerate(surface_y):
            base_y = int(sy - top)
            for row in range(rows):
                mat = materials[col][row]
                r, g, b = self._MATERIAL_COLORS.get(mat, (90, 80, 70))
                # Deterministic per-tile brightness noise.
                v = ((col * 73856093 ^ row * 19349663) & 7) - 3
                color = (
                    max(0, min(255, int(r * mr) + v * 3)),
                    max(0, min(255, int(g * mg) + v * 3)),
                    max(0, min(255, int(b * mb) + v * 3)),
                )
                alpha = 210 if mat == "water" else 255
                pygame.draw.rect(surf, (*color, alpha),
                                 (col * ts, base_y + row * ts, ts, ts))
            if materials[col][0] == "grass":
                pygame.draw.rect(surf, (*self._GRASS_TOP, 255),
                                 (col * ts, base_y, ts, max(2, ts // 4)))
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