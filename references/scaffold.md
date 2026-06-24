# 项目脚手架

> **阶段**: 03 | **前置**: PLAN.md + ASSETS.md | **输出**: `project.godot` + `STRUCTURE.md` + 脚本桩

---

## 本阶段做什么

> 大白话：搭项目骨架，就像盖房子先打地基、搭钢筋架子。
>
> 你要做的就是根据上一阶段的开发计划，创建一个能跑起来的 Godot 空项目——目录结构建好、配置文件写好、核心脚本的"空壳"（叫脚本桩）先放好、主要场景的节点树先搭好。虽然什么功能都还没有，但项目能编译通过、能正常启动。
>
> 简单说：**搭架子、建目录、写空壳、验通过**，确保项目基础结构是正确的。

---

## 1. 目的

项目脚手架（就是项目骨架，把目录结构和基础文件先搭好）阶段的核心目的是搭建一个可以成功编译和运行的 Godot 项目骨架，为后续的资产生成和脚本编写打好基础。

### 本阶段产出：
1. **可编译的 Godot 项目**：`project.godot` 配置正确，目录结构完整
2. **架构设计文档**：`STRUCTURE.md` 描述项目结构和核心系统
3. **脚本桩文件**：所有核心脚本的空实现（有类定义、信号、函数签名，但无具体逻辑）
4. **场景桩文件**：主要场景的 `.tscn` 文件（节点树结构，无美术资源）
5. **构建验证通过**：`godot --headless --check-only` 无错误

> **什么是脚本桩？** 就是只有函数名和参数、里面写 `pass`（空语句）的脚本文件。相当于先把"坑"占好，后面再填具体逻辑。好处是能提前验证整体架构对不对。

---

## 2. 操作步骤（按顺序执行）

### 步骤 1：检查工具链

**做什么**：确认 Godot 引擎和 Python 环境可用，工作目录存在。

**为什么这么做**：磨刀不误砍柴工。先确认工具都能用，不然后面写了半天发现跑不了。

**检查命令**：
```bash
# 检查 Godot 版本
godot --version

# 检查 Python
python3 --version

# 确认工作目录存在
ls -la /data/user/work/godogen-project/
```

如果 Godot 不可用，需要安装或配置环境变量。

### 步骤 2：读取参考资料

**做什么**：读取之前阶段的输出文件，搞清楚要搭什么样的架子。

**为什么这么做**：脚手架必须跟计划一致，不能自己瞎搭。

**必读文件**：
- `PLAN.md` — 了解游戏类型、核心系统、开发计划
- `ASSETS.md` — 了解美术风格、资源需求
- `reference.png` — 视觉参考

### 步骤 3：设计架构

**做什么**：根据游戏类型设计项目结构和核心系统，包括目录结构、场景树、脚本类、自动加载、信号流等。

**为什么这么做**：先设计后动手，避免建到一半发现结构不对要推倒重来。

**设计要点**：
1. 确定目录结构（场景、脚本、资源放哪）
2. 确定场景树结构（主场景、子场景怎么组织）
3. 确定脚本类和继承关系
4. 确定自动加载（AutoLoad，全局单例，任何地方都能访问的对象）单例
5. 确定信号流和模块间通信方式

### 步骤 4：编写 project.godot

**做什么**：创建 Godot 项目配置文件，设置项目名称、分辨率、输入映射、自动加载、主场景等。

**为什么这么做**：这是 Godot 项目的"身份证"，没有这个文件 Godot 不认这个项目。

**必须配置的项**：
- 项目名称和描述
- 渲染设置（分辨率、渲染器）
- 输入映射（按键对应什么动作）
- 自动加载列表
- 主场景路径

### 步骤 5：编写 STRUCTURE.md

**做什么**：输出架构设计文档，把步骤 3 的设计结果记录下来。

**为什么这么做**：后面写代码的时候要照着这个来，而且结构变了也要更新这个文档。相当于项目的"建筑图纸"。

### 步骤 6：创建脚本桩

**做什么**：为所有核心系统创建脚本文件，包含类定义、导出变量、信号定义、函数签名（空实现）。

**为什么这么做**：先把"接口"定好，后面写具体逻辑时就有了框架，不容易写乱。

