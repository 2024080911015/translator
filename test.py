#!/usr/bin/env python3
"""
测试脚本
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.config import Config
from src.audio_processor import AudioProcessor
from src.speech_recognizer import SpeechRecognizer
from src.translator import DeepSeekTranslator
from src.subtitle_generator import SubtitleGenerator, SubtitleSegment
from src.video_processor import VideoProcessor
from src.controller import VideoTranslationController

def test_config():
    print("测试配置模块...")
    config = Config()
    config.deepseek_api_key = "test_key"
    config.target_language = "en"

    # 保存和加载
    config.save_to_file("test_config.json")
    loaded_config = Config.load_from_file("test_config.json")

    assert loaded_config.target_language == "en"
    print("✓ 配置模块测试通过")
    os.remove("test_config.json")

def test_audio_processor():
    print("测试音频处理器...")
    config = Config()
    processor = AudioProcessor(config)

    # 测试音频信息获取（需要实际音频文件）
    # 这里只测试初始化
    print("✓ 音频处理器初始化成功")

def test_speech_recognizer():
    print("测试语音识别器...")
    config = Config()
    recognizer = SpeechRecognizer(config, use_offline=False)

    languages = recognizer.get_supported_languages()
    assert len(languages) > 0
    print(f"✓ 语音识别器支持 {len(languages)} 种语言")

def test_subtitle_generator():
    print("测试字幕生成器...")
    config = Config()
    generator = SubtitleGenerator(config)

    segments = [
        SubtitleSegment(0, 5, "Hello", "你好", ""),
        SubtitleSegment(5, 10, "How are you?", "你好吗？", "")
    ]

    subtitles = generator.create_subtitles(segments)
    assert len(subtitles) == 2
    print("✓ 字幕生成器测试通过")

def test_controller():
    print("测试控制器...")
    config = Config()
    config.deepseek_api_key = "test_key"  # 测试密钥

    controller = VideoTranslationController()

    # 测试组件测试功能
    results = controller.test_components()
    assert "config" in results
    print("✓ 控制器测试通过")

def main():
    print("=" * 60)
    print("视频翻译器测试")
    print("=" * 60)

    try:
        test_config()
        test_audio_processor()
        test_speech_recognizer()
        test_subtitle_generator()
        test_controller()

        print("\n" + "=" * 60)
        print("所有测试通过！")
        print("=" * 60)

    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())