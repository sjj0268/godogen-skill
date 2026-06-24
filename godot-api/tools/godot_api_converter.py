#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
godot_api_converter.py - Godot API 文档转换器

功能：
  - 将 Godot 官方 XML 文档格式转换为 Markdown 格式
  - 每个类生成一个 .md 文件
  - 包含：类描述、继承关系、属性、方法、信号、枚举、常量
  - 支持 minimal 模式：离线生成最小可用文档集

用法：
  python3 godot_api_converter.py --input-dir <xml目录> --output-dir <输出目录>
  python3 godot_api_converter.py --mode minimal --output-dir <输出目录>
"""

import argparse
import html
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# 辅助函数
# ---------------------------------------------------------------------------

def xml_to_md_text(xml_text: str) -> str:
    """将 Godot XML 文档中的 BBCode/XML 标签转换为 Markdown 格式"""
    if not xml_text:
        return ""

    text = xml_text.strip()

    # 处理 [code]...[/code] -> `...`
    text = re.sub(r'\[code\](.+?)\[/code\]', r'`\1`', text, flags=re.DOTALL)

    # 处理 [codeblock]...[/codeblock] -> ```...```
    text = re.sub(r'\[codeblock\](.+?)\[/codeblock\]',
                  lambda m: f"\n```gdscript\n{m.group(1).strip()}\n```\n",
                  text, flags=re.DOTALL)

    # 处理 [b]...[/b] -> **...**
    text = re.sub(r'\[b\](.+?)\[/b\]', r'**\1**', text)

    # 处理 [i]...[/i] -> *...*
    text = re.sub(r'\[i\](.+?)\[/i\]', r'*\1*', text)

    # 处理 [u]...[/u] -> <u>...</u>
    text = re.sub(r'\[u\](.+?)\[/u\]', r'<u>\1</u>', text)

    # 处理 [url=...]...[/url] -> [...](...)
    text = re.sub(r'\[url=([^\]]+)\](.+?)\[/url\]', r'[\2](\1)', text)

    # 处理 [member ...] 引用
    text = re.sub(r'\[member ([^\]]+)\]', r'`\1`', text)

    # 处理 [method ...] 引用
    text = re.sub(r'\[method ([^\]]+)\]', r'`\1()`', text)

    # 处理 [signal ...] 引用
    text = re.sub(r'\[signal ([^\]]+)\]', r'`\1` 信号', text)

    # 处理 [enum ...] 引用
    text = re.sub(r'\[enum ([^\]]+)\]', r'`\1` 枚举', text)

    # 处理 [constant ...] 引用
    text = re.sub(r'\[constant ([^\]]+)\]', r'`\1`', text)

    # 处理 [class ...] 引用
    text = re.sub(r'\[class ([^\]]+)\]', r'[\1](\1.md)', text)

    # 处理 [param ...] 引用
    text = re.sub(r'\[param ([^\]]+)\]', r'`\1`', text)

    # 处理 [br] -> 换行
    text = re.sub(r'\[br\]', '\n', text)

    # 处理 [hr] -> ---
    text = re.sub(r'\[hr\]', '\n---\n', text)

    # 处理列表项 [i]...[/i] 已经处理过了
    # 处理 [ol]/[li] 有序列表
    text = re.sub(r'\[ol\]', '', text)
    text = re.sub(r'\[/ol\]', '', text)
    text = re.sub(r'\[li\]', '\n1. ', text)
    text = re.sub(r'\[/li\]', '', text)

    # 处理 [ul]/[li] 无序列表
    text = re.sub(r'\[ul\]', '', text)
    text = re.sub(r'\[/ul\]', '', text)

    # 处理缩进
    text = re.sub(r'\[indent\]', '  ', text)
    text = re.sub(r'\[/indent\]', '', text)

    # 处理 HTML 实体
    text = html.unescape(text)

    return text


def format_gdscript_signature(method_name: str, params: List[Dict], return_type: str = "void") -> str:
    """格式化为 GDScript 方法签名"""
    param_strs = []
    for p in params:
        ptype = p.get("type", "Variant")
        pname = p.get("name", "")
        default = p.get("default", "")
        if default:
            param_strs.append(f"{pname}: {ptype} = {default}")
        else:
            param_strs.append(f"{pname}: {ptype}")

    params_str = ", ".join(param_strs)

    if return_type and return_type != "void":
        return f"func {method_name}({params_str}) -> {return_type}"
    else:
        return f"func {method_name}({params_str})"


# ---------------------------------------------------------------------------
# XML 解析器
# ---------------------------------------------------------------------------

class GodotXmlParser:
    """解析 Godot class XML 文档"""

    def __init__(self, xml_path: Path):
        self.xml_path = xml_path
        self.tree = ET.parse(str(xml_path))
        self.root = self.tree.getroot()

    def get_class_name(self) -> str:
        return self.root.get("name", "")

    def get_inherits(self) -> str:
        return self.root.get("inherits", "")

    def get_brief_description(self) -> str:
        elem = self.root.find("brief_description")
        if elem is not None and elem.text:
            return xml_to_md_text(elem.text.strip())
        return ""

    def get_description(self) -> str:
        elem = self.root.find("description")
        if elem is not None and elem.text:
            return xml_to_md_text(elem.text.strip())
        return ""

    def get_tutorials(self) -> List[Tuple[str, str]]:
        """获取教程链接列表 [(title, url), ...]"""
        tutorials = []
        tutorials_elem = self.root.find("tutorials")
        if tutorials_elem is not None:
            for link in tutorials_elem.findall("link"):
                title = link.get("title", link.text or "")
                url = link.text or ""
                if url:
                    tutorials.append((title, url))
        return tutorials

    def get_properties(self) -> List[Dict]:
        """获取属性列表"""
        properties = []
        props_elem = self.root.find("members")
        if props_elem is not None:
            for member in props_elem.findall("member"):
                prop = {
                    "name": member.get("name", ""),
                    "type": member.get("type", "Variant"),
                    "setter": member.get("setter", ""),
                    "getter": member.get("getter", ""),
                    "default": member.get("default", ""),
                    "enum": member.get("enum", ""),
                    "description": xml_to_md_text(member.text.strip() if member.text else ""),
                }
                properties.append(prop)
        return properties

    def get_methods(self) -> List[Dict]:
        """获取方法列表"""
        methods = []
        methods_elem = self.root.find("methods")
        if methods_elem is not None:
            for method in methods_elem.findall("method"):
                # 返回值
                return_elem = method.find("return")
                return_type = return_elem.get("type", "void") if return_elem is not None else "void"

                # 参数
                params = []
                for param in method.findall("param"):
                    params.append({
                        "name": param.get("index", "") and param.get("name", "") or param.get("name", ""),
                        "type": param.get("type", "Variant"),
                        "default": param.get("default", ""),
                    })

                # 描述
                desc_elem = method.find("description")
                description = ""
                if desc_elem is not None and desc_elem.text:
                    description = xml_to_md_text(desc_elem.text.strip())

                methods.append({
                    "name": method.get("name", ""),
                    "return_type": return_type,
                    "params": params,
                    "description": description,
                    "qualifiers": method.get("qualifiers", ""),
                })
        return methods

    def get_signals(self) -> List[Dict]:
        """获取信号列表"""
        signals = []
        signals_elem = self.root.find("signals")
        if signals_elem is not None:
            for signal in signals_elem.findall("signal"):
                params = []
                for param in signal.findall("param"):
                    params.append({
                        "name": param.get("name", ""),
                        "type": param.get("type", "Variant"),
                    })

                desc_elem = signal.find("description")
                description = ""
                if desc_elem is not None and desc_elem.text:
                    description = xml_to_md_text(desc_elem.text.strip())

                signals.append({
                    "name": signal.get("name", ""),
                    "params": params,
                    "description": description,
                })
        return signals

    def get_enums(self) -> List[Dict]:
        """获取枚举列表"""
        enums = []
        enums_elem = self.root.find("constants")
        if enums_elem is not None:
            # 按枚举名分组
            enum_groups: Dict[str, List[Dict]] = {}
            for constant in enums_elem.findall("constant"):
                enum_name = constant.get("enum", "")
                if enum_name:
                    if enum_name not in enum_groups:
                        enum_groups[enum_name] = []
                    enum_groups[enum_name].append({
                        "name": constant.get("name", ""),
                        "value": constant.get("value", ""),
                        "description": xml_to_md_text(constant.text.strip() if constant.text else ""),
                    })

            for enum_name, values in enum_groups.items():
                enums.append({
                    "name": enum_name,
                    "values": values,
                })
        return enums

    def get_constants(self) -> List[Dict]:
        """获取常量列表（非枚举的）"""
        constants = []
        consts_elem = self.root.find("constants")
        if consts_elem is not None:
            for constant in consts_elem.findall("constant"):
                # 只取不属于枚举的常量
                if not constant.get("enum", ""):
                    constants.append({
                        "name": constant.get("name", ""),
                        "value": constant.get("value", ""),
                        "description": xml_to_md_text(constant.text.strip() if constant.text else ""),
                    })
        return constants


# ---------------------------------------------------------------------------
# Markdown 生成器
# ---------------------------------------------------------------------------

class MarkdownGenerator:
    """生成 Markdown 格式的 API 文档"""

    def __init__(self, class_name: str, godot_version: str = "4.3"):
        self.class_name = class_name
        self.godot_version = godot_version
        self.lines: List[str] = []

    def add(self, text: str = ""):
        self.lines.append(text)

    def add_header(self, inherits: str, brief_desc: str):
        """添加文档头部"""
        self.add(f"# {self.class_name}")
        self.add()
        self.add(f"> **继承**: " + (f"[{inherits}]({inherits}.md)" if inherits else "无"))
        self.add(f"> **版本**: Godot {self.godot_version}")
        self.add()

        if brief_desc:
            self.add(brief_desc)
            self.add()

    def add_description(self, description: str):
        """添加详细描述"""
        if not description:
            return
        self.add("## 描述")
        self.add()
        self.add(description)
        self.add()

    def add_tutorials(self, tutorials: List[Tuple[str, str]]):
        """添加教程链接"""
        if not tutorials:
            return
        self.add("## 教程")
        self.add()
        for title, url in tutorials:
            self.add(f"- [{title}]({url})")
        self.add()

    def add_properties(self, properties: List[Dict]):
        """添加属性列表"""
        if not properties:
            return

        self.add("## 属性")
        self.add()
        self.add("| 类型 | 属性名 | 默认值 |")
        self.add("|------|--------|--------|")

        for prop in sorted(properties, key=lambda p: p["name"]):
            ptype = prop["type"]
            pname = prop["name"]
            default = prop.get("default", "")
            # 如果是类类型，添加链接
            if re.match(r'^[A-Z]', ptype) and ptype != "Variant":
                ptype_md = f"[{ptype}]({ptype}.md)"
            else:
                ptype_md = ptype
            default_str = f"`{default}`" if default else ""
            self.add(f"| {ptype_md} | [{pname}](#property_{pname}) | {default_str} |")

        self.add()

        # 详细属性说明
        self.add("### 属性详情")
        self.add()

        for prop in sorted(properties, key=lambda p: p["name"]):
            pname = prop["name"]
            ptype = prop["type"]
            setter = prop.get("setter", "")
            getter = prop.get("getter", "")
            default = prop.get("default", "")
            desc = prop.get("description", "")

            self.add(f'<a id="property_{pname}"></a>')
            self.add(f"#### `{pname}`")
            self.add()
            self.add(f"- **类型**: {ptype}")
            if setter:
                self.add(f"- **Setter**: `{setter}()`")
            if getter:
                self.add(f"- **Getter**: `{getter}()`")
            if default:
                self.add(f"- **默认值**: `{default}`")
            self.add()
            if desc:
                self.add(desc)
                self.add()

    def add_methods(self, methods: List[Dict]):
        """添加方法列表"""
        if not methods:
            return

        self.add("## 方法")
        self.add()
        self.add("| 返回值 | 方法签名 |")
        self.add("|--------|----------|")

        for method in sorted(methods, key=lambda m: m["name"]):
            ret = method["return_type"]
            name = method["name"]
            params = method["params"]
            qualifiers = method.get("qualifiers", "")

            # 构建简短签名
            param_names = [p["name"] for p in params]
            short_sig = f"{name}({', '.join(param_names)})"
            if qualifiers:
                short_sig += f" {qualifiers}"

            ret_md = f"[{ret}]({ret}.md)" if re.match(r'^[A-Z]', ret) and ret != "void" else ret

            self.add(f"| {ret_md} | [{short_sig}](#method_{name}) |")

        self.add()

        # 详细方法说明
        self.add("### 方法详情")
        self.add()

        for method in sorted(methods, key=lambda m: m["name"]):
            name = method["name"]
            ret = method["return_type"]
            params = method["params"]
            desc = method["description"]
            qualifiers = method.get("qualifiers", "")

            self.add(f'<a id="method_{name}"></a>')
            sig = format_gdscript_signature(name, params, ret)
            if qualifiers:
                sig += f" {qualifiers}"
            self.add(f"#### `{sig}`")
            self.add()
            if desc:
                self.add(desc)
                self.add()

    def add_signals(self, signals: List[Dict]):
        """添加信号列表"""
        if not signals:
            return

        self.add("## 信号")
        self.add()

        for signal in sorted(signals, key=lambda s: s["name"]):
            name = signal["name"]
            params = signal["params"]
            desc = signal["description"]

            param_strs = [f"{p['name']}: {p['type']}" for p in params]
            sig = f"signal {name}({', '.join(param_strs)})"

            self.add(f"### `{sig}`")
            self.add()
            if desc:
                self.add(desc)
                self.add()

    def add_enums(self, enums: List[Dict]):
        """添加枚举列表"""
        if not enums:
            return

        self.add("## 枚举")
        self.add()

        for enum in sorted(enums, key=lambda e: e["name"]):
            name = enum["name"]
            values = enum["values"]

            self.add(f"### enum **{name}**")
            self.add()
            self.add("| 名称 | 值 | 说明 |")
            self.add("|------|----|------|")

            for val in sorted(values, key=lambda v: v["name"]):
                vname = val["name"]
                vval = val["value"]
                vdesc = val.get("description", "")
                self.add(f"| `{vname}` | `{vval}` | {vdesc} |")

            self.add()

    def add_constants(self, constants: List[Dict]):
        """添加常量列表"""
        if not constants:
            return

        self.add("## 常量")
        self.add()
        self.add("| 名称 | 值 | 说明 |")
        self.add("|------|----|------|")

        for const in sorted(constants, key=lambda c: c["name"]):
            cname = const["name"]
            cval = const["value"]
            cdesc = const.get("description", "")
            self.add(f"| `{cname}` | `{cval}` | {cdesc} |")

        self.add()

    def add_examples(self, examples: List[Dict]):
        """添加使用示例"""
        if not examples:
            return

        self.add("## 使用示例")
        self.add()
        for ex in examples:
            title = ex.get("title", "示例")
            code = ex.get("code", "")
            desc = ex.get("description", "")

            self.add(f"### {title}")
            self.add()
            if desc:
                self.add(desc)
                self.add()
            if code:
                self.add("```gdscript")
                self.add(code.strip())
                self.add("```")
                self.add()

    def add_footer(self):
        """添加页脚"""
        self.add("---")
        self.add()
        self.add(f"*本文档基于 Godot {self.godot_version} 官方 API 文档生成*")
        self.add()

    def generate(self) -> str:
        """生成完整的 Markdown 文本"""
        return "\n".join(self.lines)


# ---------------------------------------------------------------------------
# 转换单个文件
# ---------------------------------------------------------------------------

def convert_xml_to_md(xml_path: Path, output_dir: Path, godot_version: str = "4.3",
                      examples: Optional[Dict[str, List[Dict]]] = None) -> Optional[Path]:
    """将单个 XML 文件转换为 Markdown"""
    try:
        parser = GodotXmlParser(xml_path)
        class_name = parser.get_class_name()

        if not class_name:
            return None

        gen = MarkdownGenerator(class_name, godot_version)

        # 头部
        gen.add_header(parser.get_inherits(), parser.get_brief_description())

        # 描述
        gen.add_description(parser.get_description())

        # 教程
        gen.add_tutorials(parser.get_tutorials())

        # 属性
        gen.add_properties(parser.get_properties())

        # 方法
        gen.add_methods(parser.get_methods())

        # 信号
        gen.add_signals(parser.get_signals())

        # 枚举
        gen.add_enums(parser.get_enums())

        # 常量
        gen.add_constants(parser.get_constants())

        # 使用示例
        if examples and class_name in examples:
            gen.add_examples(examples[class_name])

        # 页脚
        gen.add_footer()

        # 写入文件
        output_path = output_dir / f"{class_name}.md"
        output_path.write_text(gen.generate(), encoding="utf-8")
        return output_path

    except Exception as e:
        print(f"错误：转换 {xml_path.name} 失败: {e}", file=sys.stderr)
        return None


# ---------------------------------------------------------------------------
# 最小文档集生成器（离线模式）
# ---------------------------------------------------------------------------

MINIMAL_DOCS = {
    "Node": {
        "inherits": "Object",
        "brief": "所有场景节点的基类，构成场景树的基本单元。",
        "description": (
            "Node 是 Godot 场景系统的基类。所有场景中的节点都继承自 Node。\n\n"
            "Node 提供了以下核心功能：\n"
            "- 场景树的层级管理（父子关系）\n"
            "- 节点的生命周期管理（_ready, _process, _physics_process）\n"
            "- 组（Group）管理\n"
            "- 信号（Signal）系统\n"
            "- 场景切换与节点查找"
        ),
        "properties": [
            {"name": "name", "type": "StringName", "default": "\"\"",
             "description": "节点的名称，在同级节点中必须唯一。"},
            {"name": "owner", "type": "Node", "default": "null",
             "description": "节点的所有者，通常是场景的根节点。保存场景时只保存 owner 的后代。"},
            {"name": "parent", "type": "Node", "default": "null",
             "description": "节点的父节点。如果节点未加入场景树则为 null。",
             "getter": "get_parent"},
            {"name": "process_mode", "type": "int", "default": "0",
             "enum": "ProcessMode",
             "description": "节点的处理模式，控制 _process 和 _physics_process 是否运行。",
             "setter": "set_process_mode", "getter": "get_process_mode"},
            {"name": "paused", "type": "bool", "default": "false",
             "description": "节点是否暂停。暂停后 _process 和 _physics_process 将不会被调用。"},
        ],
        "methods": [
            {"name": "_ready", "return_type": "void", "params": [],
             "description": "节点首次进入场景树时调用，且只调用一次。在所有子节点的 _ready 之前调用。"},
            {"name": "_process", "return_type": "void",
             "params": [{"name": "delta", "type": "float"}],
             "description": "每帧调用。delta 为上一帧到当前帧的时间（秒）。"},
            {"name": "_physics_process", "return_type": "void",
             "params": [{"name": "delta", "type": "float"}],
             "description": "每次物理帧调用。delta 固定为物理步长（默认 1/60 秒）。"},
            {"name": "add_child", "return_type": "void",
             "params": [
                 {"name": "node", "type": "Node"},
                 {"name": "force_readable_name", "type": "bool", "default": "false"},
             ],
             "description": "将一个节点添加为当前节点的子节点。"},
            {"name": "remove_child", "return_type": "void",
             "params": [{"name": "node", "type": "Node"}],
             "description": "移除指定的子节点。节点不会被删除，只是从场景树中移除。"},
            {"name": "get_child", "return_type": "Node",
             "params": [
                 {"name": "idx", "type": "int"},
                 {"name": "include_internal", "type": "bool", "default": "false"},
             ],
             "description": "获取索引为 idx 的子节点。"},
            {"name": "get_child_count", "return_type": "int",
             "params": [{"name": "include_internal", "type": "bool", "default": "false"}],
             "description": "返回子节点的数量。"},
            {"name": "get_node", "return_type": "Node",
             "params": [{"name": "path", "type": "NodePath"}],
             "description": "根据节点路径获取节点。路径可以是相对路径或绝对路径。"},
            {"name": "get_node_or_null", "return_type": "Node",
             "params": [{"name": "path", "type": "NodePath"}],
             "description": "根据节点路径获取节点，如果节点不存在则返回 null。"},
            {"name": "has_node", "return_type": "bool",
             "params": [{"name": "path", "type": "NodePath"}],
             "description": "检查指定路径的节点是否存在。"},
            {"name": "find_child", "return_type": "Node",
             "params": [
                 {"name": "pattern", "type": "String"},
                 {"name": "recursive", "type": "bool", "default": "true"},
                 {"name": "owned", "type": "bool", "default": "true"},
             ],
             "description": "按名称模式查找子节点。支持通配符 *。"},
            {"name": "find_children", "return_type": "Array",
             "params": [
                 {"name": "pattern", "type": "String"},
                 {"name": "type", "type": "String", "default": "\"\""},
                 {"name": "recursive", "type": "bool", "default": "true"},
                 {"name": "owned", "type": "bool", "default": "true"},
             ],
             "description": "按名称模式和类型查找所有子节点。"},
            {"name": "queue_free", "return_type": "void",
             "params": [],
             "description": "在当前帧结束时安全地删除节点。避免在迭代或回调中直接删除节点。"},
            {"name": "free", "return_type": "void",
             "params": [],
             "description": "立即删除节点。注意：在节点的回调中调用可能导致崩溃，推荐使用 queue_free。"},
            {"name": "add_to_group", "return_type": "void",
             "params": [
                 {"name": "group", "type": "StringName"},
                 {"name": "persistent", "type": "bool", "default": "false"},
             ],
             "description": "将节点添加到指定组。"},
            {"name": "remove_from_group", "return_type": "void",
             "params": [{"name": "group", "type": "StringName"}],
             "description": "将节点从指定组中移除。"},
            {"name": "is_in_group", "return_type": "bool",
             "params": [{"name": "group", "type": "StringName"}],
             "description": "检查节点是否在指定组中。"},
            {"name": "get_tree", "return_type": "SceneTree",
             "params": [],
             "description": "获取节点所在的 SceneTree。"},
            {"name": "is_inside_tree", "return_type": "bool",
             "params": [],
             "description": "检查节点是否在场景树中。"},
            {"name": "duplicate", "return_type": "Node",
             "params": [{"name": "flags", "type": "int", "default": "15"}],
             "description": "复制节点及其子节点。flags 控制复制的内容。"},
            {"name": "call_deferred", "return_type": "Variant",
             "params": [
                 {"name": "method", "type": "StringName"},
                 {"name": "args", "type": "Array", "default": "[]"},
             ],
             "description": "延迟调用方法，在当前帧结束时执行。"},
            {"name": "set_deferred", "return_type": "void",
             "params": [
                 {"name": "property", "type": "StringName"},
                 {"name": "value", "type": "Variant"},
             ],
             "description": "延迟设置属性，在当前帧结束时设置。"},
        ],
        "signals": [
            {"name": "ready", "params": [],
             "description": "节点进入场景树并准备就绪时发出。在 _ready() 方法调用之后。"},
            {"name": "renamed", "params": [],
             "description": "节点名称改变时发出。"},
            {"name": "tree_entered", "params": [],
             "description": "节点进入场景树时发出。"},
            {"name": "tree_exiting", "params": [],
             "description": "节点即将离开场景树时发出。"},
            {"name": "tree_exited", "params": [],
             "description": "节点离开场景树后发出。"},
            {"name": "child_entered_tree", "params": [{"name": "node", "type": "Node"}],
             "description": "子节点进入场景树时发出。"},
            {"name": "child_exited_tree", "params": [{"name": "node", "type": "Node"}],
             "description": "子节点离开场景树时发出。"},
        ],
        "enums": [
            {"name": "ProcessMode",
             "values": [
                 {"name": "PROCESS_MODE_INHERIT", "value": "0",
                  "description": "继承父节点的处理模式。"},
                 {"name": "PROCESS_MODE_PAUSABLE", "value": "1",
                  "description": "当场景暂停时停止处理。"},
                 {"name": "PROCESS_MODE_WHEN_PAUSED", "value": "2",
                  "description": "仅在场景暂停时处理。"},
                 {"name": "PROCESS_MODE_ALWAYS", "value": "3",
                  "description": "总是处理，忽略暂停状态。"},
                 {"name": "PROCESS_MODE_DISABLED", "value": "4",
                  "description": "不处理。"},
             ]},
            {"name": "DuplicateFlags",
             "values": [
                 {"name": "DUPLICATE_SIGNALS", "value": "1",
                  "description": "复制信号连接。"},
                 {"name": "DUPLICATE_GROUPS", "value": "2",
                  "description": "复制组。"},
                 {"name": "DUPLICATE_SCRIPT", "value": "4",
                  "description": "复制脚本。"},
                 {"name": "DUPLICATE_USE_INSTANTIATION", "value": "8",
                  "description": "使用实例化方式复制。"},
             ]},
        ],
        "constants": [],
        "examples": [
            {
                "title": "基本节点操作",
                "code": """
