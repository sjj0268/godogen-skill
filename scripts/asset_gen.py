#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
资产生成主脚本 (asset_gen.py)

Godogen 资产生成 CLI 工具，支持 2D 图像、视频、3D 模型生成及骨骼绑定、动作重定向。
集成多后端 API（Google Gemini / Tripo3D 等），统一预算管理。

用法示例：
    # 生成图片
    python asset_gen.py image --prompt "一个卡通角色" --output character.png

    # 生成 3D 模型
    python asset_gen.py glb --image character.png --output character.glb

    # 骨骼绑定
    python asset_gen.py rig --model character.glb --output character_rigged.glb

    # 查看预算
    python asset_gen.py budget

输出格式：
    - 结构化 JSON 输出到 stdout（供程序解析）
    - 进度和日志输出到 stderr（供人工查看）

依赖环境变量：
    - GOOGLE_API_KEY / GEMINI_API_KEY : Google Gemini API 密钥（图像生成）
    - THREE_ZERO_TWO_AI_KEY           : 302AI 代理 API 密钥（备用图像生成）
    - TRIPO_API_KEY                   : Tripo3D API 密钥（3D 模型生成）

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
from typing import Any, Optional

import requests

# ---------------------------------------------------------------------------
# 常量与全局配置
# ---------------------------------------------------------------------------

# 脚本所在目录（用于定位 budget.json 等配置文件）
SCRIPT_DIR = Path(__file__).resolve().parent

# 默认预算文件路径
DEFAULT_BUDGET_FILE = SCRIPT_DIR / "budget.json"

# API 端点配置
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"
TRIPO_API_BASE = "https://api.tripo3d.ai/v2"
THREE_ZERO_TWO_API_BASE = "https://api.302.ai/v1"

# 重试配置
MAX_RETRIES = 3
RETRY_DELAY = 2  # 秒

# Tripo3D 任务轮询配置
TRIPO_POLL_INTERVAL = 5  # 秒
TRIPO_POLL_TIMEOUT = 600  # 秒（10 分钟超时）

# 预估成本（积分，用于预算管理）
COST_ESTIMATES = {
    "image_gemini": 2,
    "image_302ai": 2,
    "video": 15,
    "glb": 37,
    "rig": 12,
    "retarget": 8,
}


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def log_progress(msg: str) -> None:
    """
    输出进度信息到 stderr（供人工查看，不影响 JSON 输出）。

    Args:
        msg: 进度消息文本
    """
    print(f"[INFO] {msg}", file=sys.stderr, flush=True)


def log_error(msg: str) -> None:
    """
    输出错误信息到 stderr。

    Args:
        msg: 错误消息文本
    """
    print(f"[ERROR] {msg}", file=sys.stderr, flush=True)


def log_warning(msg: str) -> None:
    """
    输出警告信息到 stderr。

    Args:
        msg: 警告消息文本
    """
    print(f"[WARN] {msg}", file=sys.stderr, flush=True)


def output_json(data: dict[str, Any]) -> None:
    """
    输出结构化 JSON 到 stdout（供程序解析）。

    Args:
        data: 要输出的字典数据
    """
    print(json.dumps(data, ensure_ascii=False, indent=2), flush=True)


def output_error(message: str, code: str = "unknown_error", details: Optional[dict] = None) -> None:
    """
    输出错误 JSON 到 stdout 并退出。

    Args:
        message: 错误描述
        code: 错误代码
        details: 附加错误详情
    """
    result = {
        "success": False,
        "error": {
            "code": code,
            "message": message,
        }
    }
    if details:
        result["error"]["details"] = details
    output_json(result)
    sys.exit(1)


def ensure_dir(path: Path) -> Path:
    """
    确保目录存在，不存在则创建。

    Args:
        path: 目录路径

    Returns:
        目录路径（便于链式调用）
    """
    path.mkdir(parents=True, exist_ok=True)
    return path


# ---------------------------------------------------------------------------
# 预算管理
# ---------------------------------------------------------------------------

