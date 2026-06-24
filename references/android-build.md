# Android 构建

> **阶段**: 09 | **前置**: 可运行的 Godot 项目 + 导出模板 | **输出**: Android APK / AAB

## 1. 概述

将 Godot 项目导出为 Android 安装包（APK）或应用包（AAB），以便在 Android 设备上安装和运行。本文档涵盖从环境配置到最终构建的完整流程，以及常见问题的排查方法。

### 构建产物

| 格式 | 说明 | 用途 |
|------|------|------|
| `.apk` | Android 安装包 | 直接安装到设备、测试分发 |
| `.aab` | Android App Bundle | 上传到 Google Play 商店 |
| `debug.apk` | 调试版本 | 开发调试，包含调试符号 |
| `release.apk` | 发布版本 | 正式发布，经过优化和签名 |

---

## 2. 前置条件

### 2.1 Android SDK

Android SDK 是构建 Android 应用的必需工具集。

**TRAE 环境中的 SDK 路径**：
```
/opt/android-sdk/
```

**关键组件**：
```
/opt/android-sdk/
├── build-tools/        # 构建工具（aapt, dx 等）
├── platforms/          # Android 平台版本
│   └── android-34/     # Android 14 (API 34)
├── platform-tools/     # 平台工具（adb, fastboot 等）
└── cmdline-tools/      # 命令行工具（sdkmanager）
```

**环境变量配置**：
```bash
export ANDROID_HOME=/opt/android-sdk
export ANDROID_SDK_ROOT=/opt/android-sdk
export PATH=$PATH:$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin
```

**验证 SDK**：
```bash
# 检查 adb 是否可用
adb version

# 检查已安装的构建工具
sdkmanager --list_installed

# 检查 API 版本
ls /opt/android-sdk/platforms/
```

### 2.2 Godot 导出模板

Godot 需要 Android 导出模板才能构建 APK。

**检查导出模板是否安装**：
```bash
# 查看导出模板目录
ls -la ~/.local/share/godot/export_templates/

# 或通过 Godot 命令行检查
godot --headless --version
```

**安装导出模板**：
```bash
# 方式一：从 Godot 官网下载
# 下载对应版本的 export_templates.tpz

# 方式二：使用 Godot 编辑器下载
# Editor -> Manage Export Templates -> Download

# TRAE 环境中通常已预装，版本号与 Godot 一致
```

**导出模板目录结构**：
```
~/.local/share/godot/export_templates/
└── 4.x.stable/
    ├── android_debug.apk
    ├── android_release.apk
    ├── android_source.zip
    └── ...
```

### 2.3 调试密钥库（Debug Keystore）

调试版本的 APK 需要使用调试密钥库签名。Godot 会自动生成，但也可以手动配置。

**默认调试密钥库位置**：
```
~/.local/share/godot/export_templates/4.x.stable/debug.keystore
```

**密钥库信息**：
- 文件名：`debug.keystore`
- 密钥库密码：`android`
- 密钥别名：`androiddebugkey`
- 密钥密码：`android`

**手动生成调试密钥库**（如果缺失）：
```bash
keytool -keyalg RSA -genkeypair -alias androiddebugkey \
    -keypass android -keystore debug.keystore \
    -storepass android -dname "CN=Android Debug,O=Android,C=US" \
    -validity 9999 -deststoretype pkcs12
```

---

## 3. 构建步骤

### 步骤一：启用纹理压缩

Android 设备使用 GPU 纹理压缩格式以节省内存和提高性能。Godot 4 支持 ETC2 和 ASTC 两种压缩格式。

**在 `project.godot` 中配置**：
```ini
[rendering]

textures/vram_compression/import_etc2_astc=true
```

**说明**：
- **ETC2**：所有 OpenGL ES 3.0 设备都支持，兼容性最好
- **ASTC**：压缩率更高，质量更好，但需要较新的 GPU
- Godot 4 Android 导出默认使用 ETC2，建议同时启用 ASTC 以在支持的设备上获得更好效果

**重新导入纹理**：
```bash
# 更改纹理压缩设置后，需要重新导入所有纹理
# 方式一：在编辑器中点击 "Reimport"
# 方式二：删除 .godot 目录，让 Godot 重新导入
rm -rf /path/to/project/.godot/imported/
```

### 步骤二：创建 export_presets.cfg