**脚本桩包含什么**：
- `extends` 声明（继承什么节点）
- `class_name` 全局类名
- 信号定义（signal）
- 导出变量（@export）
- 节点引用（@onready）
- 函数签名，函数体写 `pass`

### 步骤 7：创建场景桩

**做什么**：为主要场景创建 `.tscn` 文件，包含节点树结构。

**为什么这么做**：场景是 Godot 的核心组织方式，先把节点树搭好，后面往里填内容就方便了。

### 步骤 8：验证构建

**做什么**：运行 Godot 命令行验证项目可以成功编译。

**为什么这么做**：这是本阶段的"毕业考试"——能编译通过说明架子搭对了。

**验证命令**：
```bash
godot --headless --path /data/user/work/godogen-project --check-only
```

> 如果有错误，修复后重新验证，直到构建通过为止。

---

## 3. project.godot 配置示例

### 3.1 2D 游戏配置

```ini
; Engine configuration file.
; 引擎配置文件。最好用编辑器 UI 编辑，但我们这里是程序化生成的。
; It's best edited using the editor UI and not by hand,
; but in our case we are generating it programmatically.

config_version=5

[application]

config/name="游戏名称"
config/description="游戏描述"
run/main_scene="res://scenes/main.tscn"    ; 主场景路径，游戏启动时加载
config/features=PackedStringArray("4.2", "GL Compatibility")
config/icon="res://icon.svg"

[autoload]
; 自动加载（AutoLoad）：全局单例，任何脚本都能直接访问
GameManager="*res://scripts/managers/game_manager.gd"
AudioManager="*res://scripts/managers/audio_manager.gd"

[display]

window/size/viewport_width=1280    ; 视口宽度
window/size/viewport_height=720    ; 视口高度
window/size/window_width_override=1280
window/size/window_height_override=720
window/stretch/mode="canvas_items"  ; 拉伸模式：按画布元素缩放
window/stretch/aspect="keep"        ; 保持宽高比

[input]
; 输入映射：把物理按键映射为逻辑动作名，代码里用动作名而不是具体按键
move_left={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":65,"key_label":0,"unicode":0,"echo":false,"script":null)
, Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194319,"key_label":0,"unicode":0,"echo":false,"script":null)
]
}
move_right={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":68,"key_label":0,"unicode":0,"echo":false,"script":null)
, Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194321,"key_label":0,"unicode":0,"echo":false,"script":null)
]
}
move_up={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":87,"key_label":0,"unicode":0,"echo":false,"script":null)
, Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194320,"key_label":0,"unicode":0,"echo":false,"script":null)
]
}
move_down={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":83,"key_label":0,"unicode":0,"echo":false,"script":null)
, Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194322,"key_label":0,"unicode":0,"echo":false,"script":null)
]
}
jump={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":32,"key_label":0,"unicode":0,"echo":false,"script":null)
, Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194306,"key_label":0,"unicode":0,"echo":false,"script":null)
]
}
interact={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194309,"key_label":0,"unicode":0,"echo":false,"script":null)
, Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":69,"key_label":0,"unicode":0,"echo":false,"script":null)
]
}
pause={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_tools_ver":"1","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194305,"key_label":0,"unicode":0,"echo":false,"script":null)
]
}

[physics]

common/physics_ticks_per_second=60  ; 物理帧率，每秒 60 次物理计算
```

### 3.2 3D 游戏配置（补充）

在 2D 配置基础上添加/修改：

```ini
[rendering]

renderer/rendering_method="gl_compatibility"   ; 渲染方式：GL 兼容模式
renderer/rendering_method.mobile="gl_compatibility"
environment/defaults/default_clear_color=Color(0.1, 0.1, 0.15, 1)  ; 默认背景色
```

### 3.3 标准输入映射参考

| 动作名 | 键位 | 用途 |
|-------|------|------|
| `move_left` | A / 左方向键 | 向左移动 |
| `move_right` | D / 右方向键 | 向右移动 |
| `move_up` | W / 上方向键 | 向上移动 / 前进 |
| `move_down` | S / 下方向键 | 向下移动 / 后退 |
| `jump` | Space / 上方向键 | 跳跃 |
| `interact` | E / Enter | 交互 |
| `attack` | Mouse Button Left / J | 攻击 |
| `pause` | Escape | 暂停 |
| `ui_accept` | Enter / Space | UI 确认 |
| `ui_cancel` | Escape | UI 取消 |