class BudgetManager:
    """
    预算管理器，记录和控制 API 调用花费。

    使用 budget.json 文件持久化预算信息，格式：
    {
        "total_budget": 1000,       // 总预算（积分）
        "spent": 256,               // 已花费
        "history": [                // 消费历史
            {"time": "...", "action": "image", "cost": 2, "desc": "..."}
        ]
    }
    """

    def __init__(self, budget_file: Path = DEFAULT_BUDGET_FILE):
        """
        初始化预算管理器。

        Args:
            budget_file: 预算 JSON 文件路径
        """
        self.budget_file = budget_file
        self._data = self._load()

    def _load(self) -> dict[str, Any]:
        """
        从文件加载预算数据，文件不存在则创建默认配置。
        """
        if self.budget_file.exists():
            try:
                with open(self.budget_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                log_warning(f"预算文件损坏，将重建: {e}")

        # 默认配置
        return {
            "total_budget": 1000,
            "spent": 0,
            "history": [],
        }

    def _save(self) -> None:
        """
        保存预算数据到文件。
        """
        ensure_dir(self.budget_file.parent)
        with open(self.budget_file, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    @property
    def total_budget(self) -> float:
        """总预算。"""
        return self._data.get("total_budget", 0)

    @property
    def spent(self) -> float:
        """已花费。"""
        return self._data.get("spent", 0)

    @property
    def remaining(self) -> float:
        """剩余预算。"""
        return self.total_budget - self.spent

    def set_budget(self, amount: float) -> None:
        """
        设置总预算。

        Args:
            amount: 预算金额（积分）
        """
        self._data["total_budget"] = amount
        self._save()
        log_progress(f"预算已设置为 {amount} 积分")

    def check_and_reserve(self, estimated_cost: float, action: str) -> bool:
        """
        检查预算是否充足，并预扣费用。

        Args:
            estimated_cost: 预估花费
            action: 操作类型（用于历史记录）

        Returns:
            预算充足返回 True，否则返回 False
        """
        if self.remaining < estimated_cost:
            log_error(
                f"预算不足！剩余 {self.remaining:.1f} 积分，"
                f"本次预估需要 {estimated_cost:.1f} 积分"
            )
            return False
        return True

    def record_spend(self, action: str, cost: float, description: str = "") -> None:
        """
        记录一次实际花费。

        Args:
            action: 操作类型
            cost: 实际花费
            description: 描述信息
        """
        self._data["spent"] = self._data.get("spent", 0) + cost
        self._data.setdefault("history", []).append({
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "cost": cost,
            "description": description,
        })
        self._save()
        log_progress(f"记录花费: {cost:.1f} 积分 ({action})，剩余 {self.remaining:.1f} 积分")

    def get_status(self) -> dict[str, Any]:
        """
        获取预算状态字典。
        """
        return {
            "total_budget": self.total_budget,
            "spent": self.spent,
            "remaining": self.remaining,
            "history_count": len(self._data.get("history", [])),
            "recent_history": self._data.get("history", [])[-5:],
        }


# ---------------------------------------------------------------------------
# API 密钥管理
# ---------------------------------------------------------------------------

def get_api_key(name: str) -> Optional[str]:
    """
    从环境变量获取 API 密钥。

    Args:
        name: 密钥名称（环境变量名）

    Returns:
        密钥值，未设置返回 None
    """
    return os.environ.get(name)


def get_gemini_api_key() -> Optional[str]:
    """
    获取 Gemini API 密钥，支持多个环境变量名。

    优先顺序: GOOGLE_API_KEY > GEMINI_API_KEY
    """
    return get_api_key("GOOGLE_API_KEY") or get_api_key("GEMINI_API_KEY")


def get_302ai_api_key() -> Optional[str]:
    """
    获取 302AI API 密钥。
    """
    return get_api_key("THREE_ZERO_TWO_AI_KEY") or get_api_key("THREEZERO_TWO_AI_KEY")


def get_tripo_api_key() -> Optional[str]:
    """
    获取 Tripo3D API 密钥。
    """
    return get_api_key("TRIPO_API_KEY")


# ---------------------------------------------------------------------------
# 重试装饰器
# ---------------------------------------------------------------------------

def retry_request(func):
    """
    为 HTTP 请求添加重试机制的装饰器。

    遇到网络错误或 5xx 响应时自动重试，最多 MAX_RETRIES 次。
    """
    def wrapper(*args, **kwargs):
        last_exception = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = func(*args, **kwargs)
                # 5xx 错误重试
                if response.status_code >= 500:
                    raise requests.HTTPError(
                        f"Server error {response.status_code}: {response.text[:200]}"
                    )
                return response
            except (requests.RequestException, requests.HTTPError) as e:
                last_exception = e
                if attempt < MAX_RETRIES:
                    log_warning(
                        f"请求失败（第 {attempt}/{MAX_RETRIES} 次）: {e}，"
                        f"{RETRY_DELAY} 秒后重试..."
                    )
                    time.sleep(RETRY_DELAY * attempt)
                else:
                    log_error(f"请求失败，已重试 {MAX_RETRIES} 次: {e}")
        raise last_exception  # type: ignore
    return wrapper


@retry_request
def _get(url: str, **kwargs) -> requests.Response:
    """带重试的 GET 请求。"""
    return requests.get(url, timeout=60, **kwargs)


@retry_request
def _post(url: str, **kwargs) -> requests.Response:
    """带重试的 POST 请求。"""
    return requests.post(url, timeout=120, **kwargs)


# ---------------------------------------------------------------------------
# 图像生成 - Gemini 后端
# ---------------------------------------------------------------------------

def generate_image_gemini(
    prompt: str,
    output_path: Path,
    size: str = "1024x1024",
    reference_path: Optional[Path] = None,
    ref_strength: float = 0.7,
    seed: Optional[int] = None,
) -> dict[str, Any]:
    """
    使用 Google Gemini 生成图像。

    Args:
        prompt: 文本提示词
        output_path: 输出文件路径
        size: 图像尺寸（格式: WxH）
        reference_path: 参考图路径（图生图模式）
        ref_strength: 参考强度 0.0~1.0
        seed: 随机种子

    Returns:
        生成结果字典
    """
    api_key = get_gemini_api_key()
    if not api_key:
        raise RuntimeError("未设置 GOOGLE_API_KEY / GEMINI_API_KEY 环境变量")

    log_progress(f"使用 Gemini 生成图像: {size}")

    # 解析尺寸
    width, height = map(int, size.lower().split("x"))

    # 构建请求
    model = "gemini-2.5-flash-image-preview"
    url = f"{GEMINI_API_BASE}/models/{model}:generateContent?key={api_key}"

    contents: list[dict[str, Any]] = []

    # 添加参考图（图生图模式）
    if reference_path and reference_path.exists():
        with open(reference_path, "rb") as f:
            img_data = base64.b64encode(f.read()).decode("utf-8")
        contents.append({
            "parts": [{
                "inline_data": {
                    "mime_type": "image/png",
                    "data": img_data,
                }
            }]
        })
        # 添加强度提示
        prompt = (
            f"{prompt}\n\n"
            f"参考强度: {ref_strength:.2f} "
            f"(0=完全自由发挥, 1=严格遵循参考图)"
        )
        log_progress(f"图生图模式，参考强度: {ref_strength}")

    # 添加文本提示
    contents.append({
        "parts": [{"text": prompt}]
    })

    payload = {
        "contents": contents,
    }

    if seed is not None:
        payload["generationConfig"] = {"seed": seed}

    # 发送请求
    response = _post(url, json=payload)
    if response.status_code != 200:
        raise RuntimeError(
            f"Gemini API 错误 {response.status_code}: {response.text[:500]}"
        )

    result = response.json()

    # 解析响应，提取图像
    candidates = result.get("candidates", [])
    if not candidates:
        raise RuntimeError("Gemini 未返回任何候选结果")

    image_data = None
    for candidate in candidates:
        for part in candidate.get("content", {}).get("parts", []):
            if "inline_data" in part:
                image_data = base64.b64decode(part["inline_data"]["data"])
                break
        if image_data:
            break

    if not image_data:
        # 尝试从其他字段获取
        raise RuntimeError(
            f"未在响应中找到图像数据。响应预览: {json.dumps(result, ensure_ascii=False)[:500]}"
        )

    # 保存图像
    ensure_dir(output_path.parent)
    with open(output_path, "wb") as f:
        f.write(image_data)

    log_progress(f"图像已保存: {output_path}")

    return {
        "success": True,
        "output": str(output_path),
        "backend": "gemini",
        "size": size,
        "prompt": prompt,
        "bytes": len(image_data),
    }


# ---------------------------------------------------------------------------
# 图像生成 - 302AI 备用后端
# ---------------------------------------------------------------------------

def generate_image_302ai(
    prompt: str,
    output_path: Path,
    size: str = "1024x1024",
    reference_path: Optional[Path] = None,
    ref_strength: float = 0.7,
    seed: Optional[int] = None,
    model: str = "grok-3-image",
) -> dict[str, Any]:
    """
    使用 302AI 代理生成图像（备用后端）。

    Args:
        prompt: 文本提示词
        output_path: 输出文件路径
        size: 图像尺寸
        reference_path: 参考图路径
        ref_strength: 参考强度
        seed: 随机种子
        model: 模型名称

    Returns:
        生成结果字典
    """
    api_key = get_302ai_api_key()
    if not api_key:
        raise RuntimeError("未设置 THREE_ZERO_TWO_AI_KEY 环境变量")

    log_progress(f"使用 302AI ({model}) 生成图像: {size}")

    url = f"{THREE_ZERO_TWO_API_BASE}/images/generations"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "size": size,
        "n": 1,
    }

    if seed is not None:
        payload["seed"] = seed

    if reference_path and reference_path.exists():
        with open(reference_path, "rb") as f:
            img_data = base64.b64encode(f.read()).decode("utf-8")
        payload["image"] = f"data:image/png;base64,{img_data}"
        payload["strength"] = ref_strength
        log_progress(f"图生图模式，参考强度: {ref_strength}")

    response = _post(url, headers=headers, json=payload)
    if response.status_code != 200:
        raise RuntimeError(
            f"302AI API 错误 {response.status_code}: {response.text[:500]}"
        )

    result = response.json()
    image_data = None

    # 尝试多种响应格式
    if "data" in result and len(result["data"]) > 0:
        item = result["data"][0]
        if "b64_json" in item:
            image_data = base64.b64decode(item["b64_json"])
        elif "url" in item:
            # 下载 URL
            img_resp = _get(item["url"])
            image_data = img_resp.content

    if not image_data:
        raise RuntimeError(
            f"未在响应中找到图像数据。响应预览: {json.dumps(result, ensure_ascii=False)[:500]}"
        )

    ensure_dir(output_path.parent)
    with open(output_path, "wb") as f:
        f.write(image_data)

    log_progress(f"图像已保存: {output_path}")

    return {
        "success": True,
        "output": str(output_path),
        "backend": "302ai",
        "model": model,
        "size": size,
        "prompt": prompt,
        "bytes": len(image_data),
    }


# ---------------------------------------------------------------------------
# 图像生成 - 统一入口
# ---------------------------------------------------------------------------

def generate_image(
    prompt: str,
    output_path: Path,
    model: str = "auto",
    size: str = "1024x1024",
    reference_path: Optional[Path] = None,
    ref_strength: float = 0.7,
    seed: Optional[int] = None,
    budget: Optional[BudgetManager] = None,
) -> dict[str, Any]:
    """
    生成图像的统一入口，自动选择可用后端。

    后端选择优先级:
    1. model="gemini" → 仅用 Gemini
    2. model="grok" / "302ai" → 仅用 302AI
    3. model="auto" → 按可用度自动选择（优先 Gemini）

    Args:
        prompt: 提示词
        output_path: 输出路径
        model: 后端模型选择
        size: 图像尺寸
        reference_path: 参考图路径
        ref_strength: 参考强度
        seed: 随机种子
        budget: 预算管理器实例

    Returns:
        生成结果
    """
    # 预估成本
    estimated_cost = COST_ESTIMATES["image_gemini"]

    # 预算检查
    if budget and not budget.check_and_reserve(estimated_cost, "image"):
        raise RuntimeError(f"预算不足，需要约 {estimated_cost} 积分")

    backends = []
    if model == "gemini":
        backends = [("gemini", generate_image_gemini)]
    elif model in ("grok", "302ai"):
        backends = [("302ai", generate_image_302ai)]
    else:  # auto
        # 优先 Gemini，302AI 作为备用
        if get_gemini_api_key():
            backends.append(("gemini", generate_image_gemini))
        if get_302ai_api_key():
            backends.append(("302ai", generate_image_302ai))

    if not backends:
        raise RuntimeError(
            "没有可用的图像生成后端。请设置 GOOGLE_API_KEY 或 THREE_ZERO_TWO_AI_KEY 环境变量。"
        )

    last_error = None
    for backend_name, backend_func in backends:
        try:
            log_progress(f"尝试后端: {backend_name}")
            result = backend_func(
                prompt=prompt,
                output_path=output_path,
                size=size,
                reference_path=reference_path,
                ref_strength=ref_strength,
                seed=seed,
            )
            # 记录实际花费
            if budget:
                actual_cost = COST_ESTIMATES.get(f"image_{backend_name}", estimated_cost)
                budget.record_spend("image", actual_cost, f"{backend_name}: {prompt[:50]}...")
            return result
        except Exception as e:
            last_error = e
            log_warning(f"后端 {backend_name} 失败: {e}")
            if len(backends) > 1:
                log_progress("尝试下一个可用后端...")

    # 所有后端都失败
    raise RuntimeError(f"所有图像生成后端均失败: {last_error}")


# ---------------------------------------------------------------------------
# 视频生成
# ---------------------------------------------------------------------------

def generate_video(
    prompt: str,
    output_path: Path,
    reference_path: Optional[Path] = None,
    duration: int = 2,
    fps: int = 12,
    size: str = "768x768",
    budget: Optional[BudgetManager] = None,
) -> dict[str, Any]:
    """
    生成视频（当前通过 302AI 代理调用视频生成模型）。

    Args:
        prompt: 动作描述
        output_path: 输出视频路径
        reference_path: 首帧参考图
        duration: 视频时长（秒）
        fps: 帧率
        size: 视频尺寸
        budget: 预算管理器

    Returns:
        生成结果
    """
    estimated_cost = COST_ESTIMATES["video"]
    if budget and not budget.check_and_reserve(estimated_cost, "video"):
        raise RuntimeError(f"预算不足，需要约 {estimated_cost} 积分")

    api_key = get_302ai_api_key()
    if not api_key:
        raise RuntimeError(
            "视频生成需要 THREE_ZERO_TWO_AI_KEY 环境变量。"
            "当前环境暂不支持视频生成，请配置 API 密钥后重试。"
        )

    log_progress(f"生成视频: {duration}s @ {fps}fps, 尺寸 {size}")

    # 302AI 视频生成接口（根据实际 API 调整）
    url = f"{THREE_ZERO_TWO_API_BASE}/videos/generations"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload: dict[str, Any] = {
        "model": "kling-v1",  # 可根据实际支持的模型调整
        "prompt": prompt,
        "duration": duration,
        "fps": fps,
        "size": size,
    }

    if reference_path and reference_path.exists():
        with open(reference_path, "rb") as f:
            img_data = base64.b64encode(f.read()).decode("utf-8")
        payload["first_frame_image"] = f"data:image/png;base64,{img_data}"
        log_progress("使用首帧参考图模式")

    try:
        response = _post(url, headers=headers, json=payload)
        if response.status_code != 200:
            raise RuntimeError(
                f"视频生成 API 错误 {response.status_code}: {response.text[:500]}"
            )

        result = response.json()
        task_id = result.get("id") or result.get("task_id")
        if not task_id:
            raise RuntimeError(f"未获取到任务 ID: {json.dumps(result, ensure_ascii=False)[:300]}")

        log_progress(f"视频任务已提交，任务 ID: {task_id}")

        # 轮询等待完成
        video_data = _poll_302ai_video_task(task_id, api_key)

        ensure_dir(output_path.parent)
        with open(output_path, "wb") as f:
            f.write(video_data)

        log_progress(f"视频已保存: {output_path}")

        if budget:
            budget.record_spend("video", estimated_cost, prompt[:50])

        return {
            "success": True,
            "output": str(output_path),
            "backend": "302ai",
            "task_id": task_id,
            "duration": duration,
            "fps": fps,
            "size": size,
            "bytes": len(video_data),
        }

    except Exception as e:
        # 优雅降级：如果 API 不支持，给出清晰错误
        if "not found" in str(e).lower() or "404" in str(e):
            raise RuntimeError(
                "视频生成 API 暂不可用。"
                "请确认 THREE_ZERO_TWO_AI_KEY 对应的账户已开通视频生成权限。"
                f"原始错误: {e}"
            ) from e
        raise


def _poll_302ai_video_task(task_id: str, api_key: str) -> bytes:
    """
    轮询 302AI 视频生成任务状态，直到完成或超时。

    Args:
        task_id: 任务 ID
        api_key: API 密钥

    Returns:
        视频二进制数据
    """
    url = f"{THREE_ZERO_TWO_API_BASE}/videos/generations/{task_id}"
    headers = {"Authorization": f"Bearer {api_key}"}

    elapsed = 0
    while elapsed < TRIPO_POLL_TIMEOUT:
        response = _get(url, headers=headers)
        result = response.json()

        status = result.get("status", "")
        log_progress(f"视频生成状态: {status} ({elapsed}s)")

        if status in ("succeeded", "completed", "success"):
            # 下载视频
            video_url = result.get("output") or result.get("video_url") or ""
            if not video_url and "data" in result:
                video_url = result["data"].get("video_url", "")
            if video_url:
                video_resp = _get(video_url)
                return video_resp.content
            # 可能直接返回 base64
            if "b64_json" in result:
                return base64.b64decode(result["b64_json"])
            raise RuntimeError(f"任务完成但未找到视频 URL: {json.dumps(result, ensure_ascii=False)[:300]}")

        elif status in ("failed", "error"):
            error_msg = result.get("error", "未知错误")
            raise RuntimeError(f"视频生成失败: {error_msg}")

        time.sleep(TRIPO_POLL_INTERVAL)
        elapsed += TRIPO_POLL_INTERVAL

    raise RuntimeError(f"视频生成超时（{TRIPO_POLL_TIMEOUT}s）")


# ---------------------------------------------------------------------------
# Tripo3D 通用函数
# ---------------------------------------------------------------------------

def _tripo_headers() -> dict[str, str]:
    """构造 Tripo3D 请求头。"""
    api_key = get_tripo_api_key()
    if not api_key:
        raise RuntimeError(
            "未设置 TRIPO_API_KEY 环境变量，无法使用 Tripo3D 3D 生成功能。"
        )
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }


