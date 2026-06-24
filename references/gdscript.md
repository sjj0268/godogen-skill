# GDScript 语法参考

> **适用版本**: Godot 4.x | **用途**: Godot 游戏开发脚本语言速查手册

## 1. 语言概述

GDScript 是 Godot 引擎内置的脚本语言，语法简洁，与引擎深度集成，专为游戏开发设计。

### 核心特性

- **缩进敏感**：使用缩进（推荐 4 个空格）表示代码块，类似 Python
- **动态类型**：变量类型在运行时确定，同时支持可选的静态类型标注
- **面向对象**：基于类的继承体系，一切皆为对象
- **内置类型丰富**：向量、颜色、变换等游戏常用类型为一等公民
- **与引擎无缝集成**：直接操作节点、资源、信号等引擎概念

### 与 Python 的主要区别

- 使用 `func` 而非 `def` 定义函数
- 使用 `var` 声明变量，`const` 声明常量
- 使用 `signal` 定义信号
- 类通过 `extends` 继承，使用 `class_name` 注册全局类名
- 数组下标使用方括号，字典也是内置类型
- 没有列表推导式，使用 `for` 循环或 `Array` 方法

---

## 2. 基本类型

### 2.1 基础数据类型

| 类型 | 说明 | 示例 |
|------|------|------|
| `null` | 空值，代表"无" | `var x = null` |
| `bool` | 布尔值，`true` 或 `false` | `var active = true` |
| `int` | 整数（64 位） | `var score = 100` |
| `float` | 浮点数（64 位） | `var speed = 3.5` |
| `String` | 字符串 | `var name = "Godot"` |
| `StringName` | 内部化字符串（性能优化） | `var sn = &"player"` |

### 2.2 向量类型

```gdscript
# 2D 向量
var pos2d: Vector2 = Vector2(100, 200)
var dir: Vector2 = Vector2.RIGHT  # (1, 0)

# 3D 向量
var pos3d: Vector3 = Vector3(1, 2, 3)
var forward: Vector3 = Vector3.FORWARD  # (0, 0, -1)

# 向量运算
var v1 = Vector2(10, 20)
var v2 = Vector2(5, 5)
var sum = v1 + v2       # (15, 25)
var scaled = v1 * 2     # (20, 40)
var length = v1.length()  # 向量长度
var normalized = v1.normalized()  # 单位向量
var dot = v1.dot(v2)    # 点积
```

### 2.3 颜色类型

```gdscript
# RGB 颜色（0-1 范围）
var red = Color(1, 0, 0)
var semi_transparent = Color(1, 1, 1, 0.5)  # 带 Alpha

# 从十六进制创建
var hex_color = Color("#FF5500")
var hex_color_with_alpha = Color("#FF550080")

# 命名颜色
var named_blue = Color.BLUE
var named_green = Color.GREEN

# HSV 颜色
var hsv_color = Color.from_hsv(0.6, 0.8, 1.0)

# 颜色操作
var lighter = red.lightened(0.2)
var darker = red.darkened(0.3)
var blended = red.lerp(blue, 0.5)  # 插值
```

### 2.4 数组（Array）

```gdscript
# 创建数组
var arr = [1, 2, 3, "hello", true]
var empty_arr: Array = []
var int_arr: Array[int] = [1, 2, 3]  # 类型化数组

# 访问元素
var first = arr[0]       # 第一个元素
var last = arr[-1]       # 最后一个元素
var sub = arr[1:3]       # 切片，索引 1 到 2

# 修改元素
arr[0] = 100

# 添加元素
arr.append(4)            # 末尾添加
arr.push_front(0)        # 开头添加
arr.insert(2, "mid")     # 指定位置插入

# 删除元素
arr.pop_back()           # 删除并返回最后一个
arr.pop_front()          # 删除并返回第一个
arr.remove_at(1)         # 删除指定索引
arr.erase("hello")       # 删除第一个匹配值

# 常用方法
var size = arr.size()
var has = arr.has(2)     # 是否包含
var idx = arr.find(3)    # 查找索引
arr.sort()               # 排序
arr.reverse()            # 反转
arr.clear()              # 清空

# 遍历
for item in arr:
    print(item)

for i in range(arr.size()):
    print(arr[i])
```

### 2.5 字典（Dictionary）

