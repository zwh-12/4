"""
插件包初始化模块 - 负责动态加载所有道具插件
"""

import importlib
import inspect
import os
from pathlib import Path
from typing import List, Type

from maze_game.interfaces.game_interfaces import IPowerUp
from maze_game.plugins.base_powerup import BasePowerUp


def load_powerup_plugins() -> List[Type[BasePowerUp]]:
    """
    动态加载所有道具插件类
    
    扫描 plugins 目录，自动发现并加载所有继承 BasePowerUp 的类
    
    Returns:
        道具插件类列表
    """
    plugin_classes = []
    
    # 获取当前包目录
    package_dir = Path(__file__).parent
    package_name = __name__
    
    # 遍历目录中的所有 .py 文件
    for file_path in package_dir.glob("*.py"):
        file_name = file_path.stem
        
        # 跳过 __init__.py 和 base_powerup.py
        if file_name in ("__init__", "base_powerup"):
            continue
        
        try:
            # 动态导入模块
            module_name = f"{package_name}.{file_name}"
            module = importlib.import_module(module_name)
            
            # 查找模块中所有继承 BasePowerUp 的类
            for name, obj in inspect.getmembers(module, inspect.isclass):
                # 检查是否是 BasePowerUp 的子类（但不是 BasePowerUp 本身）
                if (issubclass(obj, BasePowerUp) and 
                    obj is not BasePowerUp and
                    not inspect.isabstract(obj)):
                    plugin_classes.append(obj)
                    
        except Exception as e:
            print(f"警告：加载插件模块 {file_name} 失败: {e}")
    
    return plugin_classes


def get_plugin_instances() -> List[IPowerUp]:
    """
    获取所有插件的实例
    
    Returns:
        道具插件实例列表
    """
    classes = load_powerup_plugins()
    instances = []
    
    for cls in classes:
        try:
            instance = cls()
            instances.append(instance)
        except Exception as e:
            print(f"警告：创建插件实例 {cls.__name__} 失败: {e}")
    
    return instances


# 导出
__all__ = [
    'BasePowerUp',
    'load_powerup_plugins',
    'get_plugin_instances',
]
