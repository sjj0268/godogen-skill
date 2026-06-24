# 截图/视频捕获

Godot 项目的截图和视频捕获。硬件 Vulkan 提供正确的渲染性能（阴影、SSR、SSAO、辉光），是视频捕获的必要条件。没有硬件 GPU 时，截图仍可通过软件 Vulkan（`llvmpipe`/`lavapipe`）工作，但应跳过视频捕获。

示例命令中，`{task}` 是中间捕获运行的短标识名。

工作目录为 Godot 项目根目录。

## 默认捕获形式

- 使用 `test/` 目录下专门的 `SceneTree` 脚本进行自动化捕获。不要让游戏玩法脚本依赖仅用于捕获的状态。
- 设置完成后，始终通过 `.capture/run_godot` 调用 `godot`，以便自动选择正确的渲染器和 `xvfb-run` 包装。
- 最终证明先捕获 PNG 序列，再用 `ffmpeg` 编码 `video.mp4`。
- 使用 `--fixed-fps` 使运动确定，帧时序与编码视频一致。
- 用 `screenshots/.gdignore` 将 `screenshots/` 排除在 Godot 导入范围之外。

## 设置（每会话运行一次）

检测平台以及 Vulkan 是否暴露硬件 GPU。写入 `.capture/run_godot` —— 一个兼容 `timeout` 的持久包装脚本。

```bash
set -e
mkdir -p .capture
touch .capture/.gdignore

PLATFORM=$(uname -s)
GPU=none
GPU_KIND=software

# --- Timeout 命令 ---
if command -v timeout &>/dev/null; then
    TIMEOUT_CMD=timeout
elif command -v gtimeout &>/dev/null; then
    TIMEOUT_CMD=gtimeout
else
    cat > .capture/ptimeout << 'PERL'
#!/usr/bin/env perl
use POSIX; my $s=shift; my $p; $SIG{ALRM}=sub{kill 'TERM',$p;exit 124};
alarm $s; die "fork: $!" unless defined($p=fork); exec @ARGV unless $p; waitpid $p,0; exit($?>>8);
PERL
    chmod +x .capture/ptimeout
    TIMEOUT_CMD="$(pwd)/.capture/ptimeout"
fi

# --- GPU 检测 ---
NVIDIA_ICD=/usr/share/vulkan/icd.d/nvidia_icd.json
if [[ "$PLATFORM" == "Darwin" ]]; then
    GPU=metal
    GPU_KIND=hardware
elif command -v vulkaninfo &>/dev/null; then
    if vulkaninfo --summary 2>&1 | grep -Eq "deviceType *= PHYSICAL_DEVICE_TYPE_(DISCRETE_GPU|INTEGRATED_GPU|VIRTUAL_GPU)"; then
        GPU=vulkan
        GPU_KIND=hardware
    fi
fi

# --- 持久 run_godot 包装器 ---
cat > .capture/run_godot << 'WRAPPER'
#!/usr/bin/env bash
set -o pipefail
NVIDIA_ICD=/usr/share/vulkan/icd.d/nvidia_icd.json
NOISE="leaked RID|Leaked instance|ObjectDB instances"
cmd=()

# Linux 没有显示会话 → xvfb
if [[ "$(uname -s)" != "Darwin" && -z "${DISPLAY:-}" && -z "${WAYLAND_DISPLAY:-}" ]]; then
    cmd+=(xvfb-run -a -s '-screen 0 1920x1080x24')
fi

# 渲染器
if [[ "$(uname -s)" == "Darwin" ]]; then
    cmd+=(godot --path . --rendering-method forward_plus)
elif [[ -f "$NVIDIA_ICD" ]]; then
    cmd+=(env "VK_ICD_FILENAMES=$NVIDIA_ICD" godot --path . --rendering-method forward_plus)
elif command -v vulkaninfo &>/dev/null && vulkaninfo --summary 2>&1 | grep -Eq "deviceType *= PHYSICAL_DEVICE_TYPE_(DISCRETE_GPU|INTEGRATED_GPU|VIRTUAL_GPU)"; then
    cmd+=(godot --path . --rendering-method forward_plus)
else
    cmd+=(godot --path . --rendering-driver vulkan)
fi

"${cmd[@]}" "$@" 2>&1 | { grep -v "$NOISE" || true; }
WRAPPER
chmod +x .capture/run_godot

# --- 供后续 bash 调用 source 的环境变量 ---
GPU_AVAILABLE=$([[ "$GPU_KIND" == "hardware" ]] && echo true || echo false)
cat > .capture/env << ENV
GPU_AVAILABLE=$GPU_AVAILABLE
TIMEOUT_CMD=$TIMEOUT_CMD
ENV

mkdir -p screenshots
touch screenshots/.gdignore

echo "=== Capture ready: Platform=$PLATFORM  GPU=$GPU ==="
$GPU_AVAILABLE || echo "WARNING: No GPU — screenshots via lavapipe, video capture skipped"
```

设置完成后：source `.capture/env` 获取 `$GPU_AVAILABLE` 和 `$TIMEOUT_CMD`。所有渲染都使用 `.capture/run_godot` 而不是裸的 `godot`。

## 先截图验证

在录制最终片段之前，先证明一张静态图或短帧序列是正确的：

1. 运行 `$TIMEOUT_CMD 60 .capture/run_godot --headless --import 2>&1`（资产变更后）。
2. 编写一个小型 `test/capture_still.gd` 或 `test/capture_task.gd`，加载场景、放置相机、等待场景稳定，然后几帧后退出。
3. 捕获到 `screenshots/{task}/`。
4. 在添加更长的视频路径之前，直接检查 PNG 文件。

