# 场景生成

场景构建器是 GDScript 文件，在 Godot 4 中无头运行以编程方式生成 `.tscn` 文件。它们不是运行时脚本 —— 只在构建时运行一次然后退出。

运行方式：
```bash
godot --headless --script res://builders/build_xxx.gd
```

## 场景输出要求

生成单个 `.gd` 文件，满足以下 7 点：

1. `extends SceneTree`（脚本作为主场景树运行）
2. 使用 `func _init():` 或在 `_process` 首帧中作为入口点
3. 构建完整的节点层级并设置所有属性
4. 为所有后代节点设置 `owner` 以支持序列化
5. 通过 `set_script()` 挂载 `STRUCTURE.md` 中定义的脚本
6. 使用 `PackedScene.pack()` + `ResourceSaver.save()` 保存场景
7. 完成后调用 `quit()`

## Owner 链（CRITICAL）

**必须在最后调用一次 `set_owner_on_new_nodes(root, root)`**，在所有节点添加完毕之后。

```gdscript
# 在 _init() 末尾，所有 add_child() 调用之后：
set_owner_on_new_nodes(root, root)

func set_owner_on_new_nodes(node: Node, scene_owner: Node) -> void:
    for child in node.get_children():
        child.owner = scene_owner
        if child.scene_file_path.is_empty():
            # 用 new() 创建的节点 —— 递归子节点
            set_owner_on_new_nodes(child, scene_owner)
        # else: 实例化的场景（GLB/TSCN）—— 不递归，保持引用
```

### 打包后验证

在 `packed.pack(root)` 之后调用，以验证没有节点被静默丢弃：

```gdscript
func validate_packed_scene(packed: PackedScene, expected_count: int, scene_path: String) -> bool:
    var test_instance = packed.instantiate()
    var actual = count_nodes(test_instance)
    test_instance.free()
    if actual < expected_count:
        push_error("Pack validation failed for %s: expected %d nodes, got %d — nodes were dropped during serialization" % [scene_path, expected_count, actual])
        return false
    return true

func count_nodes(node: Node) -> int:
    var total = 1
    for child in node.get_children():
        total += count_nodes(child)
    return total
```

在场景模板中，夹在 `packed.pack(root)` 和 `ResourceSaver.save()` 之间使用。**保存操作必须以验证结果为条件：**

```gdscript
    var count = count_nodes(root)
    var packed = PackedScene.new()
    var err = packed.pack(root)
    if err != OK:
        push_error("Pack failed: %s" % err_string(err))
        quit(1)
        return
    if not validate_packed_scene(packed, count, "res://{output_path}.tscn"):
        quit(1)
        return
```

**错误模式**（导致保存的 `.tscn` 中节点丢失）：

```gdscript
# 错误：只设置直接子节点的 owner，忘记了孙子节点
terrain.owner = root  # Terrain 的子节点（Mesh、Collision）没有 owner！

# 错误：在容器上调用辅助函数而不是在根节点上
set_owner_on_new_nodes(track_container, root)  # track_container 自己没有 owner！
```

**GLB 所有权 bug** —— 绝不要无条件递归。如果递归进入实例化的 GLB 模型，所有内部的网格/材质节点都会被内联序列化为文本，导致 100MB+ 的 `.tscn` 文件。

## 常见节点组合

### 3D 物理对象

```gdscript
var body = RigidBody3D.new()
var collision = CollisionShape3D.new()
var mesh = MeshInstance3D.new()
var shape = BoxShape3D.new()
shape.size = Vector3(1, 1, 1)
collision.shape = shape
body.add_child(collision)
body.add_child(mesh)
```

### 相机装备

```gdscript
var pivot = Node3D.new()
var camera = Camera3D.new()
camera.position = Vector3(0, 0, 5)
pivot.add_child(camera)
```

### 2D 平台角色

```gdscript
var player = CharacterBody2D.new()
var sprite = Sprite2D.new()
var collision = CollisionShape2D.new()
var shape = RectangleShape2D.new()
shape.size = Vector2(32, 64)
collision.shape = shape
player.add_child(sprite)
player.add_child(collision)
```

## 脚本挂载（场景中）

在 GDScript 中，`set_script()` 不会像 C# 那样使对象引用失效，但脚本定义的变量和方法需要在设置后才能通过节点访问。仍然建议：先构建完整层级，最后设置脚本。

