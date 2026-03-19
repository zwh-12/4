"""
游戏引擎模块 - 核心游戏逻辑控制
"""

import random
from typing import Dict, Tuple, List, Optional

from maze_game.interfaces.game_interfaces import (
    IGameEngine, IConfigManager, ILogger, IMazeMap, IPlayer,
    IRenderer, IInputHandler, IPowerUp, Direction
)


class GameEngine(IGameEngine):
    """
    游戏引擎
    
    负责游戏主循环、状态管理、道具生成等核心逻辑
    使用依赖注入获取所有依赖
    """
    
    def __init__(self,
                 config: IConfigManager,
                 logger: ILogger,
                 maze_map: IMazeMap,
                 player: IPlayer,
                 renderer: IRenderer,
                 input_handler: IInputHandler,
                 plugin_classes: List[type]):
        """
        初始化游戏引擎
        
        Args:
            config: 配置管理器
            logger: 日志记录器
            maze_map: 迷宫地图
            player: 玩家
            renderer: 渲染器
            input_handler: 输入处理器
            plugin_classes: 道具插件类列表
        """
        self._config = config
        self._logger = logger
        self._maze_map = maze_map
        self._player = player
        self._renderer = renderer
        self._input_handler = input_handler
        self._plugin_classes = plugin_classes
        
        # 游戏状态
        self._running = False
        self._victory = False
        self._defeat = False
        
        # 道具管理
        self._powerups: Dict[Tuple[int, int], IPowerUp] = {}
        self._active_powerups: List[IPowerUp] = []  # 已拾取但效果持续的道具
        
        # 配置值缓存
        self._turn_delay = config.get_float('turn_delay', 0.1)
        self._powerup_spawn_chance = config.get_float('powerup_spawn_chance', 0.15)
        self._max_powerups_on_map = config.get_int('max_powerups_on_map', 3)
        
        # 回合计数
        self._turn_count = 0
    
    def initialize(self):
        """初始化游戏"""
        self._logger.game_start(f"(地图大小: {self._maze_map.grid_size}x{self._maze_map.grid_size})")
        self._running = True
        self._victory = False
        self._defeat = False
        self._turn_count = 0
        
        # 初始生成一些道具
        self._try_spawn_powerup()
        self._try_spawn_powerup()
    
    def run(self):
        """运行游戏主循环"""
        self.initialize()
        
        # 初始渲染
        self._renderer.clear_screen()
        self._renderer.render(self._maze_map, self._player, self._powerups)
        
        while self._running and not self._victory and not self._defeat:
            # 获取输入
            user_input = self._input_handler.get_input()
            
            # 检查退出
            if self._input_handler.is_quit(user_input):
                from maze_game.utils.logger import EventType
                self._logger.info("玩家主动退出游戏", EventType.GAME_END)
                break
            
            # 解析方向
            direction = self._input_handler.parse_direction(user_input)
            
            if direction:
                # 执行移动
                self._process_move(direction)
            else:
                self._renderer.show_message("无效指令，请使用 w/a/s/d 移动或 q 退出")
            
            # 检查游戏是否结束
            if self._victory or self._defeat:
                break
            
            # 清屏并重新渲染
            self._renderer.clear_screen()
            self._renderer.render(self._maze_map, self._player, self._powerups)
            
        # 游戏结束处理
        self._game_over()
    
    def _process_move(self, direction: Direction):
        """
        处理移动
        
        Args:
            direction: 移动方向
        """
        old_pos = self._player.position
        
        # 尝试移动
        moved = self._player.move(
            direction,
            self._maze_map.grid_size,
            self._maze_map.obstacles
        )
        
        if moved:
            new_pos = self._player.position
            self._logger.player_move(direction.value, old_pos, new_pos)
            
            # 检查是否到达宝藏
            if self._maze_map.is_treasure(new_pos):
                # 应用分数倍率
                score_gained = 100
                final_score = self._player.add_score(score_gained)
                self._logger.victory(final_score)
                self._victory = True
                return
            
            # 检查是否拾取道具
            self._check_powerup_collection(new_pos)
            
            # 更新回合
            self._turn_count += 1
            self._update_powerups()
            
            # 尝试生成新道具
            self._try_spawn_powerup()
        else:
            # 移动失败（撞墙或障碍物）
            self._renderer.show_message("无法移动到该位置！")
    
    def _check_powerup_collection(self, position: Tuple[int, int]):
        """
        检查并处理道具拾取
        
        Args:
            position: 当前位置
        """
        if position in self._powerups:
            powerup = self._powerups.pop(position)
            
            # 应用道具效果
            success = powerup.apply(self._player, self._logger)
            
            if success and not powerup.is_expired():
                # 如果是持续效果，加入活跃列表
                self._active_powerups.append(powerup)
            
            # 显示消息
            self._renderer.show_message(f"拾取了 {powerup.name}！{powerup.description}")
    
    def _update_powerups(self):
        """更新道具状态（每回合调用）"""
        # 更新玩家效果
        self._player.update_effects()
        
        # 更新活跃道具
        still_active = []
        for powerup in self._active_powerups:
            still_valid = powerup.on_turn_end(self._player, self._logger)
            if still_valid:
                still_active.append(powerup)
        self._active_powerups = still_active
    
    def _try_spawn_powerup(self):
        """尝试在地图上生成道具"""
        # 检查是否达到最大数量
        if len(self._powerups) >= self._max_powerups_on_map:
            return
        
        # 按概率生成
        if random.random() > self._powerup_spawn_chance:
            return
        
        # 检查是否有可用插件
        if not self._plugin_classes:
            return
        
        # 随机选择插件类
        plugin_class = random.choice(self._plugin_classes)
        
        # 创建道具实例
        try:
            powerup = plugin_class()
            
            # 获取随机空位置
            exclude_positions = list(self._powerups.keys())
            spawn_pos = self._maze_map.get_random_empty_position(exclude_positions)
            
            # 放置道具
            self._powerups[spawn_pos] = powerup
            from maze_game.utils.logger import EventType
            self._logger.info(f"道具生成: {powerup.name} 在 {spawn_pos}", EventType.GAME_START)
            
        except Exception as e:
            self._logger.error(f"生成道具失败: {e}")
    
    def _game_over(self):
        """游戏结束处理"""
        self._renderer.clear_screen()
        
        if self._victory:
            self._renderer.show_victory(self._player.score)
        elif self._defeat:
            self._renderer.show_defeat("生命值耗尽")
        else:
            # 玩家退出
            print(f"\n游戏结束，最终分数: {self._player.score}")
        
        self._logger.game_end(self._player.score)
        self._running = False
    
    def shutdown(self):
        """关闭游戏"""
        self._running = False
        from maze_game.utils.logger import EventType
        self._logger.info("游戏引擎已关闭", EventType.GAME_END)
    
    def is_running(self) -> bool:
        """检查游戏是否正在运行"""
        return self._running


def create_game_engine(
    config: IConfigManager,
    logger: ILogger,
    maze_map: IMazeMap,
    player: IPlayer,
    renderer: IRenderer,
    input_handler: IInputHandler,
    plugin_classes: List[type]
) -> GameEngine:
    """
    创建游戏引擎实例（工厂函数）
    
    Args:
        config: 配置管理器
        logger: 日志记录器
        maze_map: 迷宫地图
        player: 玩家
        renderer: 渲染器
        input_handler: 输入处理器
        plugin_classes: 道具插件类列表
    
    Returns:
        GameEngine 实例
    """
    return GameEngine(
        config=config,
        logger=logger,
        maze_map=maze_map,
        player=player,
        renderer=renderer,
        input_handler=input_handler,
        plugin_classes=plugin_classes
    )
