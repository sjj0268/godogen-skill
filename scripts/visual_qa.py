#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化 QA 脚本 (visual_qa.py)

基于多模态大模型（Google Gemini）的视觉质量检测工具。
支持静态图像对比、动态帧序列分析、以及针对图像的自由问答。

三种模式：
    - static : 静态模式，对比参考图与截图的一致性
    - dynamic: 动态模式，分析多帧动画的质量与一致性
    - qa     : 问答模式，针对一张或多张图片自由提问

使用场景：
    - AI 生成资产生成后的自动质量审查
    - 游戏截图与设计稿的一致性检查
    - 动画帧序列的流畅度与连贯性评估
    - 针对图像内容的自由问答

用法示例：
    # 静态模式：参考图 vs 截图
    python visual_qa.py static --reference ref.png --screenshot shot.png

    # 动态模式：分析动画帧序列
    python visual_qa.py dynamic --reference ref.png --frames-dir ./frames/

    # 问答模式：自由提问
    python visual_qa.py qa --image scene.png --question "画面中有几个角色？"

    # 输出到 JSON 文件
    python visual_qa.py static -r ref.png -s shot.png -o report.json

作者：Godogen Team
版本：1.0.0
兼容：Python 3.10+
"""

import argparse
import base64
import json
import os
import sys
import time
from pathlib import Path
from typing import Optional

import requests
from PIL import Image


# ---------------------------------------------------------------------------
# 常量
# ---------------------------------------------------------------------------

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_MODEL = "gemini-2.5-flash"
VISION_MODEL = "gemini-2.5-flash"  # 支持图像输入的模型

# 支持的图像格式
SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}

# QA 评分等级
QA_GRADES = {
    "excellent": "优秀",
    "good": "良好",
    "acceptable": "合格",
    "poor": "较差",
    "failed": "不合格",
}


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def log_info(msg: str) -> None:
    """输出信息到 stderr。"""
    print(f"[INFO] {msg}", file=sys.stderr, flush=True)


def log_warning(msg: str) -> None:
    """输出警告到 stderr。"""
    print(f"[WARN] {msg}", file=sys.stderr, flush=True)


def log_error(msg: str) -> None:
    """输出错误到 stderr。"""
    print(f"[ERROR] {msg}", file=sys.stderr, flush=True)


def get_gemini_api_key() -> Optional[str]:
    """获取 Gemini API 密钥。"""
    return os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")


def image_to_base64(image_path: Path) -> str:
    """
    将图片文件编码为 base64 字符串。

    Args:
        image_path: 图片文件路径

    Returns:
        base64 编码字符串
    """
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def get_image_mime(image_path: Path) -> str:
    """根据文件扩展名获取 MIME 类型。"""
    ext = image_path.suffix.lower()
    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".bmp": "image/bmp",
        ".webp": "image/webp",
    }
    return mime_map.get(ext, "image/png")


def validate_image(path: Path) -> None:
    """验证图片文件是否存在且可读。"""
    if not path.exists():
        raise FileNotFoundError(f"图片不存在: {path}")
    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise ValueError(f"不支持的图片格式: {path.suffix}")
    # 尝试打开验证
    try:
        with Image.open(path) as img:
            img.verify()
    except Exception as e:
        raise ValueError(f"图片损坏或无法读取: {path}, {e}")


def load_frames_from_dir(
    frames_dir: Path,
    max_frames: int = 16,
) -> list[Path]:
    """
    从目录加载帧序列文件，按文件名排序。

    Args:
        frames_dir: 帧序列目录
        max_frames: 最大帧数（均匀采样）

    Returns:
        帧文件路径列表
    """
    if not frames_dir.is_dir():
        raise FileNotFoundError(f"帧目录不存在: {frames_dir}")

    frames = sorted(
        [p for p in frames_dir.iterdir() if p.suffix.lower() in SUPPORTED_FORMATS],
        key=lambda p: p.name.lower(),
    )

    if not frames:
        raise FileNotFoundError(f"在 {frames_dir} 中未找到帧图片")

    # 如果帧数超过 max_frames，均匀采样
    if len(frames) > max_frames:
        step = len(frames) / max_frames
        sampled = [frames[int(i * step)] for i in range(max_frames)]
        log_info(f"帧数量 {len(frames)} 超过 {max_frames}，已均匀采样 {max_frames} 帧")
        return sampled

    return frames


# ---------------------------------------------------------------------------
# Gemini API 调用
# ---------------------------------------------------------------------------

def gemini_vision_query(
    prompt: str,
    images: list[Path],
    model: str = VISION_MODEL,
    max_retries: int = 3,
) -> str:
    """
    调用 Gemini 视觉模型进行多模态问答。

    Args:
        prompt: 文本提示词
        images: 图片路径列表（最多支持几张取决于模型）
        model: 模型名称
        max_retries: 最大重试次数

    Returns:
        模型生成的文本回答

    Raises:
        RuntimeError: API 调用失败
    """
    api_key = get_gemini_api_key()
    if not api_key:
        raise RuntimeError(
            "未设置 GOOGLE_API_KEY / GEMINI_API_KEY 环境变量。"
            "视觉 QA 功能需要 Gemini API 支持。"
        )

    url = f"{GEMINI_API_BASE}/models/{model}:generateContent?key={api_key}"

    # 构建内容
    contents_parts: list[dict] = []

    # 添加图片（内联数据）
    for img_path in images:
        validate_image(img_path)
        b64_data = image_to_base64(img_path)
        mime = get_image_mime(img_path)
        contents_parts.append({
            "inline_data": {
                "mime_type": mime,
                "data": b64_data,
            }
        })

    # 添加文本提示
    contents_parts.append({"text": prompt})

    payload = {
        "contents": [{"parts": contents_parts}],
        "generationConfig": {
            "temperature": 0.2,  # 低温度，保持客观
            "maxOutputTokens": 2048,
        },
    }

    # 重试循环
    last_error = None
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.post(url, json=payload, timeout=120)

            if response.status_code == 429:
                # 限流，等待后重试
                wait_time = attempt * 5
                log_warning(f"API 限流，等待 {wait_time}s 后重试 ({attempt}/{max_retries})...")
                time.sleep(wait_time)
                continue

            if response.status_code >= 500:
                raise RuntimeError(f"服务器错误 {response.status_code}: {response.text[:300]}")

            if response.status_code != 200:
                raise RuntimeError(
                    f"API 错误 {response.status_code}: {response.text[:500]}"
                )

            result = response.json()

            # 解析响应
            candidates = result.get("candidates", [])
            if not candidates:
                # 检查是否有安全过滤
                if "promptFeedback" in result:
                    feedback = result["promptFeedback"]
                    raise RuntimeError(
                        f"请求被阻止: {feedback.get('blockReason', '未知原因')}"
                    )
                raise RuntimeError("模型未返回任何候选结果")

            # 提取文本
            text_parts = []
            for part in candidates[0].get("content", {}).get("parts", []):
                if "text" in part:
                    text_parts.append(part["text"])

            if not text_parts:
                raise RuntimeError("响应中未找到文本内容")

            return "\n".join(text_parts)

        except requests.RequestException as e:
            last_error = e
            if attempt < max_retries:
                log_warning(f"网络错误，重试中 ({attempt}/{max_retries}): {e}")
                time.sleep(attempt * 2)
            else:
                raise RuntimeError(f"网络请求失败: {e}")
        except RuntimeError:
            raise
        except Exception as e:
            last_error = e
            if attempt < max_retries:
                log_warning(f"未知错误，重试中 ({attempt}/{max_retries}): {e}")
                time.sleep(attempt * 2)

    raise RuntimeError(f"API 调用失败（已重试 {max_retries} 次）: {last_error}")


# ---------------------------------------------------------------------------
# 静态模式：参考图 vs 截图对比
# ---------------------------------------------------------------------------

STATIC_QA_PROMPT = """你是一位专业的游戏美术质量审查员。请对比分析以下两张图片：

