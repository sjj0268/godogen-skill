# 常用类索引

> Godot 4.3 常用 API 类速查

本索引按功能分类列出 Godot 开发中最常用的类。点击类名可查看完整 API 文档。

## 基础节点

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Node](Node.md) | Object | 所有场景节点的基类，构成场景树的基本单元 |
| [Node2D](Node2D.md) | CanvasItem | 2D 节点基类，提供 2D 变换（位置、旋转、缩放） |
| [Node3D](Node3D.md) | Node | 3D 节点基类，提供 3D 变换（位置、旋转、缩放） |
| [Control](Control.md) | CanvasItem | UI 控件基类，提供锚点、边距、尺寸等 UI 布局功能 |
| [CanvasItem](CanvasItem.md) | Node | 2D 可绘制项基类，提供绘制和材质属性 |

## 物理/碰撞

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [CharacterBody2D](CharacterBody2D.md) | PhysicsBody2D | 2D 角色物理体，适用于玩家控制的角色 |
| [CharacterBody3D](CharacterBody3D.md) | PhysicsBody3D | 3D 角色物理体，适用于玩家控制的角色 |
| [RigidBody2D](RigidBody2D.md) | PhysicsBody2D | 2D 刚体，受物理引擎控制的物体 |
| [RigidBody3D](RigidBody3D.md) | PhysicsBody3D | 3D 刚体，受物理引擎控制的物体 |
| [StaticBody2D](StaticBody2D.md) | PhysicsBody2D | 2D 静态物体，不移动但参与碰撞 |
| [StaticBody3D](StaticBody3D.md) | PhysicsBody3D | 3D 静态物体，不移动但参与碰撞 |
| [Area2D](Area2D.md) | CollisionObject2D | 2D 区域检测，用于触发区域和重叠检测 |
| [Area3D](Area3D.md) | CollisionObject3D | 3D 区域检测，用于触发区域和重叠检测 |
| [CollisionShape2D](CollisionShape2D.md) | Node2D | 2D 碰撞形状节点，为父节点提供碰撞形状 |
| [CollisionShape3D](CollisionShape3D.md) | Node3D | 3D 碰撞形状节点，为父节点提供碰撞形状 |
| [CollisionPolygon2D](CollisionPolygon2D.md) | Node2D | 2D 碰撞多边形节点 |
| [CollisionPolygon3D](CollisionPolygon3D.md) | Node3D | 3D 碰撞多边形节点 |
| [RayCast2D](RayCast2D.md) | Node2D | 2D 射线检测，用于检测碰撞 |
| [RayCast3D](RayCast3D.md) | Node3D | 3D 射线检测，用于检测碰撞 |
| [PhysicsBody2D](PhysicsBody2D.md) | CollisionObject2D | 2D 物理体基类 |
| [PhysicsBody3D](PhysicsBody3D.md) | CollisionObject3D | 3D 物理体基类 |
| [PhysicsDirectBodyState2D](PhysicsDirectBodyState2D.md) | Object | 2D 刚体物理状态的直接访问接口 |
| [PhysicsDirectBodyState3D](PhysicsDirectBodyState3D.md) | Object | 3D 刚体物理状态的直接访问接口 |

## 2D 渲染

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Sprite2D](Sprite2D.md) | Node2D | 2D 精灵节点，显示 2D 纹理 |
| [AnimatedSprite2D](AnimatedSprite2D.md) | Node2D | 2D 帧动画精灵节点 |
| [Sprite3D](Sprite3D.md) | Node3D | 3D 空间中的 2D 精灵（广告牌） |
| [AnimatedSprite3D](AnimatedSprite3D.md) | Node3D | 3D 空间中的 2D 动画精灵 |
| [MeshInstance3D](MeshInstance3D.md) | GeometryInstance3D | 3D 网格实例，用于渲染 3D 模型 |
| [TileMap](TileMap.md) | Node2D | 瓦片地图节点，用于构建 2D 关卡 |
| [TileSet](TileSet.md) | Resource | 瓦片集资源，定义 TileMap 使用的瓦片 |
| [ParallaxBackground](ParallaxBackground.md) | CanvasLayer | 视差背景节点 |
| [ParallaxLayer](ParallaxLayer.md) | Node2D | 视差层节点 |
| [ColorRect](ColorRect.md) | Control | 纯色矩形控件 |
| [NinePatchRect](NinePatchRect.md) | Control | 九宫格矩形控件，可缩放边框 |

## 3D 渲染

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Camera3D](Camera3D.md) | Node3D | 3D 相机节点 |
| [DirectionalLight3D](DirectionalLight3D.md) | Light3D | 方向光，模拟太阳光 |
| [OmniLight3D](OmniLight3D.md) | Light3D | 点光源，向所有方向发光 |
| [SpotLight3D](SpotLight3D.md) | Light3D | 聚光灯，锥形照射范围 |
| [WorldEnvironment](WorldEnvironment.md) | Node3D | 世界环境，设置全局光照、天空、雾效等 |
| [Sky](Sky.md) | Resource | 天空资源 |

