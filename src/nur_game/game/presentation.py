"""Rendering of the v4 world plus the warm-paper menu, journal and ending."""

from __future__ import annotations

import math

import pygame

from .. import config
from ..continuum import REGIONS
from ..obstacle import ObstacleManager
from ..puzzle import PuzzleManager
from .ui import UIMixin


class PresentationMixin(UIMixin):
    def draw(self):
        screen = self.canvas
        px, py = self._player_xy()
        self.art.draw_background(screen, self.camera, self.room, self.visual_time, player_x=px)
        if self.world.quest:
            self.world.quest.draw_space(screen, self.camera, (px, py))
        self.art.draw_world_terrain(screen, self.world, self.camera, self.lantern.illumination)
        for trap in self.world.hazards.machines:
            if abs(trap.x - px) < 245 and self.lantern.charge > 0:
                from ..hazards import KINDS
                hint = ("Tombol merah menjatuhkan besi", "Duri mematikan", "Tunggu semburan berhenti",
                        "Kawat merah menjatuhkan balok", "Tunggu ayunan lewat")[trap.kind]
                self._text(KINDS[trap.kind] + " · " + hint, 480, 187, 16, (245, 185, 142), center=True)
        for r in REGIONS:
            x = r.refuge[0] - self.camera
            if -100 < x < config.SIZE[0] + 100:
                self.art.draw_refuge(screen, x, r.index in self.refuges.visited)
                if math.dist((px, py), r.refuge) < 75:
                    self._text("E · STASIUN SUMBU", max(115, x), 355, 14, config.WAX, center=True)
            if r.index < len(REGIONS) - 1 and r.index not in self.refuges.threads:
                tx = r.start + r.source.level.width + 365 - self.camera
                if -30 < tx < config.SIZE[0] + 30:
                    pygame.draw.lines(screen, (239, 168, 145), False,
                                      [(tx - 9, 296), (tx + 8, 301), (tx - 7, 310), (tx + 9, 319)], 4)
                    if abs(px - self.camera - tx) < 45 and abs(py - 328) < 42:
                        self._text("E · PITA", tx, 269, 14, config.WAX, center=True)
        self.threats.draw(screen, self.camera, self.lantern)
        self.phantoms.draw(screen, self.camera)
        if self.boss and self.room == config.BOSS_ARENA_ROOM:
            self.boss.draw(screen, self.camera, self.lantern.illumination)
        if self.world.quest:
            self.world.quest.draw(screen, self.camera, self.fonts[14], self.visual_time,
                                  (px, py), self.world.phantom_shapes)
        self.art.draw_player(screen, (px, py), self.camera, self.lantern.illumination,
                             self.world.facing, self.visual_time, self.world.player.velocity,
                             self.world.grounded, self.player_animation,
                             carried=self.lantern.carried)
        # Procedural obstacles (port from v6).
        if self.obstacle_manager is not None:
            self.obstacle_manager.draw(screen, self.camera)
        # Procedural puzzles (port from v6).
        if self.puzzle_manager is not None:
            self.puzzle_manager.draw(screen, self.camera)
        puzzle = self.region_puzzle.get(self.room) if hasattr(self, 'region_puzzle') else None
        if puzzle is not None:
            gx = REGIONS[self.room].start + 420 - self.camera
            colour = (120, 200, 160) if puzzle.solved else (200, 160, 120)
            pygame.draw.rect(screen, colour, (round(gx) - 14, 388, 28, 72), border_radius=4)
            pygame.draw.rect(screen, (40, 50, 60), (round(gx) - 10, 392, 20, 64), border_radius=3)
            if not puzzle.solved:
                self._text("E · PUZZLE", round(gx), 378, 12, (230, 200, 150), center=True)
        if self.planted:
            x, y = self.planted[0] - self.camera, self.planted[1]
            pygame.draw.rect(screen, (233, 184, 104), (x - 6, y + 8, 13, 18), border_radius=3)
        self.art.draw_foreground(screen, self.camera, self.room,
                                 (px - self.camera, py), self.visual_time)
        origin = self.light_origin
        self.art.grade(screen, (origin[0] - self.camera, origin[1]),
                       self.lantern, self.visual_time)
        self.hallucination_visuals.apply(screen, self.sanity.current_sanity,
                                         self.sanity.max_sanity, self.visual_time)
        if self.state == 'playing':
            self._draw_hud()
        if self.notice_timer and self.state == 'playing':
            self._caption(self.notice, 109, 16, min(255, round(self.notice_timer * 150)))
        if self.world.dead and self.state in ('playing', 'paused', 'pause_settings'):
            self._caption(self.world.death_reason, 250, 21, 255)
        if self.lantern.charge <= 0 and self.state == 'playing':
            self._caption("CAHAYA PADAM\nE · kembali ke stasiun sumbu terakhir", 96, 21, 255)
        if self.boss and self.room == 28 and self.state == 'playing' and self.lantern.charge > 0:
            if self.boss.phase == 1:
                self._caption("NUR · DALAM HATI: " + self.boss.line, 213, 18, 255)
                self._text(f"Dekati gaung · tahan E untuk meminta ditemani ({self.boss.name_presses}/3)",
                           480, 294, 16, config.WAX, center=True)
            elif self.boss.phase == 0:
                self._text(f"Dekati tiga benda yang masih berpendar · {sum(e['taken'] for e in self.boss.echoes)}/3",
                           480, 181, 16, config.WAX, center=True)
        if self.state == 'journal':
            self._draw_journal()
        elif self.state == 'menu':
            self._draw_menu()
        elif self.state == 'difficulty':
            self._draw_difficulty()
        elif self.state == 'settings':
            self._draw_settings()
        elif self.state in ('paused', 'pause_settings'):
            self._draw_pause()
        elif self.state == 'ending':
            self._draw_ending()
        return screen

    def _draw_ending(self):
        # No NPC figures: the ending shows the player and its surviving flame.
        self.art.draw_background(self.canvas, self.camera, 28, self.visual_time)
        pygame.draw.rect(self.canvas, (95, 109, 115), (0, 446, 960, 94))
        self.art.draw_refuge(self.canvas, 560, True)
        self.art.draw_player(self.canvas, (475, 425), 0, 1, 1, self.visual_time,
                             animation=self.player_animation)
        pages = (
            ("PULANG BUKAN SEBUAH NAMA", "Mesin di belakang masih berbunyi.\nDi sini, kau bisa berhenti."),
            ("JEJAK YANG TERTINGGAL", f"{len(self.refuges.visited)} stasiun sumbu menjadi tanda pulang.\n{len(self.refuges.delivered)} pita ditinggalkan di sepanjang jalan."),
            ("CAHAYA YANG DIRAWAT", "Ingatan tidak pulih karena satu perjalanan.\nTetapi bara kecil ini belum padam."),
            ("SATU LANGKAH LAGI", "Besok mungkin jalan ini tampak asing lagi.\nHari ini, kau sampai."),
        )
        title, text = pages[min(self.cutscene_index, 3)]
        self._caption(title, 90, 26, 255)
        self._caption(text, 170, 21, 255)
        self._text("ENTER mulai lagi · ESC keluar", 480, 499, 16, (248, 216, 177), center=True)
