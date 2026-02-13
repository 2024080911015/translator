@echo off
chcp 65001 > nul
echo.
echo ========================================
echo     视频实时翻译器启动程序
echo ========================================
echo.

REM 检查Python
REM 修复 Anaconda + PyTorch 环境下 OpenMP 运行时冲突
set KMP_DUPLICATE_LIB_OK=TRUE
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python
    echo 请安装Python 3.8或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 检查依赖
echo 检查依赖...
python -c "import openai, moviepy.editor, pydub, speech_recognition, pysrt, PIL, numpy" >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo 依赖安装失败
        echo 请手动运行: pip install -r requirements.txt
        pause
        exit /b 1
    )
    echo 依赖安装成功!
)

REM 运行程序
echo.
echo 启动视频翻译器...
echo 提示: 首次使用需要配置DeepSeek API密钥
echo.

python -m src.main

pause