```gdscript
# 创建字典
var dict = {
    "name": "玩家",
    "hp": 100,
    "speed": 5.0,
}
var empty_dict: Dictionary = {}
var typed_dict: Dictionary[String, int] = {"a": 1, "b": 2}

# 访问
var name = dict["name"]
var hp = dict.get("hp", 0)  # 带默认值

# 修改 / 添加
dict["hp"] = 80
dict["mana"] = 50

# 删除
dict.erase("mana")
var removed = dict.pop("hp")  # 删除并返回值

# 常用方法
var keys = dict.keys()
var values = dict.values()
var has = dict.has("name")
var size = dict.size()
dict.clear()

# 遍历
for key in dict:
    print(key, ": ", dict[key])

for key in dict.keys():
    print(key)

for value in dict.values():
    print(value)
```

### 2.6 其他常用类型

```gdscript
# 变换（2D）
var transform2d = Transform2D(Vector2.RIGHT, Vector2.DOWN, Vector2.ZERO)

# 矩形
var rect2 = Rect2(0, 0, 100, 50)
var rect2i = Rect2i(0, 0, 100, 50)  # 整数矩形

# 基础对象
var node_path = NodePath("Player/Sprite2D")
var rid = RID()  # 资源 ID
```

---

## 3. 变量与常量

### 3.1 变量声明

```gdscript
# 基本声明（动态类型）
var health = 100
var player_name = "Hero"

# 带类型标注（静态类型）
var score: int = 0
var speed: float = 5.0
var position: Vector2 = Vector2.ZERO

# 仅声明类型，默认值为该类型的零值
var count: int
var message: String
var velocity: Vector2

# 类型推断
var x = 10        # 推断为 int
var y = 3.14      # 推断为 float
var z = "text"    # 推断为 String
```

### 3.2 常量

```gdscript
# 常量必须在声明时赋值，且不可修改
const MAX_HEALTH = 100
const GAME_TITLE = "我的游戏"
const GRAVITY: float = 9.8

# 错误：不能修改常量
# MAX_HEALTH = 200  # 编译错误
```

### 3.3 枚举

```gdscript
# 定义枚举
enum Direction {
    UP,
    DOWN,
    LEFT,
    RIGHT,
}

enum GameState {
    MENU = 0,
    PLAYING = 1,
    PAUSED = 2,
    GAME_OVER = 3,
}

# 使用枚举
var state: GameState = GameState.PLAYING
var dir: Direction = Direction.UP

print(GameState.MENU)  # 输出 0
```

### 3.4 作用域

```gdscript
extends Node

# 成员变量（实例变量）
var member_var = 100

func _ready():
    # 局部变量
    var local_var = 200
    print(member_var)   # 可以访问成员变量
    print(local_var)    # 可以访问局部变量

func another_func():
    print(member_var)   # 可以访问成员变量
    # print(local_var)  # 错误：无法访问其他函数的局部变量
```

---

## 4. 函数

### 4.1 函数定义

```gdscript
# 基本函数
func greet():
    print("Hello, Godot!")

# 带参数
func take_damage(amount):
    health -= amount

# 带类型标注的参数
func add_score(points: int):
    score += points

# 带返回值
func get_health() -> int:
    return health

# 带参数和返回值的完整类型标注
func calculate_damage(base: int, multiplier: float) -> float:
    return base * multiplier

# 调用函数
greet()
take_damage(10)
var hp = get_health()
```

### 4.2 默认参数

```gdscript
# 带默认值的参数
func attack(target, damage = 10, critical = false):
    var total_damage = damage
    if critical:
        total_damage *= 2
    target.health -= total_damage

# 调用
attack(enemy)                    # 使用所有默认值
attack(enemy, 20)                # 指定 damage
attack(enemy, 20, true)          # 指定全部参数
```

### 4.3 值传递 vs 引用传递

```gdscript
# 基本类型（int, float, bool, String, Vector2, Color 等）是值传递
func modify_int(x: int):
    x = 100
    print("函数内: ", x)  # 100

var num = 10
modify_int(num)
print("函数外: ", num)    # 10（未改变）

# 对象类型（Node, Array, Dictionary, Object 等）是引用传递
func modify_array(arr: Array):
    arr.append(100)

var my_array = [1, 2, 3]
modify_array(my_array)
print(my_array)           # [1, 2, 3, 100]（已改变）

func modify_dict(d: Dictionary):
    d["new_key"] = "value"

var my_dict = {"a": 1}
modify_dict(my_dict)
print(my_dict)            # {"a": 1, "new_key": "value"}（已改变）
```

