import pygame


class BitmapFont:
    def __init__(self, size=20):
        self.size = size

    def render(self, text, antialias, color):
        width = max(18, int(len(str(text)) * self.size * 0.58))
        surf = pygame.Surface((width, self.size + 8), pygame.SRCALPHA)
        pygame.draw.rect(surf, color, (0, self.size // 2, width, 3), border_radius=2)
        return surf


def make_font(size, bold=False):
    candidates = [
        "PingFang SC",
        "Hiragino Sans GB",
        "Microsoft YaHei",
        "Noto Sans CJK SC",
        "Arial Unicode MS",
    ]
    try:
        for name in candidates:
            path = pygame.font.match_font(name, bold=bold)
            if path:
                return pygame.font.Font(path, size)
        return pygame.font.SysFont(None, size, bold=bold)
    except Exception:
        return BitmapFont(size)


def draw_text(surface, font, text, color, pos, max_width=None):
    rendered = font.render(str(text), True, color)
    if max_width and rendered.get_width() > max_width:
        while len(text) > 1 and rendered.get_width() > max_width:
            text = text[:-1]
            rendered = font.render(text + "...", True, color)
        surface.blit(rendered, pos)
    else:
        surface.blit(rendered, pos)
    return rendered.get_rect(topleft=pos)


def center_text(surface, font, text, color, rect):
    rendered = font.render(str(text), True, color)
    surface.blit(rendered, rendered.get_rect(center=rect.center))
    return rendered.get_rect(center=rect.center)
