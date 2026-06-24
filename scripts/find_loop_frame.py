#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
动画循环帧检测工具 (find_loop_frame.py)

分析视频帧序列，自动检测最佳循环帧位置，使动画能够无缝循环播放。

算法原理：
    1. 将帧序列视为时间序列，比较每对帧的像素相似度
    2. 使用滑动窗口避免半周期切割问题
    3. 综合考虑帧相似度、循环周期合理性和视觉连续性
    4. 输出最佳循环起点和终点帧索引

使用场景：
    - AI 生成的动画视频，提取循环精灵帧
    - 游戏动画素材的循环点优化
    - GIF/WebP 循环动画的无缝衔接处理

用法示例：
    # 基本用法
    python find_loop_frame.py --input ./frames/ --output loop_result.json

    # 指定帧范围
    python find_loop_frame.py -i ./frames/ --start 5 --end 24

    # 调整检测灵敏度
    python find_loop_frame.py -i ./frames/ --threshold 0.85 --min-loop 8

作者：Godogen Team
版本：1.0.0
兼容：Python 3.10+
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def load_frames(
    frame_dir: Path,
    start: int = 0,
    end: Optional[int] = None,
    max_size: int = 256,
) -> tuple[list[Path], list[np.ndarray]]:
    """
    加载帧序列目录中的图片。

    按文件名排序，支持 PNG/JPG/BMP 等常见格式。
    为了加速计算，将图像缩放到 max_size 以内。

    Args:
        frame_dir: 帧序列目录
        start: 起始帧索引（从 0 开始）
        end: 结束帧索引（不包含），None 表示到最后
        max_size: 最大边长（用于加速计算的缩放）

    Returns:
        (帧文件路径列表, 帧图像数组列表)

    Raises:
        FileNotFoundError: 目录不存在或没有找到帧文件
    """
    if not frame_dir.is_dir():
        raise FileNotFoundError(f"帧目录不存在: {frame_dir}")

    # 支持的图像扩展名
    extensions = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tiff"}
    frame_files = sorted(
        [p for p in frame_dir.iterdir() if p.suffix.lower() in extensions],
        key=lambda p: p.name.lower(),
    )

    if not frame_files:
        raise FileNotFoundError(f"在 {frame_dir} 中未找到图像帧文件")

    # 应用帧范围
    if end is None:
        end = len(frame_files)
    frame_files = frame_files[start:end]

    if len(frame_files) < 4:
        print(f"[WARN] 帧数量较少（{len(frame_files)} 帧），检测结果可能不准确", file=sys.stderr)

    # 加载并缩放图像
    frames = []
    for fpath in frame_files:
        try:
            img = Image.open(fpath).convert("RGB")
            # 等比例缩放到 max_size 以内（加速计算）
            w, h = img.size
            scale = min(max_size / w, max_size / h, 1.0)
            if scale < 1.0:
                new_w = int(w * scale)
                new_h = int(h * scale)
                img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            frames.append(np.array(img, dtype=np.float32) / 255.0)
        except Exception as e:
            print(f"[WARN] 跳过无法读取的帧 {fpath.name}: {e}", file=sys.stderr)

    if len(frames) < 2:
        raise RuntimeError("有效帧数量不足（至少需要 2 帧）")

    return frame_files, frames