def _tripo_create_task(endpoint: str, payload: dict[str, Any]) -> str:
    """
    创建 Tripo3D 任务。

    Args:
        endpoint: API 端点路径（如 "/open/model"）
        payload: 请求体

    Returns:
        任务 ID
    """
    url = f"{TRIPO_API_BASE}{endpoint}"
    response = _post(url, headers=_tripo_headers(), json=payload)

    if response.status_code != 200:
        raise RuntimeError(
            f"Tripo3D API 错误 {response.status_code}: {response.text[:500]}"
        )

    result = response.json()
    # Tripo 响应格式: {"code": 0, "data": {"task_id": "..."}}
    if result.get("code") != 0:
        raise RuntimeError(
            f"Tripo3D 任务创建失败: code={result.get('code')}, "
            f"msg={result.get('message', '未知错误')}"
        )

    task_id = result.get("data", {}).get("task_id")
    if not task_id:
        raise RuntimeError(f"未获取到任务 ID: {json.dumps(result, ensure_ascii=False)[:300]}")

    return task_id


def _tripo_poll_task(task_id: str, action_desc: str = "任务") -> dict[str, Any]:
    """
    轮询 Tripo3D 任务状态，直到完成或超时。

    Args:
        task_id: 任务 ID
        action_desc: 任务描述（用于日志）

    Returns:
        任务结果 data 字段
    """
    url = f"{TRIPO_API_BASE}/open/task/{task_id}"
    elapsed = 0

    while elapsed < TRIPO_POLL_TIMEOUT:
        response = _get(url, headers=_tripo_headers())
        result = response.json()

        if result.get("code") != 0:
            raise RuntimeError(
                f"Tripo3D 查询失败: code={result.get('code')}, "
                f"msg={result.get('message', '未知错误')}"
            )

        data = result.get("data", {})
        status = data.get("status", "")
        progress = data.get("progress", 0)

        log_progress(f"{action_desc}状态: {status}, 进度: {progress}% ({elapsed}s)")

        if status == "success":
            return data
        elif status == "failed":
            error_msg = data.get("error_message", "未知错误")
            raise RuntimeError(f"{action_desc}失败: {error_msg}")
        elif status in ("queued", "running", "processing"):
            pass  # 继续等待
        else:
            log_warning(f"未知任务状态: {status}")

        time.sleep(TRIPO_POLL_INTERVAL)
        elapsed += TRIPO_POLL_INTERVAL

    raise RuntimeError(
        f"{action_desc}超时（{TRIPO_POLL_TIMEOUT}s），任务 ID: {task_id}。"
        f"可使用 'resume --task-id {task_id}' 继续查询。"
    )


