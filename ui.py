from pygame import *

BG_COLOR = (8, 12, 24)
WOLF_BLUE = (30, 56, 140)
WOLF_BLUE_HOVER = (52, 92, 184)
WOLF_DARK = (12, 16, 26)
WOLF_LIGHT = (225, 225, 225)
WOLF_SHADOW = (10, 10, 14)
WOLF_GOLD = (198, 165, 61)
WOLF_GOLD_DARK = (140, 110, 30)
WOLF_RED = (182, 24, 24)
WOLF_GREEN = (50, 200, 50)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


font.init()
font_title = font.Font(None, 84)
font_button = font.Font(None, 40)
font_status = font.Font(None, 40)
font_hud_small = font.Font(None, 20)


def render_text_with_outline(
    text: str,
    base_font,
    color,
    outline_color,
    shadow_color=None,
    outline_thickness=2,
    shadow_offset=(2, 2),
) -> Surface:
    base = base_font.render(text, True, color)
    w, h = (
        base.get_width() + outline_thickness * 2,
        base.get_height() + outline_thickness * 2,
    )
    surf = Surface(
        (
            w + (shadow_offset[0] if shadow_color else 0),
            h + (shadow_offset[1] if shadow_color else 0),
        ),
        SRCALPHA,
    )

    if shadow_color:
        shadow = base_font.render(text, True, shadow_color)
        surf.blit(
            shadow,
            (
                outline_thickness + shadow_offset[0],
                outline_thickness + shadow_offset[1],
            ),
        )

    outline = base_font.render(text, True, outline_color)
    for ox in range(-outline_thickness, outline_thickness + 1):
        for oy in range(-outline_thickness, outline_thickness + 1):
            if ox == 0 and oy == 0:
                continue
            surf.blit(outline, (outline_thickness + ox, outline_thickness + oy))

    surf.blit(base, (outline_thickness, outline_thickness))
    return surf


def render_pixel_label(
    text: str, base_font, color, outline_color=BLACK, shadow_color=WOLF_SHADOW, scale=2
) -> Surface:
    label = render_text_with_outline(
        text,
        base_font,
        color,
        outline_color,
        shadow_color,
        outline_thickness=1,
        shadow_offset=(2, 2),
    )
    w, h = label.get_size()
    scaled = transform.scale(label, (w * scale, h * scale))
    return scaled


def draw_retro_panel(surface: Surface, rect: Rect):
    shadow_offset = 6
    draw.rect(
        surface,
        WOLF_SHADOW,
        Rect(rect.x + shadow_offset, rect.y + shadow_offset, rect.w, rect.h),
        border_radius=8,
    )
    draw.rect(surface, (24, 42, 90), rect, border_radius=8)
    draw.rect(surface, WOLF_GOLD, rect, width=4, border_radius=8)
    inner = rect.inflate(-8, -8)

    draw.line(
        surface,
        WOLF_LIGHT,
        (inner.left + 2, inner.top + 2),
        (inner.right - 2, inner.top + 2),
        3,
    )
    draw.line(
        surface,
        WOLF_LIGHT,
        (inner.left + 2, inner.top + 2),
        (inner.left + 2, inner.bottom - 2),
        3,
    )
    draw.line(
        surface,
        WOLF_GOLD_DARK,
        (inner.left + 2, inner.bottom - 2),
        (inner.right - 2, inner.bottom - 2),
        3,
    )
    draw.line(
        surface,
        WOLF_GOLD_DARK,
        (inner.right - 2, inner.top + 2),
        (inner.right - 2, inner.bottom - 2),
        3,
    )


