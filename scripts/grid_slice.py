#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网格切片工具 (grid_slice.py)

将网格排列的图片（如精灵图、图标集、物品合集）切割为单个 PNG 文件。

支持：
    - 自定义网格规格（行数 x 列数）
    - 自定义名称列表（按顺序命名切割后的文件）
    - 自动命名（使用序号）
    - 内边距/间距处理（应对有间隙的网格）
    - 输出质量控制（PNG 压缩级别）

使用场景：
    - AI 生成的图标网格图 → 单个图标文件
    - 精灵图集 → 单帧精灵
    - UI 素材切片

用法示例：
    # 基本用法：2x2 网格，自动命名
    python grid_slice.py --input grid.png --grid 2x2 --output-dir ./output/

    # 自定义名称
    python grid_slice.py -i icons.png -g 3x3 -o ./icons/ \\
        --names "sword,shield,potion,helmet,armor,boots,ring,amulet,bow"

    # 指定间距和内边距
    python grid_slice.py -i sprite_sheet.png -g 4x2 -o ./sprites/ \\
        --padding 10 --gap 5

作者：Godogen Team
版本：1.0.0
兼容：Python 3.10+
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from PIL import Image


# ---------------------------------------------------------------------------
# 核心切片函数
# ---------------------------------------------------------------------------

def parse_grid_spec(grid_str: str) -> tuple[int, int]:
    """
    解析网格规格字符串（如 "2x3" → (2, 3)）。

    Args:
        grid_str: 网格规格，格式为 "列数x行数" 或 "列数X行数"

    Returns:
        (列数, 行数)

    Raises:
        ValueError: 格式不正确
    """
    grid_str = grid_str.strip().lower()
    if "x" not in grid_str:
        raise ValueError(f"网格规格格式错误: '{grid_str}'，应为 '列数x行数'，如 '2x3'")

    parts = grid_str.split("x")
    if len(parts) != 2:
        raise ValueError(f"网格规格格式错误: '{grid_str}'，应为 '列数x行数'")

    try:
        cols = int(parts[0].strip())
        rows = int(parts[1].strip())
    except ValueError:
        raise ValueError(f"网格规格中的数字无效: '{grid_str}'")

    if cols < 1 or rows < 1:
        raise ValueError(f"网格行列数必须大于 0: {cols}x{rows}")

    return cols, rows


def parse_names(names_str: Optional[str]) -> list[str]:
    """
    解析名称列表字符串。

    Args:
        names_str: 逗号分隔的名称列表，如 "a,b,c"

    Returns:
        名称列表
    """
    if not names_str:
        return []
    return [n.strip() for n in names_str.split(",") if n.strip()]


def compute_cell_size(
    img_width: int,
    img_height: int,
    cols: int,
    rows: int,
    padding: int = 0,
    gap: int = 0,
) -> tuple[int, int]:
    """
    计算每个单元格的尺寸。

    公式：
        cell_width = (img_width - 2*padding - (cols-1)*gap) / cols
        cell_height = (img_height - 2*padding - (rows-1)*gap) / rows

    Args:
        img_width: 原图宽度
        img_height: 原图高度
        cols: 列数
        rows: 行数
        padding: 四周内边距（像素）
        gap: 单元格间距（像素）

    Returns:
        (单元格宽度, 单元格高度)

    Raises:
        ValueError: 尺寸计算结果无效
    """
    cell_width = (img_width - 2 * padding - (cols - 1) * gap) / cols
    cell_height = (img_height - 2 * padding - (rows - 1) * gap) / rows

    if cell_width <= 0 or cell_height <= 0:
        raise ValueError(
            f"计算得到的单元格尺寸无效: {cell_width:.1f}x{cell_height:.1f}。"
            f"请检查网格规格、padding 和 gap 参数。"
        )

    return int(cell_width), int(cell_height)


