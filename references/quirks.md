# Godot 坑点

通过构建游戏发现的引擎级已知问题和非显而易见的行为。这些是 Godot 的 bug 和反直觉行为，不是语言教程。

## 引擎行为

- **`set_script()` 的变量引用** — 在场景构建器中对节点调用 `set_script()` 后，GDScript 变量仍然指向同一节点对象，但脚本变量和方法需要通过 `$节点名` 或重新获取引用才能访问。建议先构建完整节点层级，最后再调用 `set_script()`。

  ```gdscript
  # 正确做法：先构建全部层级，最后设置脚本
  var root = Node2D.new()
  root.name = "Main"
  var child = Sprite2D.new()
  root.add_child(child)
  # ... 构建完整层级 ...
  root.set_script(load("res://scripts/game_manager.gd"))
  # 设置脚本后 root 仍可用，但自定义属性需通过 root.属性名访问
  ```

- **RID 泄漏错误（退出时）** — 无头场景构建器总会产生此类错误。无害，忽略即可。

- **`add_to_group()` 在场景构建器中** — 构建时设置的分组会保存在 `.tscn` 文件中，运行时依然生效。

- **`MultiMeshInstance3D` + GLB** — 打包保存后不会渲染（序列化过程中网格资源引用丢失）。改用独立的 GLB 实例。

- **`_ready()` 在 `_init()` / 场景构建器中被跳过** — 使用 `--script` 运行时，实例化场景节点的 `_ready()` 不会在 `_init()` 期间触发。在 `add_child(node)` 之后手动调用初始化方法。

- **`_process()` 在 SceneTree 脚本中的签名** — 必须是 `func _process(delta) -> bool:`（返回 `bool`），不能是普通的 `void`。返回 `true` 继续处理，返回 `false` 则不再调用。

  ```gdscript
  extends SceneTree

  func _process(delta: float) -> bool:
      # 每帧执行的逻辑
      return true  # 继续下一帧
  ```

- **SceneTree 脚本中的 Autoload** — 不能通过名称直接引用自动加载单例。通过 `root.get_children()` 遍历并按 `.name` 匹配。

  ```gdscript
  var game_manager = null
  for child in root.get_children():
      if child.name == "GameManager":
          game_manager = child
          break
  ```

- **`free()` vs `queue_free()`** — `queue_free()` 会将节点保留在 `get_children()` 中直到帧结束，阻止名称重用。需要立即替换场景时用 `free()`。

- **`Camera2D` 的 `current` 属性** — `current` 是属性而非方法，但必须在节点已加入场景树后设置才生效。使用 `make_current()` 方法更安全。

  ```gdscript
  # 必须在 add_child 之后
  $Camera2D.make_current()
  ```

- **`--write-movie` 第 0 帧** — 电影的第一帧在 `_process()` 运行之前渲染。在 `_process()` 中设置的相机位置要到第 1 帧才会出现。在初始化时预先放置相机（通过 `position` / `rotation_degrees`，不要用 `look_at()`），或接受第 0 帧为废帧。

- **碰撞层位掩码 vs UI 索引** — `collision_layer` 和 `collision_mask` 在代码中是位掩码，不是 UI 中的层号。UI 第 1 层 = 位掩码 1，第 2 层 = 位掩码 2，第 3 层 = 位掩码 4，第 4 层 = 位掩码 8（2 的幂）。`collision_layer = 4` 表示 UI 第 3 层，不是第 4 层。

- **GLB 的 `material_override` 不序列化** — 在 GLB 内部的 `MeshInstance3D` 节点上设置 `material_override` 不会保存到 `.tscn` 中，因为 `set_owner_on_new_nodes()` 会跳过有 `scene_file_path` 的 GLB 子节点。需要自定义材质时使用程序化 `ArrayMesh`。

