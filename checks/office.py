"""Render both dashboard tabs using a dummy SDL driver. Run as python -m checks.office."""

import os

os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from game_dev_simulator.main import build_default_simulation
from game_dev_simulator.ui import GamePygameUI


def check():
    ui = GamePygameUI(build_default_simulation(42))
    theme = ui.theme
    screen = pygame.display.set_mode((theme.WINDOW_WIDTH, theme.WINDOW_HEIGHT))
    normal = pygame.font.SysFont(theme.FONT_NAME, theme.FONT_SIZE)
    title = pygame.font.SysFont(theme.FONT_NAME, theme.FONT_SIZE_TITLE, bold=True)
    for _ in range(52):
        ui._do_next_week()
        ui.update(0.1)
        for tab in ("office", "projects"):
            ui.center_mode = tab
            ui.draw(screen, normal, title)
        assert max(b.rect.bottom for b in ui.buttons) <= theme.WINDOW_HEIGHT - theme.LOG_HEIGHT
    assert ui.simulation.current_year == 2 and ui.simulation.studio.cash == 287977
    pygame.quit()


if __name__ == "__main__":
    check()