```gdscript
# 在构建完整层级之后设置脚本
# 对于非根节点，直接最后调用即可（不需要再使用该变量）
player_node.set_script(load("res://scripts/player_controller.gd"))

# 对于根节点，设置后变量仍可用，但自定义属性需重新获取
root.set_script(load("res://scripts/game_manager.gd"))
```

## 资产加载

### 3D 模型（GLB）

```gdscript
var model_scene: PackedScene = load("res://assets/glb/car.glb")
var model = model_scene.instantiate()
model.name = "CarModel"

# 测量尺寸以缩放 —— 查找 MeshInstance3D（GLB 结构各异，可能嵌套）
var mesh_inst = find_mesh_instance(model)
var aabb = mesh_inst.get_aabb() if mesh_inst else AABB(Vector3.ZERO, Vector3.ONE)

# 缩放到目标大小（例如车长约 2 个单位）
var target_length = 2.0
var scale_factor = target_length / aabb.size.x
model.scale = Vector3.ONE * scale_factor
(model as Node3D).position = Vector3(0, -aabb.position.y * scale_factor, 0)

parent_node.add_child(model)

func find_mesh_instance(node: Node) -> MeshInstance3D:
    if node is MeshInstance3D:
        return node
    for child in node.get_children():
        var found = find_mesh_instance(child)
        if found:
            return found
    return null
```

**GLB 朝向：** 导入的模型经常朝向错误的轴。实例化后检查 AABB：最长的维度告诉你模型面朝哪个局部轴。如果车的 AABB 在 Z 轴最长但游戏期望前方 = 负 Z，则不需要旋转；如果在 X 轴最长，则旋转 90 度。对于动物/角色，朝前的轴必须与移动方向对齐 —— 侧身移动的动物是明显的 bug。在截图中验证：如果包围盒或剪影与移动方向不匹配，修正旋转。

**3D 模型的碰撞形状：** 始终使用简单图元（`BoxShape3D`、`SphereShape3D`、`CapsuleShape3D`）。绝不要在导入的 GLB 网格上使用 `create_convex_shape()` 或 `create_trimesh_shape()` —— 高多边形模型（10 万+ 三角形）会导致 <1 FPS。

```gdscript
# 从 AABB 生成盒子 —— 所有导入模型都用这个
var box = BoxShape3D.new()
box.size = aabb.size * (model as Node3D).scale
collision_shape.shape = box
```

### 纹理（PNG）

```gdscript
var mat = StandardMaterial3D.new()
mat.albedo_texture = load("res://assets/img/grass.png")
mesh_instance.set_surface_override_material(0, mat)
```

**纹理 UV 平铺：** 对于大表面，缩放 UV 以避免纹理拉伸：

```gdscript
mat.uv1_scale = Vector3(10, 10, 1)  # 20m 的地板每 2m 重复一次
```

## 子场景实例化

```gdscript
var car_scene: PackedScene = load("res://scenes/car.tscn")
var car = car_scene.instantiate()
car.name = "PlayerCar"
car.position = Vector3(0, 0, 5)
root.add_child(car)
car.owner = root  # 子场景内部已有 owner —— 只需在实例根节点上设置
```

## 共享基类

所有场景构建器继承自 `SceneBuilderBase` 而不是直接 `SceneTree`。这消除了每个构建器 30+ 行的重复样板。在脚手架阶段创建此文件一次：

**`scenes/scene_builder_base.gd`：**

```gdscript
extends SceneTree

func set_owner_on_new_nodes(node: Node, scene_owner: Node) -> void:
    for child in node.get_children():
        child.owner = scene_owner
        if child.scene_file_path.is_empty():
            set_owner_on_new_nodes(child, scene_owner)

func count_nodes(node: Node) -> int:
    var total = 1
    for child in node.get_children():
        total += count_nodes(child)
    return total

func validate_packed_scene(packed: PackedScene, expected_count: int, scene_path: String) -> bool:
    var test_instance = packed.instantiate()
    var actual = count_nodes(test_instance)
    test_instance.free()
    if actual < expected_count:
        push_error("Pack validation failed for %s: expected %d nodes, got %d" % [scene_path, expected_count, actual])
        return false
    return true

func pack_and_save(root_node: Node, output_path: String) -> void:
    set_owner_on_new_nodes(root_node, root_node)
    var count = count_nodes(root_node)

    var packed = PackedScene.new()
    var err = packed.pack(root_node)
    if err != OK:
        push_error("Pack failed: %s" % err_string(err))
        quit(1)
        return
    if not validate_packed_scene(packed, count, output_path):
        quit(1)
        return
    err = ResourceSaver.save(packed, output_path)
    if err != OK:
        push_error("Save failed: %s" % err_string(err))
        quit(1)
        return
    print("BUILT: %d nodes → %s" % [count, output_path])
    quit(0)
```