导出预设文件定义了构建 Android APK 的所有配置参数。

**文件位置**：项目根目录下的 `export_presets.cfg`

**完整模板**见下文第 4 节。

### 步骤三：构建和导出

**使用命令行导出**：
```bash
# 进入项目目录
cd /data/user/work/godogen-project/

# 导出调试版 APK
godot --headless --export-debug "Android" /data/user/work/build/game_debug.apk

# 导出版本 APK（需要签名配置）
godot --headless --export-release "Android" /data/user/work/build/game_release.apk

# 导出 Android App Bundle (AAB)
godot --headless --export-release "Android" /data/user/work/build/game_release.aab
```

**使用脚本自动化构建**：
```bash
#!/bin/bash
# build_android.sh - Android 构建脚本

set -e

PROJECT_DIR="/data/user/work/godogen-project"
OUTPUT_DIR="/data/user/work/build"
BUILD_TYPE=${1:-debug}  # debug 或 release

# 创建输出目录
mkdir -p "$OUTPUT_DIR"

# 进入项目目录
cd "$PROJECT_DIR"

# 检查 export_presets.cfg 是否存在
if [ ! -f "export_presets.cfg" ]; then
    echo "错误：export_presets.cfg 不存在"
    exit 1
fi

# 构建
if [ "$BUILD_TYPE" = "debug" ]; then
    echo "构建调试版 APK..."
    godot --headless --export-debug "Android" "$OUTPUT_DIR/game_debug.apk"
    echo "构建完成：$OUTPUT_DIR/game_debug.apk"
else
    echo "构建发布版 APK..."
    godot --headless --export-release "Android" "$OUTPUT_DIR/game_release.apk"
    echo "构建完成：$OUTPUT_DIR/game_release.apk"
fi

# 输出文件大小
ls -lh "$OUTPUT_DIR/"*.apk
```

---

## 4. export_presets.cfg 完整模板

以下是适用于 Godot 4.x 的 Android 导出预设完整模板。将其保存为项目根目录下的 `export_presets.cfg`。

```ini
[preset.0]

name="Android"
platform="Android"
runnable=true
dedicated_server=false
custom_features=""
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="build/game.apk"
encryption_include_filters=""
encryption_exclude_filters=""
encrypt_pck=false
encrypt_directory=false

[preset.0.options]

custom_template/debug=""
custom_template/release=""
gradle_build/use_gradle_build=false
gradle_build/gradle_build_directory=""
gradle_build/android_source_template=""
gradle_build/export_format=0
gradle_build/min_sdk=""
gradle_build/target_sdk=""
architectures/armeabi-v7a=true
architectures/arm64-v8a=true
architectures/x86=false
architectures/x86_64=false
version/code=1
version/name="1.0"
package/unique_name="org.godotengine.game"
package/name="游戏名称"
package/signed=true
package/app_category=0
package/retain_data_on_uninstall=false
package/exclude_from_recents=false
package/show_in_android_tv=false
package/show_in_app_library=true
package/show_as_launcher_app=true
launcher_icons/main_192x192=""
launcher_icons/adaptive_foreground_432x432=""
launcher_icons/adaptive_background_432x432=""
launcher_icons/adaptive_monochrome_432x432=""
graphics/opengl_debug=false
xr_features/xr_mode=0
screen/immersive_mode=true
screen/support_small=true
screen/support_normal=true
screen/support_large=true
screen/support_xlarge=true
user_data_backup/allow=false
command_line/extra_args=""
apk_expansion/enable=false
apk_expansion/SALT=""
apk_expansion/public_key=""
permissions/custom_permissions=PackedStringArray()
permissions/access_network_state=false
permissions/internet=false
permissions/vibrate=false
permissions/wake_lock=false
permissions/external_storage=false
permissions/write_external_storage=false
permissions/read_external_storage=false
permissions/camera=false
permissions/record_audio=false
permissions/fine_location=false
permissions/coarse_location=false
```

### 关键配置说明