```bash
source .capture/env

OUT=screenshots/{task}
rm -rf "$OUT"
mkdir -p "$OUT"

$TIMEOUT_CMD 60 .capture/run_godot --headless --import 2>&1
$TIMEOUT_CMD 60 .capture/run_godot \
    --write-movie "$OUT/frame.png" \
    --fixed-fps 10 --quit-after 60 \
    --script test/capture_task.gd
```

Godot 会将 `frame.png` 展开为编号图像（如 `frame00000003.png`），并写入配套的 `frame.wav`。将 PNG 序列视为截图输出。

`$TIMEOUT_CMD` 是安全网 —— 正常情况下 `--quit-after` 处理退出。退出码 124 表示超时触发。

### 帧率和时长

`--quit-after {N}` 是帧数。根据场景类型选择：

- **静态场景**（装饰、地形、UI）：`--fixed-fps 1`。调整 `--quit-after` 以获得需要的视角数量（例如相机环绕需要 8 帧）。
- **动态场景**（物理、运动、游戏玩法）：`--fixed-fps 10` 起步。更低的 FPS 会破坏物理 —— `delta` 变得太大，导致穿墙和不稳定行为。典型值：10-30 fps 下 3-10 秒。

## 视频路径

经过验证的视频流程是：先捕获 PNG 帧，再用 `ffmpeg` 转换。需要硬件 GPU —— 软件渲染太慢。如果 `GPU_AVAILABLE` 为 false 则跳过并报告。

原因：

- 坏的帧序列在编码前容易检查。
- `ffmpeg` 比引擎内编码更好地处理 H.264/MP4 封装。

```bash
source .capture/env

if ! $GPU_AVAILABLE; then
    echo "No GPU — skipping video capture"
else
    OUT=screenshots/{task}
    rm -rf "$OUT"
    mkdir -p "$OUT"

    $TIMEOUT_CMD 60 .capture/run_godot \
        --write-movie "$OUT/frame.png" \
        --fixed-fps 30 --quit-after 120 \
        --script test/capture_task.gd

    ffmpeg -y -framerate 30 -pattern_type glob -i "$OUT/frame*.png" \
        -c:v libx264 -pix_fmt yuv420p -preset medium -crf 22 -movflags +faststart \
        "$OUT/capture.mp4"
fi
```

`120` 帧 `30` fps 得到 4 秒片段。仅在短路径工作正常后才增加帧数。

## 最终结果包

最终交付物是 `screenshots/result/{N}/` 下的证明包，其中 `{N}` 是此仓库的下一个整数计数器。

必需内容：

- `video.mp4` —— 编码为精确 30 fps，时长在 15 秒到 30 秒之间。优先 15 秒 / 450 帧；仅当任务需要额外时间证明行为时才使用最多 30 秒 / 900 帧。
- 用于编码该视频的原始 `frameXXX.png` 文件，存储在同一文件夹中

片段必须在整个时长内证明任务：

- 展示实现的行为从头到尾的进展，而不是某一个短暂的瞬间。
- 屏幕内容要有变化。循环播放同一待机姿势、重复相同的相机环绕、或整个窗口只有一帧静态画面的片段证明不了任何东西。
- 没有死时间。开头几秒不错，但随后实体卡住、相机冻结、窗口空白或状态损坏的片段是明确的失败，不是部分通过。

推荐命令形式（30 fps × 15 秒 = 450 帧）：

```bash
source .capture/env

if ! $GPU_AVAILABLE; then
    echo "No GPU — cannot produce final video bundle"
    exit 1
fi

RESULT=screenshots/result/{N}
rm -rf "$RESULT"
mkdir -p "$RESULT"

$TIMEOUT_CMD 60 .capture/run_godot --headless --import 2>&1
$TIMEOUT_CMD 90 .capture/run_godot \
    --write-movie "$RESULT/frame.png" \
    --fixed-fps 30 --quit-after 450 \
    --script test/presentation.gd

ffmpeg -y -framerate 30 -pattern_type glob -i "$RESULT/frame*.png" \
    -c:v libx264 -pix_fmt yuv420p -preset medium -crf 22 -movflags +faststart \
    "$RESULT/video.mp4"
```

仅在确实需要 30 秒片段覆盖时使用 `900` 帧。

编码的 MP4 必须使用与捕获帧序列相同的 fps。如果不一致，产生的运动证明就是不准确的。

## 时间和运动

- 不要让捕获依赖于真实的挂钟帧时间。
- 最终证明使用 `--fixed-fps 30`，使 Godot 每帧恰好推进一个 30 fps 的 tick。
- 在第一帧捕获之前预先放置相机。电影的第一帧可能在 `_process()` 更新之前就渲染了。
- 将自动化捕获输入与键盘输入分开。如果游戏通常期望实时输入，在测试脚本中提供确定性的捕获时控制。

## 验证标准

- `.capture/run_godot --headless --import` 在资产变更后已运行
- 一张截图或短帧序列写出了真实的 `.png` 文件
- 一个最终帧序列写出了多帧不同的画面
- `ffmpeg` 将验证过的帧序列转换为 `video.mp4`

如果帧的哈希值完全相同，不要假设视频路径已经完成。这通常意味着捕获相机、时间步进或脚本输入连接有误。
