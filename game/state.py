import random

from .config import CELL_W, COLS, GRID_X, PLANTS, RESOURCE_MODES, ROWS, STATE_PLAYING, STATE_WON, ZOMBIE_KINDS
from .entities import FloatingText, Plant, ResourceDrop, Zombie


class GameState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.plants = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.zombies = []
        self.projectiles = []
        self.resources = []
        self.floating = []
        self.sun_points = 150
        self.score = 0
        self.selected_plant = "sunflower"
        self.selected_cell = None
        self.resource_mode = "normal"
        self.mode = STATE_PLAYING
        self.spawn_timer = 2.4
        self.resource_timer = 3.5
        self.elapsed = 0
        self.wave_level = 0
        self.spawned = 0
        self.target_zombies = 42
        self.message = "选择植物，点击草坪种植。"

    def cycle_resource_mode(self):
        order = ["normal", "medium", "fast"]
        self.resource_mode = order[(order.index(self.resource_mode) + 1) % len(order)]
        self.message = f"金币掉落：{RESOURCE_MODES[self.resource_mode]['label']}"

    def place_or_select(self, row, col):
        existing = self.plants[row][col]
        if existing:
            self.selected_cell = (row, col)
            self.message = f"已选择 {PLANTS[existing.kind]['name']} Lv.{existing.level}"
            return
        if not self.selected_plant:
            self.message = "先选择一张植物卡。"
            return
        info = PLANTS[self.selected_plant]
        if self.sun_points < info["cost"]:
            self.message = f"金币不足，还需要 {info['cost'] - self.sun_points}。"
            return
        self.sun_points -= info["cost"]
        self.plants[row][col] = Plant(self.selected_plant, row, col)
        self.selected_cell = (row, col)
        self.message = f"种下 {info['name']}。"

    def selected_live_plant(self):
        if not self.selected_cell:
            return None
        row, col = self.selected_cell
        return self.plants[row][col]

    def upgrade_selected(self):
        plant = self.selected_live_plant()
        if not plant:
            self.message = "先点击一株植物。"
            return
        if not plant.can_upgrade():
            self.message = "这株植物已满级。"
            return
        cost = plant.upgrade_cost
        if self.sun_points < cost:
            self.message = f"升级金币不足，需要 {cost}。"
            return
        self.sun_points -= cost
        plant.upgrade()
        self.message = f"{PLANTS[plant.kind]['name']} 升到 Lv.{plant.level}。"

    def update(self, dt):
        self.elapsed += dt
        self.wave_level = int(self.elapsed // 22)
        self.spawn_timer -= dt
        self.resource_timer -= dt

        if self.resource_timer <= 0:
            mode = RESOURCE_MODES[self.resource_mode]
            self.resource_timer = random.uniform(*mode["interval"])
            self.resources.append(ResourceDrop(random.randint(GRID_X + 35, GRID_X + COLS * CELL_W - 35), speed=mode["fall_speed"]))

        spawn_gap = max(0.72, 2.7 - self.wave_level * 0.24)
        if self.spawned < self.target_zombies and self.spawn_timer <= 0:
            self.spawn_timer = random.uniform(spawn_gap * 0.55, spawn_gap * 1.25)
            kind = self.pick_zombie_kind()
            self.zombies.append(Zombie(random.randrange(ROWS), self.wave_level, kind))
            self.spawned += 1
            if self.spawned in (10, 24, 36):
                self.message = "新一波更密集了，小心补防。"

        for row in self.plants:
            for plant in row:
                if plant:
                    plant.update(dt, self)
        for zombie in list(self.zombies):
            zombie.update(dt, self)
        for projectile in list(self.projectiles):
            projectile.update(dt, self)
        for drop in list(self.resources):
            drop.update(dt)
        for text in list(self.floating):
            text.update(dt)

        self.zombies = [z for z in self.zombies if z.alive]
        self.projectiles = [p for p in self.projectiles if p.alive]
        self.resources = [r for r in self.resources if r.ttl > 0]
        self.floating = [f for f in self.floating if f.ttl > 0]

        if self.spawned >= self.target_zombies and not self.zombies:
            self.mode = STATE_WON

    def pick_zombie_kind(self):
        if self.spawned > 16 and random.random() < 0.2:
            return "fast"
        if self.spawned > 7 and random.random() < 0.3:
            return "cone"
        return "normal"

    def on_zombie_defeated(self, zombie):
        self.score += 10
        self.floating.append(FloatingText("+10", zombie.x, zombie.y - 28, (70, 136, 198), 0.8))
        data = ZOMBIE_KINDS[zombie.kind]
        if random.random() < data["reward_chance"]:
            self.resources.append(ResourceDrop(zombie.x, zombie.y - 24, value=data["reward"], from_sky=False))