> 注意：`ui_*` 开头的动作是 Godot 内置的 UI 输入，不需要手动定义。

---

## 4. STRUCTURE.md 格式

项目架构文档保存在项目根目录：

```
/data/user/work/godogen-project/STRUCTURE.md
```

### 完整模板

```markdown
# 项目架构文档

## 一、基本信息

- **项目名称**：
- **游戏类型**：
- **引擎版本**：Godot 4.x
- **脚本语言**：GDScript

## 二、目录结构

```
project/
├── project.godot              # 项目配置文件（Godot 引擎读的）
├── icon.svg                   # 项目图标
├── scenes/                    # 场景文件（.tscn）
│   ├── main.tscn              # 主入口场景
│   ├── main_menu.tscn         # 主菜单
│   ├── game.tscn              # 游戏主场景
│   ├── game_over.tscn          # 游戏结束
│   └── pause_menu.tscn           # 暂停菜单
├── scripts/                   # 脚本文件（.gd）
│   ├── player.gd               # 玩家控制
│   ├── enemy.gd               # 敌人基类
│   └── managers/             # 管理器（AutoLoad 全局单例）
│       ├── game_manager.gd    # 游戏状态管理
│       └── audio_manager.gd   # 音频管理
├── assets/                    # 资源文件
│   ├── sprites/               # 精灵图（2D 角色/物体图片）
│   ├── textures/              # 纹理（3D 模型表面贴图）
│   ├── audio/                 # 音效和音乐
│   ├── fonts/                 # 字体
│   └── models/               # 3D 模型（如需要）
├── ui/                       # UI 场景
│   ├── hud.tscn               # 游戏内 HUD
│   └── components/            # UI 组件
└── shaders/                   # 着色器（如需要，控制渲染效果的小程序）
```

## 三、核心系统

### 1. 游戏状态管理（GameManager）

- **类型**：AutoLoad 单例（全局唯一，任何地方都能访问）
- **脚本**：`scripts/managers/game_manager.gd`
- **职责**：
  - 管理游戏全局状态（菜单/游戏中/暂停/结束）
  - 管理分数、生命值等全局数据
  - 场景切换控制
  - 游戏事件分发
- **信号**（signals，Godot 里的事件通知机制）：
  - `game_started` — 游戏开始
  - `game_over` — 游戏结束
  - `score_changed(new_score: int)` — 分数变化
  - `health_changed(new_health: int)` — 生命值变化

### 2. 玩家系统（Player）

- **类型**：CharacterBody2D / CharacterBody3D
- **脚本**：`scripts/player.gd`
- **场景**：`scenes/player.tscn`
- **职责**：
  - 玩家输入处理
  - 移动和物理
  - 生命值管理
  - 攻击/交互
- **信号**：
  - `died` — 玩家死亡
  - `took_damage(amount: int)` — 受到伤害
  - `collected_item(item_type: String)` — 收集物品

### 3. 敌人系统（Enemy）

- **类型**：CharacterBody2D / CharacterBody3D
- **脚本**：`scripts/enemy.gd`
- **职责**：
  - AI 行为
  - 移动和巡逻
  - 攻击玩家
  - 生命值管理

### 4. 关卡系统（Level）

- **类型**：Node2D / Node3D
- **脚本**：`scripts/level.gd`
- **职责**：
  - 关卡内容管理
  - 敌人出生点
  - 收集物管理
  - 关卡完成检测

### 5. UI 系统

详见「UI 架构」章节

## 四、场景流转图

```
main.tscn (主入口)
  │
  ├──→ main_menu.tscn (主菜单)
  │       │
  │       └── [开始游戏] → game.tscn
  │
  ├──→ game.tscn (游戏场景)
  │       ├── Player (玩家)
  │       ├── Level (关卡)
  │       ├── Enemies (敌人)
  │       └── HUD (UI)
  │              │
  │              └── [暂停] → pause_menu.tscn
  │
  └──→ game_over.tscn (游戏结束)
          │
          └── [重新开始] → game.tscn
          └── [返回菜单] → main_menu.tscn
```

## 五、信号流设计

```
玩家输入
  │
  ▼
