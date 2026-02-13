# 快速开始

## 一分钟上手

### Windows用户

1. **下载项目**：将整个`video_translator`文件夹保存到电脑
2. **运行程序**：双击`run.bat`
3. **配置API**：在界面中输入DeepSeek API密钥
4. **选择视频**：点击"浏览"选择视频文件
5. **开始翻译**：点击"开始翻译"按钮

### 详细步骤

#### 第一步：安装Python依赖

打开命令提示符（CMD）或PowerShell：

```bash
cd video_translator
pip install -r requirements.txt
```

如果安装缓慢，可以使用国内镜像：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 第二步：获取API密钥

1. 访问 [DeepSeek官网](https://platform.deepseek.com/)
2. 注册并登录
3. 进入"API Keys"页面
4. 点击"Create new API key"
5. 复制生成的密钥

#### 第三步：运行程序

**方法A：图形界面（推荐）**
```bash
python -m src.main
```

**方法B：命令行**
```bash
video-translator "C:\path\to\video.mp4" --api-key "sk-xxxxxx" --output "C:\output"
```

## 首次使用配置

1. 启动程序后，界面如下：
   ```
   +-----------------------------+
   |     视频实时翻译器         |
   +-----------------------------+
   | 视频文件: [浏览...]        |
   | 输出目录: [浏览...]        |
   | API密钥: [************]     |
   | 源语言: [auto▼]           |
   | 目标语言: [zh▼]           |
   | [测试连接] [开始翻译] [停止]|
   +-----------------------------+
   ```

2. **输入API密钥**：粘贴你的DeepSeek API密钥
3. **测试连接**：点击"测试连接"确保配置正确
4. **选择视频**：点击"浏览"选择要翻译的视频
5. **开始处理**：点击"开始翻译"

## 处理过程

程序会按以下步骤处理视频：

1. **提取音频**：从视频中提取音频轨道
2. **分割音频**：将音频分割为10秒片段
3. **语音识别**：识别每个片段的语音内容
4. **翻译文本**：使用DeepSeek API翻译识别结果
5. **生成字幕**：创建双语字幕文件
6. **合成视频**：将字幕嵌入视频（可选）

处理时间取决于视频长度和网络速度。

## 输出结果

处理完成后，在输出目录中会生成：

- `视频名.srt` - SRT格式字幕文件
- `视频名.ass` - ASS格式字幕文件（更好的样式支持）
- `视频名_translated.mp4` - 带字幕的视频文件

## 常见问题

### Q: 处理速度慢怎么办？
A: 可以尝试以下方法：
   - 使用更短的视频测试
   - 检查网络连接
   - 关闭其他应用程序

### Q: 字幕不显示？
A: 确保使用支持字幕的播放器，如VLC、PotPlayer等

### Q: API密钥无效？
A: 检查密钥是否正确，或到DeepSeek官网生成新的密钥

### Q: 内存不足？
A: 尝试处理更小的视频，或增加系统虚拟内存

## 高级功能

### 批量处理

创建批处理文件`batch_process.bat`：
```batch
@echo off
set API_KEY=your_api_key_here

video-translator "video1.mp4" --api-key %API_KEY% --output "output"
video-translator "video2.mp4" --api-key %API_KEY% --output "output"
video-translator "video3.mp4" --api-key %API_KEY% --output "output"
```

### 自定义设置

编辑配置文件 `~/.video_translator_config.json`：

```json
{
  "subtitle_font": "Microsoft YaHei",
  "subtitle_font_size": 28,
  "subtitle_color": "yellow",
  "chunk_duration": 5
}
```

## 获取帮助

- 查看详细文档：`README.md`
- 查看安装指南：`INSTALL.md`
- 查看日志文件：`~/.video_translator/logs/`
- 运行测试：`python test.py`

## 下一步

成功运行后，可以尝试：
1. 处理不同语言的视频
2. 调整字幕样式
3. 使用命令行进行批量处理
4. 集成到其他工作流程中