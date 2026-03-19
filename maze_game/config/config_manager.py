"""
配置管理模块 - 支持 JSON 配置文件和环境变量覆盖
优先级：环境变量 > config.json > 代码默认值
"""

import json
import os
from typing import Any, Dict, List, Optional
from pathlib import Path

from maze_game.interfaces.game_interfaces import IConfigManager


class ConfigManager(IConfigManager):
    """
    配置管理器
    
    特性：
    - 从 JSON 文件加载配置
    - 环境变量可覆盖任何配置项
    - 支持类型安全的获取方法
    """
    
    # 环境变量前缀
    ENV_PREFIX = "MAZE_"
    
    # 默认配置
    DEFAULT_CONFIG = {
        "grid_size": 10,
        "initial_health": 3,
        "initial_score": 0,
        "obstacle_count": 12,
        "powerup_spawn_chance": 0.15,  # 每回合生成道具的概率
        "max_powerups_on_map": 3,      # 地图上最多同时存在的道具数
        "player_start_pos": [1, 1],
        "treasure_pos": [8, 8],
        "log_level": "INFO",
        "log_file": "game.log",
        "plugins_dir": "plugins",
        "turn_delay": 0.1,             # 回合间隔（秒）
        "score_multiplier_duration": 8,  # 分数加倍持续回合
        "health_potion_amount": 1,      # 生命药水恢复量
    }
    
    def __init__(self, config_file: str = "config.json"):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径（相对于 config 目录）
        """
        self._config: Dict[str, Any] = {}
        self._config_file = config_file
        self._load_config()
    
    def _get_config_path(self) -> str:
        """获取配置文件的完整路径"""
        # 获取当前文件所在目录
        current_dir = Path(__file__).parent
        config_path = current_dir / self._config_file
        
        # 如果配置文件不存在，使用默认配置创建
        if not config_path.exists():
            self._create_default_config(config_path)
        
        return str(config_path)
    
    def _create_default_config(self, config_path: Path):
        """创建默认配置文件"""
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self.DEFAULT_CONFIG, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"警告：无法创建默认配置文件: {e}")
    
    def _load_config(self):
        """加载配置（文件 + 环境变量）"""
        # 1. 从默认配置开始
        self._config = self.DEFAULT_CONFIG.copy()
        
        # 2. 从 JSON 文件加载（如果存在）
        config_path = self._get_config_path()
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                file_config = json.load(f)
                self._config.update(file_config)
        except Exception as e:
            print(f"警告：无法加载配置文件 {config_path}: {e}，使用默认配置")
        
        # 3. 环境变量覆盖
        self._apply_env_overrides()
    
    def _apply_env_overrides(self):
        """应用环境变量覆盖"""
        for key in self._config.keys():
            env_key = f"{self.ENV_PREFIX}{key.upper()}"
            env_value = os.environ.get(env_key)
            
            if env_value is not None:
                # 根据默认值类型转换环境变量值
                default_value = self._config[key]
                converted_value = self._convert_env_value(env_value, default_value)
                self._config[key] = converted_value
    
    def _convert_env_value(self, env_value: str, default_value: Any) -> Any:
        """
        将环境变量字符串转换为适当的类型
        
        Args:
            env_value: 环境变量值
            default_value: 默认值（用于确定类型）
        
        Returns:
            转换后的值
        """
        if isinstance(default_value, bool):
            return env_value.lower() in ('true', '1', 'yes', 'on')
        elif isinstance(default_value, int):
            try:
                return int(env_value)
            except ValueError:
                return default_value
        elif isinstance(default_value, float):
            try:
                return float(env_value)
            except ValueError:
                return default_value
        elif isinstance(default_value, list):
            try:
                # 尝试解析 JSON 数组
                return json.loads(env_value)
            except json.JSONDecodeError:
                # 如果不是 JSON，按逗号分割
                return [item.strip() for item in env_value.split(',')]
        else:
            return env_value
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项
        
        Args:
            key: 配置键
            default: 默认值
        
        Returns:
            配置值
        """
        return self._config.get(key, default)
    
    def get_int(self, key: str, default: int = 0) -> int:
        """获取整数配置项"""
        value = self.get(key, default)
        try:
            return int(value)
        except (ValueError, TypeError):
            return default
    
    def get_float(self, key: str, default: float = 0.0) -> float:
        """获取浮点数配置项"""
        value = self.get(key, default)
        try:
            return float(value)
        except (ValueError, TypeError):
            return default
    
    def get_bool(self, key: str, default: bool = False) -> bool:
        """获取布尔配置项"""
        value = self.get(key, default)
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in ('true', '1', 'yes', 'on')
        return bool(value)
    
    def get_list(self, key: str, default: List = None) -> List:
        """获取列表配置项"""
        if default is None:
            default = []
        value = self.get(key, default)
        if isinstance(value, list):
            return value
        return default
    
    def set(self, key: str, value: Any):
        """
        设置配置项（运行时）
        
        Args:
            key: 配置键
            value: 配置值
        """
        self._config[key] = value
    
    def get_all(self) -> Dict[str, Any]:
        """获取所有配置"""
        return self._config.copy()
    
    def reload(self):
        """重新加载配置"""
        self._load_config()


def create_config_manager(config_file: str = "config.json") -> ConfigManager:
    """
    创建配置管理器实例（工厂函数）
    
    Args:
        config_file: 配置文件路径
    
    Returns:
        ConfigManager 实例
    """
    return ConfigManager(config_file)