Player 脚本
  │
  ├──→ 移动/跳跃（物理）
  ├──→ 攻击（调用敌人）
  └──→ 信号：took_damage（受伤事件）
          │
          ▼
    GameManager（全局管理器）
          │
          ├──→ 更新生命值
          ├──→ 信号：health_changed（生命值变化事件）
          │        │
          │        ▼
          │      HUD 更新显示
          │
          └──→ 生命归零 → 信号：game_over（游戏结束事件）
                   │
                   ▼
             切换到游戏结束场景
```

## 六、架构规则

1. **单一职责**：每个脚本只负责一件事
2. **信号优先**：模块间通过信号通信，减少直接引用
3. **组合优于继承**：优先使用节点组合而非深层继承
4. **数据驱动**：配置数据与逻辑分离
5. **管理器单例**：全局系统使用 AutoLoad
```

---

## 5. 场景构建器概念

### 什么是场景构建器

场景构建器（Scene Builder，就是用代码自动拼场景的工具脚本）是一种设计模式，将场景的创建逻辑封装在专门的构建脚本中，而不是在运行时手动拼接节点。

### 为什么使用场景构建器

1. **程序化生成关卡**：可以用代码生成复杂的关卡布局
2. **便于测试**：可以快速生成不同配置的场景
3. **数据驱动**：从数据配置生成场景，而非硬编码
4. **便于迭代**：修改生成参数即可调整场景

### 场景构建器示例

```gdscript
# scripts/builders/level_builder.gd
# 关卡构建器 - 负责根据配置数据构建关卡场景

extends Node

## 根据关卡数据构建关卡场景
class_name LevelBuilder

## 构建关卡
## @param level_data: 关卡配置数据（字典格式）
## @returns: 构建好的关卡节点
func build_level(level_data: Dictionary) -> Node2D:
    # 创建关卡根节点
    var level := Node2D.new()
    level.name = "Level"
    
    # 构建瓦片地图（如果有瓦片数据）
    if "tiles" in level_data:
        var tile_map := _build_tilemap(level_data.tiles)
        level.add_child(tile_map)
    
    # 放置玩家出生点（标记点，后面玩家会生成在这里）
    if "player_spawn" in level_data:
        var spawn_marker := Marker2D.new()
        spawn_marker.name = "PlayerSpawn"
        spawn_marker.position = level_data.player_spawn
        level.add_child(spawn_marker)
    
    # 放置敌人（遍历敌人数组，逐个生成）
    if "enemies" in level_data:
        for enemy_data in level_data.enemies:
            var enemy := _spawn_enemy(enemy_data)
            level.add_child(enemy)
    
    # 放置收集物
    if "collectibles" in level_data:
        for item_data in level_data.collectibles:
            var item := _spawn_collectible(item_data)
            level.add_child(item)
    
    return level

# 内部函数：构建瓦片地图
func _build_tilemap(tile_data: Array) -> TileMap:
    var tile_map := TileMap.new()
    # 设置 TileMap 配置...（瓦片集、图层等）
    return tile_map

# 内部函数：生成单个敌人
func _spawn_enemy(enemy_data: Dictionary) -> Node2D:
    var enemy_scene := preload("res://scenes/enemy.tscn")  # 预加载敌人场景
    var enemy := enemy_scene.instantiate()                  # 实例化（创建一个副本）
    enemy.position = enemy_data.get("position", Vector2.ZERO)
    enemy.type = enemy_data.get("type", "basic")
    return enemy

# 内部函数：生成单个收集物
func _spawn_collectible(item_data: Dictionary) -> Area2D:
    var item_scene := preload("res://scenes/collectible.tscn")
    var item := item_scene.instantiate()
    item.position = item_data.get("position", Vector2.ZERO)
    item.item_type = item_data.get("type", "coin")
    return item
```

### 使用方式

```gdscript
# 在游戏场景中使用构建器
@onready var level_builder: LevelBuilder = LevelBuilder.new()

func _ready() -> void:
    # 关卡配置数据（实际项目中可能从 JSON 或资源文件读取）
    var level_data := {
        "player_spawn": Vector2(100, 400),
        "enemies": [
            {"position": Vector2(300, 400), "type": "basic"},  # 普通敌人
            {"position": Vector2(500, 400), "type": "fast"}    # 快速敌人
        ],
        "collectibles": [
            {"position": Vector2(200, 350), "type": "coin"},  # 金币
        ]
    }
    
    # 构建关卡并添加到场景
    var level := level_builder.build_level(level_data)
    add_child(level)
```

