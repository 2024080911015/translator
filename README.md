# 视频实时翻译器 (Video Real-time Translator)

基于DeepSeek API的本地视频翻译工具，能够根据视频语音提供实时翻译字幕。支持多种视频格式和语言，生成双语字幕文件。

## 📋 目录

1. [功能特点](#-功能特点)
2. [系统要求](#-系统要求)
3. [从零开始完整安装指南](#-从零开始完整安装指南)
4. [获取DeepSeek API密钥](#-获取deepseek-api密钥)
5. [使用方法](#-使用方法)
6. [配置说明](#-配置说明)
7. [输出文件](#-输出文件)
8. [支持的语言](#-支持的语言)
9. [故障排除](#-故障排除)
10. [高级配置](#-高级配置)
11. [项目结构](#-项目结构)
12. [开发与测试](#-开发与测试)
13. [许可证与免责声明](#-许可证与免责声明)
14. [更新日志](#-更新日志)
15. [技术支持](#-技术支持)

## ✨ 功能特点

- 🎥 **多格式支持**：MP4、AVI、MKV、MOV、WMV、FLV等常见视频格式
- 🎤 **智能语音识别**：自动提取视频音频并进行高精度语音识别
- 🔤 **多语言识别**：支持中文、英文、日文、韩文、法文、德文等9种语言
- 🌐 **DeepSeek翻译**：使用DeepSeek API进行高质量文本翻译
- 📝 **双语字幕**：生成包含原文和翻译的双语字幕
- 🎬 **字幕嵌入**：可选将字幕嵌入到视频中
- 🖥️ **图形界面**：直观易用的图形用户界面
- ⚡ **批量处理**：支持多个视频文件批量处理
- 📊 **实时进度**：显示详细的处理进度和状态
- 🔧 **高度可配置**：支持自定义字幕样式和处理参数

## 💻 系统要求

### 最低要求
- **操作系统**：Windows 10/11（已测试），理论上支持macOS和Linux
- **Python版本**：3.8或更高版本
- **内存**：至少4GB RAM
- **存储空间**：至少500MB可用空间（用于安装依赖和临时文件）
- **网络连接**：稳定的互联网连接（用于API调用）

### 推荐配置
- **操作系统**：Windows 11
- **Python版本**：3.10或更高
- **内存**：8GB RAM或更多
- **处理器**：多核处理器（加速视频处理）
- **网络**：高速稳定的网络连接

## 🚀 从零开始完整安装指南

本文档假设您的电脑是全新的，没有任何开发环境。请按照以下步骤操作：

### 步骤1：安装Python

1. **下载Python安装程序**
   - 访问 [Python官网下载页面](https://www.python.org/downloads/)
   - 点击下载Python 3.8或更高版本（推荐Python 3.10+）
   - 下载Windows安装程序（64位）

2. **安装Python**
   - 双击下载的安装程序
   - **重要**：勾选 **"Add Python to PATH"** 选项
   - 选择"Install Now"（默认安装）或"Customize installation"（自定义安装）
   - 等待安装完成

3. **验证Python安装**
   - 打开命令提示符（按Win+R，输入`cmd`，按回车）
   - 输入以下命令：
     ```bash
     python --version
     ```
   - 应该显示Python版本号（如：Python 3.10.11）

### 步骤2：安装Git（可选，用于下载项目）

1. **下载Git**
   - 访问 [Git官网下载页面](https://git-scm.com/download/win)
   - 下载64位Git for Windows安装程序

2. **安装Git**
   - 运行安装程序，按照默认设置安装
   - 在"Choosing the default editor"页面，可以选择Notepad++或VSCode
   - 其他选项保持默认

### 步骤3：下载项目

**方法A：使用Git（推荐）**
```bash
# 打开命令提示符，导航到想要存放项目的目录
cd Desktop  # 或任何其他位置

# 克隆项目
git clone https://github.com/your-repo/video_translator.git
cd video_translator
```

**方法B：直接下载ZIP**
1. 访问项目GitHub页面
2. 点击"Code"按钮，选择"Download ZIP"
3. 解压ZIP文件到合适的位置
4. 打开命令提示符，导航到解压后的目录：
   ```bash
   cd C:\Users\YourName\Downloads\video_translator
   ```

### 步骤4：安装项目依赖

#### 标准安装方法
```bash
# 确保在项目目录中
cd video_translator

# 升级pip（Python包管理器）
python -m pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt
```

#### 中国大陆用户加速安装
如果下载速度慢，可以使用国内镜像源：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 备用安装方法
如果遇到依赖冲突，可以逐个安装核心依赖：
```bash
pip install requests openai moviepy decorator<5 pydub speechrecognition pysrt Pillow python-dotenv numpy
```

#### 验证安装
运行测试脚本检查安装是否成功：
```bash
python test.py
```
如果看到"所有测试通过"，表示安装成功。

### 步骤5：关于FFmpeg（视频处理）

本项目使用FFmpeg进行视频处理和字幕嵌入，**不需要安装ImageMagick**：

#### FFmpeg自动安装
- 安装`moviepy`时会自动安装`imageio-ffmpeg`，它包含了FFmpeg二进制文件
- 程序会自动查找和使用这些内置的FFmpeg版本

#### 可选：安装系统FFmpeg（推荐）
如果希望使用系统FFmpeg以获得更好的兼容性：

1. **下载FFmpeg**
   - 访问 [FFmpeg官网下载页面](https://ffmpeg.org/download.html)
   - 选择Windows版本，下载"Release builds"
   - 或使用 [Gyan.dev FFmpeg builds](https://www.gyan.dev/ffmpeg/builds/)

2. **安装FFmpeg**
   - 解压下载的ZIP文件到目录，如 `C:\ffmpeg`
   - 将 `C:\ffmpeg\bin` 添加到系统PATH环境变量
   - 重启命令提示符，验证安装：
     ```bash
     ffmpeg -version
     ```

#### 验证FFmpeg
程序会自动检测可用的FFmpeg。如果遇到问题，可以手动检查：
```bash
# 检查Python是否能找到FFmpeg
python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"
```

### 步骤6：运行程序

#### 方法A：使用Windows启动脚本（最简单）
- 双击项目目录中的 `run.bat` 文件
- 脚本会自动检查Python和依赖，然后启动程序

#### 方法B：手动启动图形界面
```bash
python -m src.main
```

#### 方法C：安装为系统命令
```bash
# 安装到系统（可选）
pip install -e .

# 然后可以直接运行
video-translator
```

## 🔑 获取DeepSeek API密钥

### 步骤1：注册DeepSeek账户
1. 访问 [DeepSeek官网](https://platform.deepseek.com/)
2. 点击"Sign Up"注册新账户
3. 完成邮箱验证

### 步骤2：获取API密钥
1. 登录到DeepSeek控制台
2. 导航到"API Keys"页面
3. 点击"Create new API key"
4. 输入密钥名称（如：video-translator）
5. 点击"Create"生成密钥
6. **立即复制并保存密钥**（关闭后无法再次查看完整密钥）

### 步骤3：了解计费
- DeepSeek API按使用量计费
- 新用户通常有免费额度
- 查看[DeepSeek定价页面](https://platform.deepseek.com/pricing)了解详细价格
- 建议设置使用限额

## 🖥️ 使用方法

### 图形界面模式（推荐）

#### 启动界面
1. 运行 `run.bat` 或 `python -m src.main`
2. 程序启动后显示主界面：
   ```
   +-----------------------------------+
   |       视频实时翻译器 v1.0.0       |
   +-----------------------------------+
   | 视频文件: [浏览...]               |
   | 输出目录: [浏览...]               |
   | API密钥: [                     ]  |
   | 源语言: [auto▼]                  |
   | 目标语言: [zh▼]                  |
   |                                   |
   | 字幕设置                          |
   | 字体: [Arial▼] 大小: [24]        |
   | 颜色: [white▼] 背景色: [black]   |
   | 背景透明度: [0.7]                |
   |                                   |
   | [测试连接] [开始翻译] [停止] [退出]|
   +-----------------------------------+
   ```

#### 首次使用流程
1. **输入API密钥**：粘贴你的DeepSeek API密钥
2. **测试连接**：点击"测试连接"按钮验证API配置
   - 成功：显示"连接成功"
   - 失败：检查密钥和网络连接
3. **选择视频文件**：点击"浏览..."按钮选择要翻译的视频
4. **选择输出目录**：指定结果文件的保存位置
5. **配置语言**：
   - 源语言：选择视频原始语言或"auto"自动检测
   - 目标语言：选择翻译目标语言
6. **调整字幕样式**（可选）：
   - 字体、大小、颜色、背景等
7. **开始翻译**：点击"开始翻译"按钮

#### 处理过程
程序会显示实时进度：
- 音频提取：从视频中提取音频
- 音频分割：将长音频分割为片段
- 语音识别：识别每个片段的语音
- 翻译处理：使用DeepSeek API翻译文本
- 字幕生成：创建双语字幕文件
- 视频合成：将字幕嵌入视频（可选）

### 命令行模式

#### 基本命令
```bash
video-translator <视频文件路径> --api-key <API密钥> [选项]
```

#### 常用选项
```bash
# 基本使用
video-translator "C:\Videos\sample.mp4" --api-key "sk-xxxxxx"

# 指定输出目录
video-translator "sample.mp4" --api-key "sk-xxxxxx" --output "C:\Output"

# 指定语言
video-translator "sample.mp4" --api-key "sk-xxxxxx" --source-language "en" --target-language "zh"

# 批量处理（使用通配符）
video-translator "C:\Videos\*.mp4" --api-key "sk-xxxxxx" --output "C:\Output"
```

#### 完整命令行参数
```bash
video-translator --help
```
显示所有可用参数：
- `--api-key`：DeepSeek API密钥（必需）
- `--output`：输出目录路径
- `--source-language`：源语言代码（默认：auto）
- `--target-language`：目标语言代码（默认：zh）
- `--subtitle-font`：字幕字体（默认：Arial）
- `--subtitle-font-size`：字幕字体大小（默认：24）
- `--no-video-embed`：不生成带字幕的视频文件
- `--chunk-duration`：音频分块时长（秒，默认：10）
- `--max-workers`：最大并发工作线程数（默认：4）

### 批量处理

#### Windows批处理脚本
创建 `batch_process.bat` 文件：
```batch
@echo off
set API_KEY=your_api_key_here
set OUTPUT_DIR=C:\Output\Videos

video-translator "C:\Videos\lecture1.mp4" --api-key %API_KEY% --output %OUTPUT_DIR%
video-translator "C:\Videos\lecture2.mp4" --api-key %API_KEY% --output %OUTPUT_DIR%
video-translator "C:\Videos\lecture3.mp4" --api-key %API_KEY% --output %OUTPUT_DIR%

pause
```

#### Python脚本批量处理
创建 `batch.py` 文件：
```python
import os
import subprocess

api_key = "your_api_key_here"
input_dir = "C:/Videos"
output_dir = "C:/Output"

for file in os.listdir(input_dir):
    if file.endswith((".mp4", ".avi", ".mkv")):
        input_path = os.path.join(input_dir, file)
        cmd = [
            "video-translator",
            input_path,
            "--api-key", api_key,
            "--output", output_dir,
            "--target-language", "zh"
        ]
        subprocess.run(cmd)
```

## ⚙️ 配置说明

### 配置文件位置
程序会自动创建配置文件：
- **Windows**：`C:\Users\<用户名>\.video_translator_config.json`
- **macOS/Linux**：`~/.video_translator_config.json`

### 配置文件示例
```json
{
  "deepseek_api_key": "sk-f8d24f9adf294cf3ad37018199a8630d",
  "deepseek_base_url": "https://api.deepseek.com/v1",
  "deepseek_model": "deepseek-chat",
  "audio_sample_rate": 16000,
  "audio_channels": 1,
  "subtitle_font": "Arial",
  "subtitle_font_size": 24,
  "subtitle_color": "white",
  "subtitle_bg_color": "black",
  "subtitle_bg_opacity": 0.7,
  "source_language": "auto",
  "target_language": "zh",
  "translation_timeout": 30,
  "max_workers": 4,
  "chunk_duration": 10
}
```

### 配置选项说明

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `deepseek_api_key` | DeepSeek API密钥 | 必填 |
| `deepseek_base_url` | DeepSeek API基础URL | `https://api.deepseek.com/v1` |
| `deepseek_model` | 使用的模型 | `deepseek-chat` |
| `audio_sample_rate` | 音频采样率 | `16000` |
| `audio_channels` | 音频通道数 | `1` |
| `subtitle_font` | 字幕字体 | `Arial` |
| `subtitle_font_size` | 字幕字体大小 | `24` |
| `subtitle_color` | 字幕文字颜色 | `white` |
| `subtitle_bg_color` | 字幕背景颜色 | `black` |
| `subtitle_bg_opacity` | 字幕背景透明度 | `0.7` |
| `source_language` | 源语言代码 | `auto` |
| `target_language` | 目标语言代码 | `zh` |
| `translation_timeout` | 翻译超时时间（秒） | `30` |
| `max_workers` | 最大并发工作线程 | `4` |
| `chunk_duration` | 音频分块时长（秒） | `10` |

### 环境变量配置
也可以通过环境变量配置：
```bash
# Windows（命令提示符）
set DEEPSEEK_API_KEY=sk-xxxxxx
set TARGET_LANGUAGE=en

# Windows（PowerShell）
$env:DEEPSEEK_API_KEY="sk-xxxxxx"
$env:TARGET_LANGUAGE="en"

# macOS/Linux
export DEEPSEEK_API_KEY="sk-xxxxxx"
export TARGET_LANGUAGE="en"
```

支持的环境变量：
- `DEEPSEEK_API_KEY`：API密钥
- `DEEPSEEK_BASE_URL`：API基础URL
- `DEEPSEEK_MODEL`：模型名称
- `TARGET_LANGUAGE`：目标语言
- `SOURCE_LANGUAGE`：源语言
- `SUBTITLE_FONT`：字幕字体

## 📁 输出文件

处理完成后，在输出目录中会生成以下文件：

### 1. 字幕文件
- **`视频名.srt`**：标准SRT字幕格式
  - 通用格式，几乎所有播放器都支持
  - 包含时间戳和双语文本

- **`视频名.ass`**：高级字幕格式
  - 支持更丰富的样式（字体、颜色、位置等）
  - 推荐使用VLC、PotPlayer等播放器

### 2. 视频文件
- **`视频名_translated.mp4`**：带嵌入字幕的视频文件
  - 将字幕直接嵌入视频中
  - 无需单独加载字幕文件
  - 兼容所有视频播放器

### 3. 日志文件
- **`~/.video_translator/logs/`**：程序日志目录
  - 按日期分割的日志文件
  - 用于故障诊断和调试

### 4. 临时文件
程序会创建临时文件用于处理：
- 音频提取文件（`.wav`）
- 音频分块文件
- 临时字幕文件

临时文件会在处理完成后自动清理。

## 🌐 支持的语言

### 语音识别支持的语言
| 语言 | 代码 | 说明 |
|------|------|------|
| 中文（普通话） | `zh-CN` | 中国大陆普通话 |
| 英语（美国） | `en-US` | 美式英语 |
| 日语 | `ja-JP` | 日语 |
| 韩语 | `ko-KR` | 韩语 |
| 法语 | `fr-FR` | 法语 |
| 德语 | `de-DE` | 德语 |
| 西班牙语 | `es-ES` | 西班牙语 |
| 俄语 | `ru-RU` | 俄语 |
| 阿拉伯语 | `ar-SA` | 阿拉伯语 |

### 翻译目标语言
| 语言 | 代码 | 说明 |
|------|------|------|
| 中文 | `zh` | 简体中文 |
| 英语 | `en` | 英语 |
| 日语 | `ja` | 日语 |
| 韩语 | `ko` | 韩语 |
| 法语 | `fr` | 法语 |
| 德语 | `de` | 德语 |
| 西班牙语 | `es` | 西班牙语 |
| 俄语 | `ru` | 俄语 |
| 阿拉伯语 | `ar` | 阿拉伯语 |

### 自动语言检测
- 设置 `source_language` 为 `auto` 可启用自动语言检测
- 支持检测上述所有语言
- 检测准确率取决于音频质量和说话清晰度

## 🔧 故障排除

### 常见问题及解决方案

#### 1. API连接失败
**症状**：测试连接失败，提示"API连接错误"
**解决方案**：
1. 检查API密钥是否正确
2. 确认网络连接正常
3. 验证DeepSeek账户有可用额度
4. 检查防火墙设置，允许程序访问互联网
5. 尝试使用curl测试API：
   ```bash
   curl -X POST https://api.deepseek.com/v1/chat/completions \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer YOUR_API_KEY" \
     -d '{"model":"deepseek-chat","messages":[{"role":"user","content":"Hello"}]}'
   ```

#### 2. 视频处理失败
**症状**：程序在处理视频时崩溃或报错
**解决方案**：
1. 确保视频文件没有损坏
2. 检查视频格式是否支持（尝试转换为MP4格式）
3. 确保FFmpeg可用（见下文FFmpeg问题）
4. 尝试使用更小的视频文件测试
5. 检查是否有足够的磁盘空间

#### 3. FFmpeg相关问题
**症状**：视频处理时提示FFmpeg错误或找不到FFmpeg
**解决方案**：
1. **安装imageio-ffmpeg**：
   ```bash
   pip install imageio-ffmpeg
   ```
2. **或安装系统FFmpeg**：
   - 下载FFmpeg并添加到PATH
   - 重启程序
3. **验证FFmpeg安装**：
   ```bash
   python -c "import imageio_ffmpeg; print('FFmpeg路径:', imageio_ffmpeg.get_ffmpeg_exe())"
   ```

#### 3. 字幕不显示
**症状**：处理完成但播放时字幕不显示
**解决方案**：
1. 确保使用支持字幕的播放器（推荐VLC、PotPlayer）
2. 对于SRT文件，确保播放器已加载字幕
3. 检查字幕文件是否生成在输出目录中
4. 尝试不同的字幕样式设置

#### 5. 内存不足
**症状**：处理大视频时程序崩溃，提示内存不足
**解决方案**：
1. 关闭其他应用程序释放内存
2. 增加系统虚拟内存：
   - Windows：设置 > 系统 > 关于 > 高级系统设置 > 性能设置 > 高级 > 虚拟内存
3. 减小音频分块大小（修改`chunk_duration`为5秒）
4. 减少并发工作线程数（修改`max_workers`为2）

#### 6. 依赖安装失败
**症状**：`pip install`命令失败
**解决方案**：
1. 升级pip：
   ```bash
   python -m pip install --upgrade pip
   ```
2. 使用国内镜像源：
   ```bash
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```
3. 逐个安装核心依赖：
   ```bash
   pip install requests
   pip install openai
   pip install "moviepy<2.0.0"
   pip install "decorator<5"
   pip install pydub
   pip install speechrecognition
   pip install pysrt
   pip install Pillow
   pip install python-dotenv
   pip install numpy
   ```

#### 7. 程序启动失败
**症状**：双击`run.bat`后立即关闭
**解决方案**：
1. 手动打开命令提示符，导航到项目目录
2. 运行：
   ```bash
   python -m src.main
   ```
3. 查看错误信息
4. 检查Python是否已添加到PATH

### 日志文件位置
- **主日志目录**：`C:\Users\<用户名>\.video_translator\logs\`
- **当前日志文件**：`video_translator_YYYY-MM-DD.log`
- **错误日志**：`error_YYYY-MM-DD.log`

查看日志帮助诊断问题：
```bash
# 查看最新日志
type "%USERPROFILE%\.video_translator\logs\video_translator_*.log" | tail -20
```

### 测试安装
运行测试脚本验证安装：
```bash
python test.py
```
如果所有测试通过，说明安装成功。

## ⚙️ 高级配置

### 自定义字幕样式

编辑配置文件调整字幕外观：

```json
{
  "subtitle_font": "Microsoft YaHei",
  "subtitle_font_size": 28,
  "subtitle_color": "#FFFF00",  // 黄色
  "subtitle_bg_color": "#000000",
  "subtitle_bg_opacity": 0.8,
  "subtitle_position": "bottom",  // top, middle, bottom
  "subtitle_margin": 20
}
```

### 性能调优

#### 调整分块大小
```json
{
  "chunk_duration": 5,  // 更小的分块：更快但更多API调用
  "max_workers": 2      // 减少并发：内存使用更低
}
```

#### 大视频处理策略
1. 先提取音频单独处理
2. 使用批处理模式分段处理
3. 调整内存设置

### 离线语音识别（使用Whisper）

项目支持离线语音识别，使用OpenAI Whisper模型。**这是可选功能，但强烈推荐安装**，特别是对于国内用户（避免Google Speech API的翻墙问题）。

#### 安装Whisper

```bash
# 安装Whisper（提供whisper模块）
pip install openai-whisper

# 或使用GitHub安装（如果上述方法失败）
pip install git+https://github.com/openai/whisper.git
```

#### 工作原理

1. **自动检测**：程序启动时会尝试加载Whisper模型
2. **优先离线**：如果Whisper可用，自动使用离线识别
3. **智能回退**：如果Whisper不可用，自动回退到在线识别（Google Speech API）
4. **无需配置**：默认启用离线模式，无需在配置文件中设置

#### 模型说明

首次运行时会自动下载`base`模型（约140MB）。如需修改模型大小，可编辑`src/speech_recognizer.py`第35行：

```python
# 修改模型名称：tiny, base, small, medium, large
self.whisper_model = whisper.load_model("base")
```

| 模型 | 大小 | 内存需求 | 相对速度 | 适用场景 |
|------|------|---------|---------|---------|
| `tiny` | 39M | ~1GB | ⚡最快 | 快速预览、低配电脑 |
| `base` | 74M | ~1GB | ✅推荐 | **默认设置**，平衡速度与质量 |
| `small` | 244M | ~2GB | 中等 | 需要更好的识别效果 |
| `medium` | 769M | ~5GB | 较慢 | 高质量识别 |
| `large` | 1550M | ~10GB | 🐌最慢 | 最高精度，需要显卡 |

#### 性能优化

- **GPU加速**：如果检测到NVIDIA显卡，Whisper自动使用CUDA加速
- **CPU模式**：无显卡也可运行，速度较慢
- **线程安全**：Whisper模型不支持多线程，程序已自动处理为顺序识别
- **短音频优化**：静音/极短片段自动跳过，避免错误

#### 注意事项

⚠️ **重要限制**：
- ✅ **语音识别可离线**：安装Whisper后，语音识别完全不需要网络
- ❌ **翻译仍需网络**：翻译功能依赖DeepSeek API，必须联网
- 🌐 **混合模式**：可以离线识别语音 + 联网翻译文本

### 代理配置

如果需要通过代理访问API：

#### 环境变量方式
```bash
set HTTP_PROXY=http://proxy.example.com:8080
set HTTPS_PROXY=http://proxy.example.com:8080
```

#### 程序配置方式
编辑配置文件：
```json
{
  "http_proxy": "http://proxy.example.com:8080",
  "https_proxy": "http://proxy.example.com:8080"
}
```

## 🏗️ 项目结构

```
video_translator/
├── README.md                    # 主说明文档
├── README_COMPLETE.md          # 完整安装指南（本文件）
├── INSTALL.md                  # 安装指南
├── QUICKSTART.md               # 快速开始指南
├── requirements.txt            # Python依赖列表
├── setup.py                    # 安装脚本
├── run.bat                     # Windows启动脚本
├── config_example.json         # 配置文件示例
├── test.py                     # 功能测试脚本
├── simple_test.py              # 简单语法测试
├── src/                        # 源代码目录
│   ├── __init__.py
│   ├── main.py                 # 主程序入口
│   ├── config.py               # 配置管理
│   ├── controller.py           # 主控制器
│   ├── gui.py                  # 图形用户界面
│   ├── audio_processor.py      # 音频处理
│   ├── speech_recognizer.py    # 语音识别
│   ├── translator.py           # DeepSeek API翻译
│   ├── subtitle_generator.py   # 字幕生成
│   └── video_processor.py      # 视频处理
├── data/                       # 示例数据目录
└── tests/                      # 测试目录
```

### 核心模块说明

1. **config.py**：配置管理
   - 加载和保存配置
   - 环境变量支持
   - 配置文件验证

2. **audio_processor.py**：音频处理
   - 从视频提取音频
   - 音频格式转换
   - 音频分块处理

3. **speech_recognizer.py**：语音识别
   - 在线语音识别（Google Speech Recognition）
   - 多语言支持
   - 识别结果后处理

4. **translator.py**：翻译
   - DeepSeek API接口
   - 文本翻译
   - 错误处理和重试

5. **subtitle_generator.py**：字幕生成
   - SRT和ASS格式生成
   - 双语字幕排版
   - 样式自定义

6. **video_processor.py**：视频处理
   - 视频信息读取
   - 字幕嵌入
   - 视频编码和输出

7. **controller.py**：主控制器
   - 协调各个模块
   - 工作流程管理
   - 错误处理和恢复

8. **gui.py**：图形界面
   - Tkinter界面
   - 用户交互
   - 进度显示

9. **main.py**：程序入口
   - 命令行参数解析
   - 依赖检查
   - 程序启动

## 🧪 开发与测试

### 开发环境设置
```bash
# 克隆项目
git clone <repository-url>
cd video_translator

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装开发依赖
pip install -r requirements.txt
pip install pytest pylint black
```

### 运行测试
```bash
# 运行所有测试
python test.py

# 运行简单测试
python simple_test.py

# 运行特定模块测试
python -c "from src.config import Config; print('Config test passed')"
```

### 代码风格
- 使用Black进行代码格式化
- 遵循PEP 8编码规范
- 添加适当的注释和文档字符串

### 调试技巧
1. 启用详细日志：
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

2. 使用调试器：
   ```bash
   python -m pdb -m src.main
   ```

3. 检查API响应：
   ```python
   # 在translator.py中添加调试输出
   print(f"API Response: {response.json()}")
   ```

## 📄 许可证与免责声明

### 许可证
本项目采用 MIT License 开源许可证。

```
MIT License

Copyright (c) 2024 Video Translator

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 免责声明

1. **API使用**：使用DeepSeek API需要遵守DeepSeek的服务条款和定价政策
2. **版权问题**：请确保您拥有处理视频的合法权利，或视频属于公共领域
3. **隐私保护**：视频音频会被发送到语音识别服务和DeepSeek API，请勿处理敏感内容
4. **准确性**：翻译质量取决于语音识别准确性和DeepSeek模型性能
5. **技术支持**：本项目按"原样"提供，开发者不对使用造成的任何损失负责

### 使用限制
- 仅供学习和个人使用
- 请勿用于商业用途
- 遵守当地法律法规
- 尊重知识产权

## 📝 更新日志

### v1.0.0 (2024-01-20)
- 初始版本发布
- 支持基本的视频翻译功能
- 图形用户界面
- 命令行接口
- 多语言支持
- SRT和ASS字幕格式
- 视频字幕嵌入功能

### 未来计划
- 支持更多语音识别引擎
- 离线翻译模式
- 更高级的字幕样式
- 批量处理优化
- 更多视频格式支持
- 跨平台兼容性改进

## 🆘 技术支持

### 获取帮助
1. **查看文档**：
   - 本文件（README_COMPLETE.md）
   - 快速开始指南（QUICKSTART.md）
   - 安装指南（INSTALL.md）

2. **检查日志**：
   - `%USERPROFILE%\.video_translator\logs\`

3. **运行测试**：
   ```bash
   python test.py
   ```

### 常见问题解答

**Q: 需要安装ImageMagick吗？**
A: **不需要**。本项目使用FFmpeg进行字幕嵌入，避免了对ImageMagick的依赖。

**Q: 需要安装FFmpeg吗？**
A: 安装`moviepy`时会自动安装`imageio-ffmpeg`，它包含了FFmpeg。如果需要更好的兼容性，可以安装系统FFmpeg。

**Q: 需要付费吗？**
A: 本软件免费开源，但使用DeepSeek API可能需要费用（新用户通常有免费额度）。

**Q: 支持哪些视频格式？**
A: 支持MP4、AVI、MKV、MOV、WMV、FLV等常见格式。

**Q: 处理速度如何？**
A: 取决于视频长度、网络速度和API响应时间。10分钟视频约需3-5分钟。

**Q: 可以离线使用吗？**
A: 翻译功能需要网络（DeepSeek API），但语音识别支持离线模式，安装 Whisper 即可（见下方说明）。

**Q: 支持哪些语言？**
A: 支持中文、英文、日文、韩文等9种语言的识别和翻译。

### 🎤 Whisper 离线语音识别（强烈推荐）

默认的在线语音识别（Google Speech API）需要翻墙才能使用，**强烈建议安装 Whisper 离线模型**。

#### 为什么推荐 Whisper？

| 对比项 | Whisper（离线） | Google（在线） |
|--------|----------------|---------------|
| 网络要求 | **无需联网** | 需翻墙访问 Google |
| 识别质量 | ⭐⭐⭐⭐⭐ 非常好 | ⭐⭐⭐ 一般 |
| 费用 | 免费 | 免费但有限制 |
| 速度 | 取决于 GPU/CPU | 取决于网络 |
| 中文支持 | 优秀 | 良好 |
| 英文支持 | 优秀 | 良好 |

#### 安装步骤

```bash
pip install openai-whisper
```

首次运行时会自动下载 `base` 模型（约 140MB），之后不再需要网络。

#### 模型选择

如需更高识别精度，可修改 `src/speech_recognizer.py` 中的模型名称：

| 模型名称 | 参数量 | 占用内存 | 相对速度 | 适用场景 |
|---------|--------|---------|---------|---------|
| `tiny` | 39M | ~1GB | 最快 | 快速预览、低配电脑 |
| `base` | 74M | ~1GB | 快 | **默认推荐**，平衡速度与质量 |
| `small` | 244M | ~2GB | 中等 | 需要更好的识别效果 |
| `medium` | 769M | ~5GB | 慢 | 高质量识别 |
| `large` | 1550M | ~10GB | 最慢 | 最高精度，需要显卡 |

#### 注意事项

- **GPU 加速**：如果有 NVIDIA 显卡，Whisper 会自动使用 GPU 加速，速度提升明显
- **CPU 模式**：没有独显也可以使用，只是速度较慢
- **线程安全**：Whisper 模型不支持多线程并发，程序已自动处理为顺序识别
- **短音频处理**：程序已优化，静音/极短片段会自动跳过，不会报错

### 反馈与贡献
- 提交Issue报告问题
- 提交Pull Request贡献代码
- 提出功能建议

### 联系方式
- GitHub仓库：`https://github.com/your-repo/video_translator`
- 问题反馈：GitHub Issues页面

---

## 🎯 快速参考

### 安装命令汇总
```bash
# 1. 安装Python并添加到PATH
# 2. 下载项目
git clone <repo-url>
cd video_translator

# 3. 安装依赖
pip install -r requirements.txt

# 4. 获取DeepSeek API密钥

# 5. 运行程序
python -m src.main
# 或双击run.bat
```

### 常用命令
```bash
# 测试安装
python test.py

# 图形界面
python -m src.main

# 命令行
video-translator "video.mp4" --api-key "sk-xxx" --output "output"

# 查看帮助
video-translator --help

# 查看日志
type "%USERPROFILE%\.video_translator\logs\*.log"
```

### 配置文件路径
- Windows: `C:\Users\<用户名>\.video_translator_config.json`
- macOS/Linux: `~/.video_translator_config.json`

---

**重要说明**：本项目使用FFmpeg进行视频处理，**不需要安装ImageMagick**。如果遇到视频处理问题，请参考"FFmpeg相关问题"的故障排除部分。

**祝您使用愉快！如有问题，请参考本文档或提交Issue。**

