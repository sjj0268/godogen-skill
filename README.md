# Godogen Skill - Godot 4 游戏自动生成技能（TRAE/WorkBuddy 适配版）

> 用自然语言描述游戏，AI 自动生成完整的 Godot 4 游戏项目。

## 简介

Godogen Skill 是一个基于 AI 的游戏自动生成技能，专为 TRAE、TRAE Work 和 WorkBuddy 环境适配。只需用自然语言描述你想做的游戏（例如"做个 2D 平台跳跃小游戏"），AI 就会自动完成全部开发工作：设计游戏架构、生成美术资源、编写 GDScript 代码、运行游戏截图验证、修复问题，最终交付一个可以直接运行的 Godot 4 游戏项目。

本项目移植自 [htdt/godogen](https://github.com/htdt/godogen)，在原版基础上进行了全面中文化、适配国产大模型、将脚本语言从 C# 改为 GDScript，并优化了在 TRAE 系列环境下的使用体验。

## 特性

- 🎮 **支持 2D 和 3D 游戏** — 无论是横版跳跃、俯视角射击还是 3D 冒险，都能自动生成
- 🤖 **全自动流水线** — 视觉目标 → 任务分解 → 脚手架 → 资产生成 → 代码编写 → 截图验证，一气呵成
- 🎨 **AI 资产生成** — 自动生成图片、精灵动画、3D 模型等游戏所需的美术资源
- 📸 **可视化 QA** — 不只是看代码，而是运行游戏并截图验证实际效果
- 🌍 **完全中文化** — 全中文交互，深度适配国产大模型，中文 prompt 效果更佳
- 🔧 **使用 GDScript** — Godot 原生脚本语言，轻量无依赖，上手即用
- 📱 **支持 Android APK 导出** — 生成的项目可直接导出为 Android 安装包
- 💾 **断点续跑** — 运行状态保存在文件中，中断后可从当前阶段继续

## 快速开始

### 安装方法

1. 将 `godogen-skill/` 整个目录放入 TRAE / WorkBuddy 的 `skills` 目录中
2. 确保已安装以下前置依赖（见下文）
3. 重启 TRAE / WorkBuddy，技能将自动加载

### 使用方法

在对话中使用以下触发词之一即可启动游戏生成流程：

- "做个游戏"
- "做个 2D 平台跳跃小游戏"
- "做个射击游戏"
- "生成一个 Godot 游戏"
- 其他包含「游戏」「Godot」「godogen」等关键词的描述

AI 会自动识别你的需求并开始生成游戏。

## 功能详解

Godogen Skill 的生成流程分为以下阶段：

### 1. 视觉目标（Visual Target）
根据用户的自然语言描述，生成游戏的整体视觉风格参考图和核心玩法说明，确立开发方向。

### 2. 任务分解（Decomposer）
将游戏需求拆解为多个可执行的子任务，按依赖关系排序，形成完整的开发计划。

### 3. 脚手架（Scaffold）
创建 Godot 4 项目的基础结构，包括项目配置、主场景、目录布局等。

### 4. 资产规划与生成（Asset Planner & Gen）
规划游戏所需的美术资源（角色、场景、UI 等），并通过 AI 自动生成图像和动画素材。

### 5. 场景与代码生成（Scene & Code Gen）
编写 GDScript 脚本，创建游戏场景，实现游戏逻辑、物理系统、UI 交互等核心功能。

### 6. 可视化 QA（Visual QA）
自动运行游戏并截图，通过视觉检查验证游戏是否正常运行，发现问题自动修复。

### 7. 导出（可选）
根据需要将游戏导出为 Android APK 或其他平台的可执行文件。

## 目录结构

```
godogen-skill/
├── SKILL.md              # 技能定义文件
├── README.md             # 项目说明（本文件）
├── LICENSE               # MIT 许可证
├── CHANGELOG.md          # 变更日志
├── CONTRIBUTING.md       # 贡献指南
├── .gitignore            # Git 忽略规则
├── scripts/              # Python 工具脚本
│   ├── asset_gen.py      # 资产生成脚本
│   ├── visual_qa.py      # 可视化 QA 脚本
│   ├── grid_slice.py     # 精灵表切割工具
│   ├── rembg_matting.py  # 背景去除工具
│   ├── find_loop_frame.py # 循环帧查找工具
│   └── requirements.txt  # Python 依赖
├── references/           # 参考文档
│   ├── visual-target.md  # 视觉目标阶段说明
│   ├── decomposer.md     # 任务分解阶段说明
│   ├── scaffold.md       # 脚手架阶段说明
│   ├── asset-planner.md  # 资产规划说明
│   ├── asset-gen.md      # 资产生成说明
│   ├── scene-generation.md # 场景生成说明
│   ├── gdscript.md       # GDScript 编码规范
│   ├── task-execution.md # 任务执行说明
│   ├── visual-qa-guide.md # 可视化 QA 指南
│   ├── capture.md        # 截图工具说明
│   ├── rembg.md          # 背景去除说明
│   ├── android-build.md  # Android 构建说明
│   ├── model-adaptation.md # 国产大模型适配指南
│   └── quirks.md         # 常见问题与技巧
└── godot-api/            # Godot API 文档
    ├── doc_api/          # Godot 类参考文档
    └── tools/            # API 文档转换工具
```

## 前置依赖

| 依赖 | 最低版本 | 说明 |
|------|----------|------|
| Godot | 4.2+ | 游戏引擎，用于运行和导出游戏 |
| Python | 3.10+ | 运行资产生成、QA 等辅助脚本 |
| ffmpeg | 4.0+ | 视频/图像处理，用于动画生成 |
| 图像生成模型 | - | 可选，用于 AI 资产生成（可通过 API 调用） |

### Python 依赖安装

```bash
cd scripts
pip install -r requirements.txt
```

## 触发词列表

以下关键词会触发 Godogen Skill：

- `做个游戏` / `做个 2D 游戏` / `做个 3D 游戏`
- `游戏设计` / `游戏开发`
- `Godot` / `godogen`
- `平台跳跃` / `射击游戏` / `解谜游戏` / `RPG` 等游戏类型关键词
- `生成游戏` / `自动生成游戏`

## 适配环境

- ✅ **TRAE** — 完整支持
- ✅ **TRAE Work** — 完整支持
- ✅ **WorkBuddy** — 完整支持

## 许可证

本项目基于 MIT 许可证开源，详见 [LICENSE](LICENSE) 文件。

## 致谢

- 基于 [htdt/godogen](https://github.com/htdt/godogen) 项目移植和优化
- 感谢 Godot 引擎社区提供的强大开源游戏引擎
- 感谢所有贡献者的付出