def draw_retro_button(surface: Surface, rect: Rect, text: str, hovered: bool):
    shadow_offset = 4
    draw.rect(
        surface,
        WOLF_SHADOW,
        Rect(rect.x + shadow_offset, rect.y + shadow_offset, rect.w, rect.h),
        border_radius=8,
    )
    fill_color = WOLF_BLUE_HOVER if hovered else WOLF_BLUE
    draw.rect(surface, fill_color, rect, border_radius=8)
    draw.rect(surface, WOLF_GOLD, rect, width=4, border_radius=8)
    inner = rect.inflate(-6, -6)
    draw.line(
        surface,
        WOLF_LIGHT,
        (inner.left + 2, inner.top + 2),
        (inner.right - 2, inner.top + 2),
        3,
    )
    draw.line(
        surface,
        WOLF_LIGHT,
        (inner.left + 2, inner.top + 2),
        (inner.left + 2, inner.bottom - 2),
        3,
    )
    draw.line(
        surface,
        WOLF_DARK,
        (inner.left + 2, inner.bottom - 2),
        (inner.right - 2, inner.bottom - 2),
        3,
    )
    draw.line(
        surface,
        WOLF_DARK,
        (inner.right - 2, inner.top + 2),
        (inner.right - 2, inner.bottom - 2),
        3,
    )
    label = render_text_with_outline(
        text,
        font_button,
        WHITE,
        BLACK,
        shadow_color=WOLF_SHADOW,
        outline_thickness=2,
        shadow_offset=(2, 2),
    )
    surface.blit(
        label,
        (rect.centerx - label.get_width() // 2, rect.centery - label.get_height() // 2),
    )


class RetroUI:
    def __init__(
        self, window_width: int, window_height: int, title: str = "MAZE WOLF"
    ) -> None:
        self.window_width = window_width
        self.window_height = window_height
        self.title = title

        self.menu_panel_rect = Rect(
            self.window_width // 2 - 360, self.window_height // 2 - 200, 720, 400
        )
        self.new_game_rect = Rect(
            self.window_width // 2 - 160, self.window_height // 2 - 30, 320, 60
        )
        self.exit_rect = Rect(
            self.window_width // 2 - 160, self.window_height // 2 + 60, 320, 60
        )

        self.level_announce_until = 0

    def draw_menu(self, surface: Surface, status_message: str = None) -> None:
        draw_retro_panel(surface, self.menu_panel_rect)

        title_surface = render_text_with_outline(
            self.title,
            font_title,
            WOLF_RED,
            BLACK,
            shadow_color=WOLF_SHADOW,
            outline_thickness=3,
            shadow_offset=(4, 4),
        )
        surface.blit(
            title_surface,
            (
                self.window_width // 2 - title_surface.get_width() // 2,
                self.menu_panel_rect.top + 30,
            ),
        )

        if status_message:
            color = (
                WOLF_GREEN
                if "выйграл" in status_message.lower()
                or "выиграл" in status_message.lower()
                else WOLF_RED
            )
            status_lbl = render_text_with_outline(
                status_message,
                font_status,
                color,
                BLACK,
                shadow_color=WOLF_SHADOW,
                outline_thickness=2,
                shadow_offset=(2, 2),
            )
            surface.blit(
                status_lbl,
                (
                    self.window_width // 2 - status_lbl.get_width() // 2,
                    self.menu_panel_rect.top + 130,
                ),
            )

        pos = mouse.get_pos()
        draw_retro_button(
            surface,
            self.new_game_rect,
            "Новая игра",
            self.new_game_rect.collidepoint(pos),
        )
        draw_retro_button(
            surface, self.exit_rect, "Выход", self.exit_rect.collidepoint(pos)
        )

    def draw_hud(self, surface: Surface, level: int) -> None:
        hud = render_pixel_label(
            f"LEVEL {level}",
            font_hud_small,
            WHITE,
            outline_color=BLACK,
            shadow_color=WOLF_SHADOW,
            scale=2,
        )
        surface.blit(hud, (10, 10))

        if time.get_ticks() < self.level_announce_until:
            announce = render_pixel_label(
                f"LEVEL {level}",
                font_hud_small,
                WOLF_GREEN,
                outline_color=BLACK,
                shadow_color=WOLF_SHADOW,
                scale=3,
            )
            surface.blit(announce, (12, 42))

    def handle_menu_event(self, e) -> str:
        if e.type == MOUSEBUTTONDOWN and e.button == 1:
            pos = mouse.get_pos()
            if self.new_game_rect.collidepoint(pos):
                return "new_game"
            if self.exit_rect.collidepoint(pos):
                return "exit"
        return None

    def start_level_announce(self, duration_ms: int = 1500) -> None:
        self.level_announce_until = time.get_ticks() + duration_ms


__all__ = [
    "RetroUI",
    "BG_COLOR",
]

