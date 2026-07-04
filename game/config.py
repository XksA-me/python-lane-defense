WIDTH, HEIGHT = 1180, 720
FPS = 60

ROWS, COLS = 5, 9
CELL_W, CELL_H = 88, 88
GRID_X, GRID_Y = 190, 160
HUD_H = 132

STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_WON = "won"
STATE_LOST = "lost"

RESOURCE_MODES = {
    "normal": {"label": "正常", "interval": (7.0, 9.5), "fall_speed": 52},
    "medium": {"label": "中速", "interval": (4.8, 6.4), "fall_speed": 72},
    "fast": {"label": "快速", "interval": (2.8, 4.0), "fall_speed": 96},
}

PLANTS = {
    "sunflower": {
        "name": "向日葵",
        "role": "产阳光",
        "cost": 50,
        "hp": 80,
        "color": (248, 188, 67),
        "key": "1",
        "upgrade_cost": 75,
    },
    "peashooter": {
        "name": "豌豆射手",
        "role": "单行攻击",
        "cost": 100,
        "hp": 105,
        "color": (74, 176, 84),
        "key": "2",
        "upgrade_cost": 125,
    },
    "splitpea": {
        "name": "双线射手",
        "role": "邻行支援",
        "cost": 140,
        "hp": 105,
        "color": (62, 153, 183),
        "key": "3",
        "upgrade_cost": 150,
    },
    "wallnut": {
        "name": "坚果墙",
        "role": "阻挡",
        "cost": 60,
        "hp": 360,
        "color": (163, 107, 63),
        "key": "4",
        "upgrade_cost": 95,
    },
}

ZOMBIE_KINDS = {
    "normal": {"hp": 120, "speed": 18, "reward_chance": 0.22, "reward": 25},
    "cone": {"hp": 220, "speed": 16, "reward_chance": 0.32, "reward": 25},
    "fast": {"hp": 92, "speed": 38, "reward_chance": 0.28, "reward": 25},
}

COLORS = {
    "bg": (230, 232, 203),
    "panel": (253, 246, 222),
    "panel_2": (242, 231, 198),
    "ink": (37, 44, 47),
    "muted": (91, 99, 92),
    "grass_a": (111, 178, 92),
    "grass_b": (77, 153, 86),
    "grass_edge": (67, 111, 69),
    "sun": (255, 204, 64),
    "blue": (70, 136, 198),
    "red": (216, 78, 78),
    "green_dark": (42, 96, 62),
    "card": (255, 251, 232),
    "card_disabled": (207, 198, 174),
    "shadow": (100, 87, 59),
    "purple": (139, 91, 164),
}
