"""
组件包 - 游戏组件（渲染器、输入处理器等）
"""

from maze_game.components.renderer import ConsoleRenderer, create_renderer
from maze_game.components.input_handler import ConsoleInputHandler, create_input_handler

__all__ = [
    'ConsoleRenderer',
    'create_renderer',
    'ConsoleInputHandler',
    'create_input_handler',
]
