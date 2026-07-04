import pygame

from .config import CELL_H, CELL_W, COLS, COLORS, GRID_X, GRID_Y, HEIGHT, HUD_H, PLANTS, RESOURCE_MODES, ROWS, WIDTH
from .text import center_text, draw_text


class Button:
    def __init__(self, rect, label, kind="primary", disabled=False):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.kind = kind
        self.disabled = disabled

    def contains(self, pos):
        return self.rect.collidepoint(pos) and not self.disabled

    def draw(self, screen, font, mouse_pos):
        hover = self.rect.collidepoint(mouse_pos) and not self.disabled
        if self.disabled:
            fill = (205, 199, 178)
            edge = (142, 132, 105)
        elif self.kind == "mode":
            fill = (255, 224, 116) if hover else (255, 212, 82)
            edge = (158, 111, 41)
        else:
            fill = (124, 194, 105) if hover else (96, 174, 95)
            edge = (52, 107, 65)
        pygame.draw.rect(screen, (99, 82, 54), self.rect.move(0, 4), border_radius=14)
        pygame.draw.rect(screen, fill, self.rect, border_radius=14)
        pygame.draw.rect(screen, edge, self.rect, 3, border_radius=14)
        pygame.draw.circle(screen, (255, 255, 255), (self.rect.left + 16, self.rect.top + 14), 5)
        center_text(screen, font, self.label, COLORS["ink"], self.rect)


