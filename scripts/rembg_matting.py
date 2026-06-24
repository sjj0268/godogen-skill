#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
背景去除工具 (rembg_matting.py)

基于 rembg 库（BiRefNet / U2Net / ISNet 等模型）的背景去除 CLI 工具。
支持单图处理、批处理、多种抠图模式和 QA 预览图生成。

处理模式：
    - auto  : 自动模式，先检测背景是否纯色，自动选择最佳策略
    - trust : 信任模式，完全依赖 AI 模型分割结果
    - adapt : 自适应模式，在 AI 分割基础上根据边缘信息优化 mask
    - color : 色键模式，基于指定背景色进行色键抠图

使用场景：
    - AI 生成图像去背景 → 游戏精灵
    - 视频帧批量去背景 → 动画精灵序列
    - 绿幕/纯色背景抠图

用法示例：
    # 单图处理
    python rembg_matting.py --input input.png --output output.png

    # 使用高精度模型 + 自适应模式 + 生成预览图
    python rembg_matting.py -i input.png -o output.png \\
        --model isnet-general-use --mode adapt --preview

    # 批处理（处理整个目录）
    python rembg_matting.py --input-dir ./raw/ --output-dir ./processed/

    # 色键模式（绿幕）
    python rembg_matting.py -i input.png -o output.png \\
        --mode color --bg-color "#00FF00"

