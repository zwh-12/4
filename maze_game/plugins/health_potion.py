"""
生命药水插件 - 恢复玩家生命值
"""

from maze_game.interfaces.game_interfaces import IPlayer, ILogger
from maze_game.plugins.base_powerup import BasePowerUp


class HealthPotion(BasePowerUp):
    """
    生命药水
    
    效果：立即恢复一定生命值
    符号：❤ (或 H)
    """
    
    def __init__(self, heal_amount: int = 1):
        """
        初始化生命药水
        
        Args:
            heal_amount: 恢复的生命值数量
        """
        super().__init__()
        self._heal_amount = heal_amount
    
    @property
    def name(self) -> str:
        """道具名称"""
        return "生命药水"
    
    @property
    def symbol(self) -> str:
        """道具在地图上的符号"""
        return "+"
    
    @property
    def description(self) -> str:
        """道具描述"""
        return f"恢复 {self._heal_amount} 点生命"
    
    def _apply_immediate_effect(self, player: IPlayer, logger: ILogger) -> bool:
        """
        应用即时效果 - 恢复生命值
        
        Args:
            player: 玩家对象
            logger: 日志记录器
        
        Returns:
            是否成功应用
        """
        old_health = player.health
        new_health = player.add_health(self._heal_amount)
        
        actual_heal = new_health - old_health
        if actual_heal > 0:
            from maze_game.utils.logger import EventType
            logger.info(
                f"生命药水生效！恢复了 {actual_heal} 点生命值（{old_health} -> {new_health}）",
                EventType.HEALTH_RESTORED
            )
            return True
        else:
            from maze_game.utils.logger import EventType
            logger.info("生命已满，无法恢复", EventType.HEALTH_RESTORED)
            return False


# 为了动态加载，提供创建函数
def create_powerup(heal_amount: int = 1) -> HealthPotion:
    """
    创建生命药水实例（工厂函数）
    
    Args:
        heal_amount: 恢复的生命值数量
    
    Returns:
        HealthPotion 实例
    """
    return HealthPotion(heal_amount)