### 4.4 可变参数

```gdscript
# 使用 Array 接收可变参数
func sum_numbers(numbers: Array) -> int:
    var total = 0
    for n in numbers:
        total += n
    return total

var result = sum_numbers([1, 2, 3, 4, 5])
```

### 4.5 函数作为变量

```gdscript
# 函数引用
func add(a: int, b: int) -> int:
    return a + b

var func_ref = add
var result = func_ref.call(3, 4)  # 7
```

---

## 5. 类与继承

### 5.1 类的基本结构

GDScript 中，每个 `.gd` 文件本身就是一个类。

```gdscript
# player.gd
extends Node2D
class_name Player

# 成员变量
var health: int = 100
var speed: float = 200.0

# 信号
signal health_changed(new_health)
signal died

# 构造函数
func _init(p_health: int = 100):
    health = p_health

# 成员函数
func take_damage(amount: int):
    health -= amount
    health_changed.emit(health)
    if health <= 0:
        died.emit()

func heal(amount: int):
    health = min(health + amount, 100)
    health_changed.emit(health)
```

### 5.2 继承

```gdscript
# enemy.gd - 继承自 Player
extends Player
class_name Enemy

# 新增成员变量
var attack_power: int = 15
var target: Node2D = null

# 重写函数
func take_damage(amount: int):
    # 调用父类实现
    super.take_damage(amount)
    # 新增行为：受伤后反击
    if target and health > 0:
        attack(target)

# 新增函数
func attack(target_node: Node2D):
    if target_node.has_method("take_damage"):
        target_node.take_damage(attack_power)
```

### 5.3 构造函数 `_init`

```gdscript
# 基类
class_name Base
extends Node

var name: String

func _init(p_name: String = "default"):
    name = p_name
    print("Base 构造: ", name)

# 子类
class_name Derived
extends Base

var value: int

func _init(p_name: String = "derived", p_value: int = 0).(p_name):
    value = p_value
    print("Derived 构造: ", name, ", ", value)
```

### 5.4 内部类

```gdscript
extends Node

# 内部类
class InventoryItem:
    var name: String
    var quantity: int

    func _init(p_name: String, p_quantity: int = 1):
        name = p_name
        quantity = p_quantity

    func get_description() -> String:
        return "%s x%d" % [name, quantity]

# 使用内部类
var item = InventoryItem.new("药水", 5)
print(item.get_description())  # 药水 x5
```

### 5.5 类型检查与转换

```gdscript
var node = get_node("Player")

# 类型检查
if node is Player:
    print("是 Player 类型")

# 类型转换（as 关键字，失败返回 null）
var player = node as Player
if player:
    player.take_damage(10)

# 类型转换（cast 方法，失败返回 null）
var player2 = Player.cast(node)
if player2:
    player2.heal(20)
```

---

## 6. 信号

### 6.1 定义信号

```gdscript
extends Node

# 基本信号
signal jumped
signal health_changed

# 带参数的信号
signal damaged(amount, source)
signal score_added(points: int)
signal player_died(player_name: String, final_score: int)
```

### 6.2 发射信号

```gdscript
extends Node2D
class_name Player

signal health_changed(new_health: int)
signal died

var health: int = 100

func take_damage(amount: int):
    health -= amount
    health_changed.emit(health)  # 发射信号并传递参数
    if health <= 0:
        died.emit()
```

### 6.3 连接信号

```gdscript
extends Node

var player: Player

func _ready():
    player = $Player

    # 方式一：使用 connect 方法（推荐）
    player.health_changed.connect(_on_health_changed)
    player.died.connect(_on_player_died)

    # 方式二：使用 connect 绑定额外参数
    player.health_changed.connect(_on_health_changed_with_extra.bind("玩家A"))

# 信号处理函数
func _on_health_changed(new_health: int):
    print("生命值变为: ", new_health)

func _on_health_changed_with_extra(new_health: int, who: String):
    print(who, " 的生命值变为: ", new_health)

func _on_player_died():
    print("游戏结束")
```

### 6.4 信号管理

```gdscript
# 断开信号连接
player.health_changed.disconnect(_on_health_changed)

# 检查是否已连接
if player.health_changed.is_connected(_on_health_changed):
    print("已连接")

# 获取所有连接的 Callable 列表
var connections = player.health_changed.get_connections()

# 断开某个信号的所有连接
player.health_changed.clear()
```