## 相机

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Camera2D](Camera2D.md) | Node2D | 2D 相机节点，控制 2D 视口 |
| [Camera3D](Camera3D.md) | Node3D | 3D 相机节点，控制 3D 视口 |

## 动画

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [AnimationPlayer](AnimationPlayer.md) | Node | 动画播放器，播放和管理动画 |
| [AnimationTree](AnimationTree.md) | AnimationMixer | 动画树，复杂动画状态机和混合 |
| [Tween](Tween.md) | RefCounted | 补间动画，用于代码驱动的平滑过渡 |
| [Animation](Animation.md) | Resource | 动画资源，包含关键帧数据 |

## UI 控件

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Label](Label.md) | Control | 文本标签控件 |
| [Button](Button.md) | BaseButton | 按钮控件 |
| [LineEdit](LineEdit.md) | Control | 单行文本输入框 |
| [TextureRect](TextureRect.md) | Control | 纹理显示控件 |
| [ProgressBar](ProgressBar.md) | Range | 进度条控件 |
| [Slider](Slider.md) | Range | 滑块控件基类 |
| [HSlider](HSlider.md) | Slider | 水平滑块 |
| [VSlider](VSlider.md) | Slider | 垂直滑块 |
| [CheckBox](CheckBox.md) | Button | 复选框控件 |
| [Panel](Panel.md) | Control | 面板容器，带样式的背景 |
| [PanelContainer](PanelContainer.md) | Container | 面板容器，自动调整子控件大小 |
| [HBoxContainer](HBoxContainer.md) | BoxContainer | 水平盒子容器 |
| [VBoxContainer](VBoxContainer.md) | BoxContainer | 垂直盒子容器 |
| [GridContainer](GridContainer.md) | Container | 网格容器 |
| [ScrollContainer](ScrollContainer.md) | Container | 滚动容器 |
| [TabContainer](TabContainer.md) | Container | 标签页容器 |
| [RichTextLabel](RichTextLabel.md) | Control | 富文本标签，支持 BBCode |
| [TextEdit](TextEdit.md) | Control | 多行文本编辑器 |
| [SpinBox](SpinBox.md) | Range | 数字微调框 |
| [OptionButton](OptionButton.md) | Button | 下拉选项按钮 |
| [ColorPicker](ColorPicker.md) | BoxContainer | 颜色选择器 |
| [FileDialog](FileDialog.md) | ConfirmationDialog | 文件对话框 |
| [AcceptDialog](AcceptDialog.md) | Window | 确认对话框 |
| [PopupMenu](PopupMenu.md) | Popup | 弹出菜单 |
| [MenuButton](MenuButton.md) | Button | 菜单按钮 |
| [ItemList](ItemList.md) | Control | 项目列表控件 |
| [Tree](Tree.md) | Control | 树状列表控件 |

## 音频

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [AudioStreamPlayer](AudioStreamPlayer.md) | Node | 音频流播放器（无位置） |
| [AudioStreamPlayer2D](AudioStreamPlayer2D.md) | Node2D | 2D 音频流播放器，带位置衰减 |
| [AudioStreamPlayer3D](AudioStreamPlayer3D.md) | Node3D | 3D 音频流播放器，带位置衰减 |
| [AudioStream](AudioStream.md) | Resource | 音频流资源基类 |
| [AudioStreamMP3](AudioStreamMP3.md) | AudioStream | MP3 音频流 |
| [AudioStreamWAV](AudioStreamWAV.md) | AudioStream | WAV 音频流 |
| [AudioStreamOGGVorbis](AudioStreamOGGVorbis.md) | AudioStream | OGG Vorbis 音频流 |

## 输入

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Input](Input.md) | Object | 输入系统单例，处理输入查询 |
| [InputEvent](InputEvent.md) | Resource | 输入事件基类 |
| [InputMap](InputMap.md) | Object | 输入映射单例，管理动作映射 |
| [InputEventKey](InputEventKey.md) | InputEventWithModifiers | 键盘按键事件 |
| [InputEventMouseButton](InputEventMouseButton.md) | InputEventMouse | 鼠标按键事件 |
| [InputEventMouseMotion](InputEventMouseMotion.md) | InputEventMouse | 鼠标移动事件 |
| [InputEventScreenTouch](InputEventScreenTouch.md) | InputEventFromWindow | 屏幕触摸事件 |
| [InputEventAction](InputEventAction.md) | InputEvent | 动作输入事件 |
| [InputEventJoypadButton](InputEventJoypadButton.md) | InputEvent | 游戏手柄按键事件 |
| [InputEventJoypadMotion](InputEventJoypadMotion.md) | InputEvent | 游戏手柄摇杆事件 |

## 资源

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Resource](Resource.md) | RefCounted | 所有资源的基类 |
| [PackedScene](PackedScene.md) | Resource | 打包场景资源，可实例化为节点 |
| [Texture2D](Texture2D.md) | Texture | 2D 纹理资源基类 |
| [Image](Image.md) | Resource | 图像数据资源 |
| [ImageTexture](ImageTexture.md) | Texture2D | 基于 Image 的 2D 纹理 |
| [Shader](Shader.md) | Resource | 着色器资源 |
| [ShaderMaterial](ShaderMaterial.md) | Material | 着色器材质 |
| [StandardMaterial3D](StandardMaterial3D.md) | BaseMaterial3D | 标准 3D 材质 |
| [Font](Font.md) | Resource | 字体资源 |
| [Theme](Theme.md) | Resource | UI 主题资源 |