---

## 6. UI 架构

### UI 系统使用 Godot 的 Control 节点系统，遵循以下架构原则。

### UI 分层结构

```
Game (主游戏节点)
  ├── World (游戏世界 - Node2D/3D)
  │     ├── Player
  │     └── Level
  │
  └── CanvasLayer (UI 层 - 在游戏世界之上绘制，不会被游戏物体遮挡)
        ├── HUD (游戏内界面)
        │     ├── HealthBar
        │     ├── ScoreLabel
        │     └── ...
        │
        ├── PauseMenu (暂停菜单)
        │     ├── ResumeButton
        │     ├── RestartButton
        │     └── QuitButton
        │
        └── GameOverUI (游戏结束)
              ├── FinalScore
              └── RestartButton
```

### UI 脚本示例

#### HUD 脚本：

```gdscript
# scripts/ui/hud.gd
# HUD（平视显示器）- 显示生命值、分数等游戏信息
extends CanvasLayer
class_name HUD

# 节点引用 - 用 @onready 在 _ready 时获取节点
@onready var health_bar: ProgressBar = $MarginContainer/VBoxContainer/HealthBar
@onready var score_label: Label = $MarginContainer/VBoxContainer/ScoreLabel

func _ready() -> void:
    # 连接 GameManager 的信号（事件），数据变化时自动更新 UI
    GameManager.health_changed.connect(_on_health_changed)
    GameManager.score_changed.connect(_on_score_changed)

## 更新生命值显示 - 当生命值变化时调用
func _on_health_changed(new_health: int) -> void:
    health_bar.value = new_health

## 更新分数显示 - 当分数变化时调用
func _on_score_changed(new_score: int) -> void:
    score_label.text = "分数: %d" % new_score

## 显示伤害数字（动画效果）- 预留接口，后面实现
func show_damage_number(position: Vector2, amount: int) -> void:
    pass
```

#### 主菜单脚本：

```gdscript
# scripts/ui/main_menu.gd
# 主菜单界面
extends Control
class_name MainMenu

# 使用场景唯一名称（% 前缀）获取节点，不怕节点路径变
@onready var start_button: Button = %StartButton
@onready var quit_button: Button = %QuitButton

func _ready() -> void:
    # 连接按钮点击信号
    start_button.pressed.connect(_on_start_pressed)
    quit_button.pressed.connect(_on_quit_pressed)

# 开始游戏按钮点击
func _on_start_pressed() -> void:
    GameManager.start_game()

# 退出按钮点击
func _on_quit_pressed() -> void:
    get_tree().quit()
```

### UI 命名约定

- 使用 `@onready` 获取节点引用（在 `_ready` 时初始化，避免空引用错误）
- 使用场景唯一名称（Unique Name in Scene）用 `%` 前缀获取
- UI 逻辑与游戏逻辑分离，UI 只通过信号与游戏逻辑通信
- UI 动画使用 AnimationPlayer 或 Tween（补间动画，用来做平滑过渡）

---

## 7. 架构规则

### 规则一：场景优先，代码辅助

Godot 的核心优势是场景系统。优先使用场景编辑器（.tscn 文件）组织节点，而不是用代码动态创建一切。

**正确做法**：
- 玩家角色做成独立场景（player.tscn）
- 敌人做成独立场景（enemy.tscn）
- 每个 UI 做成独立场景
- 主场景实例化子场景

**避免**：
- 不要全部用代码 `new()` 创建所有节点
- 不要把所有逻辑写在一个巨大的脚本里

### 规则二：信号优先，减少耦合

模块之间通过信号（signal，就是事件通知）通信，而不是直接引用。

**好的做法**：
```gdscript
# Player.gd - 玩家脚本
signal died               # 死亡信号
signal took_damage(amount) # 受伤信号

func take_damage(amount: int) -> void:
    health -= amount
    took_damage.emit(amount)  # 发出（发射）受伤信号
    if health <= 0:
        died.emit()           # 发出死亡信号

# GameManager.gd - 游戏管理器
func _ready() -> void:
    # 监听玩家的信号
    player.died.connect(_on_player_died)
    player.took_damage.connect(_on_player_took_damage)
```