作者：Godogen Team
版本：1.0.0
兼容：Python 3.10+
"""

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image, ImageFilter


# ---------------------------------------------------------------------------
# 全局配置
# ---------------------------------------------------------------------------

# 支持的图像格式
SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tiff"}

# 默认模型
DEFAULT_MODEL = "isnet-general-use"

# 模型描述
MODEL_DESCRIPTIONS = {
    "u2net": "U2Net 标准版，通用场景，质量较好",
    "u2netp": "U2Net 轻量版，速度快，适合快速预览",
    "u2net_human_seg": "U2Net 人像分割专用",
    "isnet-general-use": "ISNet 通用高精度，边缘质量最好",
    "isnet-anime": "ISNet 动漫/卡通风格专用",
    "silueta": "Silueta 轻量模型，速度极快",
    "birefnet-general": "BiRefNet 通用模型，最新一代",
}


# ---------------------------------------------------------------------------
# rembg 封装（延迟加载，避免导入即加载模型）
# ---------------------------------------------------------------------------

class RembgProcessor:
    """
    rembg 处理器封装，延迟加载模型，支持批量处理。

    首次调用时加载模型，后续调用复用，提高批量处理效率。
    """

    def __init__(self, model_name: str = DEFAULT_MODEL, device: str = "auto"):
        """
        初始化处理器。

        Args:
            model_name: 模型名称
            device: 计算设备（auto/cuda/cpu/mps）
        """
        self.model_name = model_name
        self.device = device
        self._session = None
        self._model_loaded = False

    def _load_model(self) -> None:
        """
        加载 rembg 模型（延迟加载）。
        """
        if self._model_loaded:
            return

        print(f"[INFO] 加载背景去除模型: {self.model_name}", file=sys.stderr)

        try:
            import rembg
            from rembg.session_factory import new_session

            # 根据设备选择 provider
            providers = None
            if self.device == "cpu":
                providers = ["CPUExecutionProvider"]
            elif self.device == "cuda":
                providers = ["CUDAExecutionProvider", "CPUExecutionProvider"]
            elif self.device == "mps":
                providers = ["CoreMLExecutionProvider", "CPUExecutionProvider"]
            # auto 模式让 rembg 自动选择

            if providers:
                self._session = new_session(self.model_name, providers=providers)
            else:
                self._session = new_session(self.model_name)

            self._model_loaded = True
            print(f"[INFO] 模型加载完成", file=sys.stderr)

        except ImportError:
            raise RuntimeError(
                "rembg 库未安装。请运行: "
                "pip install --break-system-packages rembg"
            )
        except Exception as e:
            raise RuntimeError(f"模型加载失败: {e}")

    def remove_background(
        self,
        image: Image.Image,
        alpha_matting: bool = False,
        alpha_matting_foreground_threshold: int = 240,
        alpha_matting_background_threshold: int = 10,
        alpha_matting_erode_size: int = 10,
    ) -> Image.Image:
        """
        去除图像背景。

        Args:
            image: 输入 PIL 图像
            alpha_matting: 是否启用 alpha matting 精细抠图
            alpha_matting_foreground_threshold: 前景阈值（0-255）
            alpha_matting_background_threshold: 背景阈值（0-255）
            alpha_matting_erode_size: 腐蚀大小

        Returns:
            带 alpha 通道的 RGBA 图像
        """
        self._load_model()

        import rembg

        # 转换为字节
        import io
        input_bytes = io.BytesIO()
        image.save(input_bytes, format="PNG")
        input_bytes.seek(0)

        # 调用 rembg
        output_bytes = rembg.remove(
            input_bytes.read(),
            session=self._session,
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=alpha_matting_foreground_threshold,
            alpha_matting_background_threshold=alpha_matting_background_threshold,
            alpha_matting_erode_size=alpha_matting_erode_size,
        )

        # 转回 PIL Image
        output = Image.open(io.BytesIO(output_bytes))
        return output.convert("RGBA")


# ---------------------------------------------------------------------------
# 颜色抠图（色键模式）
# ---------------------------------------------------------------------------

def color_key_matting(
    image: Image.Image,
    bg_color: tuple[int, int, int],
    threshold: int = 40,
    softness: int = 20,
) -> Image.Image:
    """
    基于颜色的色键抠图。

    适用于纯色背景（如绿幕、白幕、黑幕）。

    Args:
        image: 输入图像（RGB）
        bg_color: 背景色 (R, G, B)
        threshold: 颜色距离阈值，小于此值视为背景
        softness: 边缘柔化宽度（渐变过渡）

    Returns:
        带 alpha 通道的 RGBA 图像
    """
    img_array = np.array(image.convert("RGB"), dtype=np.float32)
    bg_array = np.array(bg_color, dtype=np.float32)

    # 计算每个像素与背景色的欧氏距离
    diff = img_array - bg_array
    distance = np.sqrt(np.sum(diff ** 2, axis=2))  # [H, W]

    # 生成 alpha 通道
    # distance < threshold - softness → 完全透明
    # threshold - softness < distance < threshold + softness → 渐变
    # distance > threshold + softness → 完全不透明
    alpha = np.clip(
        (distance - (threshold - softness)) / (2 * softness + 1e-6),
        0.0, 1.0
    )

    # 转换为 8-bit
    alpha_8bit = (alpha * 255).astype(np.uint8)

    # 合成 RGBA
    rgba = np.zeros((img_array.shape[0], img_array.shape[1], 4), dtype=np.uint8)
    rgba[:, :, :3] = img_array.astype(np.uint8)
    rgba[:, :, 3] = alpha_8bit

    return Image.fromarray(rgba, "RGBA")


# ---------------------------------------------------------------------------
# 自适应模式
# ---------------------------------------------------------------------------

def adapt_refine_mask(
    original: Image.Image,
    masked: Image.Image,
    edge_width: int = 5,
    bg_thresh: int = 30,
    fg_thresh: int = 220,
) -> Image.Image:
    """
    自适应优化 alpha 遮罩。

    在 AI 分割的基础上，根据原始图像边缘信息优化 mask 边缘，
    提高边缘细节（毛发、绒毛等）的保留程度。

    Args:
        original: 原始图像
        masked: AI 分割后的 RGBA 图像
        edge_width: 边缘处理宽度（像素）
        bg_thresh: 背景判定阈值（alpha 低于此值视为确定背景）
        fg_thresh: 前景判定阈值（alpha 高于此值视为确定前景）

    Returns:
        优化后的 RGBA 图像
    """
    # 提取 alpha 通道
    alpha = np.array(masked.split()[-1], dtype=np.float32) / 255.0
    img_rgb = np.array(original.convert("RGB"), dtype=np.float32)

    h, w = alpha.shape

    # 找到不确定区域（过渡带）
    uncertain = (alpha > bg_thresh / 255.0) & (alpha < fg_thresh / 255.0)

    if not np.any(uncertain):
        return masked  # 没有不确定区域，直接返回

    # 计算图像梯度（边缘强度）
    gray = np.mean(img_rgb, axis=2)
    gx = np.zeros_like(gray)
    gy = np.zeros_like(gray)
    gx[:, 1:] = np.diff(gray, axis=1)
    gy[1:, :] = np.diff(gray, axis=0)
    gradient = np.sqrt(gx ** 2 + gy ** 2)
    gradient_norm = gradient / (np.max(gradient) + 1e-6)

    # 边缘区域：高梯度 + 不确定区域 → 需要更精细处理
    edge_region = uncertain & (gradient_norm > 0.05)

    # 对边缘区域进行细化
    # 使用局部颜色统计自适应调整 alpha
    refined_alpha = alpha.copy()

    # 膨胀不确定区域
    from PIL import ImageFilter as PILFilter
    uncertain_pil = Image.fromarray((uncertain * 255).astype(np.uint8))
    uncertain_dilated = np.array(
        uncertain_pil.filter(PILFilter.MaxFilter(edge_width * 2 + 1))
    ) > 128

    # 在扩展的边缘区域内，使用局部对比度调整
    if np.any(uncertain_dilated):
        # 简单策略：对边缘区域，保留原始 AI 结果的基础上
        # 用图像梯度加权，增强高梯度区域的过渡
        edge_weight = gradient_norm * edge_region.astype(np.float32)
        refined_alpha = (alpha * (1 - edge_weight * 0.3) +
                         np.clip(alpha + 0.1, 0, 1) * edge_weight * 0.3)

    # 确保边界值
    refined_alpha = np.clip(refined_alpha, 0.0, 1.0)
    refined_alpha_8bit = (refined_alpha * 255).astype(np.uint8)

    # 重新合成
    result = original.convert("RGBA").copy()
    result.putalpha(Image.fromarray(refined_alpha_8bit, mode="L"))

    return result


# ---------------------------------------------------------------------------
# 后处理
# ---------------------------------------------------------------------------

def post_process_mask(
    image: Image.Image,
    erode: int = 0,
    dilate: int = 0,
    smooth_sigma: float = 0.0,
    decontaminate: bool = False,
) -> Image.Image:
    """
    对 alpha 遮罩进行后处理。

    Args:
        image: 输入 RGBA 图像
        erode: 腐蚀像素数（缩小前景，消除边缘残留）
        dilate: 膨胀像素数（扩大前景，恢复边缘细节）
        smooth_sigma: 平滑 sigma 值（高斯模糊 sigma）
        decontaminate: 是否去除颜色污染（光晕）

    Returns:
        处理后的 RGBA 图像
    """
    if erode == 0 and dilate == 0 and smooth_sigma <= 0 and not decontaminate:
        return image

    alpha = image.split()[-1]

    # 腐蚀
    if erode > 0:
        alpha = alpha.filter(ImageFilter.MinFilter(erode * 2 + 1))

    # 膨胀
    if dilate > 0:
        alpha = alpha.filter(ImageFilter.MaxFilter(dilate * 2 + 1))

    # 平滑
    if smooth_sigma > 0:
        radius = max(1, int(smooth_sigma * 2))
        alpha = alpha.filter(ImageFilter.GaussianBlur(radius=radius))

    result = image.convert("RGBA").copy()
    result.putalpha(alpha)

    # 颜色去污染（消除边缘光晕）
    if decontaminate:
        result = decontaminate_colors(result)

    return result


def decontaminate_colors(image: Image.Image, strength: float = 0.5) -> Image.Image:
    """
    去除边缘颜色污染（消除白边/黑边/彩色光晕）。

    原理：对半透明像素，根据 alpha 值推断原始前景色，
    减去背景色的影响。

    Args:
        image: 输入 RGBA 图像
        strength: 去污染强度 0.0~1.0

    Returns:
        处理后的 RGBA 图像
    """
    img_array = np.array(image, dtype=np.float32) / 255.0
    rgb = img_array[:, :, :3]
    alpha = img_array[:, :, 3:4]

    # 找到边缘半透明区域
    edge_mask = (alpha > 0.05) & (alpha < 0.95)

    if not np.any(edge_mask):
        return image

    # 估计背景色（使用完全透明区域的平均色）
    bg_pixels = rgb[(alpha[:, :, 0] < 0.02)]
    if len(bg_pixels) > 0:
        bg_color = np.mean(bg_pixels, axis=0)
    else:
        bg_color = np.array([1.0, 1.0, 1.0])  # 默认白色

    # 去污染公式：
    # 假设观察到的颜色 = alpha * 前景色 + (1 - alpha) * 背景色
    # 解出前景色 = (观察色 - (1 - alpha) * 背景色) / alpha
    alpha_safe = np.maximum(alpha, 0.01)
    foreground_est = (rgb - (1 - alpha_safe) * bg_color) / alpha_safe
    foreground_est = np.clip(foreground_est, 0.0, 1.0)

    # 按强度混合
    result_rgb = rgb * (1 - strength * edge_mask.astype(np.float32)) + \
                 foreground_est * strength * edge_mask.astype(np.float32)
    result_rgb = np.clip(result_rgb, 0.0, 1.0)

    # 合成结果
    result_array = np.zeros_like(img_array)
    result_array[:, :, :3] = result_rgb * 255
    result_array[:, :, 3] = alpha[:, :, 0] * 255

    return Image.fromarray(result_array.astype(np.uint8), "RGBA")


# ---------------------------------------------------------------------------
# 自动模式检测
# ---------------------------------------------------------------------------

def detect_background_type(image: Image.Image, sample_size: int = 10) -> str:
    """
    自动检测背景类型（纯色 or 复杂）。

    通过采样图像边缘像素，计算颜色方差来判断。

    Args:
        image: 输入图像
        sample_size: 边缘采样宽度（像素）

    Returns:
        "solid"（纯色背景）或 "complex"（复杂背景）
    """
    img_array = np.array(image.convert("RGB"), dtype=np.float32)
    h, w, _ = img_array.shape

    # 采集四周边缘像素
    edge_pixels = []
    edge_pixels.extend(img_array[:sample_size, :, :].reshape(-1, 3))
    edge_pixels.extend(img_array[-sample_size:, :, :].reshape(-1, 3))
    edge_pixels.extend(img_array[:, :sample_size, :].reshape(-1, 3))
    edge_pixels.extend(img_array[:, -sample_size:, :].reshape(-1, 3))

    edge_pixels = np.array(edge_pixels)

    # 计算颜色方差
    color_std = np.std(edge_pixels, axis=0)
    avg_std = np.mean(color_std)

    # 方差很小 → 纯色背景
    if avg_std < 15:
        return "solid"
    else:
        return "complex"


# ---------------------------------------------------------------------------
# QA 预览图生成
# ---------------------------------------------------------------------------

def generate_qa_preview(
    original: Image.Image,
    result: Image.Image,
    output_path: Path,
) -> None:
    """
    生成 QA 预览图（2x2 布局：原图、透明背景结果、Alpha 通道、边缘放大）。

    布局：
        ┌──────────────┬──────────────┐
        │   原始图像    │  透明背景结果  │
        │   (带背景)    │  (棋盘格背景)  │
        ├──────────────┼──────────────┤
        │  Alpha 通道   │  边缘放大视图  │
        │  (灰度显示)   │  (4x 放大)    │
        └──────────────┴──────────────┘

    Args:
        original: 原始图像
        result: 去背景后的 RGBA 图像
        output_path: 输出文件路径
    """
    # 统一尺寸（取原图大小）
    target_w = min(original.width, 400)
    target_h = int(original.height * target_w / original.width)

    orig_resized = original.resize((target_w, target_h), Image.Resampling.LANCZOS).convert("RGB")
    result_resized = result.resize((target_w, target_h), Image.Resampling.LANCZOS).convert("RGBA")

    # 1. 棋盘格背景下的透明图
    checkerboard = generate_checkerboard(target_w, target_h, tile_size=10)
    transparent_view = checkerboard.copy()
    transparent_view.paste(result_resized, (0, 0), result_resized)

    # 2. Alpha 通道（灰度）
    alpha_channel = result_resized.split()[-1].convert("RGB")

    # 3. 边缘放大视图（取中间部分放大 4 倍）
    cx, cy = target_w // 2, target_h // 2
    crop_w, crop_h = target_w // 4, target_h // 4
    edge_crop = result_resized.crop(
        (cx - crop_w // 2, cy - crop_h // 2, cx + crop_w // 2, cy + crop_h // 2)
    )
    edge_zoom = edge_crop.resize((crop_w * 4, crop_h * 4), Image.Resampling.NEAREST)

    # 合成 2x2 画布
    canvas_w = target_w * 2 + 10  # 中间间隔
    canvas_h = target_h * 2 + 30  # 标签空间 + 间隔
    canvas = Image.new("RGB", (canvas_w, canvas_h), (200, 200, 200))

    canvas.paste(orig_resized, (0, 0))
    canvas.paste(transparent_view, (target_w + 10, 0))
    canvas.paste(alpha_channel, (0, target_h + 10))

    # 缩放边缘放大图以适应右下格
    edge_zoom.thumbnail((target_w, target_h), Image.Resampling.NEAREST)
    # 放在棋盘格上
    edge_checker = generate_checkerboard(target_w, target_h, tile_size=8)
    ez_w, ez_h = edge_zoom.size
    edge_checker.paste(edge_zoom, ((target_w - ez_w) // 2, (target_h - ez_h) // 2), edge_zoom)
    canvas.paste(edge_checker, (target_w + 10, target_h + 10))

    # 添加标签
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except (IOError, OSError):
        font = ImageFont.load_default()

    labels = ["原图 (Original)", "去背景 (Result)", "Alpha 通道", "边缘放大 (4x)"]
    positions = [
        (5, 5),
        (target_w + 15, 5),
        (5, target_h + 15),
        (target_w + 15, target_h + 15),
    ]

    for label, pos in zip(labels, positions):
        # 文字背景
        bbox = draw.textbbox(pos, label, font=font)
        draw.rectangle(
            (bbox[0] - 3, bbox[1] - 1, bbox[2] + 3, bbox[3] + 1),
            fill=(255, 255, 255)
        )
        draw.text(pos, label, fill="black", font=font)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, "PNG", optimize=True)
    print(f"[INFO] QA 预览图已保存: {output_path}", file=sys.stderr)


def generate_checkerboard(width: int, height: int, tile_size: int = 10) -> Image.Image:
    """
    生成棋盘格图案（用于展示透明背景）。

    Args:
        width: 宽度
        height: 高度
        tile_size: 格子大小

    Returns:
        棋盘格图像（RGB）
    """
    tiles_x = (width + tile_size - 1) // tile_size
    tiles_y = (height + tile_size - 1) // tile_size

    # 生成小图案
    tile = Image.new("RGB", (tile_size * 2, tile_size * 2))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(tile)
    draw.rectangle([0, 0, tile_size - 1, tile_size - 1], fill=(200, 200, 200))
    draw.rectangle([tile_size, 0, tile_size * 2 - 1, tile_size - 1], fill=(150, 150, 150))
    draw.rectangle([0, tile_size, tile_size - 1, tile_size * 2 - 1], fill=(150, 150, 150))
    draw.rectangle([tile_size, tile_size, tile_size * 2 - 1, tile_size * 2 - 1], fill=(200, 200, 200))

    # 平铺
    result = Image.new("RGB", (tiles_x * tile_size * 2, tiles_y * tile_size * 2))
    for y in range(tiles_y):
        for x in range(tiles_x):
            result.paste(tile, (x * tile_size * 2, y * tile_size * 2))

    # 裁剪到目标尺寸
    return result.crop((0, 0, width, height))


# ---------------------------------------------------------------------------
# 质量评估
# ---------------------------------------------------------------------------

def assess_quality(original: Image.Image, result: Image.Image) -> dict:
    """
    自动评估去背景质量。

    Args:
        original: 原始图像
        result: 去背景后的 RGBA 图像

    Returns:
        质量评估字典
    """
    alpha = np.array(result.split()[-1], dtype=np.float32) / 255.0
    h, w = alpha.shape

    # 前景占比
    fg_ratio = float(np.mean(alpha > 0.5))

    # 边缘像素比例（半透明区域占比）
    edge_ratio = float(np.mean((alpha > 0.05) & (alpha < 0.95)))

    # 前景面积合理性检查
    warnings = []
    if fg_ratio < 0.01:
        warnings.append("前景面积过小，可能误将主体去除")
    elif fg_ratio > 0.95:
        warnings.append("前景面积过大，可能未去除背景")

    # Alpha 直方图分布
    hist, _ = np.histogram(alpha, bins=10, range=(0, 1))
    bimodal_score = float(hist[0] + hist[-1]) / (h * w)  # 完全透明+完全不透明的比例

    quality_score = 0.0
    # 高分 = 大部分像素是确定的前景或背景，边缘区域适中
    if bimodal_score > 0.7 and 0.001 < edge_ratio < 0.3:
        quality_score = 0.8 + bimodal_score * 0.2
    elif bimodal_score > 0.5:
        quality_score = 0.5 + bimodal_score * 0.3
    else:
        quality_score = bimodal_score

    quality_score = min(1.0, max(0.0, quality_score))

    if quality_score >= 0.85:
        grade = "excellent"
    elif quality_score >= 0.7:
        grade = "good"
    elif quality_score >= 0.5:
        grade = "acceptable"
    else:
        grade = "poor"

    return {
        "foreground_ratio": round(fg_ratio, 4),
        "edge_ratio": round(edge_ratio, 4),
        "bimodal_score": round(bimodal_score, 4),
        "quality_score": round(quality_score, 4),
        "quality_grade": grade,
        "warnings": warnings,
    }


# ---------------------------------------------------------------------------
# 单图处理
# ---------------------------------------------------------------------------

def process_single_image(
    input_path: Path,
    output_path: Path,
    processor: Optional[RembgProcessor] = None,
    mode: str = "auto",
    model: str = DEFAULT_MODEL,
    bg_color: str = "#FFFFFF",
    bg_thresh: int = 10,
    fg_thresh: int = 240,
    alpha_matting: bool = False,
    preview: bool = False,
    erode: int = 0,
    dilate: int = 0,
    smooth: float = 0.0,
    decontaminate: bool = False,
    overwrite: bool = False,
) -> dict:
    """
    处理单张图片的背景去除。

    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        processor: 复用的 rembg 处理器（批量处理时传入）
        mode: 处理模式（auto/trust/adapt/color）
        model: 模型名称
        bg_color: 背景色（十六进制，color 模式使用）
        bg_thresh: 背景阈值（adapt 模式使用）
        fg_thresh: 前景阈值（adapt 模式使用）
        alpha_matting: 是否启用 alpha matting
        preview: 是否生成 QA 预览图
        erode: 腐蚀像素数
        dilate: 膨胀像素数
        smooth: 平滑 sigma
        decontaminate: 是否去颜色污染
        overwrite: 是否覆盖已存在文件

    Returns:
        处理结果字典
    """
    if not input_path.exists():
        raise FileNotFoundError(f"输入文件不存在: {input_path}")

    # 检查输出
    if output_path.exists() and not overwrite:
        return {
            "input": str(input_path),
            "output": str(output_path),
            "status": "skipped",
            "reason": "output exists",
        }

    # 打开图像
    original = Image.open(input_path)
    print(f"[INFO] 处理: {input_path.name} ({original.width}x{original.height})", file=sys.stderr)

    start_time = time.time()

    # 自动模式：先检测背景类型
    actual_mode = mode
    if mode == "auto":
        bg_type = detect_background_type(original)
        if bg_type == "solid":
            actual_mode = "color"
            # 自动估计背景色（取四角平均色）
            bg_color = _estimate_bg_color(original)
            print(f"[INFO] 自动检测: 纯色背景 → 使用 color 模式，背景色 {bg_color}", file=sys.stderr)
        else:
            actual_mode = "adapt"
            print(f"[INFO] 自动检测: 复杂背景 → 使用 adapt 模式", file=sys.stderr)

    # 根据模式选择处理方法
    if actual_mode == "color":
        # 色键模式
        bg_rgb = _parse_hex_color(bg_color)
        result = color_key_matting(
            original,
            bg_color=bg_rgb,
            threshold=int((255 - bg_thresh) * 0.3),
            softness=int((fg_thresh - bg_thresh) * 0.1),
        )
    else:
        # AI 模型模式（trust / adapt）
        if processor is None:
            processor = RembgProcessor(model_name=model)

        result = processor.remove_background(
            original,
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=fg_thresh,
            alpha_matting_background_threshold=bg_thresh,
            alpha_matting_erode_size=10,
        )

        # adapt 模式：额外优化
        if actual_mode == "adapt":
            result = adapt_refine_mask(
                original, result,
                edge_width=5,
                bg_thresh=bg_thresh,
                fg_thresh=fg_thresh,
            )

    # 后处理
    result = post_process_mask(
        result,
        erode=erode,
        dilate=dilate,
        smooth_sigma=smooth,
        decontaminate=decontaminate,
    )

    # 保存结果
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path, "PNG", optimize=True)

    elapsed = time.time() - start_time

    # 质量评估
    quality = assess_quality(original, result)

    # 生成 QA 预览图
    if preview:
        qa_path = output_path.with_name(output_path.stem + "_qa.png")
        generate_qa_preview(original, result, qa_path)

    result_info = {
        "input": str(input_path),
        "output": str(output_path),
        "status": "success",
        "mode": actual_mode,
        "model": model if actual_mode != "color" else "color_key",
        "width": result.width,
        "height": result.height,
        "bytes": output_path.stat().st_size,
        "elapsed": round(elapsed, 2),
        "quality": quality,
    }

    if preview:
        result_info["qa_preview"] = str(qa_path)

    print(
        f"[INFO] 完成: {input_path.name} → {output_path.name} "
        f"({elapsed:.2f}s, 质量: {quality['quality_grade']})",
        file=sys.stderr,
    )

    return result_info


def _parse_hex_color(hex_color: str) -> tuple[int, int, int]:
    """解析十六进制颜色字符串为 RGB 元组。"""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(c * 2 for c in hex_color)
    if len(hex_color) != 6:
        raise ValueError(f"无效的颜色值: #{hex_color}")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))  # type: ignore


def _estimate_bg_color(image: Image.Image) -> str:
    """估计图像背景色（取四角平均色）。"""
    img_array = np.array(image.convert("RGB"), dtype=np.float32)
    h, w, _ = img_array.shape

    # 取四角各 5% 区域的平均色
    corner_size = min(h, w) // 20
    corners = [
        img_array[:corner_size, :corner_size, :],
        img_array[:corner_size, -corner_size:, :],
        img_array[-corner_size:, :corner_size, :],
        img_array[-corner_size:, -corner_size:, :],
    ]
    avg_color = np.mean(np.concatenate([c.reshape(-1, 3) for c in corners]), axis=0)
    return "#{:02X}{:02X}{:02X}".format(*avg_color.astype(int))


# ---------------------------------------------------------------------------
# 批处理
# ---------------------------------------------------------------------------

def process_batch(
    input_dir: Path,
    output_dir: Path,
    recursive: bool = True,
    **kwargs,
) -> dict:
    """
    批量处理目录中的图片。

    Args:
        input_dir: 输入目录
        output_dir: 输出目录
        recursive: 是否递归处理子目录
        **kwargs: 传递给 process_single_image 的其他参数

    Returns:
        批处理结果字典
    """
    if not input_dir.is_dir():
        raise FileNotFoundError(f"输入目录不存在: {input_dir}")

    # 收集所有图片文件
    files = []
    if recursive:
        for f in input_dir.rglob("*"):
            if f.is_file() and f.suffix.lower() in SUPPORTED_FORMATS:
                files.append(f)
    else:
        for f in input_dir.iterdir():
            if f.is_file() and f.suffix.lower() in SUPPORTED_FORMATS:
                files.append(f)

    files.sort(key=lambda p: str(p).lower())

    if not files:
        raise FileNotFoundError(f"在 {input_dir} 中未找到支持的图像文件")

    print(f"[INFO] 找到 {len(files)} 张图片，开始批处理...", file=sys.stderr)

    # 预加载模型（复用同一个 processor）
    model = kwargs.get("model", DEFAULT_MODEL)
    mode = kwargs.get("mode", "auto")
    if mode != "color":
        processor = RembgProcessor(model_name=model)
    else:
        processor = None

    # 逐张处理
    results = []
    success = 0
    failed = 0
    skipped = 0

    for i, fpath in enumerate(files, 1):
        # 计算输出路径（保持相对目录结构）
        rel_path = fpath.relative_to(input_dir)
        output_path = output_dir / rel_path.with_suffix(".png")

        try:
            result = process_single_image(
                input_path=fpath,
                output_path=output_path,
                processor=processor,
                **kwargs,
            )
            results.append(result)
            if result["status"] == "success":
                success += 1
            elif result["status"] == "skipped":
                skipped += 1
        except Exception as e:
            failed += 1
            print(f"[ERROR] 处理失败 {fpath.name}: {e}", file=sys.stderr)
            results.append({
                "input": str(fpath),
                "output": str(output_path),
                "status": "failed",
                "error": str(e),
            })

        # 进度显示
        if i % 10 == 0 or i == len(files):
            print(
                f"[PROGRESS] {i}/{len(files)} "
                f"(成功 {success}, 跳过 {skipped}, 失败 {failed})",
                file=sys.stderr,
            )

    print(
        f"[INFO] 批处理完成: 共 {len(files)} 张，"
        f"成功 {success}，跳过 {skipped}，失败 {failed}",
        file=sys.stderr,
    )

    return {
        "success": True,
        "input_dir": str(input_dir),
        "output_dir": str(output_dir),
        "total": len(files),
        "success_count": success,
        "skipped_count": skipped,
        "failed_count": failed,
        "results": results,
    }


# ---------------------------------------------------------------------------
# 参数解析
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="rembg_matting",
        description="背景去除工具 - 基于 AI 模型的高质量抠图",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s -i input.png -o output.png
  %(prog)s -i input.png -o output.png -m isnet-general-use --mode adapt --preview
  %(prog)s --input-dir ./raw/ --output-dir ./processed/ --preview
  %(prog)s -i greenscreen.png -o result.png --mode color --bg-color "#00FF00"
  %(prog)s -i input.png -o output.png --post-process --erode 1 --decontaminate
        """,
    )

    # 输入输出
    io_group = parser.add_argument_group("输入/输出")
    io_group.add_argument("--input", "-i", type=Path, help="输入图片路径（单图模式）")
    io_group.add_argument("--output", "-o", type=Path, help="输出图片路径（单图模式）")
    io_group.add_argument("--input-dir", type=Path, help="输入目录（批处理模式）")
    io_group.add_argument("--output-dir", type=Path, help="输出目录（批处理模式）")
    io_group.add_argument("--overwrite", action="store_true", help="强制覆盖已存在文件")
    io_group.add_argument("--no-recursive", action="store_true", help="批处理时不递归子目录")

    # 模型与模式
    model_group = parser.add_argument_group("模型与模式")
    model_group.add_argument(
        "--model", "-m",
        default=DEFAULT_MODEL,
        choices=list(MODEL_DESCRIPTIONS.keys()),
        help=f"AI 模型（默认: {DEFAULT_MODEL}）",
    )
    model_group.add_argument(
        "--mode",
        default="auto",
        choices=["auto", "trust", "adapt", "color"],
        help="处理模式（默认: auto，自动选择）",
    )
    model_group.add_argument(
        "--bg-color",
        default="#FFFFFF",
        help="背景色（十六进制，color 模式使用，默认: #FFFFFF）",
    )
    model_group.add_argument(
        "--bg-thresh",
        type=int,
        default=10,
        help="背景判定阈值 0-255，越小越严格（默认: 10）",
    )
    model_group.add_argument(
        "--fg-thresh",
        type=int,
        default=240,
        help="前景判定阈值 0-255，越大越严格（默认: 240）",
    )

    # 高级选项
    adv_group = parser.add_argument_group("高级选项")
    adv_group.add_argument("--alpha-matte", action="store_true", help="启用 Alpha Matting 精细抠图")
    adv_group.add_argument("--erode", type=int, default=0, help="边缘腐蚀像素数（默认: 0）")
    adv_group.add_argument("--dilate", type=int, default=0, help="边缘膨胀像素数（默认: 0）")
    adv_group.add_argument("--smooth", type=float, default=0.0, help="边缘平滑 sigma（默认: 0）")
    adv_group.add_argument("--decontaminate", action="store_true", help="去除边缘颜色污染（光晕）")

    # QA 与输出
    qa_group = parser.add_argument_group("QA 与输出")
    qa_group.add_argument("--preview", "-p", action="store_true", help="生成 QA 预览图")
    qa_group.add_argument("--json", type=Path, default=None, help="将结果保存为 JSON 文件")
    qa_group.add_argument(
        "--device",
        default="auto",
        choices=["auto", "cpu", "cuda", "mps"],
        help="计算设备（默认: auto）",
    )

    return parser