第一张是【参考图】（设计稿/原图），第二张是【截图】（实际渲染/生成结果）。

请从以下维度进行评估，给出每项的评分（1-10分）和详细说明：

1. 整体相似度（Overall Similarity）- 整体视觉一致性
2. 构图与布局（Composition）- 元素位置、比例、视角是否一致
3. 色彩与色调（Color & Tone）- 色彩搭配、色调、光影是否一致
4. 细节完整性（Details）- 关键细节是否保留，有无遗漏或多余
5. 风格一致性（Style Consistency）- 美术风格是否统一
6. 技术质量（Technical Quality）- 清晰度、边缘质量、有无 artifacts

然后给出：
- 总体评分（1-10分）
- 质量等级（excellent/good/acceptable/poor/failed）
- 主要问题列表
- 改进建议

请以 JSON 格式输出，结构如下：
{
  "scores": {
    "overall_similarity": <1-10>,
    "composition": <1-10>,
    "color_tone": <1-10>,
    "details": <1-10>,
    "style_consistency": <1-10>,
    "technical_quality": <1-10>
  },
  "overall_score": <1-10>,
  "quality_grade": "excellent|good|acceptable|poor|failed",
  "summary": "简要总结",
  "issues": ["问题1", "问题2", ...],
  "suggestions": ["建议1", "建议2", ...]
}