# 获取子节点
var player = get_node("Player")
var player2 = $Player  # 语法糖

# 安全获取节点
var enemy = get_node_or_null("Enemy")
if enemy:
    enemy.take_damage(10)

# 添加和移除子节点
var new_node = Node2D.new()
add_child(new_node)
remove_child(new_node)

# 按组查找节点
var enemies = get_tree().get_nodes_in_group("enemies")
for enemy in enemies:
    enemy.die()

# 延迟调用
call_deferred("spawn_enemy")
set_deferred("position", Vector2(100, 200))

# 安全删除节点
queue_free()
""",
            },
            {
                "title": "节点生命周期",
                "code": """
func _ready():
    # 节点首次进入场景树时调用一次
    print("节点已就绪")

func _process(delta):
    # 每帧调用
    rotation += delta * 2

func _physics_process(delta):
    # 每个物理帧调用（固定时间步长）
    move_and_slide()
""",
            },
        ],
    },
    "CharacterBody2D": {
        "inherits": "PhysicsBody2D",
        "brief": "2D 角色物理体，适用于由玩家控制的角色。",
        "description": (
            "CharacterBody2D 是专门用于 2D 角色的物理体节点。它提供了 move_and_slide() 和 move_and_collide() "
            "等方法来处理角色的移动和碰撞。\n\n"
            "与 RigidBody2D 不同，CharacterBody2D 不会受到物理力的影响，完全由代码控制移动，"
            "但会与其他物理体发生碰撞响应。"
        ),
        "properties": [
            {"name": "motion_mode", "type": "int", "default": "0",
             "enum": "MotionMode",
             "description": "运动模式，决定 move_and_slide 的行为。",
             "setter": "set_motion_mode", "getter": "get_motion_mode"},
            {"name": "up_direction", "type": "Vector2", "default": "Vector2(0, -1)",
             "description": "向上的方向，用于判断地面。",
             "setter": "set_up_direction", "getter": "get_up_direction"},
            {"name": "floor_stop_on_slope", "type": "bool", "default": "true",
             "description": "如果为 true，角色在斜坡上静止时不会下滑。",
             "setter": "set_floor_stop_on_slope_enabled", "getter": "is_floor_stop_on_slope_enabled"},
            {"name": "floor_constant_speed", "type": "bool", "default": "false",
             "description": "如果为 true，在斜坡上移动时保持恒定速度。",
             "setter": "set_floor_constant_speed_enabled", "getter": "is_floor_constant_speed_enabled"},
            {"name": "floor_block_on_wall", "type": "bool", "default": "true",
             "description": "如果为 true，贴墙时不能沿墙滑入斜坡。",
             "setter": "set_floor_block_on_wall_enabled", "getter": "is_floor_block_on_wall_enabled"},
            {"name": "slide_on_ceiling", "type": "bool", "default": "true",
             "description": "如果为 true，碰到天花板时会沿天花板滑动。",
             "setter": "set_slide_on_ceiling_enabled", "getter": "get_slide_on_ceiling_enabled"},
            {"name": "platform_floor_layers", "type": "int", "default": "1",
             "description": "可以作为地板的碰撞层。",
             "setter": "set_platform_floor_layers", "getter": "get_platform_floor_layers"},
            {"name": "platform_wall_layers", "type": "int", "default": "0",
             "description": "可以作为墙壁的碰撞层。",
             "setter": "set_platform_wall_layers", "getter": "get_platform_wall_layers"},
            {"name": "platform_ceiling_layers", "type": "int", "default": "0",
             "description": "可以作为天花板的碰撞层。",
             "setter": "set_platform_ceiling_layers", "getter": "get_platform_ceiling_layers"},
            {"name": "safe_margin", "type": "float", "default": "0.08",
             "description": "碰撞检测的安全余量，防止快速移动时穿透。",
             "setter": "set_safe_margin", "getter": "get_safe_margin"},
            {"name": "velocity", "type": "Vector2", "default": "Vector2(0, 0)",
             "description": "角色的速度向量，用于 move_and_slide。",
             "setter": "set_velocity", "getter": "get_velocity"},
        ],
        "methods": [
            {"name": "move_and_slide", "return_type": "bool",
             "params": [],
             "description": "根据 velocity 属性移动角色，自动处理碰撞和滑动。如果发生碰撞返回 true。"},
            {"name": "move_and_collide", "return_type": "KinematicCollision2D",
             "params": [
                 {"name": "motion", "type": "Vector2"},
                 {"name": "test_only", "type": "bool", "default": "false"},
                 {"name": "safe_margin", "type": "float", "default": "-1"},
                 {"name": "recovery_as_collision", "type": "bool", "default": "false"},
             ],
             "description": "沿 motion 向量移动，遇到碰撞时停止。返回碰撞信息，如果没有碰撞返回 null。"},
            {"name": "is_on_floor", "return_type": "bool",
             "params": [],
             "description": "检查角色是否站在地面上。在 move_and_slide 之后调用。"},
            {"name": "is_on_ceiling", "return_type": "bool",
             "params": [],
             "description": "检查角色是否碰到天花板。"},
            {"name": "is_on_wall", "return_type": "bool",
             "params": [],
             "description": "检查角色是否碰到墙壁。"},
            {"name": "get_floor_normal", "return_type": "Vector2",
             "params": [],
             "description": "获取地面的法线向量。"},
            {"name": "get_wall_normal", "return_type": "Vector2",
             "params": [],
             "description": "获取墙壁的法线向量。"},
            {"name": "get_last_slide_collision", "return_type": "KinematicCollision2D",
             "params": [],
             "description": "获取最后一次滑动碰撞的信息。"},
            {"name": "get_slide_collision", "return_type": "KinematicCollision2D",
             "params": [{"name": "slide_idx", "type": "int"}],
             "description": "获取指定索引的滑动碰撞信息。"},
            {"name": "get_slide_collision_count", "return_type": "int",
             "params": [],
             "description": "获取滑动碰撞的次数。"},
            {"name": "test_move", "return_type": "bool",
             "params": [
                 {"name": "from", "type": "Transform2D"},
                 {"name": "motion", "type": "Vector2"},
                 {"name": "recovery_as_collision", "type": "bool", "default": "false"},
             ],
             "description": "测试移动是否会碰撞，不实际移动。"},
            {"name": "apply_floor_snap", "return_type": "void",
             "params": [],
             "description": "应用地面吸附，使角色贴紧地面。"},
            {"name": "set_floor_max_angle", "return_type": "void",
             "params": [{"name": "radians", "type": "float"}],
             "description": "设置地面的最大角度（弧度）。超过此角度的斜面不被视为地面。"},
            {"name": "get_floor_max_angle", "return_type": "float",
             "params": [],
             "description": "获取地面的最大角度（弧度）。"},
        ],
        "signals": [],
        "enums": [
            {"name": "MotionMode",
             "values": [
                 {"name": "MOTION_MODE_GROUNDED", "value": "0",
                  "description": "地面模式，适用于平台游戏等有重力的场景。"},
                 {"name": "MOTION_MODE_FLOATING", "value": "1",
                  "description": "悬浮模式，适用于太空或飞行角色。"},
             ]},
        ],
        "constants": [],
        "examples": [
            {
                "title": "2D 平台角色移动",
                "code": """
