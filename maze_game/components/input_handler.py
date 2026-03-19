"""
输入处理组件模块 - 处理用户输入
"""

from typing import Optional

from maze_game.interfaces.game_interfaces import IInputHandler, Direction


class ConsoleInputHandler(IInputHandler):
    """
    控制台输入处理器
    
    负责获取和解析用户输入
    """
    
    def __init__(self):
        """初始化输入处理器"""
        # 方向映射
        self._direction_map = {
            'w': Direction.UP,
            'up': Direction.UP,
            's': Direction.DOWN,
            'down': Direction.DOWN,
            'a': Direction.LEFT,
            'left': Direction.LEFT,
            'd': Direction.RIGHT,
            'right': Direction.RIGHT,
        }
        
        # 退出命令
        self._quit_commands = {'q', 'quit', 'exit', '退出'}
    
    def get_input(self) -> str:
        """
        获取用户输入
        
        Returns:
            用户输入的字符串（小写、去空格）
        """
        try:
            user_input = input("\n移动 (w/a/s/d) 或 q 退出: ").lower().strip()
            return user_input
        except (EOFError, KeyboardInterrupt):
            # 处理输入中断（如 Ctrl+C）
            return 'q'
    
    def parse_direction(self, input_str: str) -> Optional[Direction]:
        """
        解析输入为方向
        
        Args:
            input_str: 用户输入
        
        Returns:
            Direction 枚举值，如果无效则返回 None
        """
        return self._direction_map.get(input_str)
    
    def is_quit(self, input_str: str) -> bool:
        """
        检查是否是退出命令
        
        Args:
            input_str: 用户输入
        
        Returns:
            是否是退出命令
        """
        return input_str in self._quit_commands
    
    def get_help_text(self) -> str:
        """
        获取帮助文本
        
        Returns:
            帮助信息字符串
        """
        return """
[游戏操作指南]
  移动:
    w 或 up    - 向上移动
    s 或 down  - 向下移动
    a 或 left  - 向左移动
    d 或 right - 向右移动
  
  其他:
    q 或 quit  - 退出游戏
    
[游戏目标]
  控制 @ 移动到 T（宝藏）的位置即可获胜！
  避开 #（障碍物）
  收集 ?（道具）获得增益效果
        """


def create_input_handler() -> ConsoleInputHandler:
    """
    创建输入处理器实例（工厂函数）
    
    Returns:
        ConsoleInputHandler 实例
    """
    return ConsoleInputHandler()
