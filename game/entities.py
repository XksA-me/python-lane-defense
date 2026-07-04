import math
import random
from dataclasses import dataclass

import pygame

from .config import CELL_H, CELL_W, COLS, COLORS, GRID_X, GRID_Y, PLANTS, ROWS, STATE_LOST, WIDTH, ZOMBIE_KINDS


@dataclass
class FloatingText:
    text: str
    x: float
    y: float
    color: tuple
    ttl: float = 1.0

    def update(self, dt):
        self.y -= 30 * dt
        self.ttl -= dt

    def draw(self, screen, font):
        if self.ttl <= 0:
            return
        surf = font.render(self.text, True, self.color)
        surf.set_alpha(max(0, min(255, int(255 * self.ttl))))
        screen.blit(surf, (self.x, self.y))


class ResourceDrop:
    def __init__(self, x, y=-32, value=25, from_sky=True, speed=60):
        self.x = x
        self.y = y
        self.value = value
        self.from_sky = from_sky
        self.speed = speed
        self.target_y = random.randint(GRID_Y + 24, GRID_Y + ROWS * CELL_H - 35)
        self.landed = not from_sky
        self.ttl = 8.5
        self.pulse = random.random() * math.tau

    @property
    def rect(self):
        return pygame.Rect(self.x - 24, self.y - 24, 48, 48)

    def update(self, dt):
        self.pulse += dt * 4.2
        if self.from_sky and self.y < self.target_y:
            self.y += self.speed * dt
            if self.y >= self.target_y:
                self.y = self.target_y
                self.landed = True
        if self.landed:
            self.ttl -= dt

    def draw(self, screen):
        radius = 17 + math.sin(self.pulse) * 2
        for i in range(9):
            angle = i * math.tau / 9 + self.pulse * 0.14
            end = (self.x + math.cos(angle) * 27, self.y + math.sin(angle) * 27)
            pygame.draw.line(screen, (255, 178, 48), (self.x, self.y), end, 4)
        pygame.draw.circle(screen, COLORS["sun"], (int(self.x), int(self.y)), int(radius))
        pygame.draw.circle(screen, (255, 242, 141), (int(self.x - 5), int(self.y - 6)), 5)


class Projectile:
    def __init__(self, x, y, target_row, damage, power=1):
        self.x = x
        self.y = y
        self.target_row = target_row
        self.damage = damage
        self.power = power
        self.speed = 290 + power * 18
        self.alive = True

    def update(self, dt, state):
        self.x += self.speed * dt
        for zombie in state.zombies:
            if zombie.row == self.target_row and zombie.alive and abs(zombie.x - self.x) < 21:
                zombie.take_damage(self.damage, state)
                self.alive = False
                state.floating.append(FloatingText(f"-{self.damage}", zombie.x - 14, zombie.y - 76, (52, 126, 70), 0.55))
                break
        if self.x > WIDTH + 40:
            self.alive = False

    def draw(self, screen):
        color = (117, 211, 90) if self.power < 3 else (255, 116, 61)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), 8 + self.power)
        pygame.draw.circle(screen, (241, 255, 197), (int(self.x - 3), int(self.y - 3)), 3)


