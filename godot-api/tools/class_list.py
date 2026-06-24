#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
class_list.py - Godot 类列表生成工具

功能：
  - 从 doc_api 目录扫描所有类文档
  - 生成 _common.md（常用类索引）和 _other.md（其他类索引）
  - 支持按分类组织常用类
  - 从 Godot 官方 XML 文档解析类列表和继承关系

用法：
  python3 class_list.py --doc-dir <doc_api目录> --output-dir <输出目录>
  python3 class_list.py --xml-dir <xml目录> --output-dir <输出目录>
"""

import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# 常用类定义（按分类组织）
# ---------------------------------------------------------------------------

COMMON_CLASSES_BY_CATEGORY = {
    "基础节点": [
        "Node", "Node2D", "Node3D", "Control", "CanvasItem",
    ],
    "物理/碰撞": [
        "CharacterBody2D", "CharacterBody3D",
        "RigidBody2D", "RigidBody3D",
        "StaticBody2D", "StaticBody3D",
        "Area2D", "Area3D",
        "CollisionShape2D", "CollisionShape3D",
        "CollisionPolygon2D", "CollisionPolygon3D",
        "RayCast2D", "RayCast3D",
        "PhysicsBody2D", "PhysicsBody3D",
        "PhysicsDirectBodyState2D", "PhysicsDirectBodyState3D",
    ],
    "2D 渲染": [
        "Sprite2D", "AnimatedSprite2D", "Sprite3D", "AnimatedSprite3D",
        "MeshInstance3D",
        "TileMap", "TileSet",
        "ParallaxBackground", "ParallaxLayer",
        "ColorRect", "NinePatchRect",
    ],
    "3D 渲染": [
        "MeshInstance3D", "Node3D",
        "Camera3D", "DirectionalLight3D", "OmniLight3D", "SpotLight3D",
        "WorldEnvironment", "Sky",
    ],
    "相机": [
        "Camera2D", "Camera3D",
    ],
    "动画": [
        "AnimationPlayer", "AnimationTree",
        "Tween", "Animation",
    ],
    "UI 控件": [
        "Label", "Button", "LineEdit", "TextureRect",
        "ProgressBar", "Slider", "HSlider", "VSlider",
        "CheckBox", "CheckBoxButton",
        "Panel", "PanelContainer",
        "HBoxContainer", "VBoxContainer", "GridContainer",
        "ScrollContainer", "TabContainer",
        "RichTextLabel", "TextEdit",
        "SpinBox", "OptionButton",
        "ColorPicker", "FileDialog", "AcceptDialog",
        "Popup", "PopupMenu",
        "MenuButton", "ToolButton",
        "ItemList", "Tree",
        "GraphNode", "GraphEdit",
    ],
    "音频": [
        "AudioStreamPlayer", "AudioStreamPlayer2D", "AudioStreamPlayer3D",
        "AudioStream", "AudioStreamMP3", "AudioStreamWAV", "AudioStreamOGGVorbis",
        "AudioBusLayout", "AudioEffect",
    ],
    "输入": [
        "Input", "InputEvent", "InputMap",
        "InputEventKey", "InputEventMouseButton", "InputEventMouseMotion",
        "InputEventScreenTouch", "InputEventAction",
        "InputEventJoypadButton", "InputEventJoypadMotion",
    ],
    "资源": [
        "Resource", "PackedScene", "Texture2D", "Image", "ImageTexture",
        "Shader", "ShaderMaterial", "StandardMaterial3D",
        "Font", "Theme",
        "AudioStream",
    ],
    "场景/引擎": [
        "SceneTree", "Engine", "OS", "ProjectSettings", "Performance",
        "MainLoop", "Window",
    ],
    "数据类型": [
        "Array", "Dictionary", "String", "StringName", "NodePath",
        "Vector2", "Vector2i", "Vector3", "Vector3i",
        "Vector4", "Vector4i",
        "Color", "Rect2", "Rect2i",
        "Transform2D", "Transform3D",
        "Basis", "Quaternion", "Plane", "AABB",
        "Signal", "Callable",
    ],
    "对象系统": [
        "Object", "RefCounted", "WeakRef", "ClassDB",
    ],
    "文件/IO": [
        "FileAccess", "DirAccess",
        "JSON", "JSONParseResult",
        "ConfigFile",
        "Marshalls",
    ],
    "网络": [
        "HTTPRequest", "HTTPClient",
        "TCPServer", "TCPConnection",
        "UDPServer", "PacketPeerUDP",
        "MultiplayerAPI", "MultiplayerPeer",
    ],
    "工具函数": [
        "GD", "ResourceLoader", "ResourceSaver",
        "RenderingServer", "PhysicsServer2D", "PhysicsServer3D",
    ],
    "计时器/信号": [
        "Timer", "Signal",
    ],
}


# 扁平化常用类列表，用于快速查找
def get_common_class_set() -> set:
    """获取所有常用类的集合"""
    common = set()
    for classes in COMMON_CLASSES_BY_CATEGORY.values():
        common.update(classes)
    return common


COMMON_CLASS_SET = get_common_class_set()


# ---------------------------------------------------------------------------
# 从 Godot XML 文档解析类信息
# ---------------------------------------------------------------------------

def parse_class_from_xml(xml_path: Path) -> Optional[Dict]:
    """从单个 XML 文件解析类信息"""
    try:
        tree = ET.parse(str(xml_path))
        root = tree.getroot()

        class_name = root.get("name", "")
        inherits = root.get("inherits", "")
        brief_desc = ""

        # 提取简要描述
        brief_elem = root.find("brief_description")
        if brief_elem is not None and brief_elem.text:
            brief_desc = brief_elem.text.strip()

        # 统计成员数量
        members = root.findall(".//member")
        methods = root.findall(".//method")
        signals = root.findall(".//signal")
        constants = root.findall(".//constant")
        enums = root.findall(".//enum")

        return {
            "name": class_name,
            "inherits": inherits,
            "brief_description": brief_desc,
            "member_count": len(members),
            "method_count": len(methods),
            "signal_count": len(signals),
            "constant_count": len(constants),
            "enum_count": len(enums),
        }
    except Exception as e:
        print(f"警告：解析 {xml_path} 失败: {e}", file=sys.stderr)
        return None


def parse_all_classes_from_xml(xml_dir: Path) -> Dict[str, Dict]:
    """从 XML 目录解析所有类"""
    classes = {}
    for xml_file in sorted(xml_dir.glob("class_*.xml")):
        info = parse_class_from_xml(xml_file)
        if info and info["name"]:
            classes[info["name"]] = info
    return classes


# ---------------------------------------------------------------------------
# 从 Markdown 文档提取类信息
# ---------------------------------------------------------------------------

def parse_class_from_md(md_path: Path) -> Optional[Dict]:
    """从 Markdown 文件提取类信息（用于扫描现有文档）"""
    try:
        content = md_path.read_text(encoding="utf-8")
        class_name = md_path.stem  # 文件名即类名

        # 尝试提取继承关系
        inherits = ""
        inherit_match = re.search(r"继承[:：]\s*(.+)", content)
        if inherit_match:
            inherits = inherit_match.group(1).strip()

        # 提取简要描述（第一段）
        brief_desc = ""
        lines = content.split("\n")
        desc_lines = []
        in_desc = False
        for line in lines:
            if line.startswith("## 描述") or line.startswith("## 简介"):
                in_desc = True
                continue
            if in_desc:
                if line.startswith("## "):
                    break
                if line.strip():
                    desc_lines.append(line.strip())
        if desc_lines:
            brief_desc = " ".join(desc_lines)[:150]

        return {
            "name": class_name,
            "inherits": inherits,
            "brief_description": brief_desc,
        }
    except Exception as e:
        print(f"警告：解析 {md_path} 失败: {e}", file=sys.stderr)
        return None


def scan_doc_dir(doc_dir: Path) -> Dict[str, Dict]:
    """扫描 doc_api 目录，获取所有类的信息"""
    classes = {}
    for md_file in sorted(doc_dir.glob("*.md")):
        # 跳过索引文件
        if md_file.name.startswith("_"):
            continue
        info = parse_class_from_md(md_file)
        if info:
            classes[info["name"]] = info
    return classes


# ---------------------------------------------------------------------------
# 生成 _common.md - 常用类索引
# ---------------------------------------------------------------------------

def generate_common_md(classes: Dict[str, Dict], output_path: Path, godot_version: str = "4.3"):
    """生成常用类索引文件"""
    lines = []
    lines.append("# 常用类索引")
    lines.append("")
    lines.append(f"> Godot {godot_version} 常用 API 类速查")
    lines.append("")
    lines.append("本索引按功能分类列出 Godot 开发中最常用的类。点击类名可查看完整 API 文档。")
    lines.append("")

    for category, class_names in COMMON_CLASSES_BY_CATEGORY.items():
        lines.append(f"## {category}")
        lines.append("")

        # 找出在文档中实际存在的类
        available = [c for c in class_names if c in classes]
        if not available:
            lines.append("*（暂无文档）*")
            lines.append("")
            continue

        lines.append("| 类名 | 继承自 | 简要描述 |")
        lines.append("|------|--------|----------|")

        for class_name in available:
            info = classes[class_name]
            inherits = info.get("inherits", "-")
            brief = info.get("brief_description", "")
            if len(brief) > 80:
                brief = brief[:77] + "..."
            if not brief:
                brief = "-"
            link = f"[{class_name}]({class_name}.md)"
            lines.append(f"| {link} | {inherits} | {brief} |")

        lines.append("")

    # 统计信息
    total_common = sum(
        1 for c in COMMON_CLASS_SET if c in classes
    )
    lines.append("---")
    lines.append("")
    lines.append(f"共收录 **{total_common}** 个常用类。")
    lines.append("")
    lines.append(f"[查看全部类列表 →](_other.md)")
    lines.append("")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成常用类索引: {output_path} ({total_common} 个常用类)")


# ---------------------------------------------------------------------------
# 生成 _other.md - 其他类索引
# ---------------------------------------------------------------------------

def generate_other_md(classes: Dict[str, Dict], output_path: Path, godot_version: str = "4.3"):
    """生成其他类索引文件（按字母顺序）"""
    lines = []
    lines.append("# 全部类索引")
    lines.append("")
    lines.append(f"> Godot {godot_version} 完整 API 类列表")
    lines.append("")

    # 分类：常用 vs 其他
    common_classes = {n: c for n, c in classes.items() if n in COMMON_CLASS_SET}
    other_classes = {n: c for n, c in classes.items() if n not in COMMON_CLASS_SET}

    lines.append(f"- 常用类：**{len(common_classes)}** 个 → [快速查看](_common.md)")
    lines.append(f"- 其他类：**{len(other_classes)}** 个")
    lines.append(f"- **总计：{len(classes)}** 个类")
    lines.append("")

    # 按首字母分组
    by_letter: Dict[str, List[str]] = {}
    for class_name in sorted(classes.keys()):
        first_letter = class_name[0].upper()
        if first_letter not in by_letter:
            by_letter[first_letter] = []
        by_letter[first_letter].append(class_name)

    # 按字母顺序输出
    for letter in sorted(by_letter.keys()):
        lines.append(f"## {letter}")
        lines.append("")

        class_names = by_letter[letter]
        # 两列布局
        mid = (len(class_names) + 1) // 2
        left = class_names[:mid]
        right = class_names[mid:]

        lines.append("| 类名 | 类名 |")
        lines.append("|------|------|")

        for i in range(mid):
            left_name = left[i]
            right_name = right[i] if i < len(right) else ""

            left_link = f"[{left_name}]({left_name}.md)"
            right_link = f"[{right_name}]({right_name}.md)" if right_name else ""

            # 标记常用类
            if left_name in COMMON_CLASS_SET:
                left_link += " ⭐"
            if right_name and right_name in COMMON_CLASS_SET:
                right_link += " ⭐"

            lines.append(f"| {left_link} | {right_link} |")

        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("⭐ = 常用类，可在 [常用类索引](_common.md) 中按分类浏览")
    lines.append("")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"已生成全部类索引: {output_path} (共 {len(classes)} 个类)")


# ---------------------------------------------------------------------------
# 生成 class_list.json - 机器可读的类列表
# ---------------------------------------------------------------------------

def generate_class_list_json(classes: Dict[str, Dict], output_path: Path):
    """生成 JSON 格式的类列表，供程序使用"""
    import json

    data = {
        "common_classes": sorted(list(COMMON_CLASS_SET & set(classes.keys()))),
        "all_classes": sorted(list(classes.keys())),
        "categories": {k: v for k, v in COMMON_CLASSES_BY_CATEGORY.items()},
        "class_info": classes,
    }

    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    print(f"已生成类列表 JSON: {output_path}")


# ---------------------------------------------------------------------------
# 主函数
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Godot 类列表生成工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 从 doc_api 目录生成索引
  python3 class_list.py --doc-dir doc_api --output-dir doc_api

  # 从 XML 文档目录解析并生成索引
  python3 class_list.py --xml-dir xml_docs --output-dir doc_api
        """
    )
    parser.add_argument(
        "--doc-dir", type=str,
        help="Markdown 文档目录（扫描现有 .md 文件）"
    )
    parser.add_argument(
        "--xml-dir", type=str,
        help="Godot XML 文档目录（解析 class_*.xml 文件）"
    )
    parser.add_argument(
        "--output-dir", type=str, required=True,
        help="输出目录"
    )
    parser.add_argument(
        "--version", type=str, default="4.3",
        help="Godot 版本（默认: 4.3）"
    )
    parser.add_argument(
        "--json", action="store_true",
        help="同时生成 JSON 格式的类列表"
    )

    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 收集类信息
    classes: Dict[str, Dict] = {}

    if args.xml_dir:
        xml_dir = Path(args.xml_dir)
        if xml_dir.exists():
            print(f"从 XML 目录解析类: {xml_dir}")
            classes = parse_all_classes_from_xml(xml_dir)
        else:
            print(f"错误：XML 目录不存在: {xml_dir}", file=sys.stderr)
            sys.exit(1)

    if args.doc_dir:
        doc_dir = Path(args.doc_dir)
        if doc_dir.exists():
            print(f"扫描文档目录: {doc_dir}")
            md_classes = scan_doc_dir(doc_dir)
            # 合并，XML 解析的信息优先
            for name, info in md_classes.items():
                if name not in classes:
                    classes[name] = info
        else:
            print(f"错误：文档目录不存在: {doc_dir}", file=sys.stderr)
            sys.exit(1)

    if not classes:
        print("警告：未找到任何类信息，将仅生成空索引", file=sys.stderr)

    # 生成索引文件
    generate_common_md(classes, output_dir / "_common.md", args.version)
    generate_other_md(classes, output_dir / "_other.md", args.version)

    if args.json:
        generate_class_list_json(classes, output_dir / "class_list.json")

    print("\n完成！")


if __name__ == "__main__":
    main()
