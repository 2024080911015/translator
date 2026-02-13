"""
音频处理模块
"""
import logging
import os
import tempfile
from typing import Optional, Tuple
from moviepy.editor import VideoFileClip
from pydub import AudioSegment
import numpy as np

logger = logging.getLogger(__name__)

class AudioProcessor:
    """音频处理器"""

    def __init__(self, config):
        self.config = config

    def extract_audio_from_video(self, video_path: str, output_path: Optional[str] = None) -> str:
        """
        从视频中提取音频

        Args:
            video_path: 视频文件路径
            output_path: 输出音频文件路径（可选）

        Returns:
            提取的音频文件路径
        """
        try:
            if output_path is None:
                # 创建临时文件
                temp_dir = tempfile.gettempdir()
                base_name = os.path.splitext(os.path.basename(video_path))[0]
                output_path = os.path.join(temp_dir, f"{base_name}_audio.wav")

            # 使用moviepy提取音频
            video = VideoFileClip(video_path)
            audio = video.audio

            # 保存为WAV格式（禁用进度条防止阻塞）
            audio.write_audiofile(output_path, fps=self.config.audio_sample_rate,
                                  nbytes=2, codec='pcm_s16le',
                                  verbose=False, logger=None)

            video.close()
            audio.close()

            logger.info(f"音频提取成功: {video_path} -> {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"音频提取失败: {e}")
            raise

    def convert_audio_format(self, audio_path: str, target_format: str = "wav",
                            sample_rate: Optional[int] = None) -> str:
        """
        转换音频格式

        Args:
            audio_path: 音频文件路径
            target_format: 目标格式（wav, mp3等）
            sample_rate: 目标采样率

        Returns:
            转换后的音频文件路径
        """
        try:
            sample_rate = sample_rate or self.config.audio_sample_rate

            # 读取音频
            audio = AudioSegment.from_file(audio_path)

            # 转换采样率和声道
            audio = audio.set_frame_rate(sample_rate)
            audio = audio.set_channels(self.config.audio_channels)

            # 创建输出路径
            base_name = os.path.splitext(audio_path)[0]
            output_path = f"{base_name}_converted.{target_format}"

            # 导出音频
            if target_format.lower() == "wav":
                audio.export(output_path, format="wav",
                            parameters=["-ac", str(self.config.audio_channels),
                                       "-ar", str(sample_rate)])
            else:
                audio.export(output_path, format=target_format)

            logger.debug(f"音频格式转换成功: {audio_path} -> {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"音频格式转换失败: {e}")
            raise

    def split_audio_to_chunks(self, audio_path: str, chunk_duration: Optional[int] = None) -> list:
        """
        将音频分割为多个片段

        Args:
            audio_path: 音频文件路径
            chunk_duration: 每个片段的时长（秒）

        Returns:
            片段文件路径列表
        """
        try:
            chunk_duration = chunk_duration or self.config.chunk_duration
            chunk_duration_ms = chunk_duration * 1000  # 转换为毫秒

            # 读取音频
            audio = AudioSegment.from_file(audio_path)

            # 计算分段数
            total_duration_ms = len(audio)
            num_chunks = (total_duration_ms + chunk_duration_ms - 1) // chunk_duration_ms

            chunks = []
            temp_dir = tempfile.gettempdir()
            base_name = os.path.splitext(os.path.basename(audio_path))[0]

            for i in range(num_chunks):
                start_ms = i * chunk_duration_ms
                end_ms = min(start_ms + chunk_duration_ms, total_duration_ms)

                # 提取片段
                chunk = audio[start_ms:end_ms]

                # 保存片段
                chunk_path = os.path.join(temp_dir, f"{base_name}_chunk_{i:03d}.wav")
                chunk.export(chunk_path, format="wav")

                chunks.append(chunk_path)

            logger.info(f"音频分割完成: {audio_path} -> {len(chunks)}个片段")
            return chunks

        except Exception as e:
            logger.error(f"音频分割失败: {e}")
            raise

    def get_audio_info(self, audio_path: str) -> dict:
        """
        获取音频文件信息

        Args:
            audio_path: 音频文件路径

        Returns:
            音频信息字典
        """
        try:
            audio = AudioSegment.from_file(audio_path)

            info = {
                "duration_seconds": len(audio) / 1000.0,
                "sample_rate": audio.frame_rate,
                "channels": audio.channels,
                "sample_width": audio.sample_width,
                "frame_count": audio.frame_count(),
                "max_amplitude": audio.max,
                "rms": audio.rms
            }

            return info

        except Exception as e:
            logger.error(f"获取音频信息失败: {e}")
            return {}

    @staticmethod
    def clean_temp_files(file_paths: list):
        """清理临时文件"""
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.debug(f"已删除临时文件: {file_path}")
            except Exception as e:
                logger.warning(f"删除临时文件失败 {file_path}: {e}")