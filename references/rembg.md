# 背景去除指南

> 适用路径：`/data/user/skills/godogen/`
> 本文档描述如何使用 Godogen 的背景去除（Remove Background）工具，将生成的图像转换为带透明通道的精灵资产。

---

## 一、背景去除概述

背景去除是 2D 资产生成流程中的关键步骤。AI 生成的图像通常带有背景色或背景场景，需要去除背景并转换为带 alpha 通道的 PNG，才能作为精灵（Sprite）在游戏中使用。

Godogen 集成了基于深度学习的背景去除模型（U2-Net / ISNet 等），在本地 GPU 上运行，**无 API 成本**。

### 1.1 处理流程

```
原始 PNG（带背景）
      ↓
  背景去除处理
      ↓
透明 PNG（带 Alpha 通道）
      ↓
  质量审查（QA）
      ├─ 通过 → 存入 assets/processed/
      └─ 失败 → 调整参数重试 / 手动修复
```

### 1.2 目录约定

```
/data/user/skills/godogen/
├── assets/
│   ├── raw/            # 原始生成图（带背景）
│   ├── processed/      # 去背景后的透明 PNG
│   └── qa/             # QA 预览图（_qa.png 后缀）
└── scripts/
    └── rembg.py        # 背景去除 CLI 工具
```

---

## 二、BG 颜色策略

### 2.1 为什么 BG 颜色很重要

生成图像时选择合适的背景色，直接影响背景去除的质量：

- **高对比度** = 更容易精确分割
- **低对比度** = 容易出现边缘残留或前景缺失
- **相近色** = 主体边缘的半透明区域会混入背景色（光晕问题）

### 2.2 颜色选择原则

**原则一：与主体颜色差异最大化**

