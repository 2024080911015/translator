# 安装指南

## 快速安装

### Windows用户（推荐）

1. 下载项目文件到本地
2. 双击运行 `run.bat`
3. 程序会自动检查并安装依赖
4. 按照提示操作

### 手动安装

#### 1. 安装Python

确保已安装Python 3.8或更高版本：
```bash
python --version
```

如果没有安装，请从 [Python官网](https://www.python.org/downloads/) 下载。

#### 2. 安装依赖

```bash
# 进入项目目录
cd video_translator

# 安装依赖
pip install -r requirements.txt
```

#### 3. 运行程序

```bash
# 图形界面模式
python -m src.main

# 或直接运行
python run.bat
```

## 获取DeepSeek API密钥

1. 访问 [DeepSeek官网](https://platform.deepseek.com/)
2. 注册账号并登录
3. 进入API控制台
4. 创建新的API密钥
5. 复制密钥备用

## 故障排除

### 安装依赖失败

**问题**: `pip install` 失败

**解决方案**:
```bash
# 升级pip
python -m pip install --upgrade pip

# 使用国内镜像源（中国大陆用户）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或逐个安装
pip install requests openai moviepy pydub speechrecognition pysrt Pillow python-dotenv
```

### FFmpeg相关问题（视频处理）

**问题**: 视频处理失败或找不到FFmpeg

**解决方案**:
1. **安装imageio-ffmpeg**：
   ```bash
   pip install imageio-ffmpeg
   ```
2. **或安装系统FFmpeg**：
   - 下载FFmpeg: https://ffmpeg.org/download.html
   - 添加到系统PATH环境变量
   - 重启程序
3. **验证FFmpeg安装**：
   ```bash
   python -c "import imageio_ffmpeg; print('FFmpeg路径:', imageio_ffmpeg.get_ffmpeg_exe())"
   ```

### 内存不足

**问题**: 处理大视频时崩溃

**解决方案**:
1. 关闭其他应用程序
2. 增加系统虚拟内存
3. 使用更小的视频进行测试

## 测试安装

运行测试脚本检查安装是否成功：

```bash
python test.py
```

如果看到"所有测试通过"，则表示安装成功。

## 更新

更新到最新版本：

```bash
# 拉取最新代码
git pull

# 重新安装依赖
pip install -r requirements.txt --upgrade
```

## 卸载

```bash
# 卸载包
pip uninstall -y $(cat requirements.txt | grep -v "^#" | cut -d'>' -f1 | cut -d'=' -f1)

# 删除配置文件
rm -rf ~/.video_translator
```

## 支持

如有问题，请查看：
- `README.md` - 详细使用说明
- 日志文件：`~/.video_translator/logs/`
- GitHub Issues