只输出 JSON，不要输出其他内容。"""


def static_qa(
    reference_path: Path,
    screenshot_path: Path,
    model: str = VISION_MODEL,
) -> dict:
    """
    静态模式：对比参考图与截图的一致性。

    Args:
        reference_path: 参考图路径
        screenshot_path: 截图路径
        model: 模型名称

    Returns:
        QA 结果字典
    """
    log_info(f"静态 QA 模式: 参考图={reference_path.name}, 截图={screenshot_path.name}")

    validate_image(reference_path)
    validate_image(screenshot_path)

    start_time = time.time()
    response_text = gemini_vision_query(
        prompt=STATIC_QA_PROMPT,
        images=[reference_path, screenshot_path],
        model=model,
    )
    elapsed = time.time() - start_time

    # 尝试解析 JSON
    qa_result = _parse_qa_json(response_text)

    result = {
        "mode": "static",
        "reference": str(reference_path),
        "screenshot": str(screenshot_path),
        "model": model,
        "elapsed": round(elapsed, 2),
        "qa_result": qa_result,
        "raw_response": response_text,
    }

    _print_qa_summary(qa_result)
    return result


# ---------------------------------------------------------------------------
# 动态模式：多帧动画分析
# ---------------------------------------------------------------------------

DYNAMIC_QA_PROMPT = """你是一位专业的游戏动画质量审查员。

第一张图片是【参考图】（角色/物体的静态参考）。
后续的图片是【动画帧序列】（按时间顺序排列的动画关键帧）。

请分析动画帧序列的质量，从以下维度评估：

1. 角色一致性（Character Consistency）- 角色外观、比例、颜色在各帧中是否一致
2. 动作流畅度（Motion Smoothness）- 动作是否自然流畅，有无抖动或跳变
3. 循环质量（Loop Quality）- 如果是循环动画，首尾衔接是否自然
4. 细节保持（Detail Retention）- 关键细节在各帧中是否保持
5. 技术质量（Technical Quality）- 各帧清晰度、有无 artifacts

请观察帧之间的连贯性和变化是否自然合理。

然后给出：
- 总体评分（1-10分）
- 质量等级（excellent/good/acceptable/poor/failed）
- 主要问题列表
- 改进建议

请以 JSON 格式输出，结构如下：
{
  "scores": {
    "character_consistency": <1-10>,
    "motion_smoothness": <1-10>,
    "loop_quality": <1-10>,
    "detail_retention": <1-10>,
    "technical_quality": <1-10>
  },
  "overall_score": <1-10>,
  "quality_grade": "excellent|good|acceptable|poor|failed",
  "summary": "简要总结",
  "issues": ["问题1", "问题2", ...],
  "suggestions": ["建议1", "建议2", ...],
  "problem_frames": [有问题的帧索引列表]
}