def slice_grid(
    image_path: Path,
    cols: int,
    rows: int,
    output_dir: Path,
    names: Optional[list[str]] = None,
    padding: int = 0,
    gap: int = 0,
    prefix: str = "cell",
    start_index: int = 1,
    overwrite: bool = False,
    auto_crop: bool = False,
    png_compress: int = 6,
) -> dict:
    """
    执行网格切片操作。

    按从左到右、从上到下的顺序切割网格。

    Args:
        image_path: 输入图片路径
        cols: 列数
        rows: 行数
        output_dir: 输出目录
        names: 自定义名称列表（按顺序），None 或数量不足时使用自动命名
        padding: 四周内边距（像素）
        gap: 单元格间距（像素）
        prefix: 自动命名的前缀
        start_index: 自动命名的起始序号
        overwrite: 是否覆盖已存在的文件
        auto_crop: 是否自动裁剪每个切片的透明/空白边缘
        png_compress: PNG 压缩级别（0-9，0=无压缩，9=最大压缩）

    Returns:
        结果字典，包含切片信息列表

    Raises:
        FileNotFoundError: 输入文件不存在
        ValueError: 参数错误
    """
    if not image_path.exists():
        raise FileNotFoundError(f"输入图片不存在: {image_path}")

    # 打开图像
    img = Image.open(image_path)
    img_width, img_height = img.size
    print(f"[INFO] 输入图像: {image_path.name} ({img_width}x{img_height}, {img.mode})", file=sys.stderr)

    # 计算单元格尺寸
    cell_width, cell_height = compute_cell_size(
        img_width, img_height, cols, rows, padding, gap
    )
    print(f"[INFO] 网格: {cols}x{rows}, 单元格尺寸: {cell_width}x{cell_height}", file=sys.stderr)

    # 创建输出目录
    output_dir.mkdir(parents=True, exist_ok=True)

    # 准备名称列表
    total_cells = cols * rows
    name_list = list(names) if names else []
    while len(name_list) < total_cells:
        idx = start_index + len(name_list) - len(names if names else [])
        if names and len(name_list) < len(names):
            pass  # 用自定义名称
        else:
            name_list.append(f"{prefix}_{idx:02d}")

    # 执行切片
    results = []
    skipped = 0
    index = 0

    for row in range(rows):
        for col in range(cols):
            # 计算当前单元格的坐标
            left = padding + col * (cell_width + gap)
            top = padding + row * (cell_height + gap)
            right = left + cell_width
            bottom = top + cell_height

            # 裁剪
            cell_img = img.crop((left, top, right, bottom))

            # 自动裁剪空白边缘
            if auto_crop:
                cell_img = autocrop_image(cell_img)

            # 输出文件路径
            name = name_list[index] if index < len(name_list) else f"{prefix}_{index+1:02d}"
            output_path = output_dir / f"{name}.png"

            # 检查是否已存在
            if output_path.exists() and not overwrite:
                print(f"[SKIP] 已存在，跳过: {output_path.name}", file=sys.stderr)
                skipped += 1
                results.append({
                    "index": index,
                    "row": row,
                    "col": col,
                    "name": name,
                    "path": str(output_path),
                    "status": "skipped",
                })
                index += 1
                continue

            # 保存
            cell_img.save(output_path, "PNG", optimize=True, compress_level=png_compress)

            results.append({
                "index": index,
                "row": row,
                "col": col,
                "name": name,
                "path": str(output_path),
                "width": cell_img.width,
                "height": cell_img.height,
                "bytes": output_path.stat().st_size,
                "status": "created",
            })

            index += 1

    print(
        f"[INFO] 完成: 共 {total_cells} 个切片，"
        f"成功 {len(results) - skipped}，跳过 {skipped}",
        file=sys.stderr,
    )

    return {
        "success": True,
        "input": str(image_path),
        "input_size": [img_width, img_height],
        "grid": {"cols": cols, "rows": rows},
        "cell_size": [cell_width, cell_height],
        "output_dir": str(output_dir),
        "total": total_cells,
        "created": sum(1 for r in results if r["status"] == "created"),
        "skipped": skipped,
        "cells": results,
    }


def autocrop_image(img: Image.Image) -> Image.Image:
    """
    自动裁剪图像的透明/空白边缘。

    如果图像有 alpha 通道，按 alpha 非零区域裁剪；
    否则按非背景色区域裁剪。

    Args:
        img: 输入图像

    Returns:
        裁剪后的图像
    """
    # 转换为 RGBA 以便处理
    rgba_img = img.convert("RGBA")
    pixels = rgba_img.load()
    w, h = rgba_img.size

    # 查找边界
    left = w
    right = 0
    top = h
    bottom = 0

    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a > 10:  # alpha 阈值
                if x < left:
                    left = x
                if x > right:
                    right = x
                if y < top:
                    top = y
                if y > bottom:
                    bottom = y

    # 全透明的情况
    if left > right or top > bottom:
        return img

    # 增加 1px 边距
    left = max(0, left - 1)
    top = max(0, top - 1)
    right = min(w - 1, right + 1)
    bottom = min(h - 1, bottom + 1)

    return img.crop((left, top, right + 1, bottom + 1))