## 场景/引擎

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [SceneTree](SceneTree.md) | MainLoop | 场景树，管理场景层级和循环 |
| [Engine](Engine.md) | Object | 引擎单例，提供引擎级信息 |
| [OS](OS.md) | Object | 操作系统单例，提供系统级功能 |
| [ProjectSettings](ProjectSettings.md) | Object | 项目设置单例 |
| [Performance](Performance.md) | Object | 性能监控单例 |
| [MainLoop](MainLoop.md) | Object | 主循环基类 |
| [Window](Window.md) | Viewport | 窗口节点 |

## 数据类型

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Array](Array.md) | - | 动态数组，可存储任意类型元素 |
| [Dictionary](Dictionary.md) | - | 字典，键值对集合 |
| [String](String.md) | - | 字符串类型 |
| [StringName](StringName.md) | - | 字符串名称，内部化的字符串 |
| [NodePath](NodePath.md) | - | 节点路径类型 |
| [Vector2](Vector2.md) | - | 2D 向量（浮点） |
| [Vector2i](Vector2i.md) | - | 2D 向量（整数） |
| [Vector3](Vector3.md) | - | 3D 向量（浮点） |
| [Vector3i](Vector3i.md) | - | 3D 向量（整数） |
| [Vector4](Vector4.md) | - | 4D 向量（浮点） |
| [Vector4i](Vector4i.md) | - | 4D 向量（整数） |
| [Color](Color.md) | - | 颜色类型（RGBA） |
| [Rect2](Rect2.md) | - | 2D 矩形（浮点） |
| [Rect2i](Rect2i.md) | - | 2D 矩形（整数） |
| [Transform2D](Transform2D.md) | - | 2D 变换矩阵 |
| [Transform3D](Transform3D.md) | - | 3D 变换矩阵 |
| [Basis](Basis.md) | - | 3D 基矩阵（旋转缩放） |
| [Quaternion](Quaternion.md) | - | 四元数，用于 3D 旋转 |
| [Plane](Plane.md) | - | 平面类型 |
| [AABB](AABB.md) | - | 轴对齐包围盒 |
| [Signal](Signal.md) | - | 信号类型 |
| [Callable](Callable.md) | - | 可调用对象类型 |

## 对象系统

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Object](Object.md) | - | Godot 所有对象的基类 |
| [RefCounted](RefCounted.md) | Object | 引用计数对象基类 |
| [WeakRef](WeakRef.md) | RefCounted | 弱引用，不增加引用计数 |
| [ClassDB](ClassDB.md) | Object | 类数据库单例，查询类信息 |

## 文件/IO

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [FileAccess](FileAccess.md) | RefCounted | 文件访问，读写文件 |
| [DirAccess](DirAccess.md) | RefCounted | 目录访问，操作目录 |
| [JSON](JSON.md) | Object | JSON 解析和序列化 |
| [JSONParseResult](JSONParseResult.md) | RefCounted | JSON 解析结果 |
| [ConfigFile](ConfigFile.md) | RefCounted | 配置文件读写（INI 格式） |
| [Marshalls](Marshalls.md) | Object | 数据序列化/反序列化工具 |

## 网络

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [HTTPRequest](HTTPRequest.md) | Node | HTTP 请求节点 |
| [HTTPClient](HTTPClient.md) | RefCounted | HTTP 客户端 |
| [TCPServer](TCPServer.md) | RefCounted | TCP 服务器 |
| [TCPConnection](TCPConnection.md) | StreamPeerTCP | TCP 连接 |
| [UDPServer](UDPServer.md) | RefCounted | UDP 服务器 |
| [PacketPeerUDP](PacketPeerUDP.md) | PacketPeer | UDP 数据报 |
| [MultiplayerAPI](MultiplayerAPI.md) | RefCounted | 多人游戏 API |
| [MultiplayerPeer](MultiplayerPeer.md) | PacketPeer | 多人游戏对等端基类 |

## 工具函数

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [GD](GD.md) | Object | GDScript 工具函数单例（print, str, rand 等） |
| [ResourceLoader](ResourceLoader.md) | Object | 资源加载单例 |
| [ResourceSaver](ResourceSaver.md) | Object | 资源保存单例 |
| [RenderingServer](RenderingServer.md) | Object | 渲染服务器单例，低级渲染 API |
| [PhysicsServer2D](PhysicsServer2D.md) | Object | 2D 物理服务器单例 |
| [PhysicsServer3D](PhysicsServer3D.md) | Object | 3D 物理服务器单例 |

## 计时器/信号

| 类名 | 继承自 | 简要描述 |
|------|--------|----------|
| [Timer](Timer.md) | Node | 计时器节点，定时触发信号 |

---

共收录 **100+** 个常用类。

[查看全部类列表 →](_other.md)