### 6.5 常用内置信号

```gdscript
# 节点树相关
func _ready():
    # 定时器
    $Timer.timeout.connect(_on_timer_timeout)

    # 按钮
    $Button.pressed.connect(_on_button_pressed)
    $Button.toggled.connect(_on_button_toggled)

    # 动画
    $AnimationPlayer.animation_finished.connect(_on_animation_finished)

    # 区域 / 碰撞
    $Area2D.body_entered.connect(_on_body_entered)
    $Area2D.body_exited.connect(_on_body_exited)
    $Area2D.area_entered.connect(_on_area_entered)

    # 可见性
    $Sprite2D.visible_changed.connect(_on_visible_changed)
```

---

## 7. 控制流

### 7.1 条件语句

```gdscript
var health = 50

# if / elif / else
if health > 80:
    print("健康")
elif health > 50:
    print("受伤")
elif health > 20:
    print("重伤")
else:
    print("濒死")

# 单行 if
if health <= 0:
    queue_free()

# 三元表达式（内联 if）
var status = "存活" if health > 0 else "死亡"

# 逻辑运算符
if health > 0 and health < 100:
    print("受伤状态")

if health <= 0 or is_invincible:
    print("不会受到伤害")

if not is_dead:
    print("还活着")
```

### 7.2 match 模式匹配

```gdscript
var state = "playing"

# 基本 match
match state:
    "menu":
        print("在菜单")
    "playing":
        print("游戏中")
    "paused":
        print("已暂停")
    _:  # 默认分支（可选）
        print("未知状态")

# 多值匹配
match direction:
    "up", "down":
        print("垂直方向")
    "left", "right":
        print("水平方向")

# 范围匹配（整数）
match score:
    0:
        print("零分")
    1 to 99:
        print("低分")
    100 to 999:
        print("中等")
    _:
        print("高分")

# 类型匹配
match value:
    int:
        print("整数:", value)
    float:
        print("浮点数:", value)
    String:
        print("字符串:", value)
    Array:
        print("数组，长度:", value.size())
```

### 7.3 for 循环

```gdscript
# 范围循环
for i in range(5):
    print(i)  # 0, 1, 2, 3, 4

for i in range(2, 10, 2):
    print(i)  # 2, 4, 6, 8

# 遍历数组
var items = ["a", "b", "c"]
for item in items:
    print(item)

# 带索引遍历
for i in range(items.size()):
    print(i, ": ", items[i])

# 遍历字典
var dict = {"x": 1, "y": 2}
for key in dict:
    print(key, ": ", dict[key])

# 遍历节点子节点
for child in get_children():
    print(child.name)
```

### 7.4 while 循环

```gdscript
# while 循环
var count = 0
while count < 5:
    print(count)
    count += 1

# do-while 风格（使用 break）
while true:
    do_something()
    if condition:
        break
```

### 7.5 break 和 continue

```gdscript
# break：跳出循环
for i in range(10):
    if i == 5:
        break  # 跳出循环
    print(i)  # 输出 0-4

# continue：跳过当前迭代
for i in range(10):
    if i % 2 == 0:
        continue  # 跳过偶数
    print(i)  # 输出 1, 3, 5, 7, 9
```

---

## 8. 常用内置函数和类

### 8.1 全局函数

```gdscript
# 打印
print("Hello ", "World")
print_debug("调试信息")
print_error("错误信息")
print_warning("警告信息")

# 类型转换
var num = int("123")       # 字符串转整数
var str = str(123)         # 任意类型转字符串
var flt = float("3.14")    # 字符串转浮点
var bool_val = bool(1)     # 转布尔值

# 数学
var abs_val = abs(-5)           # 绝对值
var floor_val = floor(3.7)      # 向下取整 3.0
var ceil_val = ceil(3.2)        # 向上取整 4.0
var round_val = round(3.5)      # 四舍五入 4.0
var min_val = min(5, 10)        # 最小值
var max_val = max(5, 10)        # 最大值
var clamped = clamp(value, 0, 100)  # 限制在范围内
var lerped = lerp(0, 100, 0.5)  # 线性插值 50.0
var mapped = remap(value, 0, 100, 0, 1)  # 数值映射

# 随机数
randomize()                       # 初始化随机种子
var rnd = randf()                 # 0.0 到 1.0 的随机浮点数
var rnd_range = randf_range(0, 10)  # 范围内随机浮点数
var rnd_int = randi_range(1, 100)  # 范围内随机整数

# 资源
var tex = load("res://assets/texture.png")  # 运行时加载
var pre_tex = preload("res://assets/texture.png")  # 预加载（编译时）
```