# ---------------------------------------------------------------------------
# 主函数
# ---------------------------------------------------------------------------

def main() -> None:
    """主入口函数。"""
    parser = build_parser()
    args = parser.parse_args()

    # 校验输入输出组合
    single_mode = args.input is not None
    batch_mode = args.input_dir is not None

    if not single_mode and not batch_mode:
        parser.error("请指定 --input（单图）或 --input-dir（批处理）")
    if single_mode and args.output is None:
        parser.error("单图模式需要指定 --output")
    if batch_mode and args.output_dir is None:
        parser.error("批处理模式需要指定 --output-dir")

    # 校验阈值
    if args.bg_thresh >= args.fg_thresh:
        parser.error("--bg-thresh 必须小于 --fg-thresh")

    try:
        if single_mode:
            # 单图模式
            result = process_single_image(
                input_path=args.input,
                output_path=args.output,
                mode=args.mode,
                model=args.model,
                bg_color=args.bg_color,
                bg_thresh=args.bg_thresh,
                fg_thresh=args.fg_thresh,
                alpha_matting=args.alpha_matte,
                preview=args.preview,
                erode=args.erode,
                dilate=args.dilate,
                smooth=args.smooth,
                decontaminate=args.decontaminate,
                overwrite=args.overwrite,
            )
            output_data = {"success": True, "result": result}

        else:
            # 批处理模式
            output_data = process_batch(
                input_dir=args.input_dir,
                output_dir=args.output_dir,
                recursive=not args.no_recursive,
                mode=args.mode,
                model=args.model,
                bg_color=args.bg_color,
                bg_thresh=args.bg_thresh,
                fg_thresh=args.fg_thresh,
                alpha_matting=args.alpha_matte,
                preview=args.preview,
                erode=args.erode,
                dilate=args.dilate,
                smooth=args.smooth,
                decontaminate=args.decontaminate,
                overwrite=args.overwrite,
            )

        # 输出结果
        output_json = json.dumps(output_data, ensure_ascii=False, indent=2)

        if args.json:
            args.json.parent.mkdir(parents=True, exist_ok=True)
            with open(args.json, "w", encoding="utf-8") as f:
                f.write(output_json)
            print(f"[INFO] JSON 结果已保存: {args.json}", file=sys.stderr)
        else:
            print(output_json)

    except FileNotFoundError as e:
        print(json.dumps({
            "success": False,
            "error": {"code": "file_not_found", "message": str(e)},
        }, ensure_ascii=False, indent=2))
        sys.exit(1)
    except ValueError as e:
        print(json.dumps({
            "success": False,
            "error": {"code": "value_error", "message": str(e)},
        }, ensure_ascii=False, indent=2))
        sys.exit(1)
    except RuntimeError as e:
        print(json.dumps({
            "success": False,
            "error": {"code": "runtime_error", "message": str(e)},
        }, ensure_ascii=False, indent=2))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({
            "success": False,
            "error": {"code": "unknown_error", "message": str(e), "type": type(e).__name__},
        }, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