只输出 JSON，不要输出其他内容。"""


def dynamic_qa(
    reference_path: Path,
    frames_dir: Path,
    max_frames: int = 16,
    model: str = VISION_MODEL,
) -> dict:
    """
    动态模式：分析动画帧序列的质量与一致性。

    Args:
        reference_path: 参考图路径
        frames_dir: 帧序列目录
        max_frames: 最大分析帧数
        model: 模型名称

    Returns:
        QA 结果字典
    """
    log_info(f"动态 QA 模式: 参考图={reference_path.name}, 帧目录={frames_dir.name}")

    validate_image(reference_path)
    frames = load_frames_from_dir(frames_dir, max_frames=max_frames)
    log_info(f"加载 {len(frames)} 帧用于分析")

    # 构建图像列表：参考图 + 所有帧
    all_images = [reference_path] + frames

    start_time = time.time()
    response_text = gemini_vision_query(
        prompt=DYNAMIC_QA_PROMPT,
        images=all_images,
        model=model,
    )
    elapsed = time.time() - start_time

    qa_result = _parse_qa_json(response_text)

    result = {
        "mode": "dynamic",
        "reference": str(reference_path),
        "frames_dir": str(frames_dir),
        "frames_count": len(frames),
        "frames_analyzed": [f.name for f in frames],
        "model": model,
        "elapsed": round(elapsed, 2),
        "qa_result": qa_result,
        "raw_response": response_text,
    }

    _print_qa_summary(qa_result)
    return result


# ---------------------------------------------------------------------------
# 问答模式：自由提问
# ---------------------------------------------------------------------------

def free_qa(
    image_paths: list[Path],
    question: str,
    model: str = VISION_MODEL,
) -> dict:
    """
    问答模式：针对一张或多张图片自由提问。

    Args:
        image_paths: 图片路径列表
        question: 问题文本
        model: 模型名称

    Returns:
        QA 结果字典
    """
    log_info(f"问答模式: {len(image_paths)} 张图片, 问题=\"{question[:50]}...\"")

    for p in image_paths:
        validate_image(p)

    prompt = f"请根据图片回答以下问题：\n\n{question}\n\n请详细回答。"

    start_time = time.time()
    answer = gemini_vision_query(
        prompt=prompt,
        images=image_paths,
        model=model,
    )
    elapsed = time.time() - start_time

    result = {
        "mode": "qa",
        "images": [str(p) for p in image_paths],
        "question": question,
        "answer": answer,
        "model": model,
        "elapsed": round(elapsed, 2),
    }

    # 打印回答
    print("\n=== 回答 ===", file=sys.stderr)
    print(answer, file=sys.stderr)
    print("============\n", file=sys.stderr)

    return result


# ---------------------------------------------------------------------------
# JSON 解析辅助
# ---------------------------------------------------------------------------

def _parse_qa_json(response_text: str) -> dict:
    """
    尝试从模型响应中解析 JSON 格式的 QA 结果。

    如果解析失败，返回包含原始文本的 fallback 结构。

    Args:
        response_text: 模型响应文本

    Returns:
        解析后的 QA 结果字典
    """
    # 尝试直接解析
    text = response_text.strip()

    # 去除 markdown 代码块标记
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # 尝试提取第一个 JSON 对象
        import re
        match = re.search(r'\{[^{}]*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        # 降级：返回原始文本
        log_warning("无法解析模型响应为 JSON，将返回原始文本")
        return {
            "overall_score": None,
            "quality_grade": "unknown",
            "summary": "解析失败，详见 raw_response",
            "raw_text": response_text[:500],
        }


def _print_qa_summary(qa_result: dict) -> None:
    """
    打印 QA 结果摘要到 stderr。

    Args:
        qa_result: QA 结果字典
    """
    overall = qa_result.get("overall_score", "N/A")
    grade = qa_result.get("quality_grade", "unknown")
    summary = qa_result.get("summary", "")

    print("", file=sys.stderr)
    print("=== QA 结果摘要 ===", file=sys.stderr)
    print(f"  总体评分: {overall}/10", file=sys.stderr)
    print(f"  质量等级: {grade} ({QA_GRADES.get(grade, grade)})", file=sys.stderr)
    if summary:
        print(f"  摘要: {summary}", file=sys.stderr)

    scores = qa_result.get("scores", {})
    if scores:
        print("  分项评分:", file=sys.stderr)
        for key, value in scores.items():
            label = key.replace("_", " ")
            print(f"    - {label}: {value}/10", file=sys.stderr)

    issues = qa_result.get("issues", [])
    if issues:
        print(f"  主要问题 ({len(issues)} 项):", file=sys.stderr)
        for issue in issues[:5]:  # 最多显示 5 项
            print(f"    - {issue}", file=sys.stderr)

    print("====================", file=sys.stderr)
    print("", file=sys.stderr)


# ---------------------------------------------------------------------------
# 生成可视化报告图
# ---------------------------------------------------------------------------

def generate_report_image(
    result: dict,
    output_path: Path,
) -> None:
    """
    生成可视化 QA 报告图片（将参考图、截图和评分信息合成一张图）。

    Args:
        result: QA 结果字典
        output_path: 输出图片路径
    """
    # 简单的文本报告图片生成
    try:
        from PIL import ImageDraw, ImageFont
    except ImportError:
        log_warning("无法生成报告图片：Pillow 不可用")
        return

    mode = result.get("mode", "unknown")
    qa = result.get("qa_result", {})

    # 创建画布
    width = 800
    height = 600
    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    try:
        title_font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24
        )
        body_font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14
        )
    except (IOError, OSError):
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()

    y = 30

    # 标题
    draw.text((30, y), f"Visual QA Report - {mode.upper()}", fill="black", font=title_font)
    y += 50

    # 总体评分
    overall = qa.get("overall_score", "N/A")
    grade = qa.get("quality_grade", "unknown")
    draw.text((30, y), f"Overall Score: {overall}/10  ({grade})", fill="#333333", font=body_font)
    y += 30

    # 分项评分
    scores = qa.get("scores", {})
    for key, value in scores.items():
        label = key.replace("_", " ").title()
        bar_width = int(value * 20) if isinstance(value, (int, float)) else 0
        draw.text((30, y), f"{label}:", fill="#555555", font=body_font)
        draw.rectangle([250, y + 4, 250 + bar_width, y + 14], fill="#4CAF50")
        draw.text((460, y), f"{value}/10", fill="#333333", font=body_font)
        y += 24

    y += 10

    # 摘要
    summary = qa.get("summary", "")
    if summary:
        draw.text((30, y), "Summary:", fill="#333333", font=body_font)
        y += 20
        # 简单的文本换行
        lines = [summary[i:i+80] for i in range(0, len(summary), 80)]
        for line in lines[:3]:
            draw.text((30, y), line, fill="#555555", font=body_font)
            y += 18

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, "PNG", optimize=True)
    log_info(f"报告图片已保存: {output_path}")


# ---------------------------------------------------------------------------
# 参数解析
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="visual_qa",
        description="可视化 QA 工具 - 基于多模态 AI 的图像质量审查",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s static -r ref.png -s shot.png
  %(prog)s dynamic -r ref.png -f ./frames/
  %(prog)s qa -i scene.png -q "画面中有几个角色？"
  %(prog)s static -r ref.png -s shot.png -o report.json --report-image report.png
        """,
    )

    parser.add_argument(
        "--model", "-m",
        default=VISION_MODEL,
        help=f"使用的 Gemini 模型（默认: {VISION_MODEL}）",
    )
    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=None,
        help="输出 JSON 报告文件路径（默认输出到 stdout）",
    )
    parser.add_argument(
        "--report-image",
        type=Path,
        default=None,
        help="生成可视化报告图片的路径（可选）",
    )
    parser.add_argument(
        "--include-raw",
        action="store_true",
        help="在输出中包含模型原始响应文本",
    )

    subparsers = parser.add_subparsers(dest="mode", help="QA 模式")

    # ---- static 模式 ----
    static_parser = subparsers.add_parser("static", help="静态模式：参考图 vs 截图对比")
    static_parser.add_argument("--reference", "-r", type=Path, required=True, help="参考图路径")
    static_parser.add_argument("--screenshot", "-s", type=Path, required=True, help="截图路径")

    # ---- dynamic 模式 ----
    dyn_parser = subparsers.add_parser("dynamic", help="动态模式：分析动画帧序列")
    dyn_parser.add_argument("--reference", "-r", type=Path, required=True, help="参考图路径")
    dyn_parser.add_argument("--frames-dir", "-f", type=Path, required=True, help="帧序列目录")
    dyn_parser.add_argument("--max-frames", type=int, default=16, help="最大分析帧数（默认: 16）")

    # ---- qa 模式 ----
    qa_parser = subparsers.add_parser("qa", help="问答模式：针对图片自由提问")
    qa_parser.add_argument("--image", "-i", type=Path, action="append", required=True,
                           help="图片路径（可多次指定多张）")
    qa_parser.add_argument("--question", "-q", required=True, help="问题文本")

    return parser