def _tripo_download_model(data: dict[str, Any], output_path: Path) -> int:
    """
    从 Tripo3D 任务结果中下载 GLB 模型。

    Args:
        data: 任务结果 data 字段
        output_path: 输出文件路径

    Returns:
        文件大小（字节）
    """
    model_url = data.get("output", {}).get("model") or data.get("model_url", "")
    if not model_url:
        # 尝试从其他字段获取
        output = data.get("output", {})
        for key in ("model", "glb", "url"):
            if key in output:
                model_url = output[key]
                break

    if not model_url:
        raise RuntimeError(
            f"未找到模型下载链接。结果预览: {json.dumps(data, ensure_ascii=False)[:500]}"
        )

    log_progress(f"下载模型: {model_url[:80]}...")
    response = _get(model_url)
    if response.status_code != 200:
        raise RuntimeError(f"模型下载失败: HTTP {response.status_code}")

    ensure_dir(output_path.parent)
    with open(output_path, "wb") as f:
        f.write(response.content)

    log_progress(f"模型已保存: {output_path} ({len(response.content)} bytes)")
    return len(response.content)


# ---------------------------------------------------------------------------
# 3D 模型生成（图生 3D）
# ---------------------------------------------------------------------------

def generate_glb(
    image_path: Path,
    output_path: Path,
    back_image_path: Optional[Path] = None,
    side_image_path: Optional[Path] = None,
    quality: str = "standard",
    budget: Optional[BudgetManager] = None,
) -> dict[str, Any]:
    """
    从 2D 图像生成 3D GLB 模型（使用 Tripo3D）。

    Args:
        image_path: 输入参考图路径（正面图）
        output_path: 输出 GLB 路径
        back_image_path: 背面参考图（可选）
        side_image_path: 侧面参考图（可选）
        quality: 生成质量（standard / high）
        budget: 预算管理器

    Returns:
        生成结果
    """
    estimated_cost = COST_ESTIMATES["glb"]
    if budget and not budget.check_and_reserve(estimated_cost, "glb"):
        raise RuntimeError(f"预算不足，需要约 {estimated_cost} 积分")

    if not image_path.exists():
        raise FileNotFoundError(f"输入图片不存在: {image_path}")

    log_progress(f"生成 3D 模型（{quality}），输入: {image_path.name}")

    # 读取并编码图片
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")

    payload: dict[str, Any] = {
        "type": "image_to_model",
        "file": {
            "type": "image/png",
            "data": image_data,
        },
        "quality": quality,
        "texture": True,
        "pbr": True,
    }

    # 多视图支持
    if back_image_path and back_image_path.exists():
        with open(back_image_path, "rb") as f:
            back_data = base64.b64encode(f.read()).decode("utf-8")
        payload["back_file"] = {
            "type": "image/png",
            "data": back_data,
        }
        log_progress("使用背面参考图")

    if side_image_path and side_image_path.exists():
        with open(side_image_path, "rb") as f:
            side_data = base64.b64encode(f.read()).decode("utf-8")
        payload["side_file"] = {
            "type": "image/png",
            "data": side_data,
        }
        log_progress("使用侧面参考图")

    # 创建任务
    task_id = _tripo_create_task("/open/model", payload)
    log_progress(f"3D 生成任务已提交，任务 ID: {task_id}")

    # 轮询等待
    result_data = _tripo_poll_task(task_id, "3D 模型生成")

    # 下载模型
    file_size = _tripo_download_model(result_data, output_path)

    if budget:
        budget.record_spend("glb", estimated_cost, f"{image_path.name} -> {output_path.name}")

    return {
        "success": True,
        "output": str(output_path),
        "task_id": task_id,
        "backend": "tripo3d",
        "quality": quality,
        "bytes": file_size,
    }


