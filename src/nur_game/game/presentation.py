"""Rendering of the v4 world, HUD, journal, menu, pause and ending screens."""

from __future__ import annotations

import math

import pygame

from .. import config
from ..continuum import REGIONS, WORLD_WIDTH


class PresentationMixin:
    def draw(self):
        screen=self.canvas
        px,py=self._player_xy()
        self.art.draw_background(screen,self.camera,self.room,self.visual_time,player_x=px)
        if self.world.quest:
            self.world.quest.draw_space(screen,self.camera,(px,py))
        self.art.draw_world_terrain(screen,self.world,self.camera,self.lantern.illumination)
        for trap in self.world.hazards.machines:
            if abs(trap.x-px)<245 and self.lantern.charge>0:
                from ..hazards import KINDS
                hint=("Tombol merah menjatuhkan besi", "Duri mematikan", "Tunggu semburan berhenti",
                      "Kawat merah menjatuhkan balok", "Tunggu ayunan lewat")[trap.kind]
                self._text(KINDS[trap.kind]+" · "+hint,480,187,16,(245,185,142),center=True)
        for r in REGIONS:
            x=r.refuge[0]-self.camera
            if -100<x<config.SIZE[0]+100:
                self.art.draw_refuge(screen,x,r.index in self.refuges.visited)
                if math.dist((px,py),r.refuge)<75:
                    self._text("E · STASIUN SUMBU",max(115,x),355,14,config.WAX,center=True)
            if r.index<len(REGIONS)-1 and r.index not in self.refuges.threads:
                tx=r.start+r.source.level.width+365-self.camera
                if -30<tx<config.SIZE[0]+30:
                    pygame.draw.lines(screen,(239,168,145),False,[(tx-9,296),(tx+8,301),(tx-7,310),(tx+9,319)],4)
                    if abs(px-self.camera-tx)<45 and abs(py-328)<42:
                        self._text("E · PITA",tx,269,14,config.WAX,center=True)
        self.threats.draw(screen,self.camera,self.lantern)
        self.phantoms.draw(screen,self.camera)
        if self.boss and self.room==config.BOSS_ARENA_ROOM:
            self.boss.draw(screen,self.camera,self.lantern.illumination)
        if self.world.quest:
            self.world.quest.draw(screen,self.camera,self.fonts[14],self.visual_time,(px,py),self.world.phantom_shapes)
        self.art.draw_player(screen,(px,py),self.camera,self.lantern.illumination,self.world.facing,
                             self.visual_time,self.world.player.velocity,self.world.grounded,self.player_animation,
                             carried=self.lantern.carried)
        puzzle=self.region_puzzle.get(self.room) if hasattr(self,'region_puzzle') else None
        if puzzle is not None:
            gx=REGIONS[self.room].start+420-self.camera
            colour=(120,200,160) if puzzle.solved else (200,160,120)
            pygame.draw.rect(screen,colour,(round(gx)-14,388,28,72),border_radius=4)
            pygame.draw.rect(screen,(40,50,60),(round(gx)-10,392,20,64),border_radius=3)
            if not puzzle.solved:
                self._text("E · PUZZLE",round(gx),378,12,(230,200,150),center=True)
        if self.planted:
            x,y=self.planted[0]-self.camera,self.planted[1]
            pygame.draw.rect(screen,(233,184,104),(x-6,y+8,13,18),border_radius=3)
        self.art.draw_foreground(screen,self.camera,self.room,(px-self.camera,py),self.visual_time)
        origin=self.light_origin
        self.art.grade(screen,(origin[0]-self.camera,origin[1]),self.lantern,self.visual_time)
        self.hallucination_visuals.apply(screen,self.sanity.current_sanity,self.sanity.max_sanity,self.visual_time)
        if self.state!='menu':
            self._draw_hud()
        if self.notice_timer and self.state=='playing':
            self._caption(self.notice,109,16,min(255,round(self.notice_timer*150)))
        if self.world.dead:
            self._caption(self.world.death_reason,250,21,255)
        if self.lantern.charge<=0 and self.state=='playing':
            self._caption("CAHAYA PADAM\nE · kembali ke stasiun sumbu terakhir",231,21,255)
        if self.boss and self.room==28 and self.state=='playing' and self.lantern.charge>0:
            if self.boss.phase==1:
                self._caption("NUR · DALAM HATI: "+self.boss.line,213,18,255)
                self._text(f"Dekati gaung · tahan E untuk meminta ditemani ({self.boss.name_presses}/3)",480,294,16,config.WAX,center=True)
            elif self.boss.phase==0:
                self._text(f"Dekati tiga benda yang masih berpendar · {sum(e['taken'] for e in self.boss.echoes)}/3",480,181,16,config.WAX,center=True)
        if self.state=='journal':
            self._draw_journal()
        elif self.state in ('menu','difficulty','settings'):
            self._draw_menu()
            if self.state=='difficulty':
                self._draw_difficulty()
            elif self.state=='settings':
                self._draw_settings()
        elif self.state in ('paused','pause_settings'):
            self._draw_pause()
        elif self.state=='ending':
            self._draw_ending()
        return screen

    def _draw_hud(self):
        panel=pygame.Surface((932,72),pygame.SRCALPHA)
        panel.fill((30,49,65,220))
        self.canvas.blit(panel,(14,12))
        self._text(f"JALAN PULANG · {REGIONS[self.room].source.name}",28,22,18,(248,220,178))
        self._text(f"{self.world.player.position.x/1000:.1f} / {WORLD_WIDTH/1000:.1f}  ·  J PETA",740,25,14,config.BONE)
        if self.world.quest:
            q=self.world.quest
            self._text(f"{q.stage}/6 · {q.instruction}",28,51,14,(193,222,211))
        else:
            self._text("E sumbu · Q gaung · H halusinasi · Shift lari · F cahaya · G lentera",28,51,14,(193,222,211))
        base=pygame.Surface((960,50),pygame.SRCALPHA)
        base.fill((23,40,53,225))
        self.canvas.blit(base,(0,490))
        self._text("CAHAYA",23,500,12,config.WAX)
        pygame.draw.rect(self.canvas,(52,70,81),(85,507,126,7),border_radius=3)
        pygame.draw.rect(self.canvas,(241,192,123),(85,507,round(126*self.lantern.charge),7),border_radius=3)
        self._text("NAPAS",239,500,12,(179,220,203))
        pygame.draw.rect(self.canvas,(52,70,81),(295,507,100,7),border_radius=3)
        pygame.draw.rect(self.canvas,(147,205,186),(295,507,round(100*self.stamina.amount),7),border_radius=3)
        self._text("PULIH" if self.stamina.exhausted else "LARI" if self.world.sprinting else "JALAN",407,500,12,config.BONE)
        self._text(f"Q · {('NYATA','GAUNG')[self.world.phase]}  PITA {len(self.refuges.threads)-len(self.refuges.delivered)}",505,500,12,config.BONE)
        ratio=max(0.0,min(1.0,self.sanity.normalized))
        sanity_colour=(round(236-96*ratio),round(126+70*ratio),round(100+50*ratio))
        self._text("H · HALUSINASI" if self.sanity.hallucinating else "AKAL",610,500,12,sanity_colour)
        pygame.draw.rect(self.canvas,(52,70,81),(650,507,92,7),border_radius=3)
        pygame.draw.rect(self.canvas,sanity_colour,(650,507,round(92*ratio),7),border_radius=3)
        self._text("LENTERA DI TANGAN" if self.lantern.carried else "G · AMBIL LENTERA",758,500,12,config.WAX)

    def _draw_journal(self):
        self.canvas.fill((28,44,59))
        self._text("ATLAS JALAN PULANG",480,24,32,(246,218,174),center=True)
        for r in REGIONS:
            x=45+r.start/WORLD_WIDTH*870
            colour=(234,186,117) if r.index in self.world.quests and self.world.quests[r.index].complete else (97,143,148)
            pygame.draw.line(self.canvas,colour,(x,90),(45+r.end/WORLD_WIDTH*870,90),5)
        px=45+self.world.player.position.x/WORLD_WIDTH*870
        pygame.draw.circle(self.canvas,(255,235,188),(round(px),90),7)
        if self.planted:
            pygame.draw.circle(self.canvas,(238,156,102),(round(45+self.planted[0]/WORLD_WIDTH*870),90),4)
        self._text("Rumah    Desa / laut    Arsip    Hutan    Perawatan    Pulang",480,110,14,config.BONE,center=True)
        entries=list(self.journal.items())
        pages=max(1,(len(entries)+1)//2)
        self.journal_page=min(self.journal_page,pages-1)
        for n,(key,text) in enumerate(entries[self.journal_page*2:self.journal_page*2+2]):
            self._text(key.upper(),60,167+n*145,16,config.WAX)
            self._caption(text,203+n*145,16,255)
        if not entries:
            self._caption("Rawat sumbu, ingat gaung dan simpan pita. Waspadai tombol merah dan mesin yang masih bergerak.",209,18,255)
        self._text(f"{self.journal_page+1}/{pages} · ←/→ halaman · J/ESC kembali",480,488,16,config.WAX,center=True)

    def _menu_veil(self, alpha=230):
        veil=pygame.Surface(config.SIZE,pygame.SRCALPHA)
        veil.fill((6,10,16,alpha))
        self.canvas.blit(veil,(0,0))

    def _button(self, rect, label, selected, sub=None):
        # card-style button
        base=(28,38,46) if not selected else (46,62,72)
        border=config.WAX if selected else (90,100,95)
        pygame.draw.rect(self.canvas,base,rect,border_radius=8)
        pygame.draw.rect(self.canvas,border,rect,2,border_radius=8)
        if selected:
            pygame.draw.rect(self.canvas,(204,174,112,40),rect.inflate(-4,-4),border_radius=6)
        self._text(label,rect.centerx,rect.centery-(6 if sub else 0),17,
                   config.WAX if selected else config.BONE,center=True)
        if sub:
            self._text(sub,rect.centerx,rect.centery+10,11,(140,150,145),center=True)

    def _draw_menu(self):
        self._menu_veil(235)
        # Title block
        self._text("NUR",480,95,68,config.BONE,center=True)
        self._text("THE LONG WAY HOME",480,155,15,(170,175,165),center=True)
        self._text("Ingatan, cahaya, dan mesin yang tidak pernah berhenti.",480,180,12,(120,130,125),center=True)
        if self.state=="menu":
            labels=["Mulai perjalanan baru","Lanjutkan checkpoint",
                    "Kesulitan: "+self.difficulty.capitalize(),
                    "Pengaturan","Keluar"]
            rects=self._menu_rects(5)
            for i,(r,label) in enumerate(zip(rects,labels)):
                self._button(r,label,i==self.menu_index)
            self._text("Klik atau ↑↓ + Enter   M mute   Esc keluar",480,485,11,(100,110,105),center=True)
        self._text("C juga melanjutkan checkpoint",480,505,10,(90,100,95),center=True)

    def _draw_difficulty(self):
        self._menu_veil(245)
        self._text("KESULITAN",480,120,40,config.BONE,center=True)
        opts=[("Mudah","cahaya melimpah, stamina lambat habis"),
              ("Sedang","pengalaman standar"),
              ("Sulit","cahaya cepat habis, ancaman lebih sering")]
        rects=self._menu_rects(3,start_y=232,height=56,gap=10)
        for i,(name,desc) in enumerate(opts):
            self._button(rects[i],name,i==self.menu_index,sub=desc)
        self._text("Klik atau ↑↓ + Enter   Esc kembali",480,485,11,(100,110,105),center=True)

    def _draw_settings(self):
        self._menu_veil(245)
        self._text("PENGATURAN",480,120,40,config.BONE,center=True)
        items=["Suara: "+("Mati" if self.muted else "Nyala"),"Kembali"]
        rects=self._menu_rects(2,start_y=250,height=44,gap=12)
        for i,label in enumerate(items):
            self._button(rects[i],label,i==self.menu_index)
        self._text("Klik atau ↑↓ + Enter   Esc kembali",480,485,11,(100,110,105),center=True)

    def _draw_pause(self):
        self._menu_veil(220)
        self._text("ISTIRAHAT",480,170,44,config.BONE,center=True)
        self._text("cahaya tetap menunggu",480,218,14,(170,175,165),center=True)
        if self.state=="paused":
            items=["Lanjut","Pengaturan","Ulangi ruangan","Menu utama"]
            rects=self._menu_rects(4,start_y=278,height=38,gap=10)
            for i,label in enumerate(items):
                self._button(rects[i],label,i==self.menu_index)
            self._text("Esc lanjut  R ulangi  S pengaturan  Q menu utama",480,470,11,(100,110,105),center=True)
        else:
            items=["Suara: "+("Mati" if self.muted else "Nyala"),"Kembali"]
            rects=self._menu_rects(2,start_y=278,height=44,gap=12)
            for i,label in enumerate(items):
                self._button(rects[i],label,i==self.menu_index)
            self._text("Klik atau ↑↓ + Enter   Esc kembali",480,470,11,(100,110,105),center=True)

    def _draw_ending(self):
        # No NPC figures: the ending shows the player and its surviving flame.
        self.art.draw_background(self.canvas,self.camera,28,self.visual_time)
        pygame.draw.rect(self.canvas,(95,109,115),(0,446,960,94))
        self.art.draw_refuge(self.canvas,560,True)
        self.art.draw_player(self.canvas,(475,425),0,1,1,self.visual_time,
                             animation=self.player_animation)
        pages=(
            ("PULANG BUKAN SEBUAH NAMA","Mesin di belakang masih berbunyi.\nDi sini, kau bisa berhenti."),
            ("JEJAK YANG TERTINGGAL",f"{len(self.refuges.visited)} stasiun sumbu menjadi tanda pulang.\n{len(self.refuges.delivered)} pita ditinggalkan di sepanjang jalan."),
            ("CAHAYA YANG DIRAWAT","Ingatan tidak pulih karena satu perjalanan.\nTetapi bara kecil ini belum padam."),
            ("SATU LANGKAH LAGI","Besok mungkin jalan ini tampak asing lagi.\nHari ini, kau sampai."),
        )
        title,text=pages[min(self.cutscene_index,3)]
        self._caption(title,90,26,255)
        self._caption(text,170,21,255)
        self._text("ENTER mulai lagi · ESC keluar",480,499,16,(248,216,177),center=True)
