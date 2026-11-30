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
            elif event.key == pygame.K_e:
                from noor.scenes.gameplay import GameplayScene
                self.game.scenes.replace(GameplayScene(self.game, "exploration"))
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

        # Main menu panel
        panel1 = pygame.Rect(C.SCREEN_W // 2 - 180, 320, 360, 120)
        self._ui_blit_shadow(panel1)
        self._ui_panel(panel1, NIGHT, EDGE)
        self._ui_text("Mode Normal", panel1.centerx, panel1.y + 26, 26, GOLD, center=True, title=True)
        self._ui_divider(panel1.x + 40, panel1.y + 62, panel1.w - 80)
        self._ui_text("ENTER / SPACE  ·  mulai", panel1.centerx, panel1.y + 78, 16, CREAM_SOFT, center=True)
        
        # Exploration mode panel
        panel2 = pygame.Rect(C.SCREEN_W // 2 - 180, 460, 360, 120)
        self._ui_blit_shadow(panel2)
        self._ui_panel(panel2, NIGHT, EDGE)
        self._ui_text("Mode Eksplorasi", panel2.centerx, panel2.y + 26, 26, GOLD, center=True, title=True)
        self._ui_divider(panel2.x + 40, panel2.y + 62, panel2.w - 80)
        self._ui_text("E  ·  15+ menit eksplorasi", panel2.centerx, panel2.y + 78, 16, CREAM_SOFT, center=True)
        
        # Instructions panel
        panel3 = pygame.Rect(C.SCREEN_W // 2 - 180, 600, 360, 80)
        self._ui_blit_shadow(panel3)
        self._ui_panel(panel3, NIGHT, EDGE)
        self._ui_text("ESC  ·  keluar", panel3.centerx, panel3.y + 26, 16, CREAM_SOFT, center=True)
        self._ui_text("Mode Eksplorasi: Map besar dengan 100+ fragmen", panel3.centerx, panel3.y + 52, 14, CREAM_SOFT, center=True)

        self._ui_icon("lantern", 90, C.SCREEN_H - 90, 40, GOLD)
        self._ui_text("v7", C.SCREEN_W - 60, C.SCREEN_H - 40, 14, CREAM_SOFT)