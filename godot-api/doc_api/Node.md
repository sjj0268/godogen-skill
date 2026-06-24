# Node

> **继承**: [Object](Object.md)
> **版本**: Godot 4.3

所有场景节点的基类，构成场景树的基本单元。提供了节点的生命周期管理、父子关系、组管理和信号系统等核心功能。

## 描述

Node 是 Godot 场景系统的基类。所有场景中的节点都继承自 Node。Node 本身不可见，它定义了所有节点共有的核心行为。

Node 提供了以下核心功能：

- **场景树层级管理**：父子节点关系、节点的添加和移除、节点查找
- **生命周期管理**：`_ready()`、`_process()`、`_physics_process()` 等回调
- **组（Group）管理**：节点分组、按组查找、组消息广播
- **信号（Signal）系统**：继承自 Object，支持信号的连接和发射
- **场景切换**：场景树的管理，场景的加载和切换
- **处理模式**：控制节点是否接收更新回调

Node 最重要的子类包括：
- [CanvasItem](CanvasItem.md)：2D 可绘制项的基类
- [Node3D](Node3D.md)：3D 节点的基类
- [Control](Control.md)：UI 控件的基类

## 教程

- [Godot 节点系统介绍](https://docs.godotengine.org/zh-cn/4.x/tutorials/scripting/nodes_and_scene_instances.html)
- [场景树](https://docs.godotengine.org/zh-cn/4.x/tutorials/scripting/scene_tree.html)
- [信号](https://docs.godotengine.org/zh-cn/4.x/tutorials/scripting/signals.html)
- [节点和场景实例](https://docs.godotengine.org/zh-cn/4.x/tutorials/scripting/nodes_and_scene_instances.html)

## 属性

| 类型 | 属性名 | 默认值 |
|------|--------|--------|
| [StringName](StringName.md) | [name](#property_name) | `"&\"Node\""` |
| [Node](Node.md) | [owner](#property_owner) | `null` |
| [NodePath](NodePath.md) | [editor_description](#property_editor_description) | `""` |
| [int](int) | [process_mode](#property_process_mode) | `0` |
| [bool](bool) | [paused](#property_paused) | `false` |
| [NodePath](NodePath.md) | [unique_name_in_owner](#property_unique_name_in_owner) | `false` |
| [MultiplayerAPI](MultiplayerAPI.md) | [multiplayer](#property_multiplayer) | `null` |
| [NodePath](NodePath.md) | [multiplayer_authority](#property_multiplayer_authority) | `1` |
| [SceneTree](SceneTree.md) | [tree](#property_tree) | `null` |

### 属性详情

<a id="property_name"></a>
#### `name`

- **类型**: [StringName](StringName.md)
- **Setter**: `set_name(value)`
- **Getter**: `get_name()`
- **默认值**: `"&\"Node\""`

节点的名称。在同一个父节点下，子节点的名称必须唯一。修改名称时会发出 `renamed` 信号。

节点名称可以包含任何字符，但不建议包含特殊字符，因为可能会影响节点路径的解析。

---

<a id="property_owner"></a>
#### `owner`

- **类型**: [Node](Node.md)
- **Setter**: `set_owner(value)`
- **Getter**: `get_owner()`
- **默认值**: `null`

节点的所有者节点。保存场景时，只会保存所有者节点的后代。通常场景的根节点就是所有子节点的 owner。

如果节点的 owner 为 null，则该节点不会被保存到场景文件中。运行时动态创建的节点默认 owner 为 null。

---

<a id="property_process_mode"></a>
#### `process_mode`

- **类型**: [int](int)
- **Setter**: `set_process_mode(value)`
- **Getter**: `get_process_mode()`
- **默认值**: `0`
- **枚举**: [ProcessMode](#enum_processmode)

节点的处理模式。控制 `_process()`、`_physics_process()`、`_input()` 等回调是否被调用，以及场景暂停时的行为。

---

<a id="property_paused"></a>
#### `paused`

- **类型**: [bool](bool)
- **Setter**: `set_process_paused(value)`
- **Getter**: `get_process_paused()`
- **默认值**: `false`

节点是否处于暂停状态。当节点暂停时，`_process()`、`_physics_process()`、`_input()` 等回调不会被调用。

此属性会影响所有子节点，除非子节点的 `process_mode` 设置为不继承。

---

<a id="property_unique_name_in_owner"></a>
#### `unique_name_in_owner`

- **类型**: [bool](bool)
- **Setter**: `set_unique_name_in_owner(value)`
- **Getter**: `is_unique_name_in_owner()`
- **默认值**: `false`

如果为 `true`，节点在所有者场景中具有唯一名称，可以使用 `%名称` 语法快速访问。

例如，如果一个节点的 unique_name_in_owner 为 true 且名称为 "Player"，则可以在场景的任何位置使用 `%Player` 来访问它。

---

<a id="property_multiplayer"></a>
#### `multiplayer`

- **类型**: [MultiplayerAPI](MultiplayerAPI.md)
- **Getter**: `get_multiplayer()`
- **默认值**: `null`

节点使用的多人游戏 API 实例。如果节点不在场景树中，则为 null。

---

<a id="property_tree"></a>
#### `tree`

- **类型**: [SceneTree](SceneTree.md)
- **Getter**: `get_tree()`
- **默认值**: `null`

节点所在的场景树。如果节点不在场景树中，则为 null。

---

## 方法

| 返回值 | 方法签名 |
|--------|----------|
| [void](#void) | [_enter_tree()](#method__enter_tree) virtual |
| [void](#void) | [_exit_tree()](#method__exit_tree) virtual |
| [void](#void) | [_ready()](#method__ready) virtual |
| [void](#void) | [_process(delta)](#method__process) virtual |
| [void](#void) | [_physics_process(delta)](#method__physics_process) virtual |
| [void](#void) | [_input(event)](#method__input) virtual |
| [void](#void) | [_unhandled_input(event)](#method__unhandled_input) virtual |
| [void](#void) | [_unhandled_key_input(event)](#method__unhandled_key_input) virtual |
| [void](#void) | [_shortcut_input(event)](#method__shortcut_input) virtual |
| [void](#void) | [add_child(node, force_readable_name=false, internal=0)](#method_add_child) |
| [void](#void) | [remove_child(node)](#method_remove_child) |
| [Node](Node.md) | [get_child(idx, include_internal=false)](#method_get_child) |
| [int](int) | [get_child_count(include_internal=false)](#method_get_child_count) |
| [Array](Array.md) | [get_children(include_internal=false)](#method_get_children) |
| [Node](Node.md) | [get_parent()](#method_get_parent) |
| [Node](Node.md) | [get_node(path)](#method_get_node) |
| [Node](Node.md) | [get_node_or_null(path)](#method_get_node_or_null) |
| [bool](bool) | [has_node(path)](#method_has_node) |
| [NodePath](NodePath.md) | [get_path()](#method_get_path) |
| [NodePath](NodePath.md) | [get_path_to(node)](#method_get_path_to) |
| [Node](Node.md) | [find_child(pattern, recursive=true, owned=true)](#method_find_child) |
| [Array](Array.md) | [find_children(pattern, type="", recursive=true, owned=true)](#method_find_children) |
| [Node](Node.md) | [find_parent(pattern)](#method_find_parent) |
| [bool](bool) | [is_ancestor_of(node)](#method_is_ancestor_of) |
| [bool](bool) | [is_ancestor_of_visible(node)](#method_is_ancestor_of_visible) |
| [void](#void) | [queue_free()](#method_queue_free) |
| [Node](Node.md) | [duplicate(flags=15)](#method_duplicate) |
| [void](#void) | [replace_by(node, keep_groups=false)](#method_replace_by) |
| [SceneTree](SceneTree.md) | [get_tree()](#method_get_tree) |
| [bool](bool) | [is_inside_tree()](#method_is_inside_tree) |
| [Window](Window.md) | [get_window()](#method_get_window) |
| [Viewport](Viewport.md) | [get_viewport()](#method_get_viewport) |
| [void](#void) | [add_to_group(group, persistent=false)](#method_add_to_group) |
| [void](#void) | [remove_from_group(group)](#method_remove_from_group) |
| [bool](bool) | [is_in_group(group)](#method_is_in_group) |
| [Array](Array.md) | [get_groups()](#method_get_groups) |
| [void](#void) | [set_owner(owner)](#method_set_owner) |
| [Node](Node.md) | [get_owner()](#method_get_owner) |
| [Variant](Variant.md) | [call_deferred(method, ...)](#method_call_deferred) |
| [void](#void) | [set_deferred(property, value)](#method_set_deferred) |
| [void](#void) | [set_process(enable)](#method_set_process) |
| [bool](bool) | [can_process()](#method_can_process) |
| [void](#void) | [set_physics_process(enable)](#method_set_physics_process) |
| [bool](bool) | [is_physics_processing()](#method_is_physics_processing) |
| [void](#void) | [set_process_input(enable)](#method_set_process_input) |
| [void](#void) | [set_process_unhandled_input(enable)](#method_set_process_unhandled_input) |
| [void](#void) | [set_process_shortcut_input(enable)](#method_set_process_shortcut_input) |
| [void](#void) | [propagate_call(method, args=[], parent_first=false)](#method_propagate_call) |
| [void](#void) | [propagate_notification(what)](#method_propagate_notification) |
| [void](#void) | [set_scene_instance_load_placeholder(load_placeholder)](#method_set_scene_instance_load_placeholder) |
| [bool](bool) | [get_scene_instance_load_placeholder()](#method_get_scene_instance_load_placeholder) |
| [PackedScene](PackedScene.md) | [get_scene_file_path()](#method_get_scene_file_path) |
| [void](#void) | [request_ready()](#method_request_ready) |
| [bool](bool) | [is_ready()](#method_is_ready) |
| [void](#void) | [move_child(child_node, to_position)](#method_move_child) |
| [int](int) | [get_index()](#method_get_index) |

### 方法详情

<a id="method__ready"></a>
#### `func _ready() -> void` virtual

节点首次进入场景树时调用，且只调用一次。在所有子节点的 `_ready()` 都调用之后才会调用父节点的 `_ready()`。

可以在 `_ready()` 中进行初始化操作，此时可以安全地访问子节点和场景树。

**注意**：如果节点在运行时被移除并重新添加到场景树，`_ready()` 不会再次调用，除非调用 `request_ready()`。

---

<a id="method__process"></a>
#### `func _process(delta: float) -> void` virtual

每帧调用一次。`delta` 为上一帧到当前帧的时间（秒）。

用于非物理相关的更新，如角色动画、UI 更新、相机跟随等。

需要调用 `set_process(true)` 或设置 `process_mode` 来启用。默认情况下，如果脚本中定义了 `_process()` 方法，会自动启用。

---

<a id="method__physics_process"></a>
#### `func _physics_process(delta: float) -> void` virtual

每个物理帧调用一次。`delta` 为物理步长时间，固定为 `1/60` 秒（可在项目设置中修改）。

用于物理相关的更新，如移动角色、处理物理碰撞等。在物理更新前后调用，保证与物理引擎同步。

---

<a id="method__enter_tree"></a>
#### `func _enter_tree() -> void` virtual

节点进入场景树时调用。此时节点已加入场景树，但 `_ready()` 尚未调用。

注意：`_enter_tree()` 可能会被调用多次（如果节点被移除后重新添加），而 `_ready()` 只调用一次。

---

<a id="method__exit_tree"></a>
#### `func _exit_tree() -> void` virtual

节点离开场景树时调用。此时节点仍然在场景树中，但即将被移除。

可以在此方法中进行清理工作，如断开信号连接、释放资源等。

---

<a id="method__input"></a>
#### `func _input(event: InputEvent) -> void` virtual

接收输入事件。如果事件被处理（调用 `get_viewport().set_input_as_handled()`），则不会继续向下传播。

输入事件的传播顺序：`_input` → GUI → `_shortcut_input` → `_unhandled_input` → 物理

---

<a id="method_add_child"></a>
#### `func add_child(node: Node, force_readable_name: bool = false, internal: int = 0) -> void`

将一个节点添加为当前节点的子节点。添加后，子节点的 `_enter_tree()` 和 `_ready()` 会被调用。

- `node`: 要添加的子节点
- `force_readable_name`: 如果为 `true`，当名称冲突时会自动重命名（如 "Node", "Node2", "Node3"）
- `internal`: 内部模式，0 为普通节点，1 为内部节点（不显示在编辑器中）

如果子节点已经有父节点，会先从原父节点移除。

---

<a id="method_remove_child"></a>
#### `func remove_child(node: Node) -> void`

移除指定的子节点。节点不会被删除，只是从场景树中移除。移除后节点仍然存在，可以重新添加到其他节点下。

如果要删除节点，使用 `queue_free()` 或 `free()`。

---

<a id="method_get_child"></a>
#### `func get_child(idx: int, include_internal: bool = false) -> Node`

获取索引为 `idx` 的子节点。索引从 0 开始，按节点添加顺序排列。

如果索引越界，会报错。建议先使用 `get_child_count()` 检查。

---

<a id="method_get_child_count"></a>
#### `func get_child_count(include_internal: bool = false) -> int`

返回子节点的数量。

---

<a id="method_get_children"></a>
#### `func get_children(include_internal: bool = false) -> Array`

返回所有子节点的数组。

**示例：**
```gdscript
for child in get_children():
    print(child.name)
```

---

<a id="method_get_parent"></a>
#### `func get_parent() -> Node`

获取父节点。如果节点没有父节点（根节点或未加入场景树），返回 `null`。

---

<a id="method_get_node"></a>
#### `func get_node(path: NodePath) -> Node`

根据节点路径获取节点。路径可以是相对路径或绝对路径。

**常用路径格式：**
- `"Child"` - 直接子节点
- `"Child/GrandChild"` - 孙子节点
- `".."` - 父节点
- `"../Sibling"` - 兄弟节点
- `"/root/Main"` - 绝对路径（从根节点开始）
- `"%UniqueName"` - 唯一名称节点

**语法糖：** `$路径` 等价于 `get_node("路径")`

**示例：**
```gdscript
var player = get_node("Player")
var player = $Player  # 等价写法
var health = $UI/HealthBar
var parent = get_node("..")
```

如果节点不存在，会报错。如需安全获取，使用 `get_node_or_null()`。

---

<a id="method_get_node_or_null"></a>
#### `func get_node_or_null(path: NodePath) -> Node`

根据节点路径获取节点。如果节点不存在，返回 `null` 而不是报错。

**示例：**
```gdscript
var enemy = get_node_or_null("Enemy")
if enemy:
    enemy.take_damage(10)
```

---

<a id="method_has_node"></a>
#### `func has_node(path: NodePath) -> bool`

检查指定路径的节点是否存在。

---

<a id="method_get_path"></a>
#### `func get_path() -> NodePath`

获取节点从根节点开始的绝对路径。

---

<a id="method_get_path_to"></a>
#### `func get_path_to(node: Node) -> NodePath`

获取从当前节点到指定节点的相对路径。

---

<a id="method_find_child"></a>
#### `func find_child(pattern: String, recursive: bool = true, owned: bool = true) -> Node`

按名称模式查找子节点。支持通配符 `*`。返回找到的第一个匹配节点。

- `pattern`: 名称模式，如 `"Player*"`、`"*Enemy*"`
- `recursive`: 是否递归查找所有后代节点
- `owned`: 是否只查找 owner 为当前节点的节点

如果没有找到，返回 `null`。

---

<a id="method_find_children"></a>
#### `func find_children(pattern: String, type: String = "", recursive: bool = true, owned: bool = true) -> Array`

按名称模式和类型查找所有子节点。返回匹配的节点数组。

- `pattern`: 名称模式，使用通配符 `*`
- `type`: 类型过滤，只返回指定类型的节点
- `recursive`: 是否递归查找
- `owned`: 是否只查找 owner 为当前节点的节点

**示例：**
```gdscript
# 查找所有敌人
var enemies = find_children("*Enemy*", "CharacterBody2D")
```

---

<a id="method_queue_free"></a>
#### `func queue_free() -> void`

在当前帧结束时安全地删除节点。避免在节点的回调方法（如 `_process`、信号处理）中直接调用 `free()` 导致崩溃。

`queue_free()` 是删除节点的推荐方式。它会：
1. 等待当前帧结束
2. 自动断开所有信号连接
3. 递归删除所有子节点
4. 释放节点内存

---

<a id="method_duplicate"></a>
#### `func duplicate(flags: int = 15) -> Node`

复制节点及其子节点。返回新创建的节点。

`flags` 参数控制复制的内容，使用 [DuplicateFlags](#enum_duplicateflags) 枚举：
- `DUPLICATE_SIGNALS` (1): 复制信号连接
- `DUPLICATE_GROUPS` (2): 复制组成员
- `DUPLICATE_SCRIPT` (4): 复制脚本
- `DUPLICATE_USE_INSTANTIATION` (8): 使用实例化方式

默认值 15 = 1 + 2 + 4 + 8，即复制所有内容。

---

<a id="method_replace_by"></a>
#### `func replace_by(node: Node, keep_groups: bool = false) -> void`

用另一个节点替换当前节点。当前节点会被删除，新节点会继承当前节点的位置（在父节点的子列表中的索引）。

- `node`: 用于替换的新节点
- `keep_groups`: 是否保留原节点的组

---

<a id="method_get_tree"></a>
#### `func get_tree() -> SceneTree`

获取节点所在的 SceneTree。如果节点不在场景树中，返回 `null`。

SceneTree 提供了场景管理、信号组调用、窗口管理等功能。

---

<a id="method_is_inside_tree"></a>
#### `func is_inside_tree() -> bool`

检查节点是否在场景树中。

---

<a id="method_add_to_group"></a>
#### `func add_to_group(group: StringName, persistent: bool = false) -> void`

将节点添加到指定组。一个节点可以属于多个组。

- `group`: 组名
- `persistent`: 是否持久化（保存到场景文件中）

组可以用来：
- 按类别查找节点（`get_tree().get_nodes_in_group()`）
- 广播消息（`get_tree().call_group()`）
- 碰撞层过滤

---

<a id="method_remove_from_group"></a>
#### `func remove_from_group(group: StringName) -> void`

将节点从指定组中移除。

---

<a id="method_is_in_group"></a>
#### `func is_in_group(group: StringName) -> bool`

检查节点是否在指定组中。

---

<a id="method_get_groups"></a>
#### `func get_groups() -> Array`

返回节点所属的所有组名的数组。

---

<a id="method_call_deferred"></a>
#### `func call_deferred(method: StringName, ...) -> Variant`

延迟调用方法。调用会被加入队列，在当前帧的空闲阶段执行。

常用于：
- 在信号回调中修改触发信号的属性
- 在迭代子节点时添加/移除子节点
- 确保在主线程中执行操作

**示例：**
```gdscript
# 延迟调用 spawn_enemy 方法
call_deferred("spawn_enemy", position, health)
```

---

<a id="method_set_deferred"></a>
#### `func set_deferred(property: StringName, value: Variant) -> void`

延迟设置属性。在当前帧结束时设置属性值。

常用于避免在属性的 setter 中修改同一属性导致的递归问题。

---

<a id="method_propagate_call"></a>
#### `func propagate_call(method: String, args: Array = [], parent_first: bool = false) -> void`

在当前节点及其所有子节点上调用指定方法。

- `method`: 方法名
- `args`: 方法参数数组
- `parent_first`: 如果为 `true`，先调用父节点再调用子节点；否则先子后父

---

<a id="method_propagate_notification"></a>
#### `func propagate_notification(what: int) -> void`

向当前节点及其所有子节点发送通知。

---

<a id="method_request_ready"></a>
#### `func request_ready() -> void`

请求再次调用 `_ready()`。下次节点进入场景树时，`_ready()` 会被再次调用。

---

<a id="method_move_child"></a>
#### `func move_child(child_node: Node, to_position: int) -> void`

移动子节点在子列表中的位置。

---

<a id="method_get_index"></a>
#### `func get_index() -> int`

获取当前节点在父节点的子列表中的索引。

---

## 信号

### `ready()`

节点进入场景树并准备就绪时发出。在 `_ready()` 方法调用之后触发。

---

### `renamed()`

节点名称改变时发出。

---

### `tree_entered()`

节点进入场景树时发出。在 `_enter_tree()` 之后触发。

---

### `tree_exiting()`

节点即将离开场景树时发出。在 `_exit_tree()` 之前触发。

---

### `tree_exited()`

节点离开场景树后发出。在 `_exit_tree()` 之后触发。

---

### `child_entered_tree(node: Node)`

子节点进入场景树时发出。`node` 为进入的子节点。

---

### `child_exited_tree(node: Node)`

子节点离开场景树时发出。`node` 为离开的子节点。

---

### `child_order_changed()`

子节点顺序改变时发出。

---

### `physics_processing_changed()`

物理处理状态改变时发出。

---

### `process_mode_changed()`

处理模式改变时发出。

---

### `ready_notification_forward()`

内部信号，用于 `_ready()` 的转发机制。

## 枚举

<a id="enum_processmode"></a>
### enum **ProcessMode**

| 名称 | 值 | 说明 |
|------|----|------|
| `PROCESS_MODE_INHERIT` | `0` | 继承父节点的处理模式。如果是根节点，则跟随场景树的暂停状态。 |
| `PROCESS_MODE_PAUSABLE` | `1` | 当场景暂停时，节点停止处理。当场景未暂停时正常处理。 |
| `PROCESS_MODE_WHEN_PAUSED` | `2` | 仅当场景暂停时处理。用于暂停菜单等。 |
| `PROCESS_MODE_ALWAYS` | `3` | 总是处理，忽略暂停状态。 |
| `PROCESS_MODE_DISABLED` | `4` | 不处理。所有回调都会被禁用。 |

---

<a id="enum_duplicateflags"></a>
### enum **DuplicateFlags**

| 名称 | 值 | 说明 |
|------|----|------|
| `DUPLICATE_SIGNALS` | `1` | 复制信号连接。 |
| `DUPLICATE_GROUPS` | `2` | 复制组。 |
| `DUPLICATE_SCRIPT` | `4` | 复制脚本实例。 |
| `DUPLICATE_USE_INSTANTIATION` | `8` | 使用 PackedScene 的实例化方式复制。 |

---

<a id="enum_internalmode"></a>
### enum **InternalMode**

| 名称 | 值 | 说明 |
|------|----|------|
| `INTERNAL_MODE_DISABLED` | `0` | 普通节点，在编辑器中可见。 |
| `INTERNAL_MODE_FRONT` | `1` | 内部节点，显示在子列表前面，在编辑器中不可见。 |
| `INTERNAL_MODE_BACK` | `2` | 内部节点，显示在子列表后面，在编辑器中不可见。 |

## 常量

Node 没有定义自身的常量。

## 使用示例

### 示例 1：节点的基本操作

```gdscript
extends Node

func _ready():
    # 获取子节点
    var player = get_node("Player")
    var player2 = $Player  # 语法糖，等价于上面
    var health_bar = $UI/HealthBar  # 嵌套路径

    # 安全获取节点
    var enemy = get_node_or_null("Enemy")
    if enemy:
        enemy.take_damage(10)
    else:
        print("没有找到敌人")

    # 检查节点是否存在
    if has_node("Boss"):
        print("Boss 存在！")

    # 获取所有子节点
    for child in get_children():
        print("子节点: ", child.name)
```

### 示例 2：添加和移除子节点

```gdscript
extends Node

func spawn_enemy(position: Vector2):
    # 创建新节点
    var enemy = CharacterBody2D.new()
    enemy.name = "Enemy"
    enemy.position = position

    # 添加为子节点
    add_child(enemy)

    # 也可以从场景实例化
    var enemy_scene = preload("res://enemy.tscn")
    var enemy2 = enemy_scene.instantiate()
    add_child(enemy2)

func remove_all_enemies():
    # 遍历并移除（注意：遍历时不能直接删除）
    var enemies = find_children("*Enemy*", "CharacterBody2D")
    for enemy in enemies:
        enemy.queue_free()  # 安全删除

func cleanup():
    # 删除所有子节点
    for child in get_children():
        child.queue_free()
```

### 示例 3：组的使用

```gdscript
extends Node

func _ready():
    # 将节点添加到组
    add_to_group("enemies")
    add_to_group("damageable")

    # 检查是否在组中
    if is_in_group("enemies"):
        print("我是敌人")

    # 查看所有组
    print("所属组: ", get_groups())

func damage_all_enemies(amount: int):
    # 获取组内所有节点
    var enemies = get_tree().get_nodes_in_group("enemies")
    for enemy in enemies:
        enemy.take_damage(amount)

func notify_all_players():
    # 对组内所有节点调用方法
    get_tree().call_group("players", "play_sound", "alert.wav")
```

### 示例 4：节点生命周期

```gdscript
extends Node

func _enter_tree():
    # 节点进入场景树时调用
    # 此时还没有调用 _ready()
    print("节点进入场景树")

func _ready():
    # 节点首次就绪时调用，只调用一次
    # 所有子节点都已就绪
    print("节点已就绪")
    print("子节点数量: ", get_child_count())

func _process(delta):
    # 每帧调用
    # 用于非物理更新
    pass

func _physics_process(delta):
    # 每个物理帧调用（固定时间步长）
    # 用于物理相关的更新
    pass

func _exit_tree():
    # 节点离开场景树时调用
    # 可以在这里做清理工作
    print("节点离开场景树")
```

### 示例 5：延迟调用和安全删除

```gdscript
extends Node

# 错误示例：在信号回调中直接删除可能导致崩溃
func _on_button_pressed():
    # 不要这样做！
    # button.free()

func _on_button_pressed_correct():
    # 正确做法：使用 queue_free()
    $Button.queue_free()

# 延迟调用方法
func delayed_action():
    # 延迟到当前帧结束时执行
    call_deferred("do_something", arg1, arg2)

func do_something(a, b):
    print("延迟执行: ", a, b)

# 延迟设置属性
func update_position(pos: Vector2):
    # 避免在 setter 中递归调用
    set_deferred("position", pos)
```

### 示例 6：节点查找技巧

```gdscript
extends Node

func find_nodes_examples():
    # 按名称模式查找（支持通配符）
    var all_buttons = find_children("*Button*", "Button")
    print("找到 ", len(all_buttons), " 个按钮")

    # 查找父节点
    var parent = get_parent()
    var grandparent = get_node("../..")

    # 检查是否为祖先
    if is_ancestor_of($Player):
        print("Player 是我的后代")

    # 使用唯一名称访问（需要节点设置 unique_name_in_owner = true）
    var player = %Player  # 等价于 get_node("%Player")

    # 获取节点路径
    var path = get_path()
    print("节点路径: ", path)
```

### 示例 7：使用场景树

```gdscript
extends Node

func _ready():
    # 获取场景树
    var tree = get_tree()

    # 退出游戏
    # tree.quit()

    # 切换场景
    # tree.change_scene_to_file("res://level2.tscn")

    # 重新加载当前场景
    # tree.reload_current_scene()

    # 暂停/继续游戏
    # tree.paused = true

    # 获取根节点
    var root = tree.root

    # 获取当前场景
    var current_scene = tree.current_scene
```

---

*本文档基于 Godot 4.3 官方 API 文档生成*