class Plant:
    def __init__(self, kind, row, col):
        self.kind = kind
        self.row = row
        self.col = col
        self.x = GRID_X + col * CELL_W + CELL_W // 2
        self.y = GRID_Y + row * CELL_H + CELL_H // 2
        self.level = 1
        self.max_hp = PLANTS[kind]["hp"]
        self.hp = self.max_hp
        self.timer = random.uniform(0.0, 1.1)
        self.bob = random.random() * math.tau

    @property
    def upgrade_cost(self):
        return int(PLANTS[self.kind]["upgrade_cost"] * self.level)

    def can_upgrade(self):
        return self.level < 3

    def upgrade(self):
        if not self.can_upgrade():
            return False
        self.level += 1
        self.max_hp = int(self.max_hp * 1.28)
        self.hp = self.max_hp
        return True

    def update(self, dt, state):
        self.bob += dt * 3
        self.timer -= dt
        if self.kind == "sunflower" and self.timer <= 0:
            self.timer = max(3.8, 7.2 - self.level * 1.1)
            state.resources.append(ResourceDrop(self.x + random.randint(-12, 12), self.y - 26, from_sky=False))
        elif self.kind in ("peashooter", "splitpea") and self.timer <= 0:
            rows = self.target_rows()
            active_rows = [r for r in rows if any(z.row == r and z.x > self.x and z.alive for z in state.zombies)]
            if active_rows:
                self.timer = max(0.55, 1.42 - self.level * 0.28)
                damage = 22 + self.level * 10
                shots = self.make_shot_rows(active_rows)
                for index, target_row in enumerate(shots):
                    y = GRID_Y + target_row * CELL_H + CELL_H // 2 - 8 + (index % 2) * 7
                    state.projectiles.append(Projectile(self.x + 28 + (index % 2) * 12, y, target_row, damage, self.level))

    def target_rows(self):
        if self.kind == "splitpea":
            if self.level >= 3:
                return list(range(ROWS))
            return [r for r in (self.row - 1, self.row, self.row + 1) if 0 <= r < ROWS]
        if self.level >= 3 and self.kind == "peashooter":
            return list(range(ROWS))
        return [self.row]

    def projectile_count(self):
        if self.kind == "splitpea":
            return 5 if self.level >= 3 else 3
        return 2 if self.level >= 2 else 1

    def make_shot_rows(self, active_rows):
        if self.kind == "peashooter":
            rows = active_rows[:1]
            if self.level >= 2 and rows:
                rows.append(rows[0])
            if self.level >= 3:
                rows.extend(r for r in active_rows[1:] if r not in rows)
            return rows[: self.projectile_count() + 3]
        return active_rows[: self.projectile_count()]

    def draw(self, screen, selected=False):
        wiggle = math.sin(self.bob) * 3
        hp_ratio = max(0, self.hp / self.max_hp)
        if selected:
            pygame.draw.circle(screen, (255, 240, 150), (self.x, self.y), 42, 4)
        if self.kind == "sunflower":
            for i in range(10):
                angle = i * math.tau / 10
                pygame.draw.circle(screen, (249, 176, 48), (self.x + math.cos(angle) * 19, self.y + math.sin(angle) * 19 + wiggle), 10)
            pygame.draw.circle(screen, (105, 72, 40), (self.x, self.y + wiggle), 18)
        elif self.kind in ("peashooter", "splitpea"):
            body = PLANTS[self.kind]["color"]
            pygame.draw.circle(screen, (50, 125, 66), (self.x - 3, self.y + 14), 20)
            pygame.draw.circle(screen, body, (self.x, self.y + wiggle), 23)
            pygame.draw.rect(screen, body, (self.x + 16, self.y - 11 + wiggle, 30, 19), border_radius=9)
            pygame.draw.circle(screen, COLORS["green_dark"], (self.x + 42, self.y - 2 + wiggle), 7)
            if self.kind == "splitpea":
                pygame.draw.rect(screen, body, (self.x + 6, self.y - 35 + wiggle, 22, 16), border_radius=8)
                pygame.draw.rect(screen, body, (self.x + 6, self.y + 20 + wiggle, 22, 16), border_radius=8)
        else:
            pygame.draw.ellipse(screen, (193, 133, 76), (self.x - 28, self.y - 33 + wiggle, 56, 66))
            pygame.draw.ellipse(screen, PLANTS[self.kind]["color"], (self.x - 22, self.y - 27 + wiggle, 44, 54))
            pygame.draw.circle(screen, (70, 46, 33), (self.x - 8, self.y - 6 + wiggle), 3)
            pygame.draw.circle(screen, (70, 46, 33), (self.x + 9, self.y - 6 + wiggle), 3)

        for i in range(self.level):
            pygame.draw.circle(screen, (255, 228, 86), (self.x - 15 + i * 15, self.y + 44), 4)
        if hp_ratio < 1:
            pygame.draw.rect(screen, (70, 60, 52), (self.x - 28, self.y + 36, 56, 6), border_radius=3)
            pygame.draw.rect(screen, (94, 203, 106), (self.x - 28, self.y + 36, 56 * hp_ratio, 6), border_radius=3)


