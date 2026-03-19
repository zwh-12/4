"""
迷宫地图实体模块 - 实现迷宫生成和管理
"""

import random
from typing import Tuple, List, Set

from maze_game.interfaces.game_interfaces import IMazeMap


class MazeMap(IMazeMap):
    """
    迷宫地图类
    
    管理地图状态：网格大小、障碍物、宝藏位置
    """
    
    def __init__(self, grid_size: int = 10, 
                 obstacle_count: int = 12,
                 treasure_pos: Tuple[int, int] = (8, 8),
                 player_start_pos: Tuple[int, int] = (1, 1)):
        """
        初始化迷宫地图
        
        Args:
            grid_size: 网格大小（默认 10x10）
            obstacle_count: 障碍物数量
            treasure_pos: 宝藏位置
            player_start_pos: 玩家起始位置（用于确保不生成障碍物）
        """
        self._grid_size = grid_size
        self._treasure_pos = treasure_pos
        self._player_start_pos = player_start_pos
        
        # 生成障碍物
        self._obstacles: Set[Tuple[int, int]] = set()
        self._generate_obstacles(obstacle_count)
    
    def _generate_obstacles(self, count: int):
        """
        随机生成障碍物
        
        Args:
            count: 障碍物数量
        """
        px, py = self._player_start_pos
        tx, ty = self._treasure_pos
        
        # 保护位置（不能生成障碍物）
        protected_positions = {
            # 玩家起始位置
            self._player_start_pos,
            # 玩家周围的位置（确保玩家可以移动）
            (px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1),
            # 宝藏位置
            self._treasure_pos,
            # 宝藏周围的位置（确保可达）
            (tx - 1, ty), (tx + 1, ty), (tx, ty - 1), (tx, ty + 1),
        }
        
        attempts = 0
        max_attempts = count * 10
        
        while len(self._obstacles) < count and attempts < max_attempts:
            attempts += 1
            x = random.randint(0, self._grid_size - 1)
            y = random.randint(0, self._grid_size - 1)
            pos = (x, y)
            
            # 检查是否是保护位置
            if pos in protected_positions:
                continue
            
            # 检查边界
            if not self.is_valid_position(pos):
                continue
            
            self._obstacles.add(pos)
    
    @property
    def grid_size(self) -> int:
        """获取网格大小"""
        return self._grid_size
    
    @property
    def treasure_position(self) -> Tuple[int, int]:
        """获取宝藏位置"""
        return self._treasure_pos
    
    @property
    def obstacles(self) -> List[Tuple[int, int]]:
        """获取障碍物列表"""
        return list(self._obstacles)
    
    def is_valid_position(self, position: Tuple[int, int]) -> bool:
        """
        检查位置是否有效（在边界内）
        
        Args:
            position: 位置坐标 (x, y)
        
        Returns:
            是否有效
        """
        x, y = position
        return 0 <= x < self._grid_size and 0 <= y < self._grid_size
    
    def is_obstacle(self, position: Tuple[int, int]) -> bool:
        """
        检查位置是否是障碍物
        
        Args:
            position: 位置坐标 (x, y)
        
        Returns:
            是否是障碍物
        """
        return position in self._obstacles
    
    def is_treasure(self, position: Tuple[int, int]) -> bool:
        """
        检查位置是否是宝藏
        
        Args:
            position: 位置坐标 (x, y)
        
        Returns:
            是否是宝藏
        """
        return position == self._treasure_pos
    
    def get_random_empty_position(self, exclude_positions: List[Tuple[int, int]] = None) -> Tuple[int, int]:
        """
        获取随机空位置（用于生成道具）
        
        Args:
            exclude_positions: 需要排除的位置列表
        
        Returns:
            随机空位置
        """
        if exclude_positions is None:
            exclude_positions = []
        
        exclude_set = set(exclude_positions)
        exclude_set.add(self._treasure_pos)
        exclude_set.add(self._player_start_pos)
        exclude_set.update(self._obstacles)
        
        # 收集所有可用位置
        available_positions = []
        for x in range(self._grid_size):
            for y in range(self._grid_size):
                pos = (x, y)
                if pos not in exclude_set:
                    available_positions.append(pos)
        
        if not available_positions:
            # 如果没有可用位置，返回一个默认值（可能导致问题）
            return (0, 0)
        
        return random.choice(available_positions)
    
    def __str__(self) -> str:
        """字符串表示"""
        return f"MazeMap(size={self._grid_size}x{self._grid_size}, obstacles={len(self._obstacles)}, treasure={self._treasure_pos})"
    
    def __repr__(self) -> str:
        """详细字符串表示"""
        return self.__str__()
