"""
迷宫寻宝游戏 - 入口模块

负责依赖注入组装和启动游戏
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root.parent))

from maze_game.config.config_manager import create_config_manager
from maze_game.utils.logger import get_logger, EventType
from maze_game.entities.player import Player
from maze_game.entities.maze_map import MazeMap
from maze_game.components.renderer import create_renderer
from maze_game.components.input_handler import create_input_handler
from maze_game.core.game_engine import create_game_engine
from maze_game.plugins import load_powerup_plugins


def create_di_container():
    """
    创建依赖注入容器
    
    组装所有游戏组件
    
    Returns:
        游戏引擎实例
    """
    # 1. 配置管理器
    config = create_config_manager("config.json")
    
    # 2. 日志记录器
    log_level_str = config.get('log_level', 'INFO')
    log_file = config.get('log_file', 'game.log')
    log_level = getattr(__import__('logging'), log_level_str, 20)
    logger = get_logger(log_file, log_level)
    
    logger.config_loaded(f"配置文件 + 环境变量")
    
    # 3. 迷宫地图
    grid_size = config.get_int('grid_size', 10)
    obstacle_count = config.get_int('obstacle_count', 12)
    treasure_pos = tuple(config.get_list('treasure_pos', [8, 8]))
    player_start_pos = tuple(config.get_list('player_start_pos', [1, 1]))
    
    maze_map = MazeMap(
        grid_size=grid_size,
        obstacle_count=obstacle_count,
        treasure_pos=treasure_pos,
        player_start_pos=player_start_pos
    )
    
    # 4. 玩家
    initial_health = config.get_int('initial_health', 3)
    initial_score = config.get_int('initial_score', 0)
    
    player = Player(
        start_pos=player_start_pos,
        initial_health=initial_health,
        initial_score=initial_score
    )
    
    # 5. 渲染器
    renderer = create_renderer()
    
    # 6. 输入处理器
    input_handler = create_input_handler()
    
    # 7. 加载插件
    plugin_classes = load_powerup_plugins()
    logger.info(f"已加载 {len(plugin_classes)} 个道具插件", EventType.PLUGIN_LOADED)
    
    for cls in plugin_classes:
        logger.plugin_loaded(cls.__name__)
    
    # 8. 创建游戏引擎（注入所有依赖）
    engine = create_game_engine(
        config=config,
        logger=logger,
        maze_map=maze_map,
        player=player,
        renderer=renderer,
        input_handler=input_handler,
        plugin_classes=plugin_classes
    )
    
    return engine


def main():
    """游戏入口函数"""
    try:
        # 创建 DI 容器并获取游戏引擎
        engine = create_di_container()
        
        # 运行游戏
        engine.run()
        
    except KeyboardInterrupt:
        print("\n\n游戏被中断")
    except Exception as e:
        print(f"\n游戏发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n感谢游玩！")


if __name__ == "__main__":
    main()