def compute_frame_similarity(
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    method: str = "mse",
) -> float:
    """
    计算两帧之间的相似度（0.0 ~ 1.0，越高越相似）。

    Args:
        frame_a: 帧 A 的浮点数组 [0, 1]
        frame_b: 帧 B 的浮点数组 [0, 1]
        method: 相似度计算方法
            - "mse": 均方误差逆（速度快，通用）
            - "ssim_approx": 结构相似度近似
            - "histogram": 直方图交集（对位移敏感低）

    Returns:
        相似度分数（0.0 ~ 1.0）
    """
    if frame_a.shape != frame_b.shape:
        # 尺寸不同，调整到相同大小
        from PIL import Image as PILImage
        h, w = frame_a.shape[:2]
        fb = PILImage.fromarray((frame_b * 255).astype(np.uint8))
        fb = fb.resize((w, h), PILImage.Resampling.LANCZOS)
        frame_b = np.array(fb, dtype=np.float32) / 255.0

    if method == "mse":
        # 均方误差 -> 相似度
        mse = np.mean((frame_a - frame_b) ** 2)
        # MSE 为 0 时相似度 1.0，MSE 为 1 时相似度 0
        similarity = 1.0 - np.clip(mse * 3.0, 0.0, 1.0)
        return float(similarity)

    elif method == "histogram":
        # 直方图交集（对平移不敏感，适合整体相似性判断）
        sims = []
        for channel in range(3):
            hist_a, _ = np.histogram(frame_a[:, :, channel], bins=32, range=(0, 1))
            hist_b, _ = np.histogram(frame_b[:, :, channel], bins=32, range=(0, 1))
            hist_a = hist_a / hist_a.sum()
            hist_b = hist_b / hist_b.sum()
            intersection = np.minimum(hist_a, hist_b).sum()
            sims.append(intersection)
        return float(np.mean(sims))

    elif method == "ssim_approx":
        # 简化版结构相似度（仅用亮度和对比度）
        mu_a = np.mean(frame_a)
        mu_b = np.mean(frame_b)
        sigma_a = np.std(frame_a)
        sigma_b = np.std(frame_b)
        sigma_ab = np.mean((frame_a - mu_a) * (frame_b - mu_b))

        C1 = 0.01 ** 2
        C2 = 0.03 ** 2

        ssim = ((2 * mu_a * mu_b + C1) * (2 * sigma_ab + C2)) / \
               ((mu_a ** 2 + mu_b ** 2 + C1) * (sigma_a ** 2 + sigma_b ** 2 + C2))
        return float(np.clip(ssim, 0.0, 1.0))

    else:
        raise ValueError(f"未知的相似度方法: {method}")


def compute_similarity_matrix(
    frames: list[np.ndarray],
    method: str = "mse",
) -> np.ndarray:
    """
    计算所有帧对之间的相似度矩阵。

    Args:
        frames: 帧图像数组列表
        method: 相似度计算方法

    Returns:
        相似度矩阵 [N x N]，N 为帧数
    """
    n = len(frames)
    sim_matrix = np.zeros((n, n), dtype=np.float32)

    # 只计算上三角（对称矩阵）
    for i in range(n):
        for j in range(i + 1, n):
            sim = compute_frame_similarity(frames[i], frames[j], method)
            sim_matrix[i, j] = sim
            sim_matrix[j, i] = sim
        sim_matrix[i, i] = 1.0  # 自身完全相似

    return sim_matrix


