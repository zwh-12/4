"""
接口包 - 所有抽象基类接口定义
"""

from maze_game.interfaces.game_interfaces import (
    Direction,
    IConfigManager,
    ILogger,
    IEntity,
    IPlayer,
    IMazeMap,
    IPowerUp,
    IRenderer,
    IInputHandler,
    IPluginManager,
    IGameEngine,
)

__all__ = [
    'Direction',
    'IConfigManager',
    'ILogger',
    'IEntity',
    'IPlayer',
    'IMazeMap',
    'IPowerUp',
    'IRenderer',
    'IInputHandler',
    'IPluginManager',
    'IGameEngine',
]