| 配置项 | 说明 | 推荐值 |
|--------|------|--------|
| `architectures/armeabi-v7a` | 32 位 ARM 架构 | `true`（兼容旧设备） |
| `architectures/arm64-v8a` | 64 位 ARM 架构 | `true`（主流设备） |
| `version/code` | 版本号（整数，每次发布递增） | `1` |
| `version/name` | 版本名称（显示给用户） | `"1.0"` |
| `package/unique_name` | 包名（唯一标识） | `"com.yourcompany.gamename"` |
| `package/name` | 应用显示名称 | `"游戏名称"` |
| `package/signed` | 是否签名 | `true` |
| `screen/immersive_mode` | 沉浸模式（隐藏状态栏） | `true` |
| `permissions/internet` | 网络权限 | 根据需要设置 |

### 发布版签名配置

如需构建发布版 APK，需添加以下签名配置：

```ini
[preset.0.options]

# ... 其他配置 ...

keystore/debug=""
keystore/debug_user=""
keystore/debug_password=""
keystore/release="release.keystore"
keystore/release_user="your_alias"
keystore/release_password="your_password"
```

---

## 5. 常见问题

### 5.1 空白配置错误（缺少 vram_compression）

**错误现象**：
```
ERROR: Cannot export Android project: no VRAM texture compression mode selected.
       Go to Project > Project Settings > Rendering > Textures > VRAM Compression
       and enable ETC2 or ASTC compression.
```

**原因**：
Android 导出要求启用 VRAM 纹理压缩（ETC2 或 ASTC），否则无法构建。

**解决方案**：

在 `project.godot` 中添加以下配置：
```ini
[rendering]

textures/vram_compression/import_etc2_astc=true
```

修改后需要重新导入纹理资源：
```bash
# 删除已导入的纹理缓存，让 Godot 重新导入
rm -rf /data/user/work/godogen-project/.godot/imported/

# 重新运行导出
godot --headless --export-debug "Android" /data/user/work/build/game.apk
```

### 5.2 密钥库错误

**错误现象**：
```
ERROR: Could not sign the APK.
       Make sure the debug keystore exists and the password is correct.
```

**原因**：
- 调试密钥库文件缺失
- 密钥库路径配置错误
- 密码或别名不正确

**解决方案**：

```bash
# 1. 检查默认调试密钥库是否存在
ls -la ~/.local/share/godot/export_templates/*/debug.keystore

# 2. 如果不存在，手动生成
keytool -keyalg RSA -genkeypair -alias androiddebugkey \
    -keypass android -keystore ~/.local/share/godot/export_templates/4.x.stable/debug.keystore \
    -storepass android -dname "CN=Android Debug,O=Android,C=US" \
    -validity 9999 -deststoretype pkcs12

# 3. 验证密钥库
keytool -list -keystore ~/.local/share/godot/export_templates/4.x.stable/debug.keystore \
    -storepass android
```

### 5.3 无法连接 ADB Daemon

**错误现象**：
```
* daemon not running; starting now at tcp:5037
* failed to start daemon
error: cannot connect to daemon
```

**原因**：
- ADB 服务未启动
- 端口 5037 被占用
- 权限不足

**解决方案**：

```bash
# 1. 杀掉已有的 adb 进程
adb kill-server

# 2. 重新启动 adb 服务
adb start-server

# 3. 检查是否成功启动
adb devices

# 4. 如果端口被占用，查找并结束占用进程
lsof -i :5037
kill -9 <PID>

# 5. 在 TRAE 容器环境中，可能需要使用 root 权限
sudo adb kill-server
sudo adb start-server
```

### 5.4 设备上缺少程序集（Missing Assembly）

**错误现象**：
```
ERROR: Could not load assembly 'GameAssembly'.
       The project may not have been built correctly.
```

**原因**：
- 导出时未正确包含 GDScript 编译后的字节码
- 导出路径或配置错误
- 项目中存在编译错误的脚本

**解决方案**：

```bash
# 1. 先检查项目是否能正常运行
godot --headless --check-only

# 2. 检查是否有脚本编译错误
# 查看控制台输出中的 ERROR 和 WARNING

# 3. 确认 export_presets.cfg 中的 export_filter 设置
# 应设置为 "all_resources"（包含所有资源）

# 4. 清理构建缓存后重新导出
rm -rf .godot/
godot --headless --export-debug "Android" build/game.apk

# 5. 检查 APK 内容（确认资源已打包）
unzip -l build/game.apk | grep .godot
```

### 5.5 安装失败（INSTALL_FAILED_UPDATE_INCOMPATIBLE）