def find_best_loop(
    sim_matrix: np.ndarray,
    min_loop_frames: int = 6,
    max_loop_frames: Optional[int] = None,
    window_size: int = 3,
    start_frame: int = 0,
) -> dict:
    """
    在相似度矩阵中寻找最佳循环帧对。

    使用滑动窗口避免半周期切割：
    - 不直接比较单帧，而是比较窗口内的平均相似度
    - 寻找使得循环周期内视觉差异最小的帧对

    Args:
        sim_matrix: 相似度矩阵 [N x N]
        min_loop_frames: 最小循环帧数（避免极短循环）
        max_loop_frames: 最大循环帧数（默认总帧数的 90%）
        window_size: 滑动窗口大小（用于平滑比较）
        start_frame: 搜索起始帧（通常从第 0 帧开始）

    Returns:
        最佳循环结果字典，包含：
        - start_idx: 循环起始帧索引
        - end_idx: 循环结束帧索引（下一帧即回到 start）
        - loop_length: 循环帧数
        - similarity: 循环点相似度
        - score: 综合评分
    """
    n = sim_matrix.shape[0]

    if max_loop_frames is None:
        max_loop_frames = max(min_loop_frames, int(n * 0.9))

    # 约束范围
    max_loop_frames = min(max_loop_frames, n - 1)
    min_loop_frames = max(min_loop_frames, 2)

    if min_loop_frames >= max_loop_frames:
        raise ValueError(
            f"最小循环帧({min_loop_frames})不能大于等于最大循环帧({max_loop_frames})"
        )

    best_score = -1.0
    best_start = start_frame
    best_end = n - 1
    best_sim = 0.0

    half_win = window_size // 2

    # 固定起始帧（通常是第 0 帧，即动画开头），寻找最佳结束帧
    # 同时也尝试其他起始帧，寻找全局最优
    candidates = []

    for s in range(start_frame, n - min_loop_frames):
        for e in range(s + min_loop_frames, min(s + max_loop_frames, n)):
            # 窗口平均相似度（避免半周期切割）
            # 比较起始窗口和结束窗口的平均相似度
            window_sims = []
            for offset in range(-half_win, half_win + 1):
                si = max(0, min(n - 1, s + offset))
                ei = max(0, min(n - 1, e + offset))
                window_sims.append(sim_matrix[si, ei])
            avg_sim = float(np.mean(window_sims))

            # 循环长度合理性评分（偏好中等长度的循环）
            loop_len = e - s
            ideal_len = (min_loop_frames + max_loop_frames) / 2
            length_penalty = 1.0 - abs(loop_len - ideal_len) / (max_loop_frames - min_loop_frames)
            length_penalty = max(0.3, length_penalty)  # 长度影响不超过 70%

            # 过渡平滑度：检查循环点前后几帧的变化是否自然
            # 即 end 帧之前的变化率与 start 帧之后的变化率是否相近
            if s > 0 and e < n - 1:
                # 进入循环点的变化量
                delta_in = sim_matrix[e - 1, e] if e > 0 else 1.0
                # 离开循环点的变化量
                delta_out = sim_matrix[s, s + 1] if s < n - 1 else 1.0
                transition_smoothness = 1.0 - abs(delta_in - delta_out)
            else:
                transition_smoothness = 0.5

            # 综合评分
            # 相似度权重最高，其次是过渡平滑度，再次是长度合理性
            score = avg_sim * 0.7 + transition_smoothness * 0.2 + length_penalty * 0.1

            candidates.append({
                "start_idx": s,
                "end_idx": e,
                "loop_length": e - s,
                "similarity": round(avg_sim, 4),
                "transition_smoothness": round(transition_smoothness, 4),
                "score": round(score, 4),
            })

    # 按综合评分排序
    candidates.sort(key=lambda x: x["score"], reverse=True)

    if not candidates:
        raise RuntimeError("未找到满足条件的循环帧对")

    best = candidates[0]

    # 附加信息：top-5 候选
    best["top_candidates"] = candidates[:5]

    return best


def compute_loop_quality(
    frames: list[np.ndarray],
    start_idx: int,
    end_idx: int,
) -> dict:
    """
    评估循环质量，输出多项指标供参考。

    Args:
        frames: 所有帧
        start_idx: 循环起始帧
        end_idx: 循环结束帧

    Returns:
        质量评估字典
    """
    n = len(frames)
    start_idx = max(0, min(n - 1, start_idx))
    end_idx = max(0, min(n - 1, end_idx))

    loop_frames = frames[start_idx:end_idx + 1]
    loop_len = len(loop_frames)

    # 首尾帧相似度
    head_tail_sim = compute_frame_similarity(loop_frames[0], loop_frames[-1], "mse")

    # 平均帧间变化（流畅度）
    frame_deltas = []
    for i in range(loop_len - 1):
        delta = 1.0 - compute_frame_similarity(loop_frames[i], loop_frames[i + 1], "mse")
        frame_deltas.append(delta)

    avg_delta = float(np.mean(frame_deltas)) if frame_deltas else 0.0
    max_delta = float(np.max(frame_deltas)) if frame_deltas else 0.0
    delta_std = float(np.std(frame_deltas)) if frame_deltas else 0.0

    # 流畅度评分（帧间变化均匀 = 流畅）
    smoothness = 1.0 - min(delta_std * 5.0, 0.5)  # 标准差越小越流畅

    # 循环突变度（结尾到开头的跳变 vs 平均帧间变化）
    loop_jump = 1.0 - head_tail_sim
    if avg_delta > 0:
        jump_ratio = loop_jump / avg_delta
    else:
        jump_ratio = 0.0

    # 总体质量评分
    quality = (head_tail_sim * 0.5 + smoothness * 0.3 +
               (1.0 - min(jump_ratio / 5.0, 1.0)) * 0.2)

    # 质量等级
    if quality >= 0.9:
        grade = "excellent"
    elif quality >= 0.75:
        grade = "good"
    elif quality >= 0.6:
        grade = "acceptable"
    else:
        grade = "poor"

    return {
        "head_tail_similarity": round(head_tail_sim, 4),
        "avg_frame_delta": round(avg_delta, 4),
        "max_frame_delta": round(max_delta, 4),
        "delta_std": round(delta_std, 4),
        "smoothness": round(smoothness, 4),
        "loop_jump": round(loop_jump, 4),
        "jump_ratio": round(jump_ratio, 2),
        "quality_score": round(quality, 4),
        "quality_grade": grade,
    }