### 8.2 String 常用方法

```gdscript
var s = "Hello, Godot!"

# 基本操作
var len = s.length()            # 长度
var upper = s.to_upper()        # "HELLO, GODOT!"
var lower = s.to_lower()        # "hello, godot!"
var stripped = s.strip_edges()  # 去除首尾空白

# 查找与替换
var has = s.contains("Godot")   # true
var idx = s.find("Godot")       # 7
var replaced = s.replace("Godot", "World")  # "Hello, World!"

# 分割与连接
var parts = "a,b,c".split(",")  # ["a", "b", "c"]
var joined = "-".join(["x", "y", "z"])  # "x-y-z"

# 格式化
var formatted = "玩家 %s 获得 %d 分" % ["小明", 100]
var template = "HP: {hp}/{max_hp}".format({"hp": 80, "max_hp": 100})
```

### 8.3 数学类（Math）

```gdscript
var pi = PI                           # π
var tau = TAU                         # 2π
var e = E                             # 自然对数底

var sin_val = sin(deg_to_rad(30))     # 正弦
var cos_val = cos(deg_to_rad(60))     # 余弦
var tan_val = tan(deg_to_rad(45))     # 正切

var deg = rad_to_deg(PI / 2)          # 弧度转角度 90.0
var rad = deg_to_rad(180)             # 角度转弧度 3.14159...

var sqrt_val = sqrt(16)               # 平方根 4.0
var pow_val = pow(2, 10)              # 幂 1024.0
var log_val = log(100)                # 自然对数

# 角度差值
var angle_diff = lerp_angle(0, deg_to_rad(270), 0.5)

# 缓动函数
var eased = ease(t, EASE_OUT)
```

---

## 9. 生命周期函数

### 9.1 核心生命周期

```gdscript
extends Node2D

# 构造函数：对象创建时调用（还未加入场景树）
func _init():
    print("对象已创建")

# 就绪：节点加入场景树后调用一次
func _ready():
    print("节点已就绪")
    # 常用于初始化、获取节点引用、连接信号

# 每帧调用（渲染帧）
func _process(delta: float):
    # delta: 距上一帧的时间（秒）
    position.x += speed * delta

# 每物理帧调用（固定时间步长，默认 60Hz）
func _physics_process(delta: float):
    # delta: 固定的物理步长（通常 1/60）
    # 用于物理相关的更新
    velocity.y += gravity * delta
    move_and_slide()
```

### 9.2 输入处理

```gdscript
extends Node2D

# 输入事件（优先于 _unhandled_input，UI 会消费输入）
func _input(event: InputEvent):
    if event is InputEventKey and event.pressed:
        if event.keycode == KEY_ESCAPE:
            get_tree().paused = true
            # 标记为已处理，阻止继续传播
            get_viewport().set_input_as_handled()

# 未处理的输入（UI 未消费的输入会到达这里）
func _unhandled_input(event: InputEvent):
    if event.is_action_pressed("move_left"):
        velocity.x = -speed

# 未处理的按键（用于游戏逻辑，最常用）
func _unhandled_key_input(event: InputEventKey):
    if event.pressed and event.keycode == KEY_SPACE:
        jump()
```

### 9.3 其他生命周期

```gdscript
# 退出树：节点从场景树移除时调用
func _exit_tree():
    print("节点已离开场景树")
    # 常用于清理、断开信号

# 进入树：节点加入场景树时调用（可能在 _ready 之前多次调用）
func _enter_tree():
    print("节点已进入场景树")

# 节点被释放时
func _notification(what):
    match what:
        NOTIFICATION_PREDELETE:
            print("节点即将被删除")
        NOTIFICATION_PAUSED:
            print("游戏暂停")
        NOTIFICATION_UNPAUSED:
            print("游戏恢复")
```

---

## 10. 节点操作

### 10.1 获取节点

