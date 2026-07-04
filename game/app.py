import sys

import pygame

from .config import FPS, HEIGHT, PLANTS, STATE_PAUSED, STATE_PLAYING, WIDTH
from .state import GameState
from .text import make_font
from .ui import GameUI


class GameApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("植物防线")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.fonts = {
            "hero": make_font(44, bold=True),
            "title": make_font(34, bold=True),
            "body": make_font(24),
            "small": make_font(18),
            "tiny": make_font(14),
        }
        self.state = GameState()
        self.ui = GameUI(self.fonts)

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            if self.state.mode == STATE_PLAYING:
                self.state.update(dt)
            self.ui.draw(self.screen, self.state)
            pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                self.handle_key(event)
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse(event)

    def handle_key(self, event):
        if event.key == pygame.K_ESCAPE:
            self.state.selected_plant = None
            self.state.selected_cell = None
            return
        if event.key == pygame.K_SPACE and self.state.mode in (STATE_PLAYING, STATE_PAUSED):
            self.state.mode = STATE_PAUSED if self.state.mode == STATE_PLAYING else STATE_PLAYING
            return
        if event.key == pygame.K_r:
            self.state.reset()
            return
        if event.key == pygame.K_u and self.state.mode == STATE_PLAYING:
            self.state.upgrade_selected()
            return
        if event.key == pygame.K_m and self.state.mode == STATE_PLAYING:
            self.state.cycle_resource_mode()
            return
        if event.unicode:
            for kind, info in PLANTS.items():
                if event.unicode == info["key"]:
                    self.state.selected_plant = kind
                    self.state.selected_cell = None
                    self.state.message = f"已选择 {info['name']}。"

    def handle_mouse(self, event):
        if event.button == 3:
            self.state.selected_plant = None
            self.state.selected_cell = None
            return
        if event.button != 1 or self.state.mode != STATE_PLAYING:
            return
        pos = event.pos
        if self.ui.buttons.get("mode") and self.ui.buttons["mode"].contains(pos):
            self.state.cycle_resource_mode()
            return
        if self.ui.buttons.get("upgrade") and self.ui.buttons["upgrade"].contains(pos):
            self.state.upgrade_selected()
            return
        for kind, rect in self.ui.card_rects.items():
            if rect.collidepoint(pos):
                self.state.selected_plant = kind
                self.state.selected_cell = None
                self.state.message = f"已选择 {PLANTS[kind]['name']}。"
                return
        for drop in list(self.state.resources):
            if drop.y > 132 and drop.rect.collidepoint(pos):
                self.state.sun_points += drop.value
                self.state.resources.remove(drop)
                self.state.message = f"获得 {drop.value} 金币。"
                return
        cell = self.ui.cell_at(pos)
        if cell:
            self.state.place_or_select(*cell)
