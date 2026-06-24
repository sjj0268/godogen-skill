#!/usr/bin/env bash
# ============================================================================
# ensure_doc_api.sh - Godot API 文档确保脚本
# 检查 doc_api 目录是否为空，如果为空则下载/生成 API 文档
# ============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GODOT_API_DIR="$(dirname "$SCRIPT_DIR")"
DOC_API_DIR="$GODOT_API_DIR/doc_api"
GODOT_VERSION="${GODOT_VERSION:-4.3}"
OFFLINE_MODE="${OFFLINE_MODE:-false}"
VERBOSE="${VERBOSE:-false}"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info()  { echo -e "${GREEN}[INFO]${NC} $*"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
log_error() { echo -e "${RED}[ERROR]${NC} $*"; }

# ----------------------------------------------------------------------------
# 检查 doc_api 目录是否为空（忽略索引文件 _common.md / _other.md）
# ----------------------------------------------------------------------------
is_doc_api_empty() {
    local count
    count=$(find "$DOC_API_DIR" -maxdepth 1 -name "*.md" ! -name "_*.md" | wc -l)
    [ "$count" -eq 0 ]
}

# ----------------------------------------------------------------------------
# 从 Godot 官方仓库下载 XML 文档
# ----------------------------------------------------------------------------
download_godot_docs() {
    local tmp_dir
    tmp_dir=$(mktemp -d)
    log_info "下载 Godot ${GODOT_VERSION} 官方 API 文档..."

    local base_url="https://raw.githubusercontent.com/godotengine/godot/${GODOT_VERSION}/doc/classes"

    # 先下载 class_list.xml 或 classes.ods 来获取所有类名
    local class_list_url="https://raw.githubusercontent.com/godotengine/godot/${GODOT_VERSION}/doc/classes/class_list.txt"

    if command -v curl &>/dev/null; then
        DOWNLOADER="curl -sSL -o"
    elif command -v wget &>/dev/null; then
        DOWNLOADER="wget -q -O"
    else
        log_error "未找到 curl 或 wget，请安装其中之一"
        return 1
    fi

    log_info "下载类列表..."
    if ! $DOWNLOADER "$tmp_dir/class_list.txt" "$class_list_url" 2>/dev/null; then
        log_warn "无法下载类列表，尝试备选方式..."
        # 尝试从 docs 仓库获取
        local alt_url="https://raw.githubusercontent.com/godotengine/godot-docs/master/modules/class_list.rst"
        if ! $DOWNLOADER "$tmp_dir/class_list_alt.txt" "$alt_url" 2>/dev/null; then
            log_error "无法从官方仓库下载文档"
            rm -rf "$tmp_dir"
            return 1
        fi
    fi

    # 下载常用类的 XML 文档（完整下载所有类文件太大，这里下载常用类）
    log_info "下载常用类 XML 文档..."
    local common_classes=(
        "Node" "Node2D" "Node3D" "Control" "CanvasItem"
        "CharacterBody2D" "CharacterBody3D" "RigidBody2D" "RigidBody3D"
        "StaticBody2D" "StaticBody3D" "Area2D" "Area3D"
        "Sprite2D" "AnimatedSprite2D" "Sprite3D" "AnimatedSprite3D" "MeshInstance3D"
        "Camera2D" "Camera3D"
        "AnimationPlayer" "AnimationTree" "Tween"
        "Timer" "SceneTree" "Resource" "PackedScene"
        "Label" "Button" "LineEdit" "TextureRect" "ProgressBar" "Slider"
        "TileMap" "TileSet"
        "AudioStreamPlayer" "AudioStreamPlayer2D" "AudioStreamPlayer3D"
        "Input" "InputEvent" "InputMap"
        "CollisionShape2D" "CollisionShape3D" "CollisionPolygon2D" "CollisionPolygon3D"
        "RayCast2D" "RayCast3D"
        "PhysicsBody2D" "PhysicsBody3D" "PhysicsDirectBodyState2D" "PhysicsDirectBodyState3D"
        "Texture2D" "Image" "ImageTexture"
        "Shader" "ShaderMaterial" "StandardMaterial3D"
        "Font" "Theme"
        "FileAccess" "DirAccess"
        "HTTPRequest" "HTTPClient" "TCPServer" "TCPConnection"
        "JSON" "JSONParseResult"
        "Array" "Dictionary" "String" "StringName"
        "Vector2" "Vector2i" "Vector3" "Vector3i" "Vector4" "Vector4i"
        "Color" "Rect2" "Rect2i" "Transform2D" "Transform3D"
        "Basis" "Quaternion" "Plane" "AABB"
        "Signal" "Callable"
        "Object" "RefCounted" "WeakRef"
        "Engine" "OS" "ProjectSettings" "Performance"
        "GD" "ClassDB" "ResourceLoader" "ResourceSaver"
    )

    local downloaded=0
    local failed=0

    for class_name in "${common_classes[@]}"; do
        local xml_file="class_$(echo "$class_name" | tr '[:upper:]' '[:lower:]').xml"
        local url="${base_url}/${xml_file}"

        if [ "$VERBOSE" = true ]; then
            log_info "下载 ${class_name}..."
        fi

        if $DOWNLOADER "$tmp_dir/$xml_file" "$url" 2>/dev/null; then
            if [ -s "$tmp_dir/$xml_file" ]; then
                downloaded=$((downloaded + 1))
            else
                failed=$((failed + 1))
                rm -f "$tmp_dir/$xml_file"
            fi
        else
            failed=$((failed + 1))
        fi
    done

    log_info "下载完成：成功 ${downloaded} 个，失败 ${failed} 个"

    if [ "$downloaded" -eq 0 ]; then
        log_error "没有成功下载任何文档"
        rm -rf "$tmp_dir"
        return 1
    fi

    # 调用 Python 转换器生成 Markdown
    log_info "转换 XML 文档为 Markdown 格式..."
    python3 "$SCRIPT_DIR/godot_api_converter.py" \
        --input-dir "$tmp_dir" \
        --output-dir "$DOC_API_DIR" \
        --version "$GODOT_VERSION"

    if [ $? -eq 0 ]; then
        log_info "文档转换成功"
    else
        log_error "文档转换失败"
        rm -rf "$tmp_dir"
        return 1
    fi

    # 生成类索引
    log_info "生成类索引..."
    python3 "$SCRIPT_DIR/class_list.py" \
        --doc-dir "$DOC_API_DIR" \
        --output-dir "$DOC_API_DIR"

    rm -rf "$tmp_dir"
    return 0
}

# ----------------------------------------------------------------------------
# 生成最小可用的常用类文档集（离线备选方案）
# ----------------------------------------------------------------------------
generate_minimal_docs() {
    log_warn "使用离线模式，生成最小可用的常用类文档集..."

    # 检查是否已有类文档，如果有则只更新索引
    local doc_count
    doc_count=$(find "$DOC_API_DIR" -maxdepth 1 -name "*.md" ! -name "_*.md" | wc -l)

    if [ "$doc_count" -gt 0 ]; then
        log_info "已存在 ${doc_count} 个类文档，仅更新索引"
    else
        log_info "生成最小文档集..."
        # 调用 Python 脚本生成最小文档集
        python3 "$SCRIPT_DIR/godot_api_converter.py" \
            --mode minimal \
            --output-dir "$DOC_API_DIR" \
            --version "$GODOT_VERSION"
    fi

    # 生成类索引
    python3 "$SCRIPT_DIR/class_list.py" \
        --doc-dir "$DOC_API_DIR" \
        --output-dir "$DOC_API_DIR"

    return 0
}

# ----------------------------------------------------------------------------
# 主逻辑
# ----------------------------------------------------------------------------
main() {
    log_info "Godot API 文档确保脚本"
    log_info "文档目录: $DOC_API_DIR"
    log_info "Godot 版本: $GODOT_VERSION"
    log_info "离线模式: $OFFLINE_MODE"

    # 确保目录存在
    mkdir -p "$DOC_API_DIR"

    # 检查是否为空
    if is_doc_api_empty; then
        log_info "doc_api 目录为空，需要生成文档"

        if [ "$OFFLINE_MODE" = true ]; then
            generate_minimal_docs
        else
            if ! download_godot_docs; then
                log_warn "在线下载失败，切换到离线模式"
                generate_minimal_docs
            fi
        fi
    else
        log_info "doc_api 目录已有文档，跳过生成"
        # 检查索引是否存在，不存在则生成
        if [ ! -f "$DOC_API_DIR/_common.md" ] || [ ! -f "$DOC_API_DIR/_other.md" ]; then
            log_info "索引文件缺失，重新生成索引..."
            python3 "$SCRIPT_DIR/class_list.py" \
                --doc-dir "$DOC_API_DIR" \
                --output-dir "$DOC_API_DIR"
        fi
    fi

    log_info "完成！文档位于: $DOC_API_DIR"
    echo ""
    echo "  常用类索引: $DOC_API_DIR/_common.md"
    echo "  其他类索引: $DOC_API_DIR/_other.md"
}

# 命令行参数解析
while [[ $# -gt 0 ]]; do
    case "$1" in
        --offline)
            OFFLINE_MODE=true
            shift
            ;;
        --version=*)
            GODOT_VERSION="${1#*=}"
            shift
            ;;
        --verbose|-v)
            VERBOSE=true
            shift
            ;;
        --force)
            # 强制重新生成：清空现有文档
            log_info "强制重新生成，清空现有文档..."
            find "$DOC_API_DIR" -maxdepth 1 -name "*.md" ! -name "_*.md" -delete
            shift
            ;;
        --help|-h)
            echo "用法: $0 [选项]"
            echo ""
            echo "选项:"
            echo "  --offline        离线模式，不下载，只生成本地文档"
            echo "  --version=VER    指定 Godot 版本（默认: 4.3）"
            echo "  --force          强制重新生成所有文档"
            echo "  --verbose, -v    详细输出"
            echo "  --help, -h       显示此帮助信息"
            exit 0
            ;;
        *)
            log_error "未知参数: $1"
            exit 1
            ;;
    esac
done

main
