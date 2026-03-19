"""
渲染组件模块 - 处理游戏画面渲染
"""

import os
import sys
from typing import Dict, Tuple, List, Any

from maze_game.interfaces.game_interfaces import IRenderer, IMazeMap, IPlayer, IPowerUp


class ConsoleRenderer(IRenderer):
    """
    控制台渲染器
    
    负责在控制台显示游戏画面
    """
    
    def __init__(self):
        """初始化渲染器"""
        self._symbols = {
            'empty': '.',      # 空地
            'player': '@',     # 玩家
            'treasure': 'T',   # 宝藏
            'obstacle': '#',   # 障碍物
        }
    
    def clear_screen(self):
        """清屏"""
        # 使用 ANSI 转义码清屏，比 os.system 更可靠
        print('\033[2J\033[H', end='')
        sys.stdout.flush()
    
    def render(self, maze_map: IMazeMap, player: IPlayer, 
               powerups: Dict[Tuple[int, int], IPowerUp]):
        """
        渲染游戏画面
        
        Args:
            maze_map: 迷宫地图
            player: 玩家
            powerups: 地图上的道具字典 {位置: 道具}
        """
        grid_size = maze_map.grid_size
        player_pos = player.position
        treasure_pos = maze_map.treasure_position
        obstacles = set(maze_map.obstacles)
        
        # 打印顶部边框
        print("+" + "-" * (grid_size * 2 - 1) + "+")
        
        # 打印地图
        for x in range(grid_size):
            row = ["|"]  # 左边框
            for y in range(grid_size):
                pos = (x, y)
                
                # 确定该位置的符号
                if pos == player_pos:
                    symbol = self._symbols['player']
                elif pos == treasure_pos:
                    symbol = self._symbols['treasure']
                elif pos in obstacles:
                    symbol = self._symbols['obstacle']
                elif pos in powerups:
                    symbol = powerups[pos].symbol
                else:
                    symbol = self._symbols['empty']
                
                row.append(symbol)
                # 添加空格分隔（除了最后一个）
                if y < grid_size - 1:
                    row.append(' ')
            
            row.append("|")  # 右边框
            print(''.join(row))
        
        # 打印底部边框
        print("+" + "-" * (grid_size * 2 - 1) + "+")
        
        # 打印状态信息
        self._render_status(player, powerups)
    
    def _render_status(self, player: IPlayer, powerups: Dict[Tuple[int, int], IPowerUp]):
        """
        渲染状态信息
        
        Args:
            player: 玩家
            powerups: 地图上的道具
        """
        print(f"\n生命: {'♥' * player.health} ({player.health})")
        print(f"分数: {player.score}")
        
        # 显示活跃效果
        active_effects = player.get_active_effects()
        if active_effects:
            print("\n[活跃效果]")
            for effect in active_effects:
                if effect['type'] == 'score_multiplier':
                    multiplier = effect['multiplier']
                    turns = effect['remaining_turns']
                    print(f"  ×{multiplier:.1f} 分数倍率（还剩 {turns} 回合）")
        
        # 显示地图上的道具
        if powerups:
            print(f"\n[地图上的道具] {len(powerups)} 个")
            for pos, powerup in powerups.items():
                print(f"  {powerup.symbol} {powerup.name} 在 {pos}")
        
        # 操作提示移到输入处显示，这里只显示图例
        print("\n[图例] @:玩家 T:宝藏 #:障碍 +:生命药水 ×:分数加倍")
    
    def show_message(self, message: str):
        """
        显示消息
        
        Args:
            message: 消息内容
        """
        print(f"\n>>> {message}")
    
    def show_victory(self, score: int):
        """
        显示胜利画面
        
        Args:
            score: 最终分数
        """
        print("\n" + "=" * 40)
        print("           🎉 恭喜胜利！🎉")
        print("=" * 40)
        print(f"\n       你找到了宝藏！")
        print(f"\n       最终分数: {score}")
        print("\n" + "=" * 40)
    
    def show_defeat(self, reason: str):
        """
        显示失败画面
        
        Args:
            reason: 失败原因
        """
        print("\n" + "=" * 40)
        print("           💀 游戏结束 💀")
        print("=" * 40)
        print(f"\n       {reason}")
        print("\n" + "=" * 40)


def create_renderer() -> ConsoleRenderer:
    """
    创建渲染器实例（工厂函数）
    
    Returns:
        ConsoleRenderer 实例
    """
    return ConsoleRenderer()
