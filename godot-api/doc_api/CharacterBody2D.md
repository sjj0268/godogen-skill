# CharacterBody2D

> **继承**: [PhysicsBody2D](PhysicsBody2D.md) → [CollisionObject2D](CollisionObject2D.md) → [Node2D](Node2D.md) → [CanvasItem](CanvasItem.md) → [Node](Node.md) → [Object](Object.md)
> **版本**: Godot 4.3

2D 角色物理体，专门用于玩家控制的角色。提供了基于滑动的移动系统，自动处理碰撞响应。

## 描述

CharacterBody2D 是专门用于 2D 角色的物理体节点。它提供了 `move_and_slide()` 和 `move_and_collide()` 等方法来处理角色的移动和碰撞。

与 RigidBody2D 不同，CharacterBody2D 不会受到物理力的影响，完全由代码控制移动，但会与其他物理体发生碰撞响应。这使得它非常适合用于平台游戏、俯视角游戏等需要精确控制角色移动的场景。

CharacterBody2D 支持两种运动模式：
- **地面模式 (Grounded)**: 适用于有重力的平台游戏，自动处理斜坡、楼梯、天花板等
- **悬浮模式 (Floating)**: 适用于太空游戏、飞行角色等无重力场景

## 教程

- [使用 CharacterBody2D](https://docs.godotengine.org/zh-cn/4.x/tutorials/physics/using_character_body_2d.html)
- [2D 运动角色演示](https://docs.godotengine.org/zh-cn/4.x/tutorials/physics/using_character_body_2d.html)

## 属性

| 类型 | 属性名 | 默认值 |
|------|--------|--------|
| [int](int) | [motion_mode](#property_motion_mode) | `0` |
| [Vector2](Vector2.md) | [velocity](#property_velocity) | `Vector2(0, 0)` |
| [Vector2](Vector2.md) | [up_direction](#property_up_direction) | `Vector2(0, -1)` |
| [bool](bool) | [floor_stop_on_slope](#property_floor_stop_on_slope) | `true` |
| [bool](bool) | [floor_constant_speed](#property_floor_constant_speed) | `false` |
| [bool](bool) | [floor_block_on_wall](#property_floor_block_on_wall) | `true` |
| [bool](bool) | [slide_on_ceiling](#property_slide_on_ceiling) | `true` |
| [int](int) | [platform_floor_layers](#property_platform_floor_layers) | `1` |
| [int](int) | [platform_wall_layers](#property_platform_wall_layers) | `0` |
| [int](int) | [platform_ceiling_layers](#property_platform_ceiling_layers) | `0` |
| [float](float) | [safe_margin](#property_safe_margin) | `0.08` |
| [float](float) | [floor_max_angle](#property_floor_max_angle) | `0.785398` |
| [int](int) | [max_slides](#property_max_slides) | `4` |
| [float](float) | [wall_min_slide_angle](#property_wall_min_slide_angle) | `0.261799` |

### 属性详情

<a id="property_motion_mode"></a>
#### `motion_mode`

- **类型**: [int](int)
- **Setter**: `set_motion_mode(value)`
- **Getter**: `get_motion_mode()`
- **默认值**: `0`
- **枚举**: [MotionMode](#enum_motionmode)

角色的运动模式。决定 `move_and_slide()` 的行为方式。地面模式适用于有重力的平台游戏，悬浮模式适用于太空或飞行游戏。

---

<a id="property_velocity"></a>
#### `velocity`

- **类型**: [Vector2](Vector2.md)
- **Setter**: `set_velocity(value)`
- **Getter**: `get_velocity()`
- **默认值**: `Vector2(0, 0)`

角色的速度向量。`move_and_slide()` 会使用这个速度进行移动，并在碰撞后自动更新速度。在每帧开始时设置此属性，然后调用 `move_and_slide()`。

---

<a id="property_up_direction"></a>
#### `up_direction`

- **类型**: [Vector2](Vector2.md)
- **Setter**: `set_up_direction(value)`
- **Getter**: `get_up_direction()`
- **默认值**: `Vector2(0, -1)`

向上的方向向量，用于判断地面、墙壁和天花板。通常设置为重力的反方向。

---

<a id="property_floor_stop_on_slope"></a>
#### `floor_stop_on_slope`

- **类型**: [bool](bool)
- **Setter**: `set_floor_stop_on_slope_enabled(value)`
- **Getter**: `is_floor_stop_on_slope_enabled()`
- **默认值**: `true`

如果为 `true`，角色在斜坡上且没有水平输入时会停止下滑。只在地面模式下有效。

---

<a id="property_floor_constant_speed"></a>
#### `floor_constant_speed`

- **类型**: [bool](bool)
- **Setter**: `set_floor_constant_speed_enabled(value)`
- **Getter**: `is_floor_constant_speed_enabled()`
- **默认值**: `false`

如果为 `true`，在斜坡上移动时保持恒定的移动速度（而不是沿斜面的速度）。只在地面模式下有效。

---

<a id="property_floor_block_on_wall"></a>
#### `floor_block_on_wall`

- **类型**: [bool](bool)
- **Setter**: `set_floor_block_on_wall_enabled(value)`
- **Getter**: `is_floor_block_on_wall_enabled()`
- **默认值**: `true`

如果为 `true`，当角色贴墙时，不能沿墙壁滑入斜坡。只在地面模式下有效。

---

<a id="property_slide_on_ceiling"></a>
#### `slide_on_ceiling`

- **类型**: [bool](bool)
- **Setter**: `set_slide_on_ceiling_enabled(value)`
- **Getter**: `get_slide_on_ceiling_enabled()`
- **默认值**: `true`

如果为 `true`，碰到天花板时会沿天花板滑动。如果为 `false`，碰到天花板时会停止。

---

<a id="property_platform_floor_layers"></a>
#### `platform_floor_layers`

- **类型**: [int](int)
- **Setter**: `set_platform_floor_layers(value)`
- **Getter**: `get_platform_floor_layers()`
- **默认值**: `1`

可以作为地板的碰撞层掩码。只对设置为 `moving_platform` 模式的平台有效。

---

<a id="property_safe_margin"></a>
#### `safe_margin`

- **类型**: [float](float)
- **Setter**: `set_safe_margin(value)`
- **Getter**: `get_safe_margin()`
- **默认值**: `0.08`

碰撞检测的安全余量。防止角色在高速移动时穿透碰撞体。值越大越安全，但可能导致轻微的视觉延迟。

---

<a id="property_floor_max_angle"></a>
#### `floor_max_angle`

- **类型**: [float](float)
- **Setter**: `set_floor_max_angle(value)`
- **Getter**: `get_floor_max_angle()`
- **默认值**: `0.785398` (45 度)

可被视为地面的最大斜坡角度（弧度）。超过此角度的斜面将被视为墙壁。

---

<a id="property_max_slides"></a>
#### `max_slides`

- **类型**: [int](int)
- **Setter**: `set_max_slides(value)`
- **Getter**: `get_max_slides()`
- **默认值**: `4`

`move_and_slide()` 单次调用中的最大滑动碰撞次数。增加此值可以处理更复杂的碰撞情况，但会增加性能开销。

---

## 方法

| 返回值 | 方法签名 |
|--------|----------|
| [bool](bool) | [move_and_slide()](#method_move_and_slide) |
| [KinematicCollision2D](KinematicCollision2D.md) | [move_and_collide(motion, test_only=false, safe_margin=-1, recovery_as_collision=false)](#method_move_and_collide) |
| [bool](bool) | [is_on_floor()](#method_is_on_floor) |
| [bool](bool) | [is_on_ceiling()](#method_is_on_ceiling) |
| [bool](bool) | [is_on_wall()](#method_is_on_wall) |
| [Vector2](Vector2.md) | [get_floor_normal()](#method_get_floor_normal) |
| [Vector2](Vector2.md) | [get_wall_normal()](#method_get_wall_normal) |
| [Vector2](Vector2.md) | [get_position_delta()](#method_get_position_delta) |
| [KinematicCollision2D](KinematicCollision2D.md) | [get_last_slide_collision()](#method_get_last_slide_collision) |
| [KinematicCollision2D](KinematicCollision2D.md) | [get_slide_collision(slide_idx)](#method_get_slide_collision) |
| [int](int) | [get_slide_collision_count()](#method_get_slide_collision_count) |
| [bool](bool) | [test_move(from, motion, recovery_as_collision=false)](#method_test_move) |
| [void](#void) | [apply_floor_snap()](#method_apply_floor_snap) |
| [void](#void) | [set_floor_max_angle(radians)](#method_set_floor_max_angle) |
| [float](float) | [get_floor_max_angle()](#method_get_floor_max_angle) |
| [bool](bool) | [is_floor_stop_on_slope_enabled()](#method_is_floor_stop_on_slope_enabled) |
| [void](#void) | [set_floor_stop_on_slope_enabled(enabled)](#method_set_floor_stop_on_slope_enabled) |
| [bool](bool) | [is_floor_constant_speed_enabled()](#method_is_floor_constant_speed_enabled) |
| [void](#void) | [set_floor_constant_speed_enabled(enabled)](#method_set_floor_constant_speed_enabled) |

### 方法详情

<a id="method_move_and_slide"></a>
#### `func move_and_slide() -> bool`

根据 `velocity` 属性移动角色，自动处理碰撞和滑动。如果在移动过程中发生任何碰撞，返回 `true`。

调用此方法后，可以使用 `is_on_floor()`、`is_on_wall()`、`is_on_ceiling()` 等方法查询碰撞状态。

每次调用 `move_and_slide()` 后，`velocity` 会根据碰撞结果被修改（例如沿斜面滑动时速度会改变方向）。

**示例：**
```gdscript
extends CharacterBody2D

func _physics_process(delta):
    velocity.x = Input.get_axis("left", "right") * speed
    move_and_slide()
```

---

<a id="method_move_and_collide"></a>
#### `func move_and_collide(motion: Vector2, test_only: bool = false, safe_margin: float = -1, recovery_as_collision: bool = false) -> KinematicCollision2D`

沿 `motion` 向量移动角色，遇到碰撞时停止。返回碰撞信息对象，如果没有碰撞则返回 `null`。

- `motion`: 移动向量
- `test_only`: 如果为 `true`，只测试碰撞而不实际移动
- `safe_margin`: 碰撞检测的安全余量，-1 表示使用属性值
- `recovery_as_collision`: 如果为 `true`，恢复移动也算作碰撞

与 `move_and_slide()` 不同，此方法在碰撞时会完全停止，不会沿表面滑动。

---

<a id="method_is_on_floor"></a>
#### `func is_on_floor() -> bool`

检查角色是否站在地面上。必须在 `move_and_slide()` 之后调用才有效。

地面的判断基于 `up_direction` 和 `floor_max_angle`。

---

<a id="method_is_on_ceiling"></a>
#### `func is_on_ceiling() -> bool`

检查角色是否碰到天花板。必须在 `move_and_slide()` 之后调用才有效。

---

<a id="method_is_on_wall"></a>
#### `func is_on_wall() -> bool`

检查角色是否碰到墙壁。必须在 `move_and_slide()` 之后调用才有效。

墙壁是指既不是地面也不是天花板的碰撞面。

---

<a id="method_get_floor_normal"></a>
#### `func get_floor_normal() -> Vector2`

获取地面碰撞的法线向量。如果没有站在地面上，返回零向量。

---

<a id="method_get_wall_normal"></a>
#### `func get_wall_normal() -> Vector2`

获取墙壁碰撞的法线向量。如果没有碰到墙壁，返回零向量。

---

<a id="method_get_position_delta"></a>
#### `func get_position_delta() -> Vector2`

获取上次 `move_and_slide()` 调用中的实际位置变化量。

---

<a id="method_get_last_slide_collision"></a>
#### `func get_last_slide_collision() -> KinematicCollision2D`

获取最后一次滑动碰撞的信息。如果没有碰撞，返回 `null`。

---

<a id="method_get_slide_collision"></a>
#### `func get_slide_collision(slide_idx: int) -> KinematicCollision2D`

获取指定索引的滑动碰撞信息。索引范围为 0 到 `get_slide_collision_count() - 1`。

---

<a id="method_get_slide_collision_count"></a>
#### `func get_slide_collision_count() -> int`

获取上次 `move_and_slide()` 调用中的滑动碰撞次数。

---

<a id="method_test_move"></a>
#### `func test_move(from: Transform2D, motion: Vector2, recovery_as_collision: bool = false) -> bool`

测试从指定位置移动是否会发生碰撞，不实际移动角色。如果会碰撞返回 `true`。

常用于预测性碰撞检测，例如 AI 预判前方是否有障碍。

---

<a id="method_apply_floor_snap"></a>
#### `func apply_floor_snap() -> void`

应用地面吸附，使角色贴紧地面。在移动后调用此方法可以防止角色在斜坡上抖动。

---

## 信号

CharacterBody2D 没有定义自身的信号。继承的信号请参考 [PhysicsBody2D](PhysicsBody2D.md) 和 [CollisionObject2D](CollisionObject2D.md)。

## 枚举

<a id="enum_motionmode"></a>
### enum **MotionMode**

| 名称 | 值 | 说明 |
|------|----|------|
| `MOTION_MODE_GROUNDED` | `0` | 地面模式。适用于平台游戏等有重力的场景，自动处理斜坡、楼梯、天花板等。 |
| `MOTION_MODE_FLOATING` | `1` | 悬浮模式。适用于太空游戏、飞行角色等无重力场景，没有地面/墙壁/天花板的区分。 |

## 常量

CharacterBody2D 没有定义自身的常量。

## 使用示例

### 示例 1：2D 平台游戏角色移动

```gdscript
extends CharacterBody2D

const SPEED = 300.0
const JUMP_VELOCITY = -400.0
const GRAVITY = 1000.0

func _physics_process(delta):
    # 应用重力
    if not is_on_floor():
        velocity.y += GRAVITY * delta

    # 水平输入
    var input_dir = Input.get_axis("move_left", "move_right")
    velocity.x = input_dir * SPEED

    # 跳跃
    if Input.is_action_just_pressed("jump") and is_on_floor():
        velocity.y = JUMP_VELOCITY

    # 执行移动
    move_and_slide()
```

### 示例 2：俯视角角色移动（无重力）

```gdscript
extends CharacterBody2D

const SPEED = 250.0

func _ready():
    # 设置为悬浮模式（无地面/墙壁/天花板区分）
    motion_mode = MOTION_MODE_FLOATING

func _physics_process(delta):
    # 获取方向输入
    var direction = Vector2(
        Input.get_axis("move_left", "move_right"),
        Input.get_axis("move_up", "move_down")
    ).normalized()

    velocity = direction * SPEED
    move_and_slide()
```

### 示例 3：检测碰撞并获取碰撞信息

```gdscript
extends CharacterBody2D

func _physics_process(delta):
    velocity.x = 100.0
    move_and_slide()

    # 检查碰撞状态
    if is_on_floor():
        print("站在地面上")
        print("地面法线: ", get_floor_normal())

    if is_on_wall():
        print("碰到墙壁")
        print("墙壁法线: ", get_wall_normal())

    # 遍历所有滑动碰撞
    for i in get_slide_collision_count():
        var collision = get_slide_collision(i)
        print("碰撞对象: ", collision.get_collider())
        print("碰撞点: ", collision.get_position())
        print("碰撞法线: ", collision.get_normal())
```

### 示例 4：使用 move_and_collide 的精确移动

```gdscript
extends CharacterBody2D

const SPEED = 200.0

func _physics_process(delta):
    var motion = Vector2(SPEED, 0) * delta
    var collision = move_and_collide(motion)

    if collision:
        print("碰到了: ", collision.get_collider_name())
        # 碰到物体后可以做一些处理，比如反弹
        velocity = velocity.bounce(collision.get_normal())
```

### 示例 5： coyote time（土狼时间）和跳跃缓冲

```gdscript
extends CharacterBody2D

const SPEED = 300.0
const JUMP_VELOCITY = -400.0
const GRAVITY = 1000.0

# 土狼时间：离开平台后仍可跳跃的时间
const COYOTE_TIME = 0.1
var coyote_timer = 0.0

# 跳跃缓冲：提前按跳跃键的容忍时间
const JUMP_BUFFER = 0.1
var jump_buffer_timer = 0.0

func _physics_process(delta):
    # 应用重力
    velocity.y += GRAVITY * delta

    # 水平移动
    var input_dir = Input.get_axis("move_left", "move_right")
    velocity.x = input_dir * SPEED

    # 更新计时器
    if is_on_floor():
        coyote_timer = COYOTE_TIME
    else:
        coyote_timer -= delta

    if Input.is_action_just_pressed("jump"):
        jump_buffer_timer = JUMP_BUFFER
    else:
        jump_buffer_timer -= delta

    # 跳跃（满足土狼时间或跳跃缓冲）
    if jump_buffer_timer > 0 and coyote_timer > 0:
        velocity.y = JUMP_VELOCITY
        jump_buffer_timer = 0
        coyote_timer = 0

    move_and_slide()
```

---

*本文档基于 Godot 4.3 官方 API 文档生成*
