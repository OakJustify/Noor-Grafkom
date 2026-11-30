"""Title scene (themed with the ported Noor UI primitives)."""

import pygame

import noor.config as C
from noor.gfx.ui import (
    ChromeMixin, IconMixin, InkMixin, TextureMixin,
    CREAM, CREAM_SOFT, EDGE, GOLD, NIGHT, PAPER, SLATE,
    ambient_motion_default,
)


class TitleScene(InkMixin, ChromeMixin, IconMixin, TextureMixin):
    def __init__(self, game):
        self.game = game
        self.game.audio.fade_out()
        self.game.audio.cue("music:L0")
        self.state = "menu"
        self.menu_index = 0
        self.menu_hover = None
        self.menu_press = None
        self.ambient_motion = ambient_motion_default()
        self.persist = True
        self.motion_time = 0.0
        self.visual_time = 0.0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                from noor.scenes.gameplay import GameplayScene
                self.game.scenes.replace(GameplayScene(self.game, "procedural"))
            elif event.key == pygame.K_ESCAPE:
                self.game.running = False

    def update(self, dt):
        self.game.audio.update(dt)
        self.visual_time += dt
        self.motion_time += dt

    def draw(self, surface):
        self.canvas = surface
        # paper backdrop tiled
        tile = self._ui_paper_tile()
        for x in range(0, C.SCREEN_W, tile.get_width()):
            for y in range(0, C.SCREEN_H, tile.get_height()):
                surface.blit(tile, (x, y))
        grain = self._ui_grain()
        for x in range(0, C.SCREEN_W, grain.get_width()):
            for y in range(0, C.SCREEN_H, grain.get_height()):
                surface.blit(grain, (x, y))

        # title block
        self._ui_text("NOOR", C.SCREEN_W // 2, 150, 96, CREAM, center=True, title=True, spacing=8)
        self._ui_text("The Long Way Home", C.SCREEN_W // 2, 260, 22, CREAM_SOFT, center=True)

        panel = pygame.Rect(C.SCREEN_W // 2 - 180, 360, 360, 150)
        self._ui_blit_shadow(panel)
        self._ui_panel(panel, NIGHT, EDGE)
        self._ui_text("Mulai perjalanan", panel.centerx, panel.y + 26, 26, GOLD, center=True, title=True)
        self._ui_divider(panel.x + 40, panel.y + 62, panel.w - 80)
        self._ui_text("ENTER / SPACE  ·  mulai", panel.centerx, panel.y + 78, 16, CREAM_SOFT, center=True)
        self._ui_text("ESC  ·  keluar", panel.centerx, panel.y + 102, 16, CREAM_SOFT, center=True)

        self._ui_icon("lantern", 90, C.SCREEN_H - 90, 40, GOLD)
        self._ui_text("v7", C.SCREEN_W - 60, C.SCREEN_H - 40, 14, CREAM_SOFT)