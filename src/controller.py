"""
主控制器模块
"""
import logging
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError as FuturesTimeoutError
from typing import List, Optional, Tuple
from dataclasses import dataclass

from .config import Config
from .audio_processor import AudioProcessor
from .speech_recognizer import SpeechRecognizer
from .translator import DeepSeekTranslator
from .subtitle_generator import SubtitleGenerator, SubtitleSegment
from .video_processor import VideoProcessor

logger = logging.getLogger(__name__)

@dataclass
class ProcessingProgress:
    """处理进度"""
    current_step: str
    progress_percentage: float
    message: str
    estimated_time_remaining: Optional[float] = None

class VideoTranslationController:
    """视频翻译控制器"""

    def __init__(self, config_path: Optional[str] = None):
        # 加载配置
        if config_path and os.path.exists(config_path):
            self.config = Config.load_from_file(config_path)
        else:
            self.config = Config.load_from_env()

        # 初始化组件
        self.audio_processor = AudioProcessor(self.config)
        self.speech_recognizer = SpeechRecognizer(self.config, use_offline=True)
        self.translator = DeepSeekTranslator(self.config)
        self.subtitle_generator = SubtitleGenerator(self.config)
        self.video_processor = VideoProcessor(self.config)

        # 状态跟踪
        self.is_processing = False
        self.current_progress = ProcessingProgress("等待", 0, "准备就绪")

    def process_video(self, video_path: str, output_dir: Optional[str] = None,
                     callback=None) -> Tuple[Optional[str], Optional[str]]:
        """Process video: extract audio -> ASR -> translate -> subtitles -> render."""
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file does not exist: {video_path}")

        self.is_processing = True
        subtitles_path = None
        output_video_path = None
        temp_files = []

        try:
            self._ensure_not_stopped()

            self._update_progress("????", 0, "??????????...", callback)
            audio_path = self.audio_processor.extract_audio_from_video(video_path)
            temp_files.append(audio_path)
            self._update_progress("????", 100, "??????", callback)
            self._ensure_not_stopped()

            self._update_progress("????", 0, "????????...", callback)
            audio_chunks = self.audio_processor.split_audio_to_chunks(audio_path)
            temp_files.extend(audio_chunks)
            self._update_progress("????", 100, f"????????{len(audio_chunks)}?", callback)
            self._ensure_not_stopped()

            self._update_progress("????", 0, "????????...", callback)
            recognized_texts = self._recognize_audio_chunks(audio_chunks, callback)
            self._update_progress("????", 100, f"??????????{len(recognized_texts)}???", callback)
            self._ensure_not_stopped()

            self._update_progress("??", 0, "??????...", callback)
            translated_texts = self._translate_texts(recognized_texts, callback)
            self._update_progress("??", 100, "????", callback)
            self._ensure_not_stopped()

            self._update_progress("????", 0, "??????...", callback)
            subtitles_path = self._generate_subtitles(
                video_path, audio_chunks, recognized_texts, translated_texts, output_dir
            )
            self._update_progress("????", 100, "??????", callback)
            self._ensure_not_stopped()

            self._update_progress("合成视频", 0, "开始合成视频...", callback)
            output_video_path = self._add_subtitles_to_video(video_path, subtitles_path, output_dir, callback)
            self._update_progress("合成视频", 100, "视频合成结束", callback)

            self._cleanup_temp_files(temp_files)
            self._update_progress("??", 100, "?????", callback)
            return subtitles_path, output_video_path

        except Exception as e:
            logger.error(f"??????: {e}")
            self._update_progress("??", 0, f"????: {str(e)}", callback)
            if temp_files:
                self._cleanup_temp_files(temp_files)
            raise
        finally:
            self.is_processing = False

    def _recognize_audio_chunks(self, audio_chunks: List[str],
                               callback=None) -> List[str]:
        """Recognize speech from audio chunks.
        
        Whisper 模型不是线程安全的，多线程并发调用会导致 tensor 冲突。
        因此当使用 Whisper（离线模式）时采用顺序处理，
        仅当使用在线 API 时才使用多线程。
        """
        total_chunks = len(audio_chunks)
        if total_chunks == 0:
            return []

        recognized_texts = ["" for _ in range(total_chunks)]
        language = self._get_speech_language()
        use_whisper = (self.speech_recognizer.use_offline 
                       and self.speech_recognizer.whisper_model is not None)

        if use_whisper:
            # Whisper 顺序处理（模型非线程安全）
            for i, chunk in enumerate(audio_chunks):
                self._ensure_not_stopped()
                try:
                    recognized_texts[i] = self.speech_recognizer.recognize_from_file(chunk, language)
                except Exception as e:
                    logger.error(f"语音识别失败: {e}")
                    recognized_texts[i] = ""

                progress = ((i + 1) / total_chunks) * 100
                self._update_progress(
                    "语音识别",
                    progress,
                    f"正在识别 ({i + 1}/{total_chunks})...",
                    callback,
                )
        else:
            # 在线 API 可以多线程
            recognize_timeout = max(30, int(self.config.chunk_duration) * 6)
            with ThreadPoolExecutor(max_workers=max(1, int(self.config.max_workers))) as executor:
                future_to_index = {
                    executor.submit(
                        self.speech_recognizer.recognize_from_file,
                        chunk,
                        language,
                    ): i
                    for i, chunk in enumerate(audio_chunks)
                }

                completed = 0
                try:
                    for future in as_completed(future_to_index, timeout=recognize_timeout * total_chunks):
                        if not self.is_processing:
                            break

                        idx = future_to_index[future]
                        try:
                            recognized_texts[idx] = future.result()
                        except Exception as e:
                            logger.error(f"语音识别失败: {e}")
                            recognized_texts[idx] = ""

                        completed += 1
                        progress = (completed / total_chunks) * 100
                        self._update_progress(
                            "语音识别",
                            progress,
                            f"正在识别 ({completed}/{total_chunks})...",
                            callback,
                        )
                except FuturesTimeoutError:
                    logger.warning("语音识别超时，部分片段未完成")
                finally:
                    for future in future_to_index:
                        if not future.done():
                            future.cancel()

        return recognized_texts

    def _translate_texts(self, texts: List[str], callback=None) -> List[str]:
        """Translate recognized texts while preserving original order."""
        non_empty_texts = [(i, text) for i, text in enumerate(texts) if text.strip()]
        if not non_empty_texts:
            return ["" for _ in texts]

        indices, filtered_texts = zip(*non_empty_texts)
        translated_dict = {}

        try:
            batch_size = 5
            total_batches = (len(filtered_texts) + batch_size - 1) // batch_size

            for batch_idx in range(total_batches):
                self._ensure_not_stopped()
                start = batch_idx * batch_size
                end = min(start + batch_size, len(filtered_texts))
                batch_texts = filtered_texts[start:end]

                translated_batch = self.translator.translate_batch(
                    batch_texts,
                    source_lang=self.config.source_language,
                    target_lang=self.config.target_language,
                )

                for j, translated_text in enumerate(translated_batch):
                    original_idx = indices[start + j]
                    translated_dict[original_idx] = translated_text

                progress = ((batch_idx + 1) / total_batches) * 100
                self._update_progress(
                    "??",
                    progress,
                    f"???? ({batch_idx + 1}/{total_batches})...",
                    callback,
                )

        except Exception as e:
            logger.error(f"?????????????: {e}")
            for i, (original_idx, text) in enumerate(non_empty_texts):
                self._ensure_not_stopped()
                try:
                    translated = self.translator.translate_text(
                        text,
                        source_lang=self.config.source_language,
                        target_lang=self.config.target_language,
                    )
                    translated_dict[original_idx] = translated
                except Exception as e2:
                    logger.error(f"??????: {e2}")
                    translated_dict[original_idx] = "[????]"

                progress = ((i + 1) / len(non_empty_texts)) * 100
                self._update_progress(
                    "??",
                    progress,
                    f"?????? ({i + 1}/{len(non_empty_texts)})...",
                    callback,
                )

        translated_texts = []
        for i in range(len(texts)):
            translated_texts.append(translated_dict.get(i, ""))

        return translated_texts

    def _generate_subtitles(self, video_path: str, audio_chunks: List[str],
                           recognized_texts: List[str], translated_texts: List[str],
                           output_dir: Optional[str]) -> str:
        """生成字幕文件"""
        # 创建字幕片段
        segments = []
        chunk_duration = self.config.chunk_duration

        for i in range(len(audio_chunks)):
            start_time = i * chunk_duration
            end_time = min((i + 1) * chunk_duration, start_time + chunk_duration)

            segment = SubtitleSegment(
                start_time=start_time,
                end_time=end_time,
                original_text=recognized_texts[i] if i < len(recognized_texts) else "",
                translated_text=translated_texts[i] if i < len(translated_texts) else "",
                display_text=""
            )
            segments.append(segment)

        # 生成字幕
        subtitles = self.subtitle_generator.create_subtitles(
            segments,
            show_original=True,
            show_translation=True
        )

        # 保存字幕
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            base_name = os.path.splitext(os.path.basename(video_path))[0]
            subtitles_path = os.path.join(output_dir, f"{base_name}.srt")
        else:
            subtitles_path = os.path.splitext(video_path)[0] + "_subtitles.srt"

        self.subtitle_generator.save_subtitles(subtitles, subtitles_path)

        # 同时保存为ASS格式（更好的样式支持）
        ass_path = os.path.splitext(subtitles_path)[0] + ".ass"
        try:
            self.subtitle_generator.export_to_ass(subtitles, ass_path)
        except Exception as e:
            logger.warning(f"导出ASS字幕失败: {e}")

        return subtitles_path

    def _add_subtitles_to_video(self, video_path: str, subtitles_path: str,
                               output_dir: Optional[str], callback=None) -> Optional[str]:
        """将字幕添加到视频"""
        try:
            # 加载字幕
            subtitles = self.subtitle_generator.load_subtitles(subtitles_path)

            # 生成输出路径
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
                base_name = os.path.splitext(os.path.basename(video_path))[0]
                output_path = os.path.join(output_dir, f"{base_name}_translated.mp4")
            else:
                output_path = os.path.splitext(video_path)[0] + "_translated.mp4"
            
            # 定义进度转换回调（仅接受一个百分比数字参数）
            def video_progress_adapter(percentage):
                progress_val = float(percentage)
                if callback:
                    self._update_progress(
                        "合成视频", 
                        progress_val, 
                        f"正在写入视频: {progress_val:.0f}%", 
                        callback
                    )

            # 添加字幕到视频
            self.video_processor.add_subtitles_to_video(
                video_path, subtitles, output_path,
                progress_callback=video_progress_adapter
            )

            return output_path

        except Exception as e:
            logger.warning(f"添加字幕到视频失败: {e}")
            return None

    def _get_speech_language(self) -> Optional[str]:
        """获取语音识别语言"""
        if self.config.source_language == "auto":
            return None

        language_code = self.config.source_language.lower()
        language_map = {
            "zh": "zh-CN",
            "en": "en-US",
            "ja": "ja-JP",
            "ko": "ko-KR",
            "fr": "fr-FR",
            "de": "de-DE",
            "es": "es-ES",
            "ru": "ru-RU"
        }

        return language_map.get(language_code, language_code)

    def _update_progress(self, step: str, progress: float, message: str, callback=None):
        """更新进度"""
        self.current_progress = ProcessingProgress(
            current_step=step,
            progress_percentage=progress,
            message=message
        )

        if callback:
            callback(self.current_progress)

        logger.info(f"{step}: {progress}% - {message}")

    def _cleanup_temp_files(self, file_paths: List[str]):
        """清理临时文件"""
        self.audio_processor.clean_temp_files(file_paths)

    def test_components(self) -> dict:
        """测试所有组件"""
        results = {
            "config": True,
            "translator": False,
            "speech_recognizer": False,
            "audio_processor": True,  # 假设可用
            "subtitle_generator": True,  # 假设可用
            "video_processor": True  # 假设可用
        }
        # test translator
        try:
            if self.config.deepseek_api_key:
                ok = self.translator.test_connection()
                if ok:
                    results["translator"] = True
                else:
                    error_msg = getattr(self.translator, "last_error", "") or "API connection/authentication failed"
                    results["translator"] = f"failed: {error_msg}"
            else:
                results["translator"] = "API key is not configured"
        except Exception as e:
            results["translator"] = f"test failed: {e}"

        # 测试语音识别器
        try:
            # 创建测试音频
            import tempfile
            import wave
            import numpy as np

            temp_file = os.path.join(tempfile.gettempdir(), "test_audio.wav")
            sample_rate = 16000
            duration = 1.0
            t = np.linspace(0, duration, int(sample_rate * duration))
            audio_data = (np.sin(2 * np.pi * 440 * t) * 32767).astype(np.int16)

            with wave.open(temp_file, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(audio_data.tobytes())

            # 测试识别
            text = self.speech_recognizer.recognize_from_file(temp_file, "en-US")
            results["speech_recognizer"] = text is not None

            # 清理
            try:
                os.remove(temp_file)
            except:
                pass

        except Exception as e:
            results["speech_recognizer"] = f"测试失败: {e}"

        return results

    def get_supported_languages(self) -> dict:
        """获取支持的语言列表"""
        return {
            "speech_recognition": self.speech_recognizer.get_supported_languages(),
            "translation_targets": ["zh", "en", "ja", "ko", "fr", "de", "es", "ru", "ar"]
        }

    def stop_processing(self):
        """Stop current processing task."""
        self.is_processing = False
        logger.info("Processing stop requested")

    def _ensure_not_stopped(self):
        """Raise when user requests to stop."""
        if not self.is_processing:
            raise RuntimeError("Processing stopped by user")
