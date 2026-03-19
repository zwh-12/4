"""
游戏接口定义模块 - 所有抽象基类(ABC)接口
定义了游戏各组件的契约，确保模块间松耦合
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional, Any, Callable
from enum import Enum


class Direction(Enum):
    """移动方向枚举"""
    UP = 'w'
    DOWN = 's'
    LEFT = 'a'
    RIGHT = 'd'


class IConfigManager(ABC):
    """配置管理器接口"""
    
    @abstractmethod
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        pass
    
    @abstractmethod
    def get_int(self, key: str, default: int = 0) -> int:
        """获取整数配置项"""
        pass
    
    @abstractmethod
    def get_float(self, key: str, default: float = 0.0) -> float:
        """获取浮点数配置项"""
        pass
    
    @abstractmethod
    def get_bool(self, key: str, default: bool = False) -> bool:
        """获取布尔配置项"""
        pass
    
    @abstractmethod
    def get_list(self, key: str, default: List = None) -> List:
        """获取列表配置项"""
        pass


class ILogger(ABC):
    """日志记录器接口"""
    
    @abstractmethod
    def debug(self, message: str, event_type: Any = None):
        """记录 DEBUG 级别日志"""
        pass
    
    @abstractmethod
    def info(self, message: str, event_type: Any = None):
        """记录 INFO 级别日志"""
        pass
    
    @abstractmethod
    def warning(self, message: str, event_type: Any = None):
        """记录 WARNING 级别日志"""
        pass
    
    @abstractmethod
    def error(self, message: str, event_type: Any = None):
        """记录 ERROR 级别日志"""
        pass
    
    @abstractmethod
    def game_start(self, config_info: str = ""):
        """记录游戏开始事件"""
        pass
    
    @abstractmethod
    def game_end(self, final_score: int):
        """记录游戏结束事件"""
        pass
    
    @abstractmethod
    def player_move(self, direction: str, from_pos: Tuple[int, int], to_pos: Tuple[int, int]):
        """记录玩家移动事件"""
        pass
    
    @abstractmethod
    def powerup_collected(self, powerup_name: str, effect: str):
        """记录道具收集事件"""
        pass
    
    @abstractmethod
    def powerup_expired(self, powerup_name: str):
        """记录道具过期事件"""
        pass
    
    @abstractmethod
    def victory(self, score: int):
        """记录胜利事件"""
        pass
    
    @abstractmethod
    def defeat(self, reason: str):
        """记录失败事件"""
        pass
    
    @abstractmethod
    def plugin_loaded(self, plugin_name: str):
        """记录插件加载事件"""
        pass
    
    @abstractmethod
    def config_loaded(self, source: str):
        """记录配置加载事件"""
        pass


class IEntity(ABC):
    """游戏实体接口"""
    
    @property
    @abstractmethod
    def position(self) -> Tuple[int, int]:
        """获取实体位置"""
        pass
    
    @position.setter
    @abstractmethod
    def position(self, value: Tuple[int, int]):
        """设置实体位置"""
        pass


class IPlayer(IEntity):
    """玩家实体接口"""
    
    @property
    @abstractmethod
    def health(self) -> int:
        """获取生命值"""
        pass
    
    @property
    @abstractmethod
    def score(self) -> int:
        """获取分数"""
        pass
    
    @abstractmethod
    def add_health(self, amount: int) -> int:
        """增加生命值，返回增加后的值"""
        pass
    
    @abstractmethod
    def take_damage(self, amount: int) -> int:
        """受到伤害，返回剩余生命值"""
        pass
    
    @abstractmethod
    def add_score(self, amount: int) -> int:
        """增加分数，返回增加后的值"""
        pass
    
    @abstractmethod
    def move(self, direction: Direction, grid_size: int, obstacles: List[Tuple[int, int]]) -> bool:
        """
        移动玩家
        
        Args:
            direction: 移动方向
            grid_size: 网格大小
            obstacles: 障碍物位置列表
        
        Returns:
            是否成功移动
        """
        pass
    
    @abstractmethod
    def is_alive(self) -> bool:
        """检查玩家是否存活"""
        pass
    
    @abstractmethod
    def apply_score_multiplier(self, multiplier: float, duration: int):
        """
        应用分数倍率效果
        
        Args:
            multiplier: 倍率值
            duration: 持续回合数
        """
        pass
    
    @abstractmethod
    def update_effects(self):
        """更新效果状态（每回合调用）"""
        pass
    
    @abstractmethod
    def get_active_effects(self) -> List[Dict[str, Any]]:
        """获取当前激活的效果列表"""
        pass


class IMazeMap(ABC):
    """迷宫地图接口"""
    
    @property
    @abstractmethod
    def grid_size(self) -> int:
        """获取网格大小"""
        pass
    
    @property
    @abstractmethod
    def treasure_position(self) -> Tuple[int, int]:
        """获取宝藏位置"""
        pass
    
    @property
    @abstractmethod
    def obstacles(self) -> List[Tuple[int, int]]:
        """获取障碍物列表"""
        pass
    
    @abstractmethod
    def is_valid_position(self, position: Tuple[int, int]) -> bool:
        """检查位置是否有效（在边界内）"""
        pass
    
    @abstractmethod
    def is_obstacle(self, position: Tuple[int, int]) -> bool:
        """检查位置是否是障碍物"""
        pass
    
    @abstractmethod
    def is_treasure(self, position: Tuple[int, int]) -> bool:
        """检查位置是否是宝藏"""
        pass


class IPowerUp(ABC):
    """道具接口 - 所有道具插件必须实现"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """道具名称"""
        pass
    
    @property
    @abstractmethod
    def symbol(self) -> str:
        """道具在地图上的符号"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """道具描述"""
        pass
    
    @abstractmethod
    def apply(self, player: IPlayer, logger: ILogger) -> bool:
        """
        应用道具效果
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        
        Returns:
            是否成功应用
        """
        pass
    
    @abstractmethod
    def on_turn_end(self, player: IPlayer, logger: ILogger) -> bool:
        """
        回合结束时的回调（用于持续效果）
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        
        Returns:
            效果是否仍然有效
        """
        pass
    
    @abstractmethod
    def is_expired(self) -> bool:
        """检查效果是否已过期"""
        pass


class IRenderer(ABC):
    """渲染器接口"""
    
    @abstractmethod
    def render(self, maze_map: IMazeMap, player: IPlayer, powerups: Dict[Tuple[int, int], IPowerUp]):
        """
        渲染游戏画面
        
        Args:
            maze_map: 迷宫地图
            player: 玩家
            powerups: 地图上的道具字典 {位置: 道具}
        """
        pass
    
    @abstractmethod
    def clear_screen(self):
        """清屏"""
        pass
    
    @abstractmethod
    def show_message(self, message: str):
        """显示消息"""
        pass
    
    @abstractmethod
    def show_victory(self, score: int):
        """显示胜利画面"""
        pass
    
    @abstractmethod
    def show_defeat(self, reason: str):
        """显示失败画面"""
        pass


class IInputHandler(ABC):
    """输入处理器接口"""
    
    @abstractmethod
    def get_input(self) -> str:
        """
        获取用户输入
        
        Returns:
            用户输入的字符串
        """
        pass
    
    @abstractmethod
    def parse_direction(self, input_str: str) -> Optional[Direction]:
        """
        解析输入为方向
        
        Args:
            input_str: 用户输入
        
        Returns:
            Direction 枚举值，如果无效则返回 None
        """
        pass
    
    @abstractmethod
    def is_quit(self, input_str: str) -> bool:
        """检查是否是退出命令"""
        pass


class IPluginManager(ABC):
    """插件管理器接口"""
    
    @abstractmethod
    def load_plugins(self) -> List[IPowerUp]:
        """
        加载所有插件
        
        Returns:
            插件实例列表
        """
        pass
    
    @abstractmethod
    def get_plugin_classes(self) -> List[type]:
        """
        获取所有插件类
        
        Returns:
            插件类列表
        """
        pass
    
    @abstractmethod
    def create_random_powerup(self) -> Optional[IPowerUp]:
        """
        随机创建一个道具
        
        Returns:
            道具实例，如果失败则返回 None
        """
        pass


class IGameEngine(ABC):
    """游戏引擎接口"""
    
    @abstractmethod
    def initialize(self):
        """初始化游戏"""
        pass
    
    @abstractmethod
    def run(self):
        """运行游戏主循环"""
        pass
    
    @abstractmethod
    def shutdown(self):
        """关闭游戏"""
        pass
    
    @abstractmethod
    def is_running(self) -> bool:
        """检查游戏是否正在运行"""
        pass
