# FPS Raycaster

用 Python + Pygame 从零实现的第一人称射击游戏，基于 DDA 光线投射（Raycasting）算法渲染 3D 透视画面。TDD 驱动开发，41 个测试覆盖核心逻辑。

## 核心技术

- **DDA 光线投射** — Wolfenstein 3D 时代经典的 3D 渲染算法
- **垂直距离投影** — 消除鱼眼效果，距离越远墙壁越矮
- **z-buffer 遮挡** — 判断敌人精灵是否被墙壁遮挡
- **鼠标捕获** — `set_grab` 锁定光标，`get_rel` 获取相对移动量控制视角
- **角度偏移命中检测** — `atan(半径/距离)` 计算命中容差

## 游戏特性

| 特性 | 说明 |
|------|------|
| 3D 墙壁渲染 | 4 种墙壁类型，不同颜色，y-side 自动变暗 |
| 敌人 AI | 自动追踪 + 射击，billboard 精灵渲染 |
| 武器系统 | 射击冷却、弹药限制、角度偏移命中检测 |
| 多关卡 | 3 个关卡，难度递增，波次敌人生成 |
| 小地图 | 右上角实时显示墙壁、玩家、敌人位置 |
| HUD | 血条、弹药数、分数、关卡显示 |

## 运行环境

| 项目 | 环境 |
|------|------|
| **操作系统** | Windows 10 |
| **Python** | 3.10.20 |
| **Pygame** | 2.6.1 |
| **pytest** | 9.0.3 |

## 快速开始

```bash
# 使用 conda 环境
conda run -n flappy_bird pip install pygame pytest

# 进入项目目录
cd fps_game

# 运行游戏
conda run -n flappy_bird python main.py

# 运行测试
conda run -n flappy_bird python -m pytest tests/ -v
```

## 操作说明

| 按键 | 功能 |
|------|------|
| `W/A/S/D` | 前进 / 左移 / 后退 / 右移 |
| `鼠标移动` | 旋转视角 |
| `鼠标左键` | 射击 |
| `ENTER / SPACE` | 开始游戏 / 重新开始 |
| `R` | 重新开始当前关卡 |
| `ESC` | 释放鼠标 / 退出游戏 |

## 项目结构

```
fps_game/
├── main.py               # 游戏入口 + 主循环
├── game/
│   ├── constants.py      # 屏幕、FOV、颜色、武器/敌人参数
│   ├── player.py         # 玩家：WASD 移动、碰撞检测
│   ├── raycaster.py      # 核心：DDA 光线投射算法
│   ├── renderer.py       # 渲染管线：墙壁、精灵、HUD、小地图
│   ├── enemy.py          # 敌人：追踪 AI、射击
│   ├── weapon.py         # 武器：射击、弹药、命中检测
│   ├── map.py            # 地图：3 个关卡数据
│   ├── audio_manager.py  # 音效管理（可选）
│   └── game.py           # 状态机、波次系统、碰撞
├── tests/                # 41 个单元测试
│   ├── test_player.py
│   ├── test_raycaster.py
│   ├── test_enemy.py
│   ├── test_weapon.py
│   └── test_game.py
└── docs/superpowers/plans/
    └── 2026-06-06-fps.md # 实施计划
```

## 技术要点

### DDA 光线投射算法

```
1. 从玩家位置发射光线，方向 = 朝向 + FOV 偏移
2. 计算到下一个 x/y 网格线的距离 (delta_dist)
3. 每步跳到更近的网格线 (side_dist 小的优先)
4. 命中墙壁 → perpDist = sideDist - deltaDist
5. 墙壁高度 = 屏幕高度 / perpDist
```

### 碰撞检测（预检后提交）

```
1. 计算玩家新位置
2. 检查新位置四个角是否在墙壁内
3. 安全 → 更新坐标 | 不安全 → 取消移动
```

## License

MIT