## 场景构建器模板

```gdscript
extends "res://scenes/scene_builder_base.gd"

func _init():
    print("Generating: {scene_name}")

    var root = {RootNodeType}.new()
    root.name = "{SceneName}"

    # ... 构建节点层级，add_child()，设置属性 ...

    # 最后设置脚本
    # root.set_script(load("res://scripts/{script}.gd"))

    pack_and_save(root, "res://{output_path}.tscn")
```

### 关键：构建顺序

场景构建器通过 `godot --headless --script res://builders/build_xxx.gd` 运行。每个构建器必须自包含。如果场景 A 实例化场景 B，先构建 B。

### 不应该包含的内容

场景构建器只产出 `.tscn` 文件。绝不能包含：

- 运行时逻辑（`_ready()`、`_process()`、`_physics_process()`、输入处理）
- 信号连接（信号在运行时脚本中连接）
- 游戏状态、得分、胜负条件
- UI 行为或按钮回调

## 场景约束

- 不要使用 `@export` 或场景时注解（这是构建时运行的）
- 不要使用 `preload()` —— 使用 `load()`（构建时动态加载）
- 不要在构建时连接信号 —— 脚本还没实例化。信号连接属于运行时脚本的 `_ready()` 方法
- **`_init()` 中不要使用空间方法** —— `look_at()`、`to_global()` 等会失败，因为节点还不在树中。使用 `rotation_degrees` 或手动计算变换。在运行时脚本中（`_ready()`、`_process()`），**始终用 `look_at()` 来定向相机和物体朝向目标** —— 那才是正确的工具。手动旋转数学容易出错且不必要。
- **2D/3D 一致性** —— 同一层级中不要混合维度。

## 环境与光照（3D 场景）

构建 3D 场景时，以编程方式设置环境和光照：

```gdscript
# WorldEnvironment
var world_env = WorldEnvironment.new()
var env = Environment.new()
env.background_mode = Environment.BG_SKY
env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
env.ambient_light_color = Color.WHITE
env.ambient_light_sky_contribution = 0.5
var sky = Sky.new()
sky.sky_material = ProceduralSkyMaterial.new()
env.sky = sky
world_env.environment = env
root.add_child(world_env)

# 太阳（DirectionalLight3D）
var sun = DirectionalLight3D.new()
sun.shadow_enabled = true
sun.shadow_bias = 0.05
sun.shadow_blur = 2.0
sun.directional_shadow_max_distance = 30.0
sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_AND_SKY
sun.rotation_degrees = Vector3(-45, -30, 0)
root.add_child(sun)
```

## CSG 快速原型

CSG 节点自动生成碰撞 —— 不需要单独的 CollisionShape：

```gdscript
var floor = CsgBox3D.new()
floor.size = Vector3(20, 0.5, 20)
floor.use_collision = true
floor.material = ground_mat
root.add_child(floor)

# 减法（挖洞）：子 CSG 在父 CSG 上
var hole = CsgCylinder3D.new()
hole.operation = CsgShape3D.OPERATION_SUBTRACTION
hole.radius = 1.0
hole.height = 1.0
floor.add_child(hole)
```

## 噪声/程序化纹理

```gdscript
var noise = FastNoiseLite.new()
noise.noise_type = FastNoiseLite.TYPE_CELLULAR
noise.frequency = 0.02
noise.fractal_type = FastNoiseLite.FRACTAL_FBM
noise.fractal_octaves = 5

var tex = NoiseTexture2D.new()
tex.noise = noise
tex.width = 1024
tex.height = 1024
tex.seamless = true       # 可平铺
tex.as_normal_map = true  # 用作法线贴图
tex.bump_strength = 2.0
```

## StandardMaterial3D 扩展属性

除基础反照率外，用于更丰富材质的有用属性：

- `normal_enabled = true` + `normal_texture` + `normal_scale = 2.0`
- `rim_enabled = true` + `rim_tint = 1.0` —— 轮廓发光
- `emission_enabled = true` + `emission_texture` —— 自发光
- `texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC`
