"""Speech recognition helpers."""

import logging
import os
import tempfile
from typing import List, Optional

# 修复 Anaconda + PyTorch 环境下 OpenMP 运行时冲突
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

import speech_recognition as sr

try:
    import whisper

    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

logger = logging.getLogger(__name__)


class SpeechRecognizer:
    """Speech recognizer with optional Whisper offline backend."""

    def __init__(self, config, use_offline: bool = True):
        self.config = config
        self.use_offline = use_offline
        self.recognizer = sr.Recognizer()
        # Prevent network recognition from blocking forever.
        self.recognizer.operation_timeout = max(
            10, int(getattr(config, "translation_timeout", 30))
        )

        self.whisper_model = None
        if use_offline and WHISPER_AVAILABLE:
            try:
                self.whisper_model = whisper.load_model("base")
                logger.info("Whisper model loaded")
            except Exception as exc:
                logger.warning("Failed to load Whisper model: %s", exc)
                self.use_offline = False
        elif use_offline and not WHISPER_AVAILABLE:
            logger.info("Whisper not installed, using online speech recognition")

    def recognize_from_file(self, audio_file: str, language: Optional[str] = None) -> str:
        """Recognize text from an audio file."""
        try:
            if self.use_offline and self.whisper_model:
                return self._recognize_offline(audio_file, language)
            return self._recognize_online(audio_file, language)
        except Exception as exc:
            logger.error("Speech recognition failed: %s", exc)
            return ""

    def _recognize_offline(self, audio_file: str, language: Optional[str] = None) -> str:
        """Use Whisper for offline recognition."""
        try:
            import numpy as np
            import whisper

            # 检查音频文件是否有效且足够长
            try:
                audio = whisper.load_audio(audio_file)
            except Exception as exc:
                logger.warning("无法加载音频文件 %s: %s", audio_file, exc)
                return ""

            # 如果音频太短（< 0.5秒），补零到至少1秒
            min_samples = 16000  # 1秒 @ 16kHz
            if len(audio) < min_samples:
                if len(audio) == 0:
                    logger.debug("空音频片段，跳过: %s", audio_file)
                    return ""
                audio = np.pad(audio, (0, min_samples - len(audio)))

            # Whisper expects ISO-639-1 language code (e.g. zh, en), not zh-CN.
            whisper_lang = None
            if language:
                whisper_lang = language.split("-")[0].lower()

            result = self.whisper_model.transcribe(
                audio,
                language=whisper_lang,
                fp16=False,
            )
            return result.get("text", "").strip()
        except Exception as exc:
            logger.error("Whisper recognition failed: %s", exc)
            return ""

    def _recognize_online(self, audio_file: str, language: Optional[str] = None) -> str:
        """Use Google Speech Recognition API."""
        try:
            with sr.AudioFile(audio_file) as source:
                audio_data = self.recognizer.record(source)
                kwargs = {}
                if language:
                    kwargs["language"] = language
                text = self.recognizer.recognize_google(audio_data, **kwargs)
                return text.strip()
        except sr.UnknownValueError:
            logger.warning("Speech service could not understand audio")
            return ""
        except sr.RequestError as exc:
            logger.error("Speech service request failed: %s", exc)
            return ""
        except Exception as exc:
            logger.error("Online recognition failed: %s", exc)
            return ""

    def recognize_batch(self, audio_files: List[str], language: Optional[str] = None) -> List[str]:
        """Recognize a batch of audio files."""
        return [self.recognize_from_file(path, language) for path in audio_files]

    def recognize_realtime(
        self,
        audio_chunk: bytes,
        sample_rate: int = 16000,
        sample_width: int = 2,
        language: Optional[str] = None,
    ) -> str:
        """Recognize a single raw audio chunk."""
        temp_file = os.path.join(tempfile.gettempdir(), "realtime_audio.wav")
        try:
            import wave

            with wave.open(temp_file, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(sample_width)
                wf.setframerate(sample_rate)
                wf.writeframes(audio_chunk)

            return self.recognize_from_file(temp_file, language)
        except Exception as exc:
            logger.error("Realtime speech recognition failed: %s", exc)
            return ""
        finally:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except Exception:
                pass

    def get_supported_languages(self) -> List[str]:
        """Get a list of supported language codes."""
        return [
            "zh-CN",
            "zh-TW",
            "en-US",
            "en-GB",
            "ja-JP",
            "ko-KR",
            "fr-FR",
            "de-DE",
            "es-ES",
            "ru-RU",
            "ar-SA",
        ]

    def set_language_from_code(self, language_code: str) -> Optional[str]:
        """Map short language code to speech-recognition language code."""
        language_map = {
            "zh": "zh-CN",
            "en": "en-US",
            "ja": "ja-JP",
            "ko": "ko-KR",
            "fr": "fr-FR",
            "de": "de-DE",
            "es": "es-ES",
            "ru": "ru-RU",
            "ar": "ar-SA",
        }
        return language_map.get(language_code.lower())