- **相机 lerp 从原点开始** — 在 `_physics_process()` 中使用 `lerp()` 的相机会在第一帧从 (0,0,0) 明显飞过来。用 `_initialized` 标志，第一帧直接跳到目标位置，之后再 lerp。

  ```gdscript
  var _initialized = false

  func _physics_process(delta: float) -> void:
      var target_pos = target.global_position + offset
      if not _initialized:
          global_position = target_pos
          _initialized = true
      else:
          global_position = global_position.lerp(target_pos, 0.1)
  ```

- **追击相机 `current` 重声明** — 游戏相机如果在 `_physics_process()` 中每帧设置 `current = true`，会每帧覆盖测试框架的相机。测试框架必须每帧都禁用游戏相机。

- **`CharacterBody3D` 的 `MOTION_MODE_FLOATING`** — 3D 非平台跳跃运动（斜坡上的载具、滑雪板）需要使用浮动模式以绕过 GROUNDED 模式的 `floor_stop_on_slope`。但浮动模式下的 `move_and_slide()` 不会沿表面投影速度 —— 物体会直接撞进斜坡而不是滑上去。需要手动做表面物理（斜坡法线投影、重力分解），完全绕过 `move_and_slide()`。

- **默认碰撞遮罩不包含非默认层** — 新创建的碰撞体 `collision_mask = 1`。如果地形/墙壁使用第 2 层及以上，玩家会直接穿过去且没有任何错误。务必设置遮罩包含所有应该碰撞的层。

- **帧率相关的阻力** — 每帧执行 `speed *= (1 - drag)` 是与帧率绑定的指数衰减。60Hz 时：`(1-0.04)^60 ≈ 8.5%/秒`。120Hz 时：`(1-0.04)^120 ≈ 0.7%/秒`。使用 `speed *= exp(-rate * delta)` 实现帧率无关的阻尼。

  ```gdscript
  # 帧率无关阻尼
  speed *= exp(-drag_rate * delta)
  ```

- **`BoxShape3D` 在三角网格上** — 会卡在碰撞边缘（Godot/Jolt bug）。在三角网格表面滑动的物体（载具、滚动的物体）使用 `CapsuleShape3D`。

- **Jolt `ConcavePolygonShape3D` 环绕顺序** — 向上的碰撞法线需要顺时针环绕顺序。逆时针三角形会产生向下的法线 —— 物体从上方穿过但从下方碰撞。用一个平面四边形测试：如果 `RigidBody` 掉下去了，反转三角形索引顺序。

- **射线 vs `ConcavePolygonShape3D`** — `RayCast3D` 和 `PhysicsRayQueryParameters3D` 不能可靠检测 `ConcavePolygonShape3D` 碰撞。使用 `PhysicsShapeQueryParameters3D`（形状投射）或直接查询网格几何（例如 `SurfaceTool` 数据上的最近点）来检测三角网格地形的地面/表面。

- **`ArrayMesh.generate_normals()` 对阴影必需** — 用 `SurfaceTool` 或原始 `ArrayMesh` 构建的程序化网格在提交前必须调用 `generate_normals()`。没有它就不会接收阴影 —— 没有错误，没有警告，阴影就是不出现。手动计算的法线（即使视觉上正确）如果不符合 Godot 期望的格式也可能破坏阴影接收。始终使用 `generate_normals()`。

- **`reset_physics_interpolation()`** — 传送或切换相机时调用，防止可见的插值 glitch。

- **`MultiMeshInstance3D` 的 `mesh.duplicate()`** — 释放源 GLB 实例之前需要复制网格，否则网格资源会被垃圾回收。

- **`MultiMeshInstance3D` 的 `custom_aabb`** — 必须覆盖整个可见区域。没有它，当相机移动到边缘时 MultiMesh 会被视锥体剔除。

- **`MultiMeshInstance3D` 的材质** — 没有 `set_surface_override_material()` 方法。使用 `GeometryInstance3D` 上的 `material_override`，或保留源网格的材质。