class Zombie:
    def __init__(self, row, wave_level, kind="normal"):
        self.kind = kind
        self.row = row
        data = ZOMBIE_KINDS[kind]
        self.x = WIDTH + random.randint(0, 170)
        self.y = GRID_Y + row * CELL_H + CELL_H // 2
        self.max_hp = data["hp"] + wave_level * 16
        self.hp = self.max_hp
        self.speed = data["speed"] + wave_level * 1.2 + random.random() * 4
        self.damage = 16
        self.attack_timer = 0
        self.alive = True
        self.step = random.random() * math.tau

    def update(self, dt, state):
        if self.hp <= 0:
            self.die(state)
            return
        self.step += dt * 6
        col = max(0, min(COLS - 1, int((self.x - GRID_X) // CELL_W)))
        target = state.plants[self.row][col]
        if target and abs(target.x - self.x) < 42:
            self.attack_timer -= dt
            if self.attack_timer <= 0:
                self.attack_timer = 0.55
                target.hp -= self.damage
                state.floating.append(FloatingText(f"-{self.damage}", target.x - 12, target.y - 34, COLORS["red"], 0.55))
                if target.hp <= 0:
                    state.plants[target.row][target.col] = None
        else:
            self.x -= self.speed * dt

        if self.hp <= 0:
            self.die(state)
        if self.x < GRID_X - 70:
            state.mode = STATE_LOST

    def take_damage(self, amount, state):
        if not self.alive:
            return
        self.hp -= amount
        if self.hp <= 0:
            self.die(state)

    def die(self, state):
        if not self.alive:
            return
        self.alive = False
        state.on_zombie_defeated(self)

    def draw(self, screen):
        sway = math.sin(self.step) * 4
        hp_ratio = max(0, self.hp / self.max_hp)
        body = (118, 130, 121) if self.kind != "fast" else (139, 126, 159)
        shirt = (82, 91, 87) if self.kind != "fast" else COLORS["purple"]
        pygame.draw.line(screen, (72, 79, 76), (self.x - 5, self.y + 20), (self.x - 17 + sway, self.y + 38), 8)
        pygame.draw.line(screen, (72, 79, 76), (self.x + 8, self.y + 20), (self.x + 18 - sway, self.y + 38), 8)
        pygame.draw.ellipse(screen, body, (self.x - 18, self.y - 32, 36, 54))
        pygame.draw.circle(screen, (139, 153, 145), (self.x, self.y - 40), 20 if self.kind != "fast" else 17)
        pygame.draw.circle(screen, COLORS["ink"], (self.x - 7, self.y - 44), 3)
        pygame.draw.circle(screen, COLORS["ink"], (self.x + 8, self.y - 42), 3)
        pygame.draw.rect(screen, shirt, (self.x - 18, self.y - 3, 36, 26), border_radius=7)
        pygame.draw.line(screen, (72, 79, 76), (self.x - 17, self.y - 15), (self.x - 40, self.y - 2 + sway), 6)
        pygame.draw.line(screen, (72, 79, 76), (self.x + 17, self.y - 15), (self.x + 39, self.y - 2 - sway), 6)
        if self.kind == "cone":
            points = [(self.x - 16, self.y - 57), (self.x + 16, self.y - 57), (self.x, self.y - 88)]
            pygame.draw.polygon(screen, (221, 125, 49), points)
            pygame.draw.polygon(screen, (119, 74, 43), points, 2)
        if self.kind == "fast":
            pygame.draw.line(screen, (218, 192, 245), (self.x - 23, self.y - 59), (self.x + 20, self.y - 61), 3)
        pygame.draw.rect(screen, (82, 72, 65), (self.x - 24, self.y - 68, 48, 5), border_radius=3)
        pygame.draw.rect(screen, COLORS["red"], (self.x - 24, self.y - 68, 48 * hp_ratio, 5), border_radius=3)
