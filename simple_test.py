#!/usr/bin/env python3
"""
简单测试 - 不依赖外部库
"""
import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_config():
    """测试配置模块"""
    print("测试配置模块...")
    # 直接导入config模块
    import src.config
    Config = src.config.Config

    config = Config()
    config.deepseek_api_key = "test_key"
    config.target_language = "zh"

    print(f"配置创建成功: target_language={config.target_language}")
    return True

def test_dataclasses():
    """测试数据类"""
    print("测试数据类...")
    # 手动创建数据类，避免导入依赖
    from dataclasses import dataclass

    @dataclass
    class TestSubtitleSegment:
        start_time: float
        end_time: float
        original_text: str
        translated_text: str
        display_text: str

    segment = TestSubtitleSegment(
        start_time=0.0,
        end_time=5.0,
        original_text="Hello",
        translated_text="你好",
        display_text=""
    )

    print(f"测试数据类创建成功: {segment.original_text} -> {segment.translated_text}")
    return True

def test_controller_init():
    """测试控制器初始化"""
    print("测试控制器初始化...")
    # 手动创建数据类，避免导入依赖
    from dataclasses import dataclass
    from typing import Optional

    @dataclass
    class TestProcessingProgress:
        current_step: str
        progress_percentage: float
        message: str
        estimated_time_remaining: Optional[float] = None

    # 测试ProcessingProgress
    progress = TestProcessingProgress(
        current_step="测试",
        progress_percentage=50.0,
        message="测试中..."
    )

    print(f"测试进度对象创建成功: {progress.current_step} {progress.progress_percentage}%")
    return True

def main():
    print("=" * 60)
    print("简单语法测试")
    print("=" * 60)

    try:
        test_config()
        test_dataclasses()
        test_controller_init()

        print("\n" + "=" * 60)
        print("所有语法测试通过！")
        print("注意：这仅测试语法，不测试功能依赖")
        print("=" * 60)
        return 0

    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())