- **`ProceduralSkyMaterial` 的太阳圆盘** — 自动使用 `DirectionalLight3D` 的方向/颜色。在主光源上设置 `sky_mode = DIRECTIONAL_LIGHT_SKY_MODE_LIGHT_AND_SKY`，在补光上设置 `DIRECTIONAL_LIGHT_SKY_MODE_LIGHT_ONLY` —— 否则会出现多个太阳圆盘。

- **2D 碰撞形状尺寸** — 比瓦片稍小一点（例如 64px 网格中用 48px）可以让角色在 1 格宽的走廊中顺畅转弯。否则角色会卡在走廊入口。

- **平滑偏航追踪 360 度旋转** — 对原始角度使用 `lerp()` 会导致 360 度打转。在 lerp 之前将角度差包裹到 `[-PI, PI]` 范围内：

  ```gdscript
  var diff = posmod(target_yaw - current_yaw + PI * 3, TAU) - PI
  current_yaw += diff * 0.1
  ```

- **兄弟信号在 `_ready()` 中的时序** — `_ready()` 按树顺序在子节点上触发。如果兄弟节点 A 在自己的 `_ready()` 中发射信号，兄弟节点 B 还没来得及连接。修复方法：连接后检查发射方是否已有数据，并手动调用处理函数。

- **`.gdignore` 静默阻止导入** — 任何目录中的 `.gdignore` 文件都会让 Godot 导入器完全跳过该目录。绝不要在 `assets/` 中创建 —— 只有 `screenshots/` 应该有。如果纹理没有导入，检查是否有多余的 `.gdignore` 文件。

## 常见运行时陷阱

### 回调中修改碰撞状态

在 `body_entered` / `body_exited` 回调中修改碰撞形状的 `disabled` 会触发 "Can't change state while flushing queries" 错误。使用 `set_deferred`：

```gdscript
shape.set_deferred("disabled", true)
```

### 生成免疫（被揭示的物品）

在激活的 `Area2D` 内部生成的物品（例如爆炸揭示的道具）会立即触发 `area_entered` —— 同一帧就被销毁。

修复：在 `_process()` 中追踪 `_alive_time`，约 0.8 秒内忽略 `area_entered`（比触发效果的存活时间更长）。

### 值传递类型

`bool`、`int`、`float`、`Vector2`、`Vector3`、`Aabb`、`Transform3D` 等都是值类型 —— 在函数内给参数赋值不会更新调用者的变量。直接返回修改后的值：

```gdscript
# 错误 — 结果不会更新调用者
func collect(node: Node, result: Aabb) -> void:
    result = result.merge(child_aabb)

# 正确
func collect(node: Node, result: Aabb) -> Aabb:
    return result.merge(child_aabb)
```

### UV 平铺双重缩放

不要同时使用世界空间 UV 坐标和 `uv1_scale` —— 会导致严重的摩尔纹。二选一：世界空间 UV + `uv1_scale = Vector3.ONE`，或归一化 UV + `uv1_scale = Vector3(tiles, tiles, 1)`。

### forward_plus 中的材质可见性

- `StandardMaterial3D` 同时设置 `no_depth_test = true` + 透明 alpha = 不可见。叠加层用不透明 + unshaded。
- 层叠表面之间的 Z-fighting（道路在地形上）：垂直偏移 0.15-0.30m + `render_priority = 1`。
- `cull_mode = CULL_DISABLED` —— 不要在程序化网格上当作"安全网"使用。禁用背面剔除会静默破坏阴影接收（没有错误，阴影直接消失）。改为修正环绕顺序，并在 `ArrayMesh` 上调用 `generate_normals()`。

## 反馈循环

坑点在此文件中（技能源码仓库）人工维护。当任务执行器在游戏构建中发现变通方案时，写入项目级的 `MEMORY.md`。技能维护者定期审查各项目的 `MEMORY.md` 条目，将反复出现的模式提升到这里。这是人工维护步骤 —— 不要在游戏项目内修改此文件。