```gdscript
extends Node2D

func _ready():
    # 方式一：$ 语法（推荐，最常用）
    var sprite = $Sprite2D
    var label = $UI/Label

    # 方式二：get_node
    var sprite2 = get_node("Sprite2D")
    var label2 = get_node("UI/Label")

    # 方式三：获取子节点（按索引）
    var first_child = get_child(0)
    var last_child = get_child(-1)

    # 获取所有子节点
    var children = get_children()

    # 获取父节点
    var parent = get_parent()

    # 获取根节点
    var root = get_tree().root

    # 通过组查找
    var enemies = get_tree().get_nodes_in_group("enemies")
```

### 10.2 添加和移除子节点

```gdscript
# 创建节点
var sprite = Sprite2D.new()
sprite.texture = preload("res://icon.png")
sprite.position = Vector2(100, 100)

# 添加为子节点
add_child(sprite)

# 指定位置插入
add_child(sprite)
move_child(sprite, 0)  # 移到第 0 个位置

# 移除节点
remove_child(sprite)
sprite.queue_free()  # 安全释放（推荐）

# 立即释放（慎用）
sprite.free()

# 重新设置父节点
sprite.reparent(new_parent)
```

### 10.3 节点属性

```gdscript
var node = $SomeNode

# 名称
node.name = "NewName"

# 可见性
node.visible = false
node.hide()
node.show()

# 启用 / 禁用进程
node.process_mode = Node.PROCESS_MODE_INHERIT
node.set_process(false)       # 禁用 _process
node.set_physics_process(false)  # 禁用 _physics_process
node.set_process_input(false)    # 禁用 _input

# 分组
node.add_to_group("enemies")
node.remove_from_group("enemies")
if node.is_in_group("enemies"):
    print("在 enemies 组中")
```

### 10.4 场景实例化

```gdscript
# 预加载场景
var EnemyScene = preload("res://scenes/enemy.tscn")

func spawn_enemy(position: Vector2):
    # 实例化场景
    var enemy = EnemyScene.instantiate()
    enemy.position = position
    add_child(enemy)
    return enemy

# 动态加载场景
func spawn_dynamic(scene_path: String):
    var scene = load(scene_path)
    if scene:
        var instance = scene.instantiate()
        add_child(instance)
```

### 10.5 场景切换

```gdscript
# 切换场景
get_tree().change_scene_to_file("res://scenes/level2.tscn")

# 切换场景（使用预加载的 PackedScene）
var next_scene = preload("res://scenes/level2.tscn")
get_tree().change_scene_to_packed(next_scene)

# 重新加载当前场景
get_tree().reload_current_scene()
```

---

## 11. 资源加载

### 11.1 预加载 vs 运行时加载

```gdscript
# preload：编译时加载，性能更好，但不能用变量路径
const PlayerTexture = preload("res://assets/player.png")
const EnemyScene = preload("res://scenes/enemy.tscn")

# load：运行时加载，可以使用变量路径
var texture = load("res://assets/enemy_%d.png" % enemy_id)
var scene = load(scene_path)

# 检查加载是否成功
var tex = load("res://assets/missing.png")
if tex == null:
    print("加载失败")
```

### 11.2 常用资源类型

```gdscript
# 纹理
var texture: Texture2D = load("res://assets/sprite.png")
$Sprite2D.texture = texture

# 场景
var scene: PackedScene = load("res://scenes/level.tscn")
var instance = scene.instantiate()

# 脚本
var script: Script = load("res://scripts/ai.gd")
$Enemy.set_script(script)

# 材质
var material: Material = load("res://materials/flash.tres")
$Sprite2D.material = material

# 字体
var font: Font = load("res://fonts/pixel.ttf")
$Label.add_theme_font_size_override("font_size", 24)

# 音频
var sound: AudioStream = load("res://sounds/jump.wav")
$AudioStreamPlayer.stream = sound
$AudioStreamPlayer.play()
```

---

## 12. 错误处理

### 12.1 断言

```gdscript
# 断言：条件不满足时触发错误（调试用，发布版本会被移除）
func deal_damage(target, amount: int):
    assert(amount >= 0, "伤害值不能为负数")
    assert(target != null, "目标不能为空")
    target.health -= amount

# 断言失败会在编辑器中显示错误并暂停
```

### 12.2 错误与警告输出

```gdscript
# 输出错误（红色，带调用栈）
push_error("无法找到玩家节点")

# 输出警告（黄色）
push_warning("资源未找到，使用默认值")

# 普通打印
print("正常信息")
print_debug("调试信息")  # 仅在调试版本显示
```

### 12.3 空值检查