**错误现象**：
```
Failure [INSTALL_FAILED_UPDATE_INCOMPATIBLE: Package ... signatures do not match previously installed version]
```

**原因**：
设备上已安装的应用使用了不同的签名密钥（如之前用发布版签名安装，现在安装调试版）。

**解决方案**：
```bash
# 卸载设备上已有的应用
adb uninstall org.godotengine.game

# 重新安装
adb install game_debug.apk
```

### 5.6 应用启动后黑屏

**错误现象**：APK 安装成功，但启动后只有黑屏，无任何内容。

**可能原因与解决方案**：

| 原因 | 排查方法 | 修复方案 |
|------|----------|----------|
| 主场景配置错误 | 检查 `project.godot` 中的 `run/main_scene` | 设置正确的主场景路径 |
| 纹理加载失败 | 查看 logcat 输出 | 确认纹理路径和格式正确 |
| 脚本运行时错误 | 使用 `adb logcat` 查看错误日志 | 修复脚本错误 |
| OpenGL 版本不兼容 | 检查设备 GPU 支持的 OpenGL ES 版本 | 降低渲染要求或添加兼容性配置 |

---

## 6. 调试技巧

### 6.1 使用 logcat 查看日志

```bash
# 实时查看 Godot 相关日志
adb logcat -s godot

# 查看所有错误日志
adb logcat *:E

# 按标签过滤
adb logcat -s godot GodotPlugin

# 保存日志到文件
adb logcat -s godot > /data/user/work/logcat.log

# 清除旧日志
adb logcat -c
```

### 6.2 无线调试

```bash
# 1. 设备通过 USB 连接，确保已启用 USB 调试
adb devices

# 2. 设置设备监听 TCP/IP 连接（端口 5555）
adb tcpip 5555

# 3. 查看设备 IP 地址
adb shell ip addr show wlan0

# 4. 通过 Wi-Fi 连接
adb connect <设备IP>:5555

# 5. 断开 USB，确认无线连接正常
adb devices
```

### 6.3 快速安装和启动

```bash
# 安装 APK
adb install /data/user/work/build/game_debug.apk

# 覆盖安装（保留数据）
adb install -r /data/user/work/build/game_debug.apk

# 启动应用
adb shell am start -n org.godotengine.game/com.godot.game.GodotApp

# 停止应用
adb shell am force-stop org.godotengine.game

# 卸载应用
adb uninstall org.godotengine.game
```

### 6.4 屏幕截图和录屏

```bash
# 截取设备屏幕
adb exec-out screencap -p > /data/user/work/device_screenshot.png

# 录屏（最长 180 秒）
adb shell screenrecord /sdcard/gameplay.mp4
# 按 Ctrl+C 停止录制
adb pull /sdcard/gameplay.mp4 /data/user/work/
```

### 6.5 性能分析

```bash
# 查看 CPU 和内存使用
adb shell top -n 1 | grep godot

# 查看应用内存信息
adb shell dumpsys meminfo org.godotengine.game

# 查看 GPU 渲染性能
adb shell dumpsys gfxinfo org.godotengine.game

# 使用 Android Studio Profiler（需要 GUI 环境）
# 推荐用于详细性能分析
```

### 6.6 调试构建检查清单

- [ ] 确保使用 `--export-debug` 构建（包含调试符号）
- [ ] 设备已启用 USB 调试
- [ ] 设备已授权当前计算机进行调试
- [ ] 应用包名与导出配置一致
- [ ] `export_presets.cfg` 中的 `package/unique_name` 正确
- [ ] 已启用 `permissions/internet`（如需要网络调试）
- [ ] logcat 中没有致命错误（FATAL EXCEPTION）

---

## 7. TRAE 环境构建速查

```bash
# 环境变量
export ANDROID_HOME=/opt/android-sdk
export PATH=$PATH:$ANDROID_HOME/platform-tools

# 项目路径
PROJECT_DIR="/data/user/work/godogen-project"
BUILD_DIR="/data/user/work/build"

# 一步构建（调试版）
mkdir -p "$BUILD_DIR"
cd "$PROJECT_DIR"
godot --headless --export-debug "Android" "$BUILD_DIR/game_debug.apk"

# 验证 APK
ls -lh "$BUILD_DIR/game_debug.apk"

# 检查 APK 内容
unzip -l "$BUILD_DIR/game_debug.apk" | head -30
```
