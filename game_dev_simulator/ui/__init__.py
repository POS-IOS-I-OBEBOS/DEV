"""Keep the text interface usable without Pygame."""

from .cli import GameCLI, run_cli

__all__ = ["GameCLI", "GamePygameUI", "run_cli", "DEFAULT_THEME", "Theme"]


def __getattr__(name):
    if name == "GamePygameUI":
        from .pygame_ui import GamePygameUI
        return GamePygameUI
    if name in {"DEFAULT_THEME", "Theme"}:
        from . import theme
        return getattr(theme, name)
    raise AttributeError(name)
