# 变更日志

本项目所有重要变更都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/) 规范。

---

## [v1.0.0] - 2026-06-25

### 新增
- 初始版本发布
- 完整的游戏自动生成流水线（视觉目标 → 任务分解 → 脚手架 → 资产生成 → 代码编写 → 截图验证）
- 支持 2D 和 3D Godot 4 游戏自动生成
- AI 资产生成功能（图片、精灵动画）
- 可视化 QA 系统，支持截图验证游戏运行效果
- Android APK 导出支持
- 断点续跑机制，运行状态保存在文件中

### 变更
- 从 htdt/godogen 项目移植至 TRAE/WorkBuddy 技能体系
- 全面中文化：所有文档、提示词、交互均使用中文
- 适配 TRAE、TRAE Work、WorkBuddy 环境
- 脚本语言从 C# 改为 GDScript，更符合 Godot 原生开发生态
- 增加国产大模型适配指南，优化中文 prompt 效果
- 重构参考文档结构，更易于维护和扩展

### 技术细节
- Godot API 文档随项目内置，便于 AI 参考
- 提供多个 Python 辅助脚本（资产生成、背景去除、精灵表切割、循环帧查找等）
- 完善的常见问题（quirks）文档