```gdscript
# 检查节点是否存在
var player = get_node_or_null("Player")
if player:
    player.take_damage(10)

# 安全调用（可选链）
# 注意：GDScript 没有 ?. 操作符，需要手动检查
var sprite = get_node_or_null("Player/Sprite2D")
if sprite:
    sprite.modulate = Color.RED

# 方法存在性检查
if node.has_method("take_damage"):
    node.take_damage(10)
```

---

## 13. 最佳实践和常见陷阱

### 13.1 最佳实践

```gdscript
# 1. 使用类型标注提高性能和可读性
var health: int = 100
var speed: float = 200.0

func calculate_damage(base: int, multiplier: float) -> float:
    return base * multiplier

# 2. 使用信号解耦模块
# 好：通过信号通信
signal score_changed(new_score)
# 坏：直接引用并调用其他模块的内部方法

# 3. 使用组管理同类对象
# 好：
for enemy in get_tree().get_nodes_in_group("enemies"):
    enemy.alert()
# 坏：手动维护敌人列表

# 4. 优先使用 $ 语法获取节点
# 好：
$UI/ScoreLabel.text = str(score)
# 坏：
get_node("UI").get_node("ScoreLabel").text = str(score)

# 5. 使用 queue_free() 而非 free()
# 好：
enemy.queue_free()
# 坏：在回调中直接 free() 可能导致崩溃
```

### 13.2 常见陷阱

```gdscript
# 陷阱 1：修改 for 循环中的数组
var arr = [1, 2, 3, 4, 5]
# 错误：遍历时删除元素会导致跳过
for item in arr:
    if item % 2 == 0:
        arr.erase(item)

# 正确：倒序遍历或使用临时数组
for i in range(arr.size() - 1, -1, -1):
    if arr[i] % 2 == 0:
        arr.remove_at(i)

# 陷阱 2：浮点精度问题
if 0.1 + 0.2 == 0.3:  # 不成立！
    print("相等")  # 不会执行

# 正确：使用近似比较
if is_equal_approx(0.1 + 0.2, 0.3):
    print("近似相等")

# 陷阱 3：在 _init 中访问场景树
# 错误：_init 时节点还未加入场景树
func _init():
    $Sprite2D.texture = preload("...")  # 会报错

# 正确：在 _ready 中访问
func _ready():
    $Sprite2D.texture = preload("...")

# 陷阱 4：忘记调用 super
# 重写 _ready 等函数时，父类逻辑可能丢失
func _ready():
    super._ready()  # 确保调用父类实现
    # 你的代码

# 陷阱 5：使用 == 比较浮点数
var a = 0.1 + 0.2
var b = 0.3
print(a == b)  # false
print(is_equal_approx(a, b))  # true
```

### 13.3 性能优化建议

```gdscript
# 1. 缓存节点引用，避免每帧查找
# 好：
var _player: Node2D

func _ready():
    _player = $Player

func _process(delta):
    _player.position.x += 10 * delta

# 坏：每帧都查找
func _process(delta):
    $Player.position.x += 10 * delta

# 2. 使用物理帧处理物理逻辑
# 好：
func _physics_process(delta):
    velocity.y += gravity * delta
    move_and_slide()

# 3. 避免在 _process 中分配内存
# 好：使用成员变量
var _temp_vector: Vector2

func _process(delta):
    _temp_vector.x = speed * delta
    position += _temp_vector

# 坏：每帧创建新对象
func _process(delta):
    position += Vector2(speed * delta, 0)
```

---

## 14. 常用代码模式

### 14.1 单例模式（自动加载）

通过 Godot 的 AutoLoad 功能实现单例，在 `project.godot` 中配置：

```ini
[autoload]
GameManager="*res://scripts/game_manager.gd"
AudioManager="*res://scripts/audio_manager.gd"
```

```gdscript
# game_manager.gd - 全局单例
extends Node

signal game_started
signal game_over

var score: int = 0
var is_paused: bool = false

func add_score(points: int):
    score += points

func restart():
    score = 0
    is_paused = false
    game_started.emit()

# 在任何脚本中都可以直接访问
# GameManager.add_score(100)
# GameManager.score
```

### 14.2 状态机