**不好的做法**：
```gdscript
# Player.gd 直接调用 GameManager（紧耦合 - 改一个另一个也得改）
func take_damage(amount: int) -> void:
    health -= amount
    GameManager.update_health(health)  # 直接调用，耦合太紧
```

### 规则三：管理器使用 AutoLoad

全局系统（游戏状态、音频、存档等）使用 AutoLoad（自动加载）单例模式。

**常用管理器列表**：

| 管理器 | 职责 |
|--------|------|
| GameManager | 游戏状态、分数、全局事件 |
| AudioManager | 音效、背景音乐、音量控制 |
| SaveManager | 存档、读档、设置持久化 |
| SceneManager | 场景切换、过渡动画 |

### 规则四：资源路径规范

- 所有资源路径使用 `res://` 前缀（res = resource，项目资源根目录）
- 目录组织清晰，按类型分类
- 文件名使用小写字母 + 下划线（snake_case）
- 场景文件名和脚本文件名对应

```
好：player.gd / player.tscn
坏：Player.gd / PlayerScene.tscn
```

### 规则五：脚本组织

脚本组织遵循以下约定（从上到下的顺序）：

1. **extends** 声明在文件顶部（继承什么节点）
2. **class_name** 用于全局可访问的类
3. **信号**定义在 extends 之后
4. **@export** 导出变量（在编辑器里能看到和修改的变量）
5. **@onready** 节点引用
6. **变量**
7. **_ready()** 初始化函数
8. **_process() / _physics_process()** 每帧执行的函数
9. **公共函数**
10. **私有函数**（下划线开头，表示外部不该直接调用）

示例：

```gdscript
extends CharacterBody2D
class_name Player

# ========== 信号 ==========
signal died                          # 死亡信号
signal took_damage(amount: int)      # 受伤信号

# ========== 导出变量（编辑器可见）==========
@export var speed: float = 200.0          # 移动速度
@export var jump_force: float = -400.0    # 跳跃力（负数=向上）
@export var max_health: int = 100         # 最大生命值

# ========== 节点引用 ==========
@onready var sprite: AnimatedSprite2D = $AnimatedSprite2D  # 精灵节点
@onready var collision: CollisionShape2D = $CollisionShape2D  # 碰撞形状

# ========== 普通变量 ==========
var health: int = 100           # 当前生命值
var is_grounded: bool = false   # 是否在地面上

# ========== 生命周期函数 ==========
func _ready() -> void:
    health = max_health  # 初始化生命值

func _physics_process(delta: float) -> void:
    _handle_input(delta)  # 处理输入
    _check_ground()       # 检测地面
    move_and_slide()      # 执行移动

# ========== 公共函数 ==========
# 受到伤害 - 外部可以调用
func take_damage(amount: int) -> void:
    health -= amount
    took_damage.emit(amount)
    if health <= 0:
        _die()

# ========== 私有函数（下划线开头，内部使用）==========
# 处理玩家输入
func _handle_input(delta: float) -> void:
    pass

# 检测是否在地面上
func _check_ground() -> void:
    is_grounded = is_on_floor()

# 玩家死亡
func _die() -> void:
    died.emit()
    queue_free()  # 从场景中移除自己
```

### 规则六：预制场景组合

优先使用场景组合（把多个小场景拼在一起）而非深层继承。Godot 的场景系统本身就是组合模式的最佳实践。

**好的做法**：
- 有一个基础敌人场景（enemy_base.tscn）
- 不同类型的敌人通过添加不同组件
- 用脚本组合行为，而不是继承链

**避免**：
- 不要创建超过 2-3 层的深继承链
- 不要为每种敌人做一个子类

### 规则七：输入动作，不要硬编码

所有输入使用 InputMap 动作（输入映射），不要在代码里写死具体的按键。

```gdscript
# 好 - 用动作名，改按键不用改代码
func _handle_input() -> void:
    var direction := Input.get_axis("move_left", "move_right")
    velocity.x = direction * speed

# 不好 - 硬编码按键，想换键就得改代码
func _input(event: InputEvent) -> void:
    if event is InputEventKey and event.keycode == KEY_A:
        velocity.x = -speed
```

---

## 8. 脚本桩生成脚本

可以使用 Python 脚本批量生成项目脚手架：