def generate_contact_sheet(
    output_dir: Path,
    results: list[dict],
    sheet_path: Path,
    cols: int,
    thumb_size: int = 128,
) -> None:
    """
    生成切片预览的联系表（缩略图汇总）。

    Args:
        output_dir: 输出目录（用于读取切片文件）
        results: 切片结果列表
        sheet_path: 联系表输出路径
        cols: 联系表列数
        thumb_size: 缩略图尺寸（正方形边长）
    """
    # 只包含成功创建的
    created = [r for r in results if r["status"] == "created"]
    if not created:
        print("[WARN] 没有成功创建的切片，跳过联系表生成", file=sys.stderr)
        return

    rows = (len(created) + cols - 1) // cols
    padding = 4
    label_height = 20

    sheet_width = cols * (thumb_size + padding) + padding
    sheet_height = rows * (thumb_size + label_height + padding) + padding

    sheet = Image.new("RGB", (sheet_width, sheet_height), (240, 240, 240))

    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
    except (IOError, OSError):
        font = ImageFont.load_default()

    for idx, cell in enumerate(created):
        row = idx // cols
        col = idx % cols

        x = padding + col * (thumb_size + padding)
        y = padding + row * (thumb_size + label_height + padding)

        # 打开并缩放缩略图
        try:
            thumb = Image.open(cell["path"])
            thumb.thumbnail((thumb_size, thumb_size), Image.Resampling.LANCZOS)
            # 居中粘贴
            tw, th = thumb.size
            offset_x = x + (thumb_size - tw) // 2
            offset_y = y + (thumb_size - th) // 2
            if thumb.mode == "RGBA":
                sheet.paste(thumb, (offset_x, offset_y), thumb)
            else:
                sheet.paste(thumb, (offset_x, offset_y))
        except Exception as e:
            draw.rectangle([x, y, x + thumb_size, y + thumb_size], fill=(200, 200, 200))
            draw.text((x + 5, y + 5), "Error", fill="red", font=font)

        # 标签
        label = cell["name"]
        if len(label) > 12:
            label = label[:10] + ".."
        draw.text((x, y + thumb_size + 2), label, fill="black", font=font)

    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(sheet_path, "PNG", optimize=True)
    print(f"[INFO] 联系表已保存: {sheet_path}", file=sys.stderr)


# ---------------------------------------------------------------------------
# 参数解析
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="grid_slice",
        description="网格切片工具 - 将网格排列的图片切割为单个文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s -i grid.png -g 2x2 -o ./output/
  %(prog)s -i icons.png -g 3x3 -o ./icons/ -n "sword,shield,potion"
  %(prog)s -i sprites.png -g 4x2 -o ./out/ --padding 10 --gap 5 --auto-crop
  %(prog)s -i sheet.png -g 5x5 -o ./out/ --contact-sheet preview.png
        """,
    )

    parser.add_argument(
        "--input", "-i",
        type=Path,
        required=True,
        help="输入网格图片路径",
    )
    parser.add_argument(
        "--grid", "-g",
        required=True,
        help="网格规格，格式为 列数x行数，如 2x3",
    )
    parser.add_argument(
        "--output-dir", "-o",
        type=Path,
        required=True,
        help="输出目录路径",
    )
    parser.add_argument(
        "--names", "-n",
        default=None,
        help="逗号分隔的名称列表（按从左到右、从上到下的顺序）",
    )
    parser.add_argument(
        "--prefix",
        default="cell",
        help="自动命名前缀（默认: cell）",
    )
    parser.add_argument(
        "--start-index",
        type=int,
        default=1,
        help="自动命名起始序号（默认: 1）",
    )
    parser.add_argument(
        "--padding",
        type=int,
        default=0,
        help="图片四周内边距像素（默认: 0）",
    )
    parser.add_argument(
        "--gap",
        type=int,
        default=0,
        help="单元格之间的间距像素（默认: 0）",
    )
    parser.add_argument(
        "--auto-crop",
        action="store_true",
        help="自动裁剪每个切片的透明/空白边缘",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="强制覆盖已存在的输出文件",
    )
    parser.add_argument(
        "--png-compress",
        type=int,
        default=6,
        choices=range(10),
        metavar="0-9",
        help="PNG 压缩级别（默认: 6）",
    )
    parser.add_argument(
        "--contact-sheet",
        type=Path,
        default=None,
        help="生成切片预览联系表的输出路径（可选）",
    )
    parser.add_argument(
        "--json",
        type=Path,
        default=None,
        help="将结果保存为 JSON 文件（可选，默认输出到 stdout）",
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
        # 解析网格规格
        cols, rows = parse_grid_spec(args.grid)

        # 解析名称列表
        names = parse_names(args.names)

        # 执行切片
        result = slice_grid(
            image_path=args.input,
            cols=cols,
            rows=rows,
            output_dir=args.output_dir,
            names=names,
            padding=args.padding,
            gap=args.gap,
            prefix=args.prefix,
            start_index=args.start_index,
            overwrite=args.overwrite,
            auto_crop=args.auto_crop,
            png_compress=args.png_compress,
        )

        # 生成联系表（可选）
        if args.contact_sheet:
            generate_contact_sheet(
                output_dir=args.output_dir,
                results=result["cells"],
                sheet_path=args.contact_sheet,
                cols=cols,
            )
            result["contact_sheet"] = str(args.contact_sheet)

        # 输出结果
        output_json = json.dumps(result, ensure_ascii=False, indent=2)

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
    except Exception as e:
        print(json.dumps({
            "success": False,
            "error": {"code": "unknown_error", "message": str(e), "type": type(e).__name__},
        }, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