```gdscript
# state_machine.gd - 通用状态机
extends Node
class_name StateMachine

signal state_changed(old_state: String, new_state: String)

var current_state: String = ""
var states: Dictionary = {}  # state_name -> callable

func add_state(name: String, enter_func: Callable, update_func: Callable, exit_func: Callable = Callable()):
    states[name] = {
        "enter": enter_func,
        "update": update_func,
        "exit": exit_func,
    }

func change_state(new_state: String):
    if new_state == current_state:
        return
    if not states.has(new_state):
        push_error("未知状态: " + new_state)
        return

    var old_state = current_state

    # 退出旧状态
    if current_state != "" and states[current_state].has("exit"):
        states[current_state]["exit"].call()

    current_state = new_state

    # 进入新状态
    states[new_state]["enter"].call()

    state_changed.emit(old_state, new_state)

func update(delta: float):
    if current_state == "":
        return
    states[current_state]["update"].call(delta)
```

使用示例：

```gdscript
# player.gd
extends Node2D

var state_machine: StateMachine
var velocity: Vector2 = Vector2.ZERO

func _ready():
    state_machine = StateMachine.new()
    add_child(state_machine)

    state_machine.add_state(
        "idle",
        func(): print("进入待机"),
        _update_idle,
        func(): print("离开待机")
    )
    state_machine.add_state(
        "walk",
        func(): print("进入行走"),
        _update_walk
    )
    state_machine.change_state("idle")

func _process(delta: float):
    state_machine.update(delta)

func _update_idle(delta: float):
    if Input.get_vector("left", "right", "up", "down").length() > 0:
        state_machine.change_state("walk")

func _update_walk(delta: float):
    var input_dir = Input.get_vector("left", "right", "up", "down")
    if input_dir.length() == 0:
        state_machine.change_state("idle")
    position += input_dir * 200 * delta
```

### 14.3 对象池

```gdscript
# object_pool.gd - 对象池
extends Node
class_name ObjectPool

var _scene: PackedScene
var _pool: Array = []
var _active: Array = []

func setup(scene: PackedScene, initial_count: int = 10):
    _scene = scene
    for i in initial_count:
        _create_instance()

func _create_instance():
    var inst = _scene.instantiate()
    inst.visible = false
    add_child(inst)
    _pool.append(inst)
    return inst

func get_object():
    var inst: Node
    if _pool.size() > 0:
        inst = _pool.pop_back()
    else:
        inst = _create_instance()
    inst.visible = true
    _active.append(inst)
    return inst

func return_object(inst: Node):
    inst.visible = false
    _active.erase(inst)
    _pool.append(inst)

func return_all():
    for inst in _active.duplicate():
        return_object(inst)
```

### 14.4 事件总线

```gdscript
# event_bus.gd - 全局事件总线（作为 AutoLoad 单例）
extends Node
class_name EventBus

# 通用事件信号
signal event_emitted(event_name: String, data: Dictionary)

# 玩家相关事件
signal player_hit(damage: int, source: String)
signal player_died(final_score: int)
signal player_healed(amount: int)

# 游戏事件
signal game_started
signal game_paused
signal game_resumed
signal game_over(score: int)

# 分数事件
signal score_changed(new_score: int, delta: int)

# UI 事件
signal ui_opened(ui_name: String)
signal ui_closed(ui_name: String)

# 音频事件
signal play_sfx(sfx_name: String)
signal play_bgm(bgm_name: String)

# 用法：
# 在任何地方发出事件
# EventBus.player_hit.emit(10, "enemy")
# EventBus.score_changed.emit(100, 10)

# 在任何地方订阅事件
# EventBus.player_hit.connect(_on_player_hit)
```

### 14.5 观察者模式（信号的灵活使用）

```gdscript
# 成就系统：监听各种事件解锁成就
# achievement_manager.gd（AutoLoad）
extends Node

var unlocked_achievements: Array[String] = []
signal achievement_unlocked(name: String, description: String)

func _ready():
    EventBus.score_changed.connect(_on_score_changed)
    EventBus.player_died.connect(_on_player_died)

func _on_score_changed(new_score: int, delta: int):
    if new_score >= 1000 and not unlocked_achievements.has("score_1000"):
        _unlock("score_1000", "获得 1000 分")
    if new_score >= 10000 and not unlocked_achievements.has("score_10000"):
        _unlock("score_10000", "获得 10000 分")

func _on_player_died(final_score: int):
    if final_score == 0 and not unlocked_achievements.has("zero_score"):
        _unlock("zero_score", "零分死亡")

func _unlock(name: String, description: String):
    unlocked_achievements.append(name)
    achievement_unlocked.emit(name, description)
```
