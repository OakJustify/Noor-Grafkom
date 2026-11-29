"""v4 continuous controller: construction, input, simulation and progression."""

from __future__ import annotations

import math
from dataclasses import replace
from typing import cast

import pygame

from .. import config
from ..art import islands
from ..baseline_game import EVENT_SOUNDS
from ..baseline_game import Game as PrototypeGame
from ..continuum import REGIONS, WORLD_WIDTH, ContinuousWorld, region_at
from ..encounters import EncounterDirector
from ..engine import DT
from ..light import LivingLantern
from ..memory_puzzle import MemoryPuzzle, near_station
from ..physics import NurInput

from ..refuges import INWARD, RefugeBook
from ..sanity.core import SanityManager
from ..sanity.effects import HallucinationAudio, HallucinationVisuals
from ..sanity.phantoms import PhantomDirector
from ..soundscape import Soundscape
from ..story import FRAGMENTS
from ..vistas import Vistas
from ..wisp import WispAnimation
from .debug import DebugMode, PuzzleWaypoint
from .finale import LocalFinale
from .persistence import PersistenceMixin
from .presentation import PresentationMixin
from .ui import layout
from .ui.motion import ambient_motion_default


START_HINT = "A/D jalan · Space lompat · E rawat sumbu. Lis terang menandai pijakan."
_INTERACT_KEYS = (pygame.K_e, pygame.K_LCTRL)
_DEBUG_ACTION_KEYS = (*_INTERACT_KEYS, pygame.K_q)