# ---------------------------------------------------------------------------
# 骨骼绑定
# ---------------------------------------------------------------------------

def rig_model(
    model_path: Path,
    output_path: Path,
    rig_type: str = "humanoid",
    budget: Optional[BudgetManager] = None,
) -> dict[str, Any]:
    """
    为 3D 模型添加骨骼绑定（使用 Tripo3D）。

    Args:
        model_path: 输入模型路径（GLB）
        output_path: 输出绑定后模型路径
        rig_type: 绑定类型（humanoid / quadruped / generic）
        budget: 预算管理器

    Returns:
        绑定结果
    """
    estimated_cost = COST_ESTIMATES["rig"]
    if budget and not budget.check_and_reserve(estimated_cost, "rig"):
        raise RuntimeError(f"预算不足，需要约 {estimated_cost} 积分")

    if not model_path.exists():
        raise FileNotFoundError(f"输入模型不存在: {model_path}")

    log_progress(f"骨骼绑定（{rig_type}），输入: {model_path.name}")

    # 读取模型文件
    with open(model_path, "rb") as f:
        model_data = base64.b64encode(f.read()).decode("utf-8")

    payload = {
        "type": "rig",
        "file": {
            "type": "model/gltf-binary",
            "data": model_data,
        },
        "rig_type": rig_type,
    }

    task_id = _tripo_create_task("/open/animate", payload)
    log_progress(f"骨骼绑定任务已提交，任务 ID: {task_id}")

    result_data = _tripo_poll_task(task_id, "骨骼绑定")
    file_size = _tripo_download_model(result_data, output_path)

    if budget:
        budget.record_spend("rig", estimated_cost, f"{model_path.name} ({rig_type})")

    return {
        "success": True,
        "output": str(output_path),
        "task_id": task_id,
        "backend": "tripo3d",
        "rig_type": rig_type,
        "bytes": file_size,
    }


