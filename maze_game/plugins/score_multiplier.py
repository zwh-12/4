"""
分数加倍插件 - 接下来若干回合分数翻倍
"""

from maze_game.interfaces.game_interfaces import IPlayer, ILogger
from maze_game.plugins.base_powerup import BasePowerUp


class ScoreMultiplier(BasePowerUp):
    """
    分数加倍器
    
    效果：接下来若干回合内获得的分数翻倍
    符号：× (或 X)
    """
    
    def __init__(self, multiplier: float = 2.0, duration: int = 8):
        """
        初始化分数加倍器
        
        Args:
            multiplier: 倍率值（默认 2.0 表示双倍）
            duration: 持续回合数
        """
        super().__init__()
        self._multiplier = multiplier
        self._duration = duration
        self._remaining_turns = duration  # 设置持续回合
    
    @property
    def name(self) -> str:
        """道具名称"""
        return "分数加倍"
    
    @property
    def symbol(self) -> str:
        """道具在地图上的符号"""
        return "×"
    
    @property
    def description(self) -> str:
        """道具描述"""
        return f"接下来 {self._duration} 回合分数 ×{self._multiplier:.1f}"
    
    def _apply_immediate_effect(self, player: IPlayer, logger: ILogger) -> bool:
        """
        应用即时效果 - 激活分数倍率
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        
        Returns:
            是否成功应用
        """
        # 应用分数倍率效果到玩家
        player.apply_score_multiplier(self._multiplier, self._duration)
        
        logger.info(
            f"分数加倍激活！接下来 {self._duration} 回合分数 ×{self._multiplier:.1f}",
            EventType.POWERUP_COLLECTED
        )
        return True
    
    def _on_effect_start(self, player: IPlayer, logger: ILogger):
        """效果开始时的回调"""
        # 效果已在 _apply_immediate_effect 中应用
        pass
    
    def _on_effect_tick(self, player: IPlayer, logger: ILogger):
        """每回合效果触发时的回调"""
        # 倍率效果由 Player 类管理，这里不需要额外操作
        pass
    
    def _on_effect_end(self, player: IPlayer, logger: ILogger):
        """效果结束时的回调"""
        from maze_game.utils.logger import EventType
        logger.info(f"分数加倍效果结束（×{self._multiplier:.1f}）", EventType.POWERUP_EXPIRED)


# 为了动态加载，提供创建函数
def create_powerup(multiplier: float = 2.0, duration: int = 8) -> ScoreMultiplier:
    """
    创建分数加倍器实例（工厂函数）
    
    Args:
        multiplier: 倍率值
        duration: 持续回合数
    
    Returns:
        ScoreMultiplier 实例
    """
    return ScoreMultiplier(multiplier, duration)
