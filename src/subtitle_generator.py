"""
字幕生成模块
"""
import logging
import pysrt
from datetime import timedelta
from typing import List, Tuple, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class SubtitleSegment:
    """字幕片段"""
    start_time: float  # 开始时间（秒）
    end_time: float    # 结束时间（秒）
    original_text: str  # 原始文本
    translated_text: str  # 翻译文本
    display_text: str   # 显示文本（原始+翻译）

class SubtitleGenerator:
    """字幕生成器"""

    def __init__(self, config):
        self.config = config

    def create_subtitles(self, segments: List[SubtitleSegment],
                        show_original: bool = True,
                        show_translation: bool = True) -> pysrt.SubRipFile:
        """
        创建字幕对象

        Args:
            segments: 字幕片段列表
            show_original: 是否显示原文
            show_translation: 是否显示翻译

        Returns:
            SubRipFile对象
        """
        subs = pysrt.SubRipFile()

        for i, segment in enumerate(segments, 1):
            # 构建显示文本
            display_text = self._format_display_text(
                segment.original_text,
                segment.translated_text,
                show_original,
                show_translation
            )

            if not display_text:
                continue

            # 创建字幕项
            sub = pysrt.SubRipItem(
                index=i,
                start=self._seconds_to_srt_time(segment.start_time),
                end=self._seconds_to_srt_time(segment.end_time),
                text=display_text
            )

            subs.append(sub)

        logger.info(f"字幕生成完成: {len(subs)}条字幕")
        return subs

    def save_subtitles(self, subtitles: pysrt.SubRipFile, output_path: str,
                      encoding: str = 'utf-8'):
        """
        保存字幕文件

        Args:
            subtitles: SubRipFile对象
            output_path: 输出文件路径
            encoding: 文件编码
        """
        try:
            subtitles.save(output_path, encoding=encoding)
            logger.info(f"字幕文件保存成功: {output_path}")
        except Exception as e:
            logger.error(f"保存字幕文件失败: {e}")
            raise

    def load_subtitles(self, file_path: str, encoding: str = 'utf-8') -> pysrt.SubRipFile:
        """
        加载字幕文件

        Args:
            file_path: 字幕文件路径
            encoding: 文件编码

        Returns:
            SubRipFile对象
        """
        try:
            subs = pysrt.open(file_path, encoding=encoding)
            logger.info(f"字幕文件加载成功: {file_path}")
            return subs
        except Exception as e:
            logger.error(f"加载字幕文件失败: {e}")
            raise

    def merge_subtitles(self, original_subs: pysrt.SubRipFile,
                       translated_subs: pysrt.SubRipFile) -> pysrt.SubRipFile:
        """
        合并原文和翻译字幕

        Args:
            original_subs: 原文字幕
            translated_subs: 翻译字幕

        Returns:
            合并后的字幕
        """
        merged = pysrt.SubRipFile()

        # 确保两个字幕文件长度相同
        min_len = min(len(original_subs), len(translated_subs))

        for i in range(min_len):
            original = original_subs[i]
            translated = translated_subs[i]

            # 合并文本
            merged_text = f"{original.text}\n{translated.text}"

            # 使用原文的时间戳
            merged_item = pysrt.SubRipItem(
                index=i + 1,
                start=original.start,
                end=original.end,
                text=merged_text
            )

            merged.append(merged_item)

        logger.info(f"字幕合并完成: {len(merged)}条字幕")
        return merged

    def adjust_timing(self, subtitles: pysrt.SubRipFile,
                     offset_seconds: float) -> pysrt.SubRipFile:
        """
        调整字幕时间

        Args:
            subtitles: 字幕对象
            offset_seconds: 时间偏移量（秒）

        Returns:
            调整后的字幕
        """
        adjusted = pysrt.SubRipFile()

        for sub in subtitles:
            adjusted_sub = pysrt.SubRipItem(
                index=sub.index,
                start=sub.start + timedelta(seconds=offset_seconds),
                end=sub.end + timedelta(seconds=offset_seconds),
                text=sub.text
            )
            adjusted.append(adjusted_sub)

        return adjusted

    def _format_display_text(self, original: str, translated: str,
                            show_original: bool, show_translation: bool) -> str:
        """格式化显示文本"""
        if not show_original and not show_translation:
            return ""

        if show_original and show_translation:
            if original and translated:
                return f"{original}\n{translated}"
            elif original:
                return original
            elif translated:
                return translated
            else:
                return ""

        elif show_original:
            return original or ""

        else:  # show_translation
            return translated or ""

    @staticmethod
    def _seconds_to_srt_time(seconds: float) -> pysrt.SubRipTime:
        """将秒转换为SRT时间格式"""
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

    @staticmethod
    def _srt_time_to_seconds(srt_time: pysrt.SubRipTime) -> float:
        """将SRT时间转换为秒"""
        return (srt_time.hours * 3600 +
                srt_time.minutes * 60 +
                srt_time.seconds +
                srt_time.milliseconds / 1000.0)

    def export_to_ass(self, subtitles: pysrt.SubRipFile, output_path: str):
        """
        导出为ASS字幕格式（支持样式）

        Args:
            subtitles: SubRipFile对象
            output_path: 输出文件路径
        """
        try:
            # ASS文件头
            ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 384
PlayResY: 288
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},{size},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,2,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""".format(font=self.config.subtitle_font, size=self.config.subtitle_font_size)

            # 转换字幕
            ass_lines = []
            for sub in subtitles:
                start_time = self._format_ass_time(sub.start)
                end_time = self._format_ass_time(sub.end)
                text = sub.text.replace('\n', '\\N')  # ASS格式的换行符

                line = f"Dialogue: 0,{start_time},{end_time},Default,,0,0,0,,{text}"
                ass_lines.append(line)

            # 写入文件
            with open(output_path, 'w', encoding='utf-8-sig') as f:
                f.write(ass_header)
                f.write('\n'.join(ass_lines))

            logger.info(f"ASS字幕文件保存成功: {output_path}")

        except Exception as e:
            logger.error(f"导出ASS字幕失败: {e}")
            raise

    def _format_ass_time(self, srt_time: pysrt.SubRipTime) -> str:
        """将SRT时间转换为ASS时间格式"""
        total_seconds = self._srt_time_to_seconds(srt_time)
        hours = int(total_seconds // 3600)
        minutes = int((total_seconds % 3600) // 60)
        seconds = total_seconds % 60
        centiseconds = int((seconds - int(seconds)) * 100)

        return f"{hours}:{minutes:02d}:{int(seconds):02d}.{centiseconds:02d}"