# ---------------------------------------------------------------------------
# 动作重定向
# ---------------------------------------------------------------------------

def retarget_animation(
    model_path: Path,
    animation_path: Path,
    output_path: Path,
    budget: Optional[BudgetManager] = None,
) -> dict[str, Any]:
    """
    将动画重定向到已绑定骨骼的角色模型上（使用 Tripo3D）。

    Args:
        model_path: 绑定好的角色模型（GLB）
        animation_path: 源动画文件（GLB / FBX）
        output_path: 输出动画模型路径
        budget: 预算管理器

    Returns:
        重定向结果
    """
    estimated_cost = COST_ESTIMATES["retarget"]
    if budget and not budget.check_and_reserve(estimated_cost, "retarget"):
        raise RuntimeError(f"预算不足，需要约 {estimated_cost} 积分")

    if not model_path.exists():
        raise FileNotFoundError(f"角色模型不存在: {model_path}")
    if not animation_path.exists():
        raise FileNotFoundError(f"动画文件不存在: {animation_path}")

    log_progress(
        f"动作重定向: 角色={model_path.name}, 动画={animation_path.name}"
    )

    # 读取模型和动画
    with open(model_path, "rb") as f:
        model_data = base64.b64encode(f.read()).decode("utf-8")
    with open(animation_path, "rb") as f:
        anim_data = base64.b64encode(f.read()).decode("utf-8")

    payload = {
        "type": "retarget",
        "character_file": {
            "type": "model/gltf-binary",
            "data": model_data,
        },
        "animation_file": {
            "type": "model/gltf-binary",
            "data": anim_data,
        },
    }

    task_id = _tripo_create_task("/open/animate", payload)
    log_progress(f"动作重定向任务已提交，任务 ID: {task_id}")

    result_data = _tripo_poll_task(task_id, "动作重定向")
    file_size = _tripo_download_model(result_data, output_path)

    if budget:
        budget.record_spend(
            "retarget", estimated_cost,
            f"{model_path.name} + {animation_path.name}"
        )

    return {
        "success": True,
        "output": str(output_path),
        "task_id": task_id,
        "backend": "tripo3d",
        "bytes": file_size,
    }


