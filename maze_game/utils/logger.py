"""
日志系统模块 - 提供游戏日志记录功能
支持同时输出到控制台和文件，带时间戳和事件类型
"""

import logging
import sys
from datetime import datetime
from typing import Optional
from enum import Enum


class EventType(Enum):
    """游戏事件类型枚举"""
    GAME_START = "GAME_START"
    GAME_END = "GAME_END"
    MOVE = "MOVE"
    COLLISION = "COLLISION"
    POWERUP_COLLECTED = "POWERUP_COLLECTED"
    POWERUP_EXPIRED = "POWERUP_EXPIRED"
    DAMAGE_TAKEN = "DAMAGE_TAKEN"
    HEALTH_RESTORED = "HEALTH_RESTORED"
    SCORE_CHANGED = "SCORE_CHANGED"
    VICTORY = "VICTORY"
    DEFEAT = "DEFEAT"
    CONFIG_LOADED = "CONFIG_LOADED"
    PLUGIN_LOADED = "PLUGIN_LOADED"
    ERROR = "ERROR"


class GameLogger:
    """
    游戏日志记录器
    
    特性：
    - 同时输出到控制台和文件
    - 每条日志带时间戳和事件类型
    - 支持不同日志级别
    """
    
    _instance: Optional['GameLogger'] = None
    
    def __new__(cls, log_file: str = "game.log", level: int = logging.INFO):
        """单例模式确保只有一个日志实例"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, log_file: str = "game.log", level: int = logging.INFO):
        if self._initialized:
            return
            
        self._initialized = True
        self.logger = logging.getLogger("MazeGame")
        self.logger.setLevel(level)
        
        # 清除已有处理器（避免重复）
        self.logger.handlers.clear()
        
        # 创建格式化器
        formatter = logging.Formatter(
            '[%(asctime)s] [%(event_type)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # 文件处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8', mode='w')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        self._event_type = EventType.GAME_START
    
    def log(self, message: str, event_type: EventType = EventType.GAME_START, level: int = logging.INFO):
        """
        记录日志
        
        Args:
            message: 日志消息
            event_type: 事件类型
            level: 日志级别
        """
        event_type_value = event_type.value if event_type else EventType.GAME_START.value
        extra = {'event_type': event_type_value}
        self.logger.log(level, message, extra=extra)
    
    def debug(self, message: str, event_type: EventType = EventType.GAME_START):
        """记录 DEBUG 级别日志"""
        self.log(message, event_type, logging.DEBUG)
    
    def info(self, message: str, event_type: EventType = EventType.GAME_START):
        """记录 INFO 级别日志"""
        self.log(message, event_type, logging.INFO)
    
    def warning(self, message: str, event_type: EventType = EventType.ERROR):
        """记录 WARNING 级别日志"""
        self.log(message, event_type, logging.WARNING)
    
    def error(self, message: str, event_type: EventType = EventType.ERROR):
        """记录 ERROR 级别日志"""
        self.log(message, event_type, logging.ERROR)
    
    def game_start(self, config_info: str = ""):
        """记录游戏开始事件"""
        self.info(f"游戏开始 {config_info}", EventType.GAME_START)
    
    def game_end(self, final_score: int):
        """记录游戏结束事件"""
        self.info(f"游戏结束，最终分数: {final_score}", EventType.GAME_END)
    
    def player_move(self, direction: str, from_pos: tuple, to_pos: tuple):
        """记录玩家移动事件"""
        self.info(f"玩家移动: {direction} 从 {from_pos} 到 {to_pos}", EventType.MOVE)
    
    def powerup_collected(self, powerup_name: str, effect: str):
        """记录道具收集事件"""
        self.info(f"拾取道具: {powerup_name} - 效果: {effect}", EventType.POWERUP_COLLECTED)
    
    def powerup_expired(self, powerup_name: str):
        """记录道具过期事件"""
        self.info(f"道具效果过期: {powerup_name}", EventType.POWERUP_EXPIRED)
    
    def victory(self, score: int):
        """记录胜利事件"""
        self.info(f"🎉 找到宝藏！胜利！分数: {score}", EventType.VICTORY)
    
    def defeat(self, reason: str):
        """记录失败事件"""
        self.info(f"游戏失败: {reason}", EventType.DEFEAT)
    
    def plugin_loaded(self, plugin_name: str):
        """记录插件加载事件"""
        self.info(f"插件已加载: {plugin_name}", EventType.PLUGIN_LOADED)
    
    def config_loaded(self, source: str):
        """记录配置加载事件"""
        self.info(f"配置已加载: {source}", EventType.CONFIG_LOADED)


def get_logger(log_file: str = "game.log", level: int = logging.INFO) -> GameLogger:
    """
    获取日志记录器实例（工厂函数）
    
    Args:
        log_file: 日志文件路径
        level: 日志级别
    
    Returns:
        GameLogger 实例
    """
    return GameLogger(log_file, level)