class Game(PersistenceMixin, PresentationMixin, PrototypeGame):
    def __init__(self, room: int = 0, seed: int = config.SEED, start: bool = True,
                 muted: bool = False, persist: bool = True, *, debug: bool = False) -> None:
        self.debug_mode = DebugMode() if debug else None
        self._debug_pressed_keys: set[int] = set()
        self._debug_blocked_keys: set[int] = set()
        if not pygame.get_init():
            pygame.mixer.pre_init(22050,-16,2,512)
        self.refuges=RefugeBook()
        self.planted=None
        self.interaction_held=False
        self.phase_held=False
        self.last_refuge=0
        self.inward_timer=16.
        self.transitions=0
        self.legacy_puzzle_progress = {}
        super().__init__(room, seed, start, muted, persist=persist and not debug)
        self.audio.close()
        self.audio=Soundscape(enabled=not self.muted)
        self.art=Vistas(config.SIZE,seed=self.seed)
        self.lantern=LivingLantern()
        self.sanity=SanityManager()
        self.phantoms=PhantomDirector(seed=self.seed)
        self.hallucination_visuals=HallucinationVisuals(seed=self.seed)
        self.hallucination_audio=HallucinationAudio()
        self.camera=max(0,self.world.player.position.x-config.SIZE[0]*.30)
        self.last_refuge=self.room
        self.menu_index=0
        self.menu_hover: tuple[str, int] | None = None
        self.menu_press: tuple[str, int] | None = None
        self.memory_puzzle: MemoryPuzzle | None = None
        self._menu_cursor = pygame.SYSTEM_CURSOR_ARROW
        self.preview_index = 0
        self.ambient_motion = ambient_motion_default()
        self.ambient_time = 0.0
        self._difficulty_then_start=False
        self.difficulty="medium"
        self.difficulty_factor=1.0
        self._apply_difficulty()
        if self.state=='playing':
            self._say(START_HINT, 8)

    def _init_puzzle_manager(self):
        # ContinuousWorld owns the live hazards and quests, not the room overlay.
        self.puzzle_manager = None

    def _build_world(self,room):
        world=ContinuousWorld(room,self.quest_progress)
        world.stamina=self.stamina
        q=world.quest
        if q and q.stage:
            n=q.plan.nodes[q.plan.order[q.stage-1]]
            world.player.position=(n.x,n.y)
        return world

    def _build_threats(self,room):
        return EncounterDirector()

    def _build_boss(self,room):
        return LocalFinale(self.seed+17*room)

    def start(self,room=None,seed=None):
        self.legacy_puzzle_progress = {}
        self.memory_puzzle = None
        super().start(room,seed)
        self.lantern=LivingLantern()
        self._apply_difficulty()
        self.refuges=RefugeBook()
        self.sanity=SanityManager()
        self.phantoms=PhantomDirector(seed=self.seed)
        self.hallucination_visuals=HallucinationVisuals(seed=self.seed)
        self.hallucination_audio=HallucinationAudio()
        self.planted=None
        self.last_refuge=self.room
        self.camera=max(0,self.world.player.position.x-config.SIZE[0]*.30)
        self.transitions=0
        self.interaction_held=self.plant_held=self.free_shift_held=False
        self.phase_held=False
        self.inward_timer=16.
        if self.room == 0:
            self._say(START_HINT, 8)
        self._save()

    def _apply_difficulty(self):
        factors={"easy":0.7,"medium":1.0,"hard":1.4}
        self.difficulty_factor=factors.get(self.difficulty,1.0)
        if hasattr(self,'lantern') and isinstance(self.lantern,LivingLantern):
            self.lantern.difficulty_multiplier=self.difficulty_factor
        if hasattr(self,'stamina'):
            self.stamina.drain_scale=self.difficulty_factor

    def _menu_rects(self):
        return layout.menu_rects(self.state)

    def _toggle_mute(self):
        self.muted=not self.muted
        if hasattr(self,'audio'):
            self.audio.set_muted(self.muted)

    @property
    def motion_time(self):
        return self.ambient_time if self.ambient_motion else None

    def _toggle_motion(self):
        self.ambient_motion = not self.ambient_motion

    def _menu_hit(self, pos):
        point = layout.canvas_position(pos, self.display.get_size())
        if point is None:
            return None
        for i, rect in enumerate(self._menu_rects()):
            if rect.collidepoint(point):
                return i
        return None

    def _menu_enabled(self, index):
        if self.state == "memory":
            if index == layout.MEMORY_LEAVE:
                return True
            if self.memory_puzzle is None:
                return False
            return (self.memory_puzzle.phase == "retry" if index == layout.MEMORY_REPLAY
                    else 0 <= index < layout.MEMORY_REPLAY and self.memory_puzzle.phase == "input")
        if self.state == "menu" and index == 1:
            return config.SAVE_PATH.is_file()
        if self.state == "menu" and index == layout.PREVIEW_INDEX:
            return len(islands.available_islets()) > 1
        if self.state == "journal" and index == 0:
            return self.journal_page > 0
        if self.state == "journal" and index == 1:
            return self.journal_page + 1 < self._journal_pages()
        return True

    def _update_menu_hover(self, index):
        self.menu_hover = None if index is None else (self.state, index)
        cursor = pygame.SYSTEM_CURSOR_ARROW
        if index is not None:
            cursor = pygame.SYSTEM_CURSOR_HAND if self._menu_enabled(index) else pygame.SYSTEM_CURSOR_NO
        if cursor != self._menu_cursor:
            try:
                pygame.mouse.set_cursor(cursor)
            except pygame.error:  # Some drivers, including SDL dummy, provide no system cursor.
                pass
            self._menu_cursor = cursor

    def _continue_checkpoint(self):
        if not config.SAVE_PATH.is_file():
            self._say("Belum ada checkpoint. Mulai perjalanan untuk membuatnya.", 6)
        elif not self.load_save():
            self._say("Checkpoint tidak bisa dibuka. File tidak diubah.", 6)

    def _journal_pages(self):
        return max(1, (len(self.journal) + 1) // 2)

    def _turn_journal(self, delta):
        self.journal_page = max(0, min(self._journal_pages() - 1, self.journal_page + delta))
        if not self._menu_enabled(self.menu_index):
            self.menu_index = 2

    def _activate_menu(self):
        """Run the highlighted row. Keyboard and mouse share this path."""
        index=self.menu_index
        self._update_menu_hover(None)
        if not self._menu_enabled(index):
            return
        if self.state=="menu":
            if index==0:
                self._difficulty_then_start=True
                self.state="difficulty"
                self.menu_index={"easy":0,"medium":1,"hard":2}.get(self.difficulty,1)
            elif index==1:
                self._continue_checkpoint()
            elif index==2:
                self._difficulty_then_start=False
                self.state="difficulty"
                self.menu_index={"easy":0,"medium":1,"hard":2}.get(self.difficulty,1)
            elif index==3:
                self.state="settings"; self.menu_index=0
            elif index==4:
                self.running=False
            elif index == layout.PREVIEW_INDEX:
                self.preview_index = (self.preview_index + 1) % len(islands.available_islets())
        elif self.state == "playing":
            self._toggle_motion()
        elif self.state=="difficulty":
            self.difficulty=("easy","medium","hard")[min(index,2)]
            self._apply_difficulty()
            if self._difficulty_then_start:
                self._difficulty_then_start=False
                self.start(0)
            else:
                self.state="menu"; self.menu_index=2
        elif self.state in ("settings", "pause_settings"):
            if index == 0:
                self._toggle_mute()
            elif index == 1:
                self._toggle_motion()
            else:
                self.state, self.menu_index = ("paused", 1) if self.state == "pause_settings" else ("menu", 3)
        elif self.state=="paused":
            if index==0:
                self.state="playing"
            elif index==1:
                self.state="pause_settings"; self.menu_index=0
            elif index==2:
                self.restart_room()
            else:
                self.state="menu"; self.menu_index=0; self._save(); self.notice_timer=0
        elif self.state == "journal":
            if index == 2:
                self.state = "playing"
            else:
                self._turn_journal(-1 if index == 0 else 1)
        elif self.state == "memory":
            puzzle = self.memory_puzzle
            if index == layout.MEMORY_LEAVE:
                self.state, self.menu_index = "playing", 0
                self.memory_puzzle = None
                self.pending_action = self.pending_shift = False
            elif puzzle is not None:
                if index == layout.MEMORY_REPLAY:
                    puzzle.replay()
                else:
                    puzzle.choose(index)
                if puzzle.phase == "retry":
                    self.menu_index = layout.MEMORY_REPLAY
                elif puzzle.phase != "input":
                    self.menu_index = layout.MEMORY_LEAVE
                if puzzle.phase == "won":
                    self.journal["Papan Ingatan"] = f"Empat kotak, {puzzle.round_total} ronde. Urutannya berhasil diingat."

    def _remember_quest(self):
        self.quest_progress=self.world.progress()

    def _clear_debug_actions(self) -> None:
        self.pending_action = self.pending_shift = False
        self.interaction_held = self.phase_held = False
        if self.world.quest is not None:
            self.world.quest.pressed = False

    def teleport_to_puzzle(self, waypoint: PuzzleWaypoint) -> bool:
        if self.debug_mode is None or self.state != "playing":
            return False
        if not self.world.try_teleport_player(waypoint.position):
            return False

        self.room = self.world.chapter
        x = self.world.player.position.x
        width = config.SIZE[0]
        self.camera = max(0, min(WORLD_WIDTH - width, x - width * 0.42))
        self._clear_debug_actions()
        self.plant_held = self.free_shift_held = False
        self.lantern.focus = False
        self.accumulator = self.death_timer = self.notice_timer = 0.0
        self.world.dead = False
        self.world.death_reason = ""
        if self.sanity.current_sanity > 0:
            # Refuge care can restore sanity after exhaustion latched death.
            self.sanity.dead = False
        self.world.drain_events()
        self.player_animation = WispAnimation()
        self.on_teleport_to_puzzle(waypoint)
        return True

    def on_teleport_to_puzzle(self, waypoint: PuzzleWaypoint) -> None:
        """Optional setup hook after a successful debug arrival."""

    def restart_room(self,keep_boss=False):
        # Retry is an intentional checkpoint move inside the SAME physics world.
        r=REGIONS[self.last_refuge]
        self.world._release()
        self.world.player.position=r.refuge
        self.world.player.velocity=(0,0)
        self.world.hazards.reset_near(r.refuge[0])
        self.world.space.reindex_shapes_for_body(self.world.player)
        self.world.dead=False
        self.world.death_reason=""
        self.sanity.reset()
        self.phantoms.clear()
        self.world.grounded=False
        self.world.support=None
        self.world.gliding=self.world.sprinting=False
        self.world.jump_buffer=self.world.coyote=0
        self.death_timer=0
        self.state='playing'
        self.room=r.index
        self.world.chapter=self.room
        self.world.quest=self.world.quests.get(self.room)
        self.player_animation=WispAnimation()
        self.planted=None
        self.lantern.carried=True
        self.lantern.focus=False
        self.pending_action=self.pending_shift=False
        self.interaction_held=self.plant_held=self.free_shift_held=False
        self.phase_held=False
        self.accumulator=0
        self.camera=max(0,r.refuge[0]-config.SIZE[0]*.42)

    def _control(self) -> NurInput:
        pending_action = self.pending_action
        control = cast(NurInput, super()._control())
        keys = pygame.key.get_pressed()
        focus = bool(keys[pygame.K_f])
        if self.debug_mode is not None:
            self._debug_pressed_keys = {key for key in _DEBUG_ACTION_KEYS if keys[key]}
            self._debug_blocked_keys.intersection_update(self._debug_pressed_keys)
        blocked = self._debug_blocked_keys
        if not blocked:
            return replace(control, focus=focus)
        grab = any(keys[key] and key not in blocked for key in _INTERACT_KEYS)
        return replace(control, focus=focus, grab=grab, action=pending_action or grab,
                       shift=control.shift and pygame.K_q not in blocked)

    def event(self,event):
        if event.type==pygame.QUIT:
            self._save(); self.running=False; return
        if event.type in (pygame.WINDOWLEAVE, pygame.WINDOWFOCUSLOST):
            self.menu_press = None
            self._update_menu_hover(None)
            if event.type == pygame.WINDOWFOCUSLOST:
                self._debug_pressed_keys.clear()
                self._debug_blocked_keys.clear()
            return
        debug = self.debug_mode
        if (debug is not None and event.type in (pygame.KEYDOWN, pygame.KEYUP)
                and event.key in _DEBUG_ACTION_KEYS):
            if event.type == pygame.KEYDOWN:
                self._debug_pressed_keys.add(event.key)
            else:
                self._debug_pressed_keys.discard(event.key)
                self._debug_blocked_keys.discard(event.key)
        if self.state == "playing" and debug is not None:
            was_open = debug.is_open
            if event.type == pygame.KEYDOWN and debug.handle_key(event.key, self.teleport_to_puzzle):
                if was_open and not debug.is_open:
                    # SDL's polled state already includes later events in this batch.
                    self._debug_blocked_keys = self._debug_pressed_keys.copy()
                if event.key == pygame.K_F1:
                    self._clear_debug_actions()
                    self.menu_press = None
                    self._update_menu_hover(None)
                return
            if debug.is_open or (event.type == pygame.KEYDOWN and event.key in self._debug_blocked_keys):
                return
        if event.type==pygame.MOUSEMOTION:
            self._update_menu_hover(self._menu_hit(event.pos)); return
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP) and event.button == 1:
            index = self._menu_hit(event.pos)
            self._update_menu_hover(index)
            control = (self.state, index) if index is not None and self._menu_enabled(index) else None
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.menu_press = control
            else:
                pressed, self.menu_press = self.menu_press, None
                if control is not None and control == pressed:
                    self.menu_index = control[1]
                    self._activate_menu()
            return
        if event.type!=pygame.KEYDOWN:
            super().event(event); return
        key=event.key
        self.menu_press = None
        self._update_menu_hover(None)
        # Global mute.
        if key==pygame.K_m:
            self._toggle_mute(); return
        if key == pygame.K_v:
            self._toggle_motion(); return
        # Every menu-like screen shares navigation, activation and escape.
        if self.state == "journal":
            if key in (pygame.K_ESCAPE, pygame.K_j):
                self.state = "playing"; return
            if key in (pygame.K_RIGHT, pygame.K_PAGEDOWN, pygame.K_LEFT, pygame.K_PAGEUP):
                self._turn_journal(1 if key in (pygame.K_RIGHT, pygame.K_PAGEDOWN) else -1)
                return
        if self.state in ("menu", "difficulty", "settings", "paused", "pause_settings", "journal", "memory"):
            if self.state == "memory" and pygame.K_1 <= key <= pygame.K_4:
                index = key - pygame.K_1
                if self._menu_enabled(index):
                    self.menu_index = index
                    self._activate_menu()
                return
            if self.state=="menu" and key==pygame.K_c:
                self._continue_checkpoint()
                return
            count = len(self._menu_rects())
            if key in (pygame.K_UP, pygame.K_LEFT, pygame.K_DOWN, pygame.K_RIGHT, pygame.K_TAB):
                back = key in (pygame.K_UP, pygame.K_LEFT) or (
                    key == pygame.K_TAB and getattr(event, "mod", 0) & pygame.KMOD_SHIFT)
                for _ in range(count):
                    self.menu_index = (self.menu_index + (-1 if back else 1)) % count
                    if self._menu_enabled(self.menu_index):
                        break
                return
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self._activate_menu(); return
            if key==pygame.K_ESCAPE:
                if self.state=="menu":
                    self.running=False
                elif self.state=="difficulty":
                    self.menu_index=0 if self._difficulty_then_start else 2
                    self._difficulty_then_start=False
                    self.state="menu"
                elif self.state=="settings":
                    self.state="menu"; self.menu_index=3
                elif self.state=="paused":
                    self.state="playing"; self._save()
                elif self.state == "memory":
                    self.menu_index = layout.MEMORY_LEAVE
                    self._activate_menu()
                else:
                    self.state="paused"; self.menu_index=1
                return
            if self.state=="paused":
                if key==pygame.K_r:
                    self.restart_room(); return
                if key==pygame.K_s:
                    self.state="pause_settings"; self.menu_index=0; return
                if key==pygame.K_q:
                    self.state="menu"; self.menu_index=0; self._save(); return
            return
        if self.state=="ending":
            if key in (pygame.K_RETURN,pygame.K_SPACE):
                self.start(0); return
            if key==pygame.K_ESCAPE:
                self.running=False; return
            return
        # Playing state.
        if key==pygame.K_j:
            self.journal_page=self._journal_pages()-1
            self.menu_index=2
            self.state="journal"; return
        if key==pygame.K_g:
            self._plant(); return
        if key==pygame.K_h:
            self.sanity.trigger_hallucination(); return
        if self.lantern.charge<=0 and key==pygame.K_e:
            self._recover_darkness(); return
        if key==pygame.K_ESCAPE:
            self.state="paused"; self.menu_index=0; self._save(); return
        if key==pygame.K_e:
            self.pending_action=True; return
        if key==pygame.K_q:
            self.pending_shift=True; return
        if key==pygame.K_r:
            self.restart_room(); return
        super().event(event)

    @property
    def light_origin(self):
        return self.planted if self.planted is not None else self._player_xy()

    def _plant(self):
        if self.planted is None:
            self.planted=self._player_xy()
            self.lantern.carried=False
            self.lantern.focus=False
            self._say("Lentera tinggal di sini. G dekat lentera untuk mengambil. Di luar cahayanya, bayangan bisa menyentuhmu.",5)
        elif math.dist(self.planted,self._player_xy())<45:
            self.planted=None
            self.lantern.carried=True
        else:
            self._say("Kembali ke lentera dahulu · J untuk melihat letaknya.",3)

    def _recover_darkness(self):
        self.lantern.recover()
        self.restart_room()
        self._say("Bara cadangan di stasiun terakhir. Jejak yang sudah diikat tidak hilang.",7)
        self._save()

    def _care(self,control):
        edge=control.action and not self.interaction_held
        self.interaction_held=bool(control.action)
        if not edge:
            return False
        r=REGIONS[self.room]
        px,py=self._player_xy()
        if self.room == 0 and not self.world.dead and near_station((px, py)):
            self.memory_puzzle = MemoryPuzzle()
            self.state, self.menu_index = "memory", layout.MEMORY_LEAVE
            self.menu_press = None
            self._update_menu_hover(None)
            return True
        if math.dist((px,py),r.refuge)<75:
            self.last_refuge=r.index
            kindled=self.lantern.kindle(f"refuge:{r.index}")
            if kindled:
                self.stamina.amount=max(.8,self.stamina.amount)
                self.stamina.exhausted=False
                self.stamina.recovery_delay=0
                self.sanity.restore_sanity(20)
            self.world.glide_unlocked=True
            self.refuges.visited.add(r.index)
            available=self.refuges.threads-self.refuges.delivered
            if available:
                thread=min(available)
                self.refuges.delivered.add(thread)
                self.lantern.kindle(f"thread:{thread}")
                text="PITA DISIMPAN · satu cadangan bara ditambahkan. Stasiun ini menjadi tanda perjalanan balik."
            elif kindled:
                text="STASIUN SUMBU · satu bara, napas, dan ketenangan baru. Tahan lompat saat turun untuk melayang; napas berkurang."
            else:
                text="SUMBU SUDAH DIRAWAT · cahaya stasiun ini telah dipakai. Bawa pita ke stasiun berikutnya."
            self.journal[f"care:{r.index}"]=text
            self._say(text,5)
            self.audio.play('memory',.4)
            self._save()
            return True
        for region in REGIONS[:-1]:
            x=region.start+region.source.level.width+365
            if abs(px-x)<45 and abs(py-328)<42 and region.index not in self.refuges.threads:
                self.refuges.threads.add(region.index)
                self.journal[f"thread:{region.index}"]="Pita ditemukan di tempat tinggi. Simpan di stasiun sumbu berikutnya."
                self._say("PITA INGATAN · simpan di stasiun sumbu berikutnya.",5)
                return True
        return False

    def update(self,dt,control=None):
        if self.state == "playing" and self.debug_mode is not None and self.debug_mode.is_open:
            return
        dt=min(.1,max(0,dt))
        if self.state == "memory" and self.memory_puzzle is not None:
            previous = self.memory_puzzle.phase
            self.memory_puzzle.update(dt)
            if previous == "show" and self.memory_puzzle.phase == "input":
                self.menu_index = 0
                self._update_menu_hover(None)
            return
        self.visual_time+=dt
        if self.ambient_motion and (self.state == "menu" or self.state == "playing" and not self.world.dead):
            self.ambient_time += dt
        self.notice_timer=max(0,self.notice_timer-dt)
        self.audio.update(dt,self.lantern.band,self.lantern.illumination,
                          boss=self.boss is not None and self.boss.phase>=1,
                          phase=self.world.phase,ending=self.state=='ending')
        if self.state=='ending':
            self.cutscene_timer+=dt
            if self.cutscene_timer>4.6:
                self.cutscene_index=min(7,self.cutscene_index+1)
                self.cutscene_timer=0
            return
        if self.state!='playing':
            return
        control=control or self._control()
        if self.lantern.charge<=0:
            if control.action:
                self._recover_darkness()
            return
        self.play_seconds+=dt
        self.lantern.focus=bool(getattr(control,'focus',False) and self.lantern.carried)
        self.lantern.step(dt)
        if self.lantern.charge<=0:
            return
        if self.sanity.update(dt,self.lantern) and not self.world.dead:
            self.world.kill("Akalmu kehabisan tempat untuk berdiri. Cahaya pun tidak menemukan jalan pulang.")
        self.hallucination_audio.apply(self.audio,self.sanity.intensity)
        self.phantoms.update(dt,self.sanity.current_sanity,self.sanity.max_sanity,self._player_xy())
        if getattr(control,'plant',False) and not getattr(self,'plant_held',False):
            self._plant()
        self.plant_held=getattr(control,'plant',False)
        if self._care(control):
            return
        shift_edge=bool(getattr(control,'shift',False)) and not self.phase_held
        self.phase_held=bool(getattr(control,'shift',False))
        self.accumulator=min(.1,self.accumulator+dt)
        while self.accumulator>=DT:
            self.world.step(control,DT)
            self.accumulator-=DT
            for event in self.world.drain_events():
                if event in EVENT_SOUNDS:
                    self.audio.play(EVENT_SOUNDS[event],.4)
            if self.world.dead:
                break
        r=region_at(self.world.player.position.x)
        if r.index!=self.room:
            self.room=r.index
            self.world.chapter=self.room
            self.world.quest=self.world.quests.get(self.room)
            self.transitions+=1
            self._say(r.source.name+" · jalan tetap terbuka di belakangmu",4)
            if self.room==config.BOSS_ARENA_ROOM and self.boss is None:
                self.boss=self._build_boss(self.room)
            self._save()
        if math.dist(self._player_xy(),r.refuge)<75:
            self.last_refuge=r.index
        self.player_animation.update(dt,self.world.player.velocity,self.world.grounded,self.world.sprinting)
        pose='glide' if self.world.gliding else 'focus' if self.lantern.focus and abs(self.world.player.velocity.x)<12 else None
        if pose:
            self.player_animation.pose=pose
            self.player_animation.frame=int(self.visual_time*(10 if pose=='glide' else 8))%8
        if self.world.quest:
            self.world.quest.shift_held=False
            quest_control=replace(control,shift=shift_edge) if isinstance(control,NurInput) else control
            result=self.world.quest.update(quest_control,self.world,dt)
            self.world.set_phase(self.world.quest.phase)
            if result:
                self._say(result['text'],5)
                if result.get('shifted'):
                    self.audio.play('breath',.25)
                if result.get('journal'):
                    self.journal[f"{self.room:02d}:{result['index']}"]=result['journal']
                if result.get('solved'):
                    self.lantern.milestone(sum(q.stage for q in self.world.quests.values()))
                    self.audio.play('memory',.45)
                    self._save()
        elif shift_edge:
            self.world.set_phase(1-self.world.phase)
        self.free_shift_held=bool(getattr(control,'shift',False))
        px,py=self._player_xy()
        for f in FRAGMENTS:
            if f.room==self.room and f.key not in self.memory.found and math.dist((px,py),(f.x+r.start,f.y))<36:
                self.memory.add(f.key,false=False)
                self.lantern.collect_fragment()
                self.journal[f"memory:{f.key}"]=f.true_text
                self._say(f.true_text,5)
                self.audio.play('memory',.5)
        if self.threats.update(dt,(px,py),self.lantern,self.light_origin,elapsed=self.play_seconds,world=self.world) and not self.world.dead:
            self.world.kill("Bayangan menyentuhmu di luar cahaya lentera yang ditinggalkan.")
        self.inward_timer-=dt
        if self.inward_timer<=0:
            self.inward_timer=(24,18,12,8)[self.lantern.band]
            if self.notice_timer<=0:
                self._say("NUR · DALAM HATI: "+INWARD[self.lantern.band],5)
        if self.boss is not None and self.room==config.BOSS_ARENA_ROOM and not self.world.dead:
            self._handle_boss_event(self.boss.update(dt,(px,py),control.action,self.lantern.illumination,self.lantern.protects))
        if self.world.dead:
            self.death_timer+=dt
            if self.death_timer>1.05:
                self.lantern.die()
                self.restart_room()
            return
        target=max(0,min(WORLD_WIDTH-config.SIZE[0],px-config.SIZE[0]*.42))
        self.camera+=(target-self.camera)*min(1,dt*4)


