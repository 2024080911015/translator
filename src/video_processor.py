"""
视频处理模块 - 使用 ffmpeg 直接合成字幕，避免 ImageMagick 依赖
"""
import logging
import os
import subprocess
import shutil
from typing import Optional
from moviepy.editor import VideoFileClip
import pysrt

logger = logging.getLogger(__name__)


class VideoProcessor:
    """视频处理器 - 使用 ffmpeg 直接烧录字幕，不依赖 ImageMagick"""

    def __init__(self, config):
        self.config = config
        self._ffmpeg_bin = self._find_ffmpeg()

    def _find_ffmpeg(self) -> str:
        """查找 ffmpeg 可执行文件路径"""
        # moviepy 自带的 ffmpeg 路径
        try:
            from moviepy.config import get_setting
            ffmpeg_path = get_setting("FFMPEG_BINARY")
            if ffmpeg_path and os.path.exists(ffmpeg_path):
                logger.info(f"使用 moviepy 内置 ffmpeg: {ffmpeg_path}")
                return ffmpeg_path
        except Exception:
            pass

        # 系统 PATH
        ffmpeg_in_path = shutil.which("ffmpeg")
        if ffmpeg_in_path:
            logger.info(f"使用系统 ffmpeg: {ffmpeg_in_path}")
            return ffmpeg_in_path

        # imageio-ffmpeg 附带的
        try:
            import imageio_ffmpeg
            ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
            if ffmpeg_path and os.path.exists(ffmpeg_path):
                logger.info(f"使用 imageio-ffmpeg: {ffmpeg_path}")
                return ffmpeg_path
        except Exception:
            pass

        return "ffmpeg"  # 最后尝试直接调用

    def add_subtitles_to_video(self, video_path: str, subtitles: pysrt.SubRipFile,
                             output_path: str, font_name: Optional[str] = None,
                             font_size: Optional[int] = None,
                             subtitle_color: Optional[str] = None,
                             progress_callback=None) -> str:
        """
        使用 ffmpeg subtitles 滤镜将 ASS/SRT 字幕烧录到视频中。
        不依赖 ImageMagick，不会卡死。

        Args:
            video_path: 输入视频路径
            subtitles: 字幕对象（仅用于获取对应的 .ass 文件路径）
            output_path: 输出视频路径
            font_name: 字体名称（unused, 字幕样式由 ass 文件控制）
            font_size: 字体大小
            subtitle_color: 字幕颜色
            progress_callback: 进度回调函数 callback(percentage: float)

        Returns:
            输出视频路径
        """
        # 查找对应的 ASS 字幕文件（优先）或 SRT 文件
        output_dir = os.path.dirname(output_path)
        base_name = os.path.splitext(os.path.basename(video_path))[0]
        ass_path = os.path.join(output_dir, f"{base_name}.ass")
        srt_path = os.path.join(output_dir, f"{base_name}.srt")

        if os.path.exists(ass_path):
            sub_file = ass_path
        elif os.path.exists(srt_path):
            sub_file = srt_path
        else:
            # 如果都没有，先保存一份 srt
            import tempfile
            sub_file = os.path.join(output_dir, f"{base_name}_burn.srt")
            with open(sub_file, 'w', encoding='utf-8') as f:
                f.write(str(subtitles))

        # 获取视频时长用于计算进度
        video_duration = None
        try:
            video = VideoFileClip(video_path)
            video_duration = video.duration
            video.close()
        except Exception:
            pass

        # ffmpeg 的 subtitles 滤镜需要路径中的反斜杠转义
        # Windows 路径: C:\a\b.ass -> C\\:\\\\a\\\\b.ass (for ffmpeg filter)
        sub_file_escaped = sub_file.replace('\\', '/').replace(':', '\\:')

        cmd = [
            self._ffmpeg_bin,
            '-y',               # 覆盖输出
            '-i', video_path,   # 输入视频
            '-vf', f"subtitles='{sub_file_escaped}'",
            '-c:v', 'libx264',
            '-preset', 'fast',
            '-crf', '23',
            '-c:a', 'copy',     # 音频直接复制不重编码
            '-threads', '4',
            output_path,
        ]

        logger.info(f"开始 ffmpeg 字幕烧录: {os.path.basename(video_path)}")
        logger.debug(f"ffmpeg 命令: {' '.join(cmd)}")

        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                encoding='utf-8',
                errors='replace',
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
            )

            last_pct = -1
            # ffmpeg 把进度信息输出到 stderr
            for line in process.stderr:
                line = line.strip()
                # 解析 ffmpeg 的 time= 输出来计算进度
                if 'time=' in line and video_duration and video_duration > 0:
                    try:
                        time_str = line.split('time=')[1].split(' ')[0]
                        parts = time_str.split(':')
                        current_time = float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
                        pct = min(100.0, (current_time / video_duration) * 100)
                        int_pct = int(pct)
                        if int_pct > last_pct:
                            last_pct = int_pct
                            if progress_callback:
                                progress_callback(pct)
                    except (IndexError, ValueError):
                        pass

            process.wait()

            if process.returncode != 0:
                # 获取错误输出
                raise RuntimeError(f"ffmpeg 返回错误码 {process.returncode}")

            if not os.path.exists(output_path):
                raise RuntimeError("ffmpeg 执行完毕但输出文件不存在")

            logger.info(f"视频字幕烧录成功: {output_path}")
            return output_path

        except FileNotFoundError:
            raise RuntimeError(
                "找不到 ffmpeg。请确保已安装 ffmpeg 或运行: pip install imageio-ffmpeg"
            )
        except Exception as e:
            logger.error(f"添加字幕到视频失败: {e}")
            raise

    def extract_video_info(self, video_path: str) -> dict:
        """
        提取视频信息

        Args:
            video_path: 视频文件路径

        Returns:
            视频信息字典
        """
        try:
            video = VideoFileClip(video_path)

            info = {
                "duration": video.duration,
                "fps": video.fps,
                "size": video.size,  # (width, height)
                "aspect_ratio": video.aspect_ratio,
                "has_audio": video.audio is not None,
                "filename": os.path.basename(video_path),
                "file_size": os.path.getsize(video_path)
            }

            if video.audio:
                audio_info = {
                    "audio_fps": video.audio.fps,
                    "audio_duration": video.audio.duration,
                    "audio_nchannels": video.audio.nchannels
                }
                info.update(audio_info)

            video.close()

            return info

        except Exception as e:
            logger.error(f"提取视频信息失败: {e}")
            return {}

    def create_preview(self, video_path: str, subtitles: pysrt.SubRipFile,
                      preview_duration: float = 30.0,
                      output_path: Optional[str] = None) -> str:
        """
        创建带字幕的视频预览

        Args:
            video_path: 视频文件路径
            subtitles: 字幕对象
            preview_duration: 预览时长（秒）
            output_path: 输出路径

        Returns:
            预览视频路径
        """
        try:
            if output_path is None:
                base_name = os.path.splitext(video_path)[0]
                output_path = f"{base_name}_preview.mp4"

            # 加载视频
            video = VideoFileClip(video_path)

            # 截取前N秒
            preview_video = video.subclip(0, min(preview_duration, video.duration))

            # 过滤在预览时间段内的字幕
            preview_subtitles = []
            for sub in subtitles:
                start_time = self._srt_time_to_seconds(sub.start)
                if start_time < preview_duration:
                    preview_subtitles.append(sub)

            # 添加字幕
            if preview_subtitles:
                result = self.add_subtitles_to_video(
                    video_path,
                    pysrt.SubRipFile(preview_subtitles),
                    output_path
                )
            else:
                # 如果没有字幕，直接保存预览
                preview_video.write_videofile(output_path, verbose=False, logger=None, threads=4)
                result = output_path

            video.close()
            preview_video.close()

            logger.info(f"预览视频创建成功: {result}")
            return result

        except Exception as e:
            logger.error(f"创建预览视频失败: {e}")
            raise

    def batch_process(self, video_files: list, subtitles_files: list,
                     output_dir: str) -> list:
        """
        批量处理视频添加字幕

        Args:
            video_files: 视频文件列表
            subtitles_files: 字幕文件列表
            output_dir: 输出目录

        Returns:
            处理成功的文件列表
        """
        if len(video_files) != len(subtitles_files):
            raise ValueError("视频文件和字幕文件数量不匹配")

        os.makedirs(output_dir, exist_ok=True)
        results = []

        for video_file, subtitle_file in zip(video_files, subtitles_files):
            try:
                # 加载字幕
                subtitles = pysrt.open(subtitle_file)

                # 生成输出路径
                base_name = os.path.splitext(os.path.basename(video_file))[0]
                output_path = os.path.join(output_dir, f"{base_name}_subtitled.mp4")

                # 添加字幕
                result = self.add_subtitles_to_video(
                    video_file, subtitles, output_path
                )
                results.append(result)

                logger.info(f"批量处理完成: {video_file} -> {output_path}")

            except Exception as e:
                logger.error(f"批量处理失败 {video_file}: {e}")
                results.append(None)

        return results

    @staticmethod
    def _srt_time_to_seconds(srt_time: pysrt.SubRipTime) -> float:
        """将SRT时间转换为秒"""
        return (srt_time.hours * 3600 +
                srt_time.minutes * 60 +
                srt_time.seconds +
                srt_time.milliseconds / 1000.0)

    @staticmethod
    def _seconds_to_srt_time(seconds: float) -> pysrt.SubRipTime:
        """将秒转换为SRT时间"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        milliseconds = int((secs - int(secs)) * 1000)

        return pysrt.SubRipTime(
            hours=hours,
            minutes=minutes,
            seconds=int(secs),
            milliseconds=milliseconds
        )