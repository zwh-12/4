"""
玩家实体模块 - 实现玩家属性和行为
"""

from typing import Tuple, List, Dict, Any, Optional
from copy import deepcopy

from maze_game.interfaces.game_interfaces import IPlayer, Direction


class Player(IPlayer):
    """
    玩家实体类
    
    管理玩家状态：位置、生命值、分数、效果
    """
    
    def __init__(self, start_pos: Tuple[int, int] = (1, 1), 
                 initial_health: int = 3, 
                 initial_score: int = 0):
        """
        初始化玩家
        
        Args:
            start_pos: 起始位置 (x, y)
            initial_health: 初始生命值
            initial_score: 初始分数
        """
        self._position = list(start_pos)
        self._health = initial_health
        self._score = initial_score
        
        # 效果系统
        self._score_multiplier: float = 1.0
        self._multiplier_duration: int = 0
        self._active_effects: List[Dict[str, Any]] = []
    
    @property
    def position(self) -> Tuple[int, int]:
        """获取玩家位置"""
        return tuple(self._position)
    
    @position.setter
    def position(self, value: Tuple[int, int]):
        """设置玩家位置"""
        self._position = list(value)
    
    @property
    def health(self) -> int:
        """获取生命值"""
        return self._health
    
    @property
    def score(self) -> int:
        """获取分数"""
        return self._score
    
    def add_health(self, amount: int) -> int:
        """
        增加生命值
        
        Args:
            amount: 增加的数量
        
        Returns:
            增加后的生命值
        """
        self._health += amount
        return self._health
    
    def take_damage(self, amount: int) -> int:
        """
        受到伤害
        
        Args:
            amount: 伤害值
        
        Returns:
            剩余生命值
        """
        self._health -= amount
        return self._health
    
    def add_score(self, amount: int) -> int:
        """
        增加分数（自动应用倍率）
        
        Args:
            amount: 基础分数
        
        Returns:
            增加后的总分数
        """
        # 应用分数倍率
        actual_amount = int(amount * self._score_multiplier)
        self._score += actual_amount
        return self._score
    
    def move(self, direction: Direction, grid_size: int, 
             obstacles: List[Tuple[int, int]]) -> bool:
        """
        移动玩家
        
        Args:
            direction: 移动方向
            grid_size: 网格大小
            obstacles: 障碍物位置列表
        
        Returns:
            是否成功移动
        """
        x, y = self._position
        
        # 计算新位置
        if direction == Direction.UP:
            x -= 1
        elif direction == Direction.DOWN:
            x += 1
        elif direction == Direction.LEFT:
            y -= 1
        elif direction == Direction.RIGHT:
            y += 1
        
        # 检查边界
        if not (0 <= x < grid_size and 0 <= y < grid_size):
            return False
        
        # 检查障碍物
        if (x, y) in obstacles:
            return False
        
        # 更新位置
        self._position = [x, y]
        return True
    
    def is_alive(self) -> bool:
        """检查玩家是否存活"""
        return self._health > 0
    
    def apply_score_multiplier(self, multiplier: float, duration: int):
        """
        应用分数倍率效果
        
        Args:
            multiplier: 倍率值
            duration: 持续回合数
        """
        self._score_multiplier = multiplier
        self._multiplier_duration = duration
        
        # 添加到活跃效果列表
        self._active_effects.append({
            'type': 'score_multiplier',
            'multiplier': multiplier,
            'remaining_turns': duration
        })
    
    def update_effects(self):
        """更新效果状态（每回合调用）"""
        # 更新分数倍率
        if self._multiplier_duration > 0:
            self._multiplier_duration -= 1
            if self._multiplier_duration <= 0:
                self._score_multiplier = 1.0
        
        # 更新活跃效果列表
        new_effects = []
        for effect in self._active_effects:
            if effect['type'] == 'score_multiplier':
                effect['remaining_turns'] -= 1
                if effect['remaining_turns'] > 0:
                    new_effects.append(effect)
        self._active_effects = new_effects
    
    def get_active_effects(self) -> List[Dict[str, Any]]:
        """获取当前激活的效果列表"""
        return deepcopy(self._active_effects)
    
    def get_score_multiplier(self) -> float:
        """获取当前分数倍率"""
        return self._score_multiplier
    
    def get_multiplier_turns_remaining(self) -> int:
        """获取分数倍率剩余回合数"""
        return self._multiplier_duration
    
    def __str__(self) -> str:
        """字符串表示"""
        return f"Player(pos={self.position}, health={self._health}, score={self._score})"
    
    def __repr__(self) -> str:
        """详细字符串表示"""
        effects = f", effects={len(self._active_effects)}" if self._active_effects else ""
        return f"Player(pos={self.position}, health={self._health}, score={self._score}{effects})"
