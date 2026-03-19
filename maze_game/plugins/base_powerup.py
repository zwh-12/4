"""
道具基类模块 - 所有道具插件的抽象基类
定义了道具的基本行为和接口
"""

from abc import abstractmethod
from typing import Optional

from maze_game.interfaces.game_interfaces import IPowerUp, IPlayer, ILogger


class BasePowerUp(IPowerUp):
    """
    道具基类
    
    所有道具插件必须继承此类并实现抽象方法
    支持即时效果和持续效果
    """
    
    def __init__(self):
        """初始化道具"""
        self._remaining_turns: int = 0  # 效果剩余回合数，0表示即时效果
        self._is_active: bool = False   # 效果是否激活
    
    @property
    @abstractmethod
    def name(self) -> str:
        """道具名称"""
        pass
    
    @property
    @abstractmethod
    def symbol(self) -> str:
        """道具在地图上的符号（单字符）"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """道具描述"""
        pass
    
    @property
    def remaining_turns(self) -> int:
        """获取效果剩余回合数"""
        return self._remaining_turns
    
    @property
    def is_active(self) -> bool:
        """检查效果是否激活"""
        return self._is_active and self._remaining_turns > 0
    
    @abstractmethod
    def _apply_immediate_effect(self, player: IPlayer, logger: ILogger) -> bool:
        """
        应用即时效果（子类必须实现）
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        
        Returns:
            是否成功应用
        """
        pass
    
    def _on_effect_start(self, player: IPlayer, logger: ILogger):
        """
        效果开始时的回调（可选重写）
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        """
        pass
    
    def _on_effect_tick(self, player: IPlayer, logger: ILogger):
        """
        每回合效果触发时的回调（可选重写）
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        """
        pass
    
    def _on_effect_end(self, player: IPlayer, logger: ILogger):
        """
        效果结束时的回调（可选重写）
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        """
        pass
    
    def apply(self, player: IPlayer, logger: ILogger) -> bool:
        """
        应用道具效果
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        
        Returns:
            是否成功应用
        """
        try:
            # 应用即时效果
            success = self._apply_immediate_effect(player, logger)
            
            if success:
                # 如果有持续回合，激活效果
                if self._remaining_turns > 0:
                    self._is_active = True
                    self._on_effect_start(player, logger)
                
                # 记录日志
                effect_desc = self._get_effect_description()
                logger.powerup_collected(self.name, effect_desc)
            
            return success
        
        except Exception as e:
            logger.error(f"应用道具 {self.name} 时出错: {e}")
            return False
    
    def on_turn_end(self, player: IPlayer, logger: ILogger) -> bool:
        """
        回合结束时的回调
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        
        Returns:
            效果是否仍然有效
        """
        if not self._is_active:
            return False
        
        if self._remaining_turns > 0:
            # 触发效果
            self._on_effect_tick(player, logger)
            
            # 减少剩余回合
            self._remaining_turns -= 1
            
            # 检查效果是否结束
            if self._remaining_turns <= 0:
                self._on_effect_end(player, logger)
                logger.powerup_expired(self.name)
                self._is_active = False
                return False
            
            return True
        
        return False
    
    def is_expired(self) -> bool:
        """检查效果是否已过期"""
        if self._remaining_turns == 0:
            # 即时效果，应用后即过期
            return not self._is_active
        return self._remaining_turns <= 0
    
    def _get_effect_description(self) -> str:
        """
        获取效果描述（用于日志）
        
        Returns:
            效果描述字符串
        """
        if self._remaining_turns > 0:
            return f"{self.description}（持续{self._remaining_turns}回合）"
        return self.description
    
    def __str__(self) -> str:
        """字符串表示"""
        return f"{self.name}({self.symbol}): {self.description}"
    
    def __repr__(self) -> str:
        """详细字符串表示"""
        return f"{self.__class__.__name__}(name='{self.name}', symbol='{self.symbol}', remaining_turns={self._remaining_turns})"