```python
# /data/user/work/scaffold_project.py
"""
Godot 项目脚手架生成脚本
一键创建目录结构、project.godot、核心脚本桩
"""
import os
import json

PROJECT_ROOT = "/data/user/work/godogen-project"

def create_directories():
    """创建目录结构 - 把所有需要的文件夹先建好"""
    dirs = [
        "scenes",
        "scripts",
        "scripts/managers",
        "scripts/ui",
        "assets/sprites",
        "assets/textures",
        "assets/audio",
        "assets/fonts",
        "ui",
        "ui/components",
    ]
    for d in dirs:
        os.makedirs(os.path.join(PROJECT_ROOT, d), exist_ok=True)
    print("目录结构创建完成")

def create_project_godot():
    """创建 project.godot 配置文件"""
    config = '''; Engine configuration file.
config_version=5

[application]
config/name="MyGame"
run/main_scene="res://scenes/main.tscn"
config/features=PackedStringArray("4.2", "GL Compatibility")

[autoload]
GameManager="*res://scripts/managers/game_manager.gd"
AudioManager="*res://scripts/managers/audio_manager.gd"

[display]
window/size/viewport_width=1280
window/size/viewport_height=720
window/stretch/mode="canvas_items"
window/stretch/aspect="keep"

[physics]
common/physics_ticks_per_second=60
'''
    with open(os.path.join(PROJECT_ROOT, "project.godot"), "w") as f:
        f.write(config)
    print("project.godot 创建完成")

def create_script_stubs():
    """创建脚本桩文件 - 只有函数签名，没有具体逻辑"""
    scripts = {
        # 游戏管理器 - 全局单例
        "scripts/managers/game_manager.gd": '''extends Node
class_name GameManager

## 游戏状态枚举（MENU=菜单, PLAYING=游戏中, PAUSED=暂停, GAME_OVER=结束）
enum GameState { MENU, PLAYING, PAUSED, GAME_OVER }

## 当前游戏状态
var current_state: GameState = GameState.MENU

## 分数
var score: int = 0

## 生命值
var health: int = 100

## 信号
signal game_started                     # 游戏开始信号
signal game_over                        # 游戏结束信号
signal score_changed(new_score: int)    # 分数变化信号
signal health_changed(new_health: int)  # 生命值变化信号

## 开始游戏 - 重置数据，切换到游戏场景
func start_game() -> void:
    current_state = GameState.PLAYING
    score = 0
    health = 100
    game_started.emit()
    get_tree().change_scene_to_file("res://scenes/game.tscn")

## 游戏结束
func end_game() -> void:
    current_state = GameState.GAME_OVER
    game_over.emit()

## 增加分数
func add_score(amount: int) -> void:
    score += amount
    score_changed.emit(score)

## 受到伤害
func take_damage(amount: int) -> void:
    health = max(0, health - amount)
    health_changed.emit(health)
    if health <= 0:
        end_game()
''',
        # 音频管理器 - 全局单例
        "scripts/managers/audio_manager.gd": '''extends Node
class_name AudioManager

## 播放音效
func play_sfx(sound_path: String) -> void:
    pass

## 播放音乐
func play_music(music_path: String) -> void:
    pass

## 停止音乐
func stop_music() -> void:
    pass

## 设置音量
func set_volume(volume: float) -> void:
    pass
''',
    }
    
    for path, content in scripts.items():
        full_path = os.path.join(PROJECT_ROOT, path)
        with open(full_path, "w") as f:
            f.write(content)
    print(f"创建了 {len(scripts)} 个脚本桩")

def main():
    create_directories()     # 第一步：建目录
    create_project_godot()   # 第二步：建配置
    create_script_stubs()    # 第三步：建脚本桩
    print("项目脚手架生成完成！")

if __name__ == "__main__":
    main()
```

运行方式：
```bash
python3 /data/user/work/scaffold_project.py
```

---

## 9. 构建验证

脚手架创建完成后，必须通过以下命令验证项目可以正常构建：

```bash
# 语法检查（headless 无头模式 - 不显示窗口，只在后台运行）
godot --headless --path /data/user/work/godogen-project --check-only 2>&1

# 检查退出码应为 0（0 表示成功）
echo "Exit code: $?"
```

> **什么是无头模式（headless）？** 就是不打开图形界面，只在命令行里运行 Godot。用于自动化构建、CI/CD 等场景。

### 常见构建错误及修复：