# ---------------------------------------------------------------------------
# 可视化辅助（生成对比图）
# ---------------------------------------------------------------------------

def generate_loop_preview(
    frame_files: list[Path],
    start_idx: int,
    end_idx: int,
    output_path: Path,
) -> None:
    """
    生成循环预览图（首尾帧对比 + 拼接 strip）。

    Args:
        frame_files: 帧文件路径列表
        start_idx: 循环起始帧索引
        end_idx: 循环结束帧索引
        output_path: 输出图片路径
    """
    start_img = Image.open(frame_files[start_idx]).convert("RGB")
    end_img = Image.open(frame_files[end_idx]).convert("RGB")

    # 统一高度
    h = min(start_img.height, end_img.height, 300)
    scale = h / start_img.height
    w1 = int(start_img.width * scale)
    start_img = start_img.resize((w1, h), Image.Resampling.LANCZOS)

    scale = h / end_img.height
    w2 = int(end_img.width * scale)
    end_img = end_img.resize((w2, h), Image.Resampling.LANCZOS)

    # 创建对比图
    total_w = w1 + w2 + 20  # 中间留 20px 间隔
    canvas = Image.new("RGB", (total_w, h + 40), (255, 255, 255))

    canvas.paste(start_img, (0, 0))
    canvas.paste(end_img, (w1 + 20, 0))

    # 标注文字（用简单方式）
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except (IOError, OSError):
        font = ImageFont.load_default()

    draw.text((w1 // 2 - 30, h + 10), f"起始帧 #{start_idx}", fill="black", font=font)
    draw.text((w1 + 20 + w2 // 2 - 30, h + 10), f"结束帧 #{end_idx}", fill="black", font=font)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path)
    print(f"[INFO] 循环预览图已保存: {output_path}", file=sys.stderr)


# ---------------------------------------------------------------------------
# 参数解析
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="find_loop_frame",
        description="动画循环帧检测工具 - 自动寻找最佳循环帧位置",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s -i ./frames/ -o loop_result.json
  %(prog)s -i ./frames/ --start 2 --end 24 --min-loop 8
  %(prog)s -i ./frames/ --threshold 0.8 --preview loop_preview.png
        """,
    )

    parser.add_argument(
        "--input", "-i",
        type=Path,
        required=True,
        help="输入帧序列目录",
    )
    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=None,
        help="输出 JSON 结果文件路径（不指定则输出到 stdout）",
    )
    parser.add_argument(
        "--start",
        type=int,
        default=0,
        help="起始帧索引（默认: 0）",
    )
    parser.add_argument(
        "--end",
        type=int,
        default=None,
        help="结束帧索引（默认: 最后一帧）",
    )
    parser.add_argument(
        "--min-loop",
        type=int,
        default=6,
        help="最小循环帧数（默认: 6）",
    )
    parser.add_argument(
        "--max-loop",
        type=int,
        default=None,
        help="最大循环帧数（默认: 总帧数的 90%%）",
    )
    parser.add_argument(
        "--window-size",
        type=int,
        default=3,
        help="滑动窗口大小，用于避免半周期切割（默认: 3）",
    )
    parser.add_argument(
        "--method",
        default="mse",
        choices=["mse", "histogram", "ssim_approx"],
        help="相似度计算方法（默认: mse）",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.7,
        help="相似度阈值，低于此值的循环会被标记为警告（默认: 0.7）",
    )
    parser.add_argument(
        "--preview",
        type=Path,
        default=None,
        help="生成循环预览图的路径（可选）",
    )
    parser.add_argument(
        "--max-size",
        type=int,
        default=256,
        help="计算时使用的最大图像边长（默认: 256，越大越慢越准确）",
    )

    return parser


# ---------------------------------------------------------------------------
# 主函数
# ---------------------------------------------------------------------------

def main() -> None:
    """主入口函数。"""
    parser = build_parser()
    args = parser.parse_args()

    try:
        # 1. 加载帧
        print(f"[INFO] 加载帧序列: {args.input}", file=sys.stderr)
        frame_files, frames = load_frames(
            args.input,
            start=args.start,
            end=args.end,
            max_size=args.max_size,
        )
        print(f"[INFO] 共加载 {len(frames)} 帧", file=sys.stderr)

        # 2. 计算相似度矩阵
        print(f"[INFO] 计算帧相似度矩阵（方法: {args.method}）...", file=sys.stderr)
        sim_matrix = compute_similarity_matrix(frames, method=args.method)

        # 3. 寻找最佳循环
        print("[INFO] 搜索最佳循环帧位置...", file=sys.stderr)
        best_loop = find_best_loop(
            sim_matrix,
            min_loop_frames=args.min_loop,
            max_loop_frames=args.max_loop,
            window_size=args.window_size,
            start_frame=0,
        )

        # 4. 评估循环质量
        print("[INFO] 评估循环质量...", file=sys.stderr)
        quality = compute_loop_quality(
            frames,
            best_loop["start_idx"],
            best_loop["end_idx"],
        )

        # 5. 组装结果
        result = {
            "success": True,
            "input_dir": str(args.input),
            "total_frames": len(frames),
            "method": args.method,
            "best_loop": {
                "start_frame": best_loop["start_idx"],
                "end_frame": best_loop["end_idx"],
                "loop_length": best_loop["loop_length"],
                "similarity": best_loop["similarity"],
                "score": best_loop["score"],
            },
            "quality": quality,
            "warnings": [],
            "top_candidates": best_loop.get("top_candidates", []),
        }

        # 添加警告
        if quality["head_tail_similarity"] < args.threshold:
            result["warnings"].append(
                f"首尾帧相似度({quality['head_tail_similarity']})低于阈值({args.threshold})，"
                f"循环可能不自然"
            )
        if quality["quality_grade"] in ("poor", "acceptable"):
            result["warnings"].append(
                f"循环质量评级为 {quality['quality_grade']}，建议调整参数或重新生成"
            )

        # 6. 生成预览图（可选）
        if args.preview:
            generate_loop_preview(
                frame_files,
                best_loop["start_idx"],
                best_loop["end_idx"],
                args.preview,
            )
            result["preview_image"] = str(args.preview)

        # 7. 输出结果
        output_json = json.dumps(result, ensure_ascii=False, indent=2)

        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output_json)
            print(f"[INFO] 结果已保存: {args.output}", file=sys.stderr)
        else:
            print(output_json)

        # 打印摘要到 stderr
        print(
            f"[INFO] 最佳循环: 帧 {best_loop['start_idx']} -> {best_loop['end_idx']} "
            f"({best_loop['loop_length']} 帧), "
            f"相似度: {best_loop['similarity']:.3f}, "
            f"质量: {quality['quality_grade']}",
            file=sys.stderr,
        )

    except FileNotFoundError as e:
        print(json.dumps({
            "success": False,
            "error": {"code": "file_not_found", "message": str(e)},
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
