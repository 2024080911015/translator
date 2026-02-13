"""
配置管理模块
"""
import os
from dataclasses import dataclass
from typing import Optional
import json

@dataclass
class Config:
    """应用程序配置"""
    # DeepSeek API配置
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    # 视频处理配置
    video_extensions: list = None
    audio_sample_rate: int = 16000
    audio_channels: int = 1

    # 字幕配置
    subtitle_font: str = "Arial"
    subtitle_font_size: int = 24
    subtitle_color: str = "white"
    subtitle_bg_color: str = "black"
    subtitle_bg_opacity: float = 0.7

    # 翻译配置
    source_language: str = "auto"
    target_language: str = "zh"
    translation_timeout: int = 30

    # 性能配置
    max_workers: int = 4
    chunk_duration: int = 10  # 音频分块时长（秒）

    def __post_init__(self):
        if self.video_extensions is None:
            self.video_extensions = ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv']

    @classmethod
    def load_from_file(cls, filepath: str) -> 'Config':
        """从JSON文件加载配置"""
        if not os.path.exists(filepath):
            return cls()

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return cls(**data)

    def save_to_file(self, filepath: str):
        """保存配置到JSON文件"""
        data = {
            'deepseek_api_key': self.deepseek_api_key,
            'deepseek_base_url': self.deepseek_base_url,
            'deepseek_model': self.deepseek_model,
            'audio_sample_rate': self.audio_sample_rate,
            'audio_channels': self.audio_channels,
            'subtitle_font': self.subtitle_font,
            'subtitle_font_size': self.subtitle_font_size,
            'subtitle_color': self.subtitle_color,
            'subtitle_bg_color': self.subtitle_bg_color,
            'subtitle_bg_opacity': self.subtitle_bg_opacity,
            'source_language': self.source_language,
            'target_language': self.target_language,
            'translation_timeout': self.translation_timeout,
            'max_workers': self.max_workers,
            'chunk_duration': self.chunk_duration
        }

        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @classmethod
    def load_from_env(cls) -> 'Config':
        """从环境变量加载配置"""
        config = cls()
        config.deepseek_api_key = os.getenv('DEEPSEEK_API_KEY', config.deepseek_api_key)
        config.deepseek_base_url = os.getenv('DEEPSEEK_BASE_URL', config.deepseek_base_url)
        config.deepseek_model = os.getenv('DEEPSEEK_MODEL', config.deepseek_model)
        config.target_language = os.getenv('TARGET_LANGUAGE', config.target_language)
        return config