# ---------------------------------------------------------------------------
# 断点续传（恢复任务）
# ---------------------------------------------------------------------------

def resume_task(
    task_id: str,
    output_path: Path,
    action_type: str = "auto",
) -> dict[str, Any]:
    """
    恢复（查询）之前的 Tripo3D 任务状态并下载结果。

    Args:
        task_id: 任务 ID
        output_path: 输出文件路径
        action_type: 操作类型（auto / glb / rig / retarget）

    Returns:
        任务结果
    """
    log_progress(f"恢复任务: {task_id}")

    result_data = _tripo_poll_task(task_id, f"任务 {task_id}")
    file_size = _tripo_download_model(result_data, output_path)

    return {
        "success": True,
        "output": str(output_path),
        "task_id": task_id,
        "status": "success",
        "bytes": file_size,
    }


# ---------------------------------------------------------------------------
# 命令行参数解析
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    """
    构建命令行参数解析器。

    Returns:
        配置好的 ArgumentParser
    """
    parser = argparse.ArgumentParser(
        prog="asset_gen",
        description="Godogen 资产生成工具 - 支持 2D图像/视频/3D模型生成",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s image -p "一个卡通角色" -o character.png
  %(prog)s glb -i character.png -o character.glb
  %(prog)s rig -m character.glb -o character_rigged.glb -t humanoid
  %(prog)s budget
  %(prog)s set_budget --amount 500
        """,
    )

    parser.add_argument(
        "--budget-file",
        type=Path,
        default=DEFAULT_BUDGET_FILE,
        help=f"预算文件路径（默认: {DEFAULT_BUDGET_FILE}）",
    )

    subparsers = parser.add_subparsers(dest="command", help="可用子命令")

    # ---- image 子命令 ----
    img_parser = subparsers.add_parser("image", help="生成 PNG 图像")
    img_parser.add_argument("--prompt", "-p", required=True, help="文本提示词")
    img_parser.add_argument("--output", "-o", type=Path, required=True, help="输出文件路径")
    img_parser.add_argument(
        "--model", "-m",
        default="auto",
        choices=["auto", "gemini", "grok", "302ai"],
        help="后端模型（默认: auto，自动选择可用后端）",
    )
    img_parser.add_argument("--size", "-s", default="1024x1024", help="图像尺寸 WxH（默认: 1024x1024）")
    img_parser.add_argument("--reference", "-r", type=Path, default=None, help="参考图路径（图生图）")
    img_parser.add_argument("--ref-strength", type=float, default=0.7, help="参考强度 0.0~1.0（默认: 0.7）")
    img_parser.add_argument("--count", "-n", type=int, default=1, help="生成数量（默认: 1）")
    img_parser.add_argument("--seed", type=int, default=None, help="随机种子（可复现）")

    # ---- video 子命令 ----
    vid_parser = subparsers.add_parser("video", help="生成视频/动画")
    vid_parser.add_argument("--prompt", "-p", required=True, help="动作描述提示词")
    vid_parser.add_argument("--output", "-o", type=Path, required=True, help="输出视频路径")
    vid_parser.add_argument("--reference", "-r", type=Path, default=None, help="首帧参考图")
    vid_parser.add_argument("--duration", type=int, default=2, help="视频时长秒（默认: 2）")
    vid_parser.add_argument("--fps", type=int, default=12, help="帧率（默认: 12）")
    vid_parser.add_argument("--size", default="768x768", help="视频尺寸 WxH（默认: 768x768）")

    # ---- glb 子命令 ----
    glb_parser = subparsers.add_parser("glb", help="图片转 3D GLB 模型（Tripo3D）")
    glb_parser.add_argument("--image", "-i", type=Path, required=True, help="输入参考图路径")
    glb_parser.add_argument("--output", "-o", type=Path, required=True, help="输出 GLB 路径")
    glb_parser.add_argument("--back-image", type=Path, default=None, help="背面参考图（可选）")
    glb_parser.add_argument("--side-image", type=Path, default=None, help="侧面参考图（可选）")
    glb_parser.add_argument(
        "--quality", "-q",
        default="standard",
        choices=["standard", "high"],
        help="生成质量（默认: standard）",
    )

    # ---- rig 子命令 ----
    rig_parser = subparsers.add_parser("rig", help="3D 模型骨骼绑定（Tripo3D）")
    rig_parser.add_argument("--model", "-m", type=Path, required=True, help="输入模型路径（GLB）")
    rig_parser.add_argument("--output", "-o", type=Path, required=True, help="输出绑定后模型路径")
    rig_parser.add_argument(
        "--type", "-t",
        dest="rig_type",
        default="humanoid",
        choices=["humanoid", "quadruped", "generic"],
        help="绑定类型（默认: humanoid）",
    )

    # ---- retarget 子命令 ----
    ret_parser = subparsers.add_parser("retarget", help="动作重定向（Tripo3D）")
    ret_parser.add_argument("--model", "-m", type=Path, required=True, help="绑定好的角色模型")
    ret_parser.add_argument("--animation", "-a", type=Path, required=True, help="源动画文件")
    ret_parser.add_argument("--output", "-o", type=Path, required=True, help="输出动画模型路径")

    # ---- resume 子命令 ----
    res_parser = subparsers.add_parser("resume", help="恢复超时的 Tripo3D 任务")
    res_parser.add_argument("--task-id", required=True, help="之前生成任务的 ID")
    res_parser.add_argument("--output", "-o", type=Path, required=True, help="输出文件路径")
    res_parser.add_argument(
        "--action-type",
        default="auto",
        choices=["auto", "glb", "rig", "retarget"],
        help="任务类型（默认: auto）",
    )

    # ---- set_budget 子命令 ----
    budget_parser = subparsers.add_parser("set_budget", help="设置预算上限")
    budget_parser.add_argument("--amount", type=float, required=True, help="预算金额（积分）")

    # ---- budget 子命令 ----
    subparsers.add_parser("budget", help="查看当前预算状态")

    return parser


# ---------------------------------------------------------------------------
# 主函数
# ---------------------------------------------------------------------------

def main() -> None:
    """主入口函数。"""
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # 初始化预算管理器
    budget = BudgetManager(args.budget_file)

    try:
        # ---- image ----
        if args.command == "image":
            if args.count > 1:
                # 批量生成
                results = []
                base_path = args.output
                stem = base_path.stem
                suffix = base_path.suffix
                for i in range(args.count):
                    # 为每个文件添加序号
                    if args.count > 1:
                        numbered_path = base_path.with_name(f"{stem}_{i+1:02d}{suffix}")
                    else:
                        numbered_path = base_path
                    result = generate_image(
                        prompt=args.prompt,
                        output_path=numbered_path,
                        model=args.model,
                        size=args.size,
                        reference_path=args.reference,
                        ref_strength=args.ref_strength,
                        seed=args.seed + i if args.seed is not None else None,
                        budget=budget,
                    )
                    results.append(result)
                output_json({
                    "success": True,
                    "count": len(results),
                    "results": results,
                })
            else:
                result = generate_image(
                    prompt=args.prompt,
                    output_path=args.output,
                    model=args.model,
                    size=args.size,
                    reference_path=args.reference,
                    ref_strength=args.ref_strength,
                    seed=args.seed,
                    budget=budget,
                )
                output_json(result)

        # ---- video ----
        elif args.command == "video":
            result = generate_video(
                prompt=args.prompt,
                output_path=args.output,
                reference_path=args.reference,
                duration=args.duration,
                fps=args.fps,
                size=args.size,
                budget=budget,
            )
            output_json(result)

        # ---- glb ----
        elif args.command == "glb":
            result = generate_glb(
                image_path=args.image,
                output_path=args.output,
                back_image_path=args.back_image,
                side_image_path=args.side_image,
                quality=args.quality,
                budget=budget,
            )
            output_json(result)

        # ---- rig ----
        elif args.command == "rig":
            result = rig_model(
                model_path=args.model,
                output_path=args.output,
                rig_type=args.rig_type,
                budget=budget,
            )
            output_json(result)

        # ---- retarget ----
        elif args.command == "retarget":
            result = retarget_animation(
                model_path=args.model,
                animation_path=args.animation,
                output_path=args.output,
                budget=budget,
            )
            output_json(result)

        # ---- resume ----
        elif args.command == "resume":
            result = resume_task(
                task_id=args.task_id,
                output_path=args.output,
                action_type=args.action_type,
            )
            output_json(result)

        # ---- set_budget ----
        elif args.command == "set_budget":
            budget.set_budget(args.amount)
            output_json({
                "success": True,
                "budget": budget.get_status(),
            })

        # ---- budget ----
        elif args.command == "budget":
            output_json({
                "success": True,
                "budget": budget.get_status(),
            })

    except FileNotFoundError as e:
        output_error(str(e), code="file_not_found")
    except RuntimeError as e:
        output_error(str(e), code="runtime_error")
    except requests.RequestException as e:
        output_error(f"网络请求错误: {e}", code="network_error")
    except KeyboardInterrupt:
        output_error("用户中断操作", code="user_interrupt")
    except Exception as e:
        output_error(f"未知错误: {e}", code="unknown_error", details={"type": type(e).__name__})


if __name__ == "__main__":
    main()