| 错误 | 原因 | 修复方法 |
|------|------|----------|
| `Couldn't load script` | 脚本文件不存在或路径错误 | 检查脚本路径，确保文件存在 |
| `Parse Error` | 脚本语法错误 | 检查 GDScript 语法 |
| `Identifier not found` | 变量/类名拼写错误 | 检查变量名拼写 |
| `No loader found for resource` | 资源路径错误 | 检查 res:// 路径是否正确 |
| `Main scene has not been set` | 未设置主场景 | 在 project.godot 中设置 main_scene |

### 验证通过标准

- [ ] `godot --check-only` 无错误输出
- [ ] 退出码为 0
- [ ] 主场景可以加载（无缺失资源）
- [ ] 所有脚本无语法错误
- [ ] AutoLoad 正确加载

---

## 10. 常见错误与修复

### 错误 1：目录结构混乱，文件乱放

**现象**：脚本和场景混在一个文件夹里，资源文件随便丢，找个文件找半天。

**原因**：没有提前规划目录结构，想到什么加什么。

**怎么修**：
- 严格按照 `scenes/`、`scripts/`、`assets/`、`ui/` 分类
- 子目录也要按功能细分（比如 `scripts/managers/`、`scripts/ui/`）
- 文件名用 snake_case，场景和脚本同名

### 错误 2：脚本桩写了具体逻辑，越写越多

**现象**：本来只想写个空壳，结果写着写着把功能也实现了，导致脚手架阶段花了太多时间。

**原因**：控制不住自己的手，想一次性写完整。

**怎么修**：
- 记住：脚手架阶段只搭架子，函数体写 `pass` 就行
- 把具体实现留到任务执行阶段
- 如果忍不住，就先写注释说明思路，别写实际代码

### 错误 3：AutoLoad 路径写错，启动就崩

**现象**：`project.godot` 里配置了 AutoLoad，但路径不对，Godot 启动直接报错。

**原因**：脚本文件还没创建就配置了 AutoLoad，或者路径拼错了。

**怎么修**：
- 先创建脚本文件，再配置 AutoLoad
- 路径一定要用 `res://` 开头的完整路径
- 文件名和路径大小写要一致（Linux 系统区分大小写）

### 错误 4：场景文件手动写错格式

**现象**：手写的 `.tscn` 文件打开报错，或者节点树不对。

**原因**：`.tscn` 文件是文本格式但结构复杂，手写容易写错。

**怎么修**：
- 简单场景可以用代码生成（`.tscn` 是文本格式）
- 复杂场景建议用场景构建器脚本在运行时生成
- 或者先在 Godot 编辑器里做一个，导出 .tscn 参考格式

### 错误 5：构建验证只看退出码，不看警告

**现象**：退出码是 0 就觉得没问题，但运行时一堆警告和小问题。

**原因**：以为退出码 0 = 一切正常，忽略了警告信息。

**怎么修**：
- 仔细阅读构建输出的每一行
- 警告（Warning）也要尽量处理
- 特别是资源缺失、节点找不到这类警告，后面一定会出问题

---

## 11. 本阶段检查清单

对照以下清单逐项检查，全部打勾才算完成：

| 检查项 | 状态 | 说明 |
|--------|------|------|
| project.godot 配置正确 | ✅ / ❌ | 项目名、分辨率、主场景都设好了 |
| 输入映射配置完整 | ✅ / ❌ | 移动、跳跃、交互、暂停等都有 |
| AutoLoad 配置正确 | ✅ / ❌ | 管理器路径正确，脚本文件存在 |
| 目录结构完整 | ✅ / ❌ | scenes/scripts/assets/ui 等目录都有 |
| STRUCTURE.md 已创建 | ✅ / ❌ | 架构文档完整，描述清晰 |
| 核心脚本桩都创建了 | ✅ / ❌ | 类名、信号、函数签名都有 |
| 脚本遵循组织规范 | ✅ / ❌ | extends/class_name/信号/变量顺序正确 |
| 主要场景桩都创建了 | ✅ / ❌ | 主菜单、游戏场景、HUD 等都有 |
| 构建验证通过 | ✅ / ❌ | godot --check-only 无错误 |
| 无严重警告 | ✅ / ❌ | 资源缺失、节点找不到等警告都处理了 |

> 如果有任何一项打了 ❌，回到对应步骤修复，全部通过后再进入下一阶段。