class GameUI:
    def __init__(self, fonts):
        self.fonts = fonts
        self.card_rects = {}
        self.buttons = {}

    def draw(self, screen, state):
        mouse = pygame.mouse.get_pos()
        self.draw_lawn(screen, state, mouse)
        for drop in state.resources:
            drop.draw(screen)
        selected = state.selected_cell
        for row in state.plants:
            for plant in row:
                if plant:
                    plant.draw(screen, selected == (plant.row, plant.col))
        for projectile in state.projectiles:
            projectile.draw(screen)
        for zombie in sorted(state.zombies, key=lambda z: z.y):
            zombie.draw(screen)
        self.draw_hud(screen, state, mouse)
        for text in state.floating:
            text.draw(screen, self.fonts["small"])
        if state.mode != "playing":
            self.draw_overlay(screen, state)

    def draw_lawn(self, screen, state, mouse):
        screen.fill(COLORS["bg"])
        pygame.draw.rect(screen, (178, 203, 126), (0, HUD_H, WIDTH, HEIGHT - HUD_H))
        pygame.draw.rect(screen, (105, 132, 76), (GRID_X - 18, GRID_Y - 18, COLS * CELL_W + 36, ROWS * CELL_H + 36), border_radius=18)
        for r in range(ROWS):
            for c in range(COLS):
                x = GRID_X + c * CELL_W
                y = GRID_Y + r * CELL_H
                color = COLORS["grass_a"] if (r + c) % 2 == 0 else COLORS["grass_b"]
                pygame.draw.rect(screen, color, (x, y, CELL_W, CELL_H))
                pygame.draw.rect(screen, COLORS["grass_edge"], (x, y, CELL_W, CELL_H), 1)
                if c == 0:
                    pygame.draw.circle(screen, (66, 112, 66), (x - 52, y + CELL_H // 2), 27)
                    pygame.draw.rect(screen, (54, 88, 55), (x - 68, y + CELL_H // 2 - 8, 30, 16), border_radius=8)
        cell = self.cell_at(mouse)
        if cell:
            row, col = cell
            rect = pygame.Rect(GRID_X + col * CELL_W + 4, GRID_Y + row * CELL_H + 4, CELL_W - 8, CELL_H - 8)
            pygame.draw.rect(screen, (255, 250, 176), rect, 4, border_radius=12)

    def draw_hud(self, screen, state, mouse):
        pygame.draw.rect(screen, COLORS["panel"], (0, 0, WIDTH, HUD_H))
        pygame.draw.line(screen, (159, 147, 104), (0, HUD_H), (WIDTH, HUD_H), 3)
        pygame.draw.circle(screen, COLORS["sun"], (42, 42), 23)
        draw_text(screen, self.fonts["title"], str(state.sun_points), COLORS["ink"], (76, 20), 86)
        draw_text(screen, self.fonts["tiny"], "金币", COLORS["muted"], (80, 64), 60)

        self.card_rects.clear()
        x = 164
        for kind, info in PLANTS.items():
            rect = pygame.Rect(x, 14, 136, 88)
            self.card_rects[kind] = rect
            affordable = state.sun_points >= info["cost"]
            selected = state.selected_plant == kind
            fill = COLORS["card"] if affordable else COLORS["card_disabled"]
            if selected:
                pygame.draw.rect(screen, (255, 207, 76), rect.inflate(8, 8), border_radius=16)
            pygame.draw.rect(screen, (117, 92, 55), rect.move(0, 4), border_radius=14)
            pygame.draw.rect(screen, fill, rect, border_radius=14)
            pygame.draw.rect(screen, (110, 100, 77), rect, 2, border_radius=14)
            pygame.draw.circle(screen, info["color"], (x + 26, 42), 18)
            draw_text(screen, self.fonts["small"], info["name"], COLORS["ink"], (x + 50, 24), 76)
            draw_text(screen, self.fonts["tiny"], f"{info['key']}  {info['cost']}金币", COLORS["muted"], (x + 50, 50), 76)
            draw_text(screen, self.fonts["tiny"], info["role"], COLORS["muted"], (x + 14, 75), 108)
            x += 146

        mode_label = RESOURCE_MODES[state.resource_mode]["label"]
        self.buttons["mode"] = Button((770, 20, 112, 46), f"掉落 {mode_label}", "mode")
        self.buttons["mode"].draw(screen, self.fonts["small"], mouse)

        selected_plant = state.selected_live_plant()
        upgrade_disabled = not selected_plant or not selected_plant.can_upgrade() or state.sun_points < selected_plant.upgrade_cost
        label = "升级 U"
        if selected_plant:
            label = f"升级 {selected_plant.upgrade_cost}"
        self.buttons["upgrade"] = Button((900, 20, 104, 46), label, "primary", upgrade_disabled)
        self.buttons["upgrade"].draw(screen, self.fonts["small"], mouse)

        progress = state.spawned / state.target_zombies
        pygame.draw.rect(screen, (214, 203, 170), (770, 82, 300, 16), border_radius=8)
        pygame.draw.rect(screen, COLORS["red"], (770, 82, 300 * progress, 16), border_radius=8)
        draw_text(screen, self.fonts["tiny"], f"波次 {state.wave_level + 1}   分数 {state.score}", COLORS["ink"], (774, 104), 180)

        if selected_plant:
            info = PLANTS[selected_plant.kind]
            msg = f"{info['name']} Lv.{selected_plant.level}  生命 {int(selected_plant.hp)}/{selected_plant.max_hp}"
        else:
            name = PLANTS[state.selected_plant]["name"] if state.selected_plant else "未选择"
            msg = f"当前：{name}"
        draw_text(screen, self.fonts["small"], state.message, COLORS["ink"], (22, 106), 460)
        draw_text(screen, self.fonts["tiny"], msg, COLORS["muted"], (500, 108), 330)

    def draw_overlay(self, screen, state):
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 132))
        screen.blit(shade, (0, 0))
        if state.mode == "paused":
            title = "已暂停"
            subtitle = "按 Space 继续，按 R 重新开始"
        elif state.mode == "won":
            title = "你守住了草坪！"
            subtitle = f"分数 {state.score}    按 R 再来一局"
        else:
            title = "防线被突破了"
            subtitle = f"分数 {state.score}    按 R 重新开始"
        center_text(screen, self.fonts["hero"], title, (255, 255, 255), pygame.Rect(0, HEIGHT // 2 - 70, WIDTH, 60))
        center_text(screen, self.fonts["body"], subtitle, (255, 241, 183), pygame.Rect(0, HEIGHT // 2, WIDTH, 46))

    def cell_at(self, pos):
        x, y = pos
        if not (GRID_X <= x < GRID_X + COLS * CELL_W and GRID_Y <= y < GRID_Y + ROWS * CELL_H):
            return None
        return int((y - GRID_Y) // CELL_H), int((x - GRID_X) // CELL_W)