# ---------------------------------------------------------------------------
# 主函数
# ---------------------------------------------------------------------------

def main() -> None:
    """主入口函数。"""
    parser = build_parser()
    args = parser.parse_args()

    if not args.mode:
        parser.print_help()
        sys.exit(1)

    try:
        # 检查 API key
        if not get_gemini_api_key():
            log_error(
                "未设置 GOOGLE_API_KEY / GEMINI_API_KEY 环境变量。"
                "视觉 QA 功能需要 Gemini API 支持。"
            )
            sys.exit(1)

        result: dict = {}

        if args.mode == "static":
            result = static_qa(
                reference_path=args.reference,
                screenshot_path=args.screenshot,
                model=args.model,
            )

        elif args.mode == "dynamic":
            result = dynamic_qa(
                reference_path=args.reference,
                frames_dir=args.frames_dir,
                max_frames=args.max_frames,
                model=args.model,
            )

        elif args.mode == "qa":
            result = free_qa(
                image_paths=args.image,
                question=args.question,
                model=args.model,
            )

        # 生成报告图片（可选）
        if args.report_image and args.mode != "qa":
            generate_report_image(result, args.report_image)
            result["report_image"] = str(args.report_image)

        # 移除原始响应（除非指定包含）
        if not args.include_raw and "raw_response" in result:
            del result["raw_response"]

        # 添加成功标记
        result["success"] = True

        # 输出结果
        output_json = json.dumps(result, ensure_ascii=False, indent=2)

        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output_json)
            log_info(f"QA 报告已保存: {args.output}")
        else:
            print(output_json)

    except FileNotFoundError as e:
        error_result = {
            "success": False,
            "error": {"code": "file_not_found", "message": str(e)},
        }
        print(json.dumps(error_result, ensure_ascii=False, indent=2))
        sys.exit(1)
    except ValueError as e:
        error_result = {
            "success": False,
            "error": {"code": "value_error", "message": str(e)},
        }
        print(json.dumps(error_result, ensure_ascii=False, indent=2))
        sys.exit(1)
    except RuntimeError as e:
        error_result = {
            "success": False,
            "error": {"code": "runtime_error", "message": str(e)},
        }
        print(json.dumps(error_result, ensure_ascii=False, indent=2))
        sys.exit(1)
    except Exception as e:
        error_result = {
            "success": False,
            "error": {
                "code": "unknown_error",
                "message": str(e),
                "type": type(e).__name__,
            },
        }
        print(json.dumps(error_result, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