| 主体主色调 | 推荐背景色 | 避免使用 |
|-----------|-----------|---------|
| 暖色系（红/橙/黄） | 纯蓝 (#0000FF) 或青色 | 米色、棕色 |
| 冷色系（蓝/绿/紫） | 纯红 (#FF0000) 或橙色 | 深蓝、墨绿 |
| 亮色系（白/浅灰/金） | 纯黑 (#000000) 或深灰 | 白色、米色 |
| 暗色系（黑/深棕/深蓝） | 纯白 (#FFFFFF) 或浅灰 | 黑色、深蓝 |
| 绿色系（植物/皮肤偏绿） | 品红 (#FF00FF) 或红色 | 绿色、青色 |

**原则二：接近游戏环境色（进阶技巧）**

如果精灵的边缘会有半透明区域（如毛发、薄纱），背景色选择接近游戏中实际环境的颜色，可以减少边缘违和感：

- 游戏以森林场景为主 → 用深绿色背景
- 游戏以沙漠场景为主 → 用土黄色背景
- 游戏以太空场景为主 → 用深蓝色/黑色背景

**原理**：半透明像素是前景色与背景色的混合。如果生成时背景色接近游戏环境色，去背景后的半透明像素在游戏中看起来更自然。

### 2.3 提示词中的背景色指定

在生成图像时，在提示词末尾明确指定背景色：

```
... , isolated on pure white background, no shadows
... , isolated on solid black background
... , isolated on bright green chroma key background
```

常用关键词：
- `pure white background` — 纯白色背景
- `solid black background` — 纯黑色背景
- `green screen background` / `chroma key background` — 绿幕背景
- `flat color background` — 纯色背景
- `no shadows, no reflections` — 无阴影无反光（关键！）

---

## 三、GPU 加速

### 3.1 硬件要求

背景去除使用深度学习模型，推荐使用 GPU 加速：

| 硬件 | 单图处理时间 | 说明 |
|-----|------------|------|
| NVIDIA GPU（CUDA） | ~0.2 ~ 1 秒 | 推荐，速度最快 |
| Apple Silicon（MPS） | ~0.5 ~ 2 秒 | Mac 上可用 |
| CPU | ~5 ~ 20 秒 | 较慢，批量处理不推荐 |

### 3.2 显存需求

| 模型 | 显存占用 | 适用场景 |
|-----|---------|---------|
| u2netp（轻量版） | < 1 GB | 快速预览，简单背景 |
| u2net（标准版） | ~1.5 GB | 通用场景，质量较好 |
| isnet-general-use | ~2 GB | 高精度，边缘质量最好 |
| isnet-anime | ~2 GB | 动漫/卡通风格专用 |

### 3.3 启用 GPU 加速

CLI 工具会自动检测可用的 GPU。如需手动指定：

```bash
# 使用 CUDA GPU（默认）
python /data/user/skills/godogen/scripts/rembg.py --device cuda ...

# 使用 CPU（无 GPU 时）
python /data/user/skills/godogen/scripts/rembg.py --device cpu ...

# 查看当前设备
python /data/user/skills/godogen/scripts/rembg.py --version
```

---

## 四、CLI 用法

### 4.1 单图处理

**基本命令**：
```bash
python /data/user/skills/godogen/scripts/rembg.py \
  --input /data/user/skills/godogen/assets/raw/character.png \
  --output /data/user/skills/godogen/assets/processed/character.png
```

**常用参数组合**：
```bash
# 使用高精度模型 + 生成 QA 预览图
python /data/user/skills/godogen/scripts/rembg.py \
  --input input.png \
  --output output.png \
  --model isnet-general-use \
  --preview \
  --mode adapt
```

### 4.2 批处理模式

处理整个目录下的所有图片：

```bash
python /data/user/skills/godogen/scripts/rembg.py \
  --input-dir /data/user/skills/godogen/assets/raw/ \
  --output-dir /data/user/skills/godogen/assets/processed/ \
  --model isnet-general-use \
  --preview
```

**批处理特性**：
- 自动递归处理子目录（可通过 `--no-recursive` 关闭）
- 自动跳过已处理文件（可通过 `--overwrite` 强制覆盖）
- 显示进度条和处理速度
- 处理完成后输出统计报告（成功/失败数量）

**批处理示例输出**：
```
Processing 42 images...
[████████████████████] 42/42 — 28.5s (0.7s/img)

Done! Summary:
  Success: 40
  Failed:  2
  Skipped: 0
  
Failed files:
  - problematic_image.png (mask generation error)
  - another_image.png (alpha channel looks wrong)
```

### 4.3 完整参数列表

| 参数 | 说明 | 默认值 |
|-----|------|-------|
| `--input` / `-i` | 输入文件路径 | 与 `--input-dir` 二选一 |
| `--input-dir` | 输入目录路径（批处理） | - |
| `--output` / `-o` | 输出文件路径 | 自动命名 |
| `--output-dir` | 输出目录路径（批处理） | 与输入同目录 |
| `--model` / `-m` | 模型名称：`u2net`, `u2netp`, `isnet-general-use`, `isnet-anime`, `silueta` | `isnet-general-use` |
| `--mode` | 处理模式：`trust`, `adapt`, `color` | `trust` |
| `--bg-color` | 背景色（十六进制，用于 color 模式） | `#FFFFFF` |
| `--device` | 计算设备：`cuda`, `cpu`, `mps` | 自动检测 |
| `--preview` / `-p` | 生成 QA 预览图（_qa.png） | 关闭 |
| `--alpha-matte` | 启用 alpha 遮罩精细化 | 关闭 |
| `--post-process` | 启用后处理（边缘平滑 + 腐蚀） | 关闭 |
| `--overwrite` | 强制覆盖已存在的输出文件 | 关闭 |
| `--no-recursive` | 批处理时不递归子目录 | 关闭（即默认递归） |
| `--version` / `-v` | 显示版本和设备信息 | - |

---

## 五、模式选择

背景去除支持三种处理模式，适用于不同的输入情况。

### 5.1 trust 模式（信任模式）

**特点**：完全信任 AI 模型的分割结果，不做额外调整。

**适用场景**：
- 背景复杂（非纯色）的图像
- 主体与背景对比度高
- 初步快速处理，用于评估

**优点**：速度快，不依赖背景色假设
**缺点**：边缘可能不够精确，容易有残留

```bash
python /data/user/skills/godogen/scripts/rembg.py -i input.png -o output.png --mode trust
```

### 5.2 adapt 模式（自适应模式）

**特点**：在 AI 分割的基础上，根据图像边缘信息自适应优化 mask。

**适用场景**：
- 大多数通用场景
- 边缘有毛发、绒毛等细节的图像
- 需要较高边缘质量的精灵

**优点**：边缘质量好，处理精细
**缺点**：速度稍慢（约慢 30%）

```bash
python /data/user/skills/godogen/scripts/rembg.py -i input.png -o output.png --mode adapt
```

### 5.3 color 模式（色键模式）

**特点**：基于指定的背景色进行色键抠图，适合纯色背景的图像。

**适用场景**：
- 生成时使用了纯色背景（绿幕/白幕/黑幕）
- 背景颜色均匀一致
- 需要快速批量处理

**优点**：速度最快，边缘干净
**缺点**：依赖纯色背景，对渐变或阴影效果差

```bash
# 绿色背景抠图
python /data/user/skills/godogen/scripts/rembg.py -i input.png -o output.png \
  --mode color --bg-color "#00FF00"

# 白色背景抠图
python /data/user/skills/godogen/scripts/rembg.py -i input.png -o output.png \
  --mode color --bg-color "#FFFFFF"
```

### 5.4 模式选择决策树

```
图像背景是否为纯色？
├─ 是 → 使用 color 模式（指定背景色）
└─ 否 → 边缘要求是否很高？
        ├─ 是 → 使用 adapt 模式
        └─ 否 → 使用 trust 模式
```

---

## 六、QA 质量验证

### 6.1 预览图（--preview）

使用 `--preview` 参数生成 QA 预览图，文件名以 `_qa.png` 结尾。预览图将原始图与去背景结果并排展示，便于快速检查质量。

**QA 预览图布局**：
```
┌──────────────────┬──────────────────┐
│   原始图像        │   透明背景结果    │
│   (带背景)        │   (棋盘格背景)    │
├──────────────────┼──────────────────┤
│   Alpha 通道      │   边缘放大视图    │
│   (灰度显示)      │   (4x 放大)       │
└──────────────────┴──────────────────┘
```

```bash
# 生成 QA 预览图
python /data/user/skills/godogen/scripts/rembg.py -i input.png -o output.png --preview
# 输出：output.png + output_qa.png
```

### 6.2 检查要点

查看 QA 图时，重点检查以下方面：

| 检查项 | 通过标准 | 常见问题 |
|-------|---------|---------|
| **主体完整性** | 主体完整，没有被误删的部分 | 手指、发丝、薄布料被去除 |
| **背景残留** | 背景完全去除，无残留色块 | 边缘有背景色残留 |
| **边缘质量** | 边缘干净，无明显锯齿 | 锯齿状边缘、毛边 |
| **Alpha 通道** | Alpha 渐变自然，无硬边 | 二值化边缘（无半透明过渡） |
| **光晕效应** | 边缘无明显的亮色/暗色光环 | 白边、黑边、彩色边 |
| **细节保留** | 细小结构（毛发、线头）保留 | 细节丢失，轮廓变粗 |

### 6.3 自动质量评估

CLI 工具内置基础的自动质量检测，会标记可能有问题的图像：

```
Quality check for character.png:
  ✓ Foreground area: reasonable (45% of image)
  ✓ Edge smoothness: good
  ⚠ Halo detected: mild (consider post-processing)
  ✓ No missing parts detected
  
Overall: PASS with warnings
```

> **注意**：自动检测仅供参考，最终质量需人工确认。

---

## 七、常见问题与修复方法

### 7.1 背景残留

**症状**：去背景后，边缘仍有原背景色的痕迹。

**原因**：
- 主体边缘半透明区域与背景色混合
- AI 模型分割不够精确
- 背景与主体颜色相近

**修复方案**：

| 方案 | 操作 | 适用情况 |
|-----|------|---------|
| 更换模型 | 改用 `isnet-general-use` 或 `isnet-anime` | 模型精度不足 |
| 换用 adapt 模式 | `--mode adapt` | 边缘不够精细 |
| 启用后处理 | `--post-process` | 轻微残留 |
| 颜色模式 + 正确色值 | `--mode color --bg-color "#XXXXXX"` | 纯色背景残留 |
| 边缘腐蚀 | 后处理中加腐蚀操作 | 残留很薄（1~2 像素） |

**腐蚀处理命令**：
```bash
python /data/user/skills/godogen/scripts/rembg.py -i input.png -o output.png \
  --mode adapt \
  --post-process \
  --erode 2
```

### 7.2 缺失前景

**症状**：主体的部分区域被误判为背景而去除（如透明衣物、手指、发丝）。

**原因**：
- 主体区域颜色与背景接近
- 透明或半透明材质
- AI 模型对该类物体识别不佳

**修复方案**：

| 方案 | 操作 | 适用情况 |
|-----|------|---------|
| 换用 anime 模型 | `--model isnet-anime` | 卡通/动漫风格 |
| 降低分割阈值 | `--alpha-threshold 0.3`（默认 0.5） | 大面积缺失 |
| 使用膨胀操作 | `--post-process --dilate 2` | 小范围边缘缺失 |
| 重新生成 | 生成时换用对比更强的背景色 | 颜色过于接近 |
| 手动修复 | 使用图像编辑工具补全 | 重要资产 |

### 7.3 边缘光晕

**症状**：主体边缘有一圈亮色或暗色的光环，在游戏背景中很明显。

**原因**：
- 边缘半透明像素混合了原始背景色
- 白色背景 → 白边，黑色背景 → 黑边
- 尤其在毛发、羽毛等细碎边缘明显

**修复方案**：

| 方案 | 操作 | 适用情况 |
|-----|------|---------|
| 启用 alpha matte | `--alpha-matte` | 大多数光晕问题 |
| 边缘去污染 | `--decontaminate-colors` | 彩色光晕 |
| 生成时选对背景色 | 用接近游戏环境的背景色生成 | 从源头避免 |
| 细微腐蚀 | `--post-process --erode 1` | 轻微光晕 |

**去光晕完整命令**：
```bash
python /data/user/skills/godogen/scripts/rembg.py -i input.png -o output.png \
  --model isnet-general-use \
  --mode adapt \
  --alpha-matte \
  --decontaminate-colors \
  --post-process
```

### 7.4 边缘锯齿

**症状**：边缘呈阶梯状/锯齿状，不够平滑。

**修复方案**：
```bash
# 启用边缘平滑
python /data/user/skills/godogen/scripts/rembg.py -i input.png -o output.png \
  --post-process --smooth 1.5
```

### 7.5 批量处理部分失败

**症状**：批量处理中个别文件失败或质量极差。

**处理方法**：
1. 从批处理报告中找到失败文件列表
2. 单独对失败文件使用不同参数重试：
   - 尝试不同的模型（`--model isnet-anime`）
   - 尝试不同的模式（`--mode color` 如果是纯色背景）
   - 调整阈值（`--alpha-threshold`）
3. 仍无法解决 → 手动处理或重新生成原图

---

## 八、最佳实践总结

### 8.1 工作流建议

1. **生成阶段**：选择与主体高对比度的背景色，加入 `no shadows` 关键词
2. **首次处理**：使用 `isnet-general-use` + `adapt` 模式 + `--preview` 快速评估
3. **质量检查**：查看 QA 预览图，标记有问题的资产
4. **问题修复**：对有问题的资产调整参数重试
5. **最终确认**：在游戏引擎中实际查看效果（在真实背景下验证）

### 8.2 模型选择速查

| 资产类型 | 推荐模型 | 推荐模式 |
|---------|---------|---------|
| 写实角色 | isnet-general-use | adapt |
| 卡通/动漫角色 | isnet-anime | adapt |
| 道具/物品（简单形状） | u2net | trust |
| UI 图标 | u2netp | trust |
| 纯色背景生成图 | silueta | color |
| 毛发/绒毛多的角色 | isnet-general-use | adapt + alpha-matte |

### 8.3 性能优化

- **批量处理**：一次处理多张图，减少模型加载开销
- **先小后大**：先用低精度模型快速预览，满意后再用高精度处理
- **GPU 预热**：首次加载较慢，后续处理会变快
- **复用结果**：使用默认的跳过已处理机制，避免重复计算

---

## 九、检查清单

背景去除完成后，使用以下清单确认质量：

- [ ] 所有精灵都已去除背景，保存为带 Alpha 通道的 PNG
- [ ] 主体完整，无意外缺失的部分
- [ ] 背景无明显残留色块
- [ ] 边缘无明显光晕或彩色边
- [ ] 边缘平滑，无严重锯齿
- [ ] QA 预览图已生成并经过检查
- [ ] 在游戏引擎的实际背景中验证过显示效果
- [ ] 文件名符合命名规范（小写 + 下划线，无空格）

---

> **相关文档**：
> - 资产规划方法：参见 `asset-planner.md`
> - 资产生成实操：参见 `asset-gen.md`