extends CharacterBody2D

const SPEED = 300.0
const JUMP_VELOCITY = -400.0

# 重力加速度
const GRAVITY = 1000.0

func _physics_process(delta):
    # 应用重力
    if not is_on_floor():
        velocity.y += GRAVITY * delta

    # 水平输入
    var input_dir = Input.get_axis("move_left", "move_right")
    velocity.x = input_dir * SPEED

    # 跳跃
    if Input.is_action_just_pressed("jump") and is_on_floor():
        velocity.y = JUMP_VELOCITY

    # 移动
    move_and_slide()
""",
            },
            {
                "title": "使用 move_and_collide 检测碰撞",
                "code": """
extends CharacterBody2D

func _physics_process(delta):
    var motion = Vector2(100, 0) * delta
    var collision = move_and_collide(motion)

    if collision:
        print("碰到了: ", collision.get_collider_name())
        print("碰撞点: ", collision.get_position())
        print("碰撞法线: ", collision.get_normal())
""",
            },
        ],
    },
}


def generate_minimal_docs(output_dir: Path, godot_version: str = "4.3") -> int:
    """生成最小文档集（离线模式）"""
    count = 0

    for class_name, data in MINIMAL_DOCS.items():
        gen = MarkdownGenerator(class_name, godot_version)

        gen.add_header(data.get("inherits", ""), data.get("brief", ""))
        gen.add_description(data.get("description", ""))
        gen.add_properties(data.get("properties", []))
        gen.add_methods(data.get("methods", []))
        gen.add_signals(data.get("signals", []))
        gen.add_enums(data.get("enums", []))
        gen.add_constants(data.get("constants", []))
        gen.add_examples(data.get("examples", []))
        gen.add_footer()

        output_path = output_dir / f"{class_name}.md"
        output_path.write_text(gen.generate(), encoding="utf-8")
        count += 1
        print(f"  已生成: {class_name}.md")

    return count


# ---------------------------------------------------------------------------
# 主函数
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Godot API 文档转换器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 从 XML 目录转换所有文档
  python3 godot_api_converter.py --input-dir xml_docs --output-dir doc_api

  # 生成最小文档集（离线模式）
  python3 godot_api_converter.py --mode minimal --output-dir doc_api
        """
    )
    parser.add_argument(
        "--input-dir", type=str,
        help="Godot XML 文档输入目录"
    )
    parser.add_argument(
        "--output-dir", type=str, required=True,
        help="Markdown 输出目录"
    )
    parser.add_argument(
        "--mode", type=str, default="convert",
        choices=["convert", "minimal"],
        help="运行模式: convert=从XML转换, minimal=生成最小文档集（默认: convert）"
    )
    parser.add_argument(
        "--version", type=str, default="4.3",
        help="Godot 版本（默认: 4.3）"
    )

    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if args.mode == "minimal":
        print(f"生成最小文档集（Godot {args.version}）...")
        count = generate_minimal_docs(output_dir, args.version)
        print(f"\n完成！共生成 {count} 个类文档。")

    else:  # convert 模式
        if not args.input_dir:
            print("错误：convert 模式需要指定 --input-dir", file=sys.stderr)
            sys.exit(1)

        input_dir = Path(args.input_dir)
        if not input_dir.exists():
            print(f"错误：输入目录不存在: {input_dir}", file=sys.stderr)
            sys.exit(1)

        print(f"从 {input_dir} 转换 Godot XML 文档...")
        print(f"输出目录: {output_dir}")

        xml_files = list(input_dir.glob("class_*.xml"))
        if not xml_files:
            print("错误：未找到任何 class_*.xml 文件", file=sys.stderr)
            sys.exit(1)

        print(f"找到 {len(xml_files)} 个 XML 文件")

        success = 0
        failed = 0

        for xml_path in sorted(xml_files):
            result = convert_xml_to_md(xml_path, output_dir, args.version)
            if result:
                success += 1
                print(f"  ✓ {xml_path.stem}")
            else:
                failed += 1
                print(f"  ✗ {xml_path.stem} (失败)")

        print(f"\n完成！成功 {success} 个，失败 {failed} 个。")


if __name__ == "__main__":
    main()
