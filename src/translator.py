"""DeepSeek translation module."""

import logging
from typing import List, Optional

from openai import OpenAI

from .config import Config

logger = logging.getLogger(__name__)


class DeepSeekTranslator:
    """Wrapper around DeepSeek-compatible chat completion API."""

    def __init__(self, config: Config):
        self.config = config
        self.last_error: str = ""
        self.client = OpenAI(
            api_key=config.deepseek_api_key,
            base_url=config.deepseek_base_url,
            timeout=config.translation_timeout,
        )

    def translate_text(
        self,
        text: str,
        source_lang: Optional[str] = None,
        target_lang: Optional[str] = None,
    ) -> str:
        """Translate one text block."""
        if not text.strip():
            return ""

        source_lang = source_lang or self.config.source_language
        target_lang = target_lang or self.config.target_language

        if source_lang == "auto":
            prompt = f"请将以下文本翻译成{target_lang}：\n\n{text}"
        else:
            prompt = f"请将以下{source_lang}文本翻译成{target_lang}：\n\n{text}"

        try:
            response = self.client.chat.completions.create(
                model=self.config.deepseek_model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是专业翻译助手，请准确保留原意并输出自然表达。",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=2000,
                temperature=0.3,
                timeout=self.config.translation_timeout,
            )
            return (response.choices[0].message.content or "").strip()
        except Exception as exc:
            logger.error("Translation failed: %s", exc)
            return f"[翻译错误: {exc}]"

    def translate_batch(
        self,
        texts: List[str],
        source_lang: Optional[str] = None,
        target_lang: Optional[str] = None,
    ) -> List[str]:
        """Translate multiple blocks with separator-preserving prompt."""
        if not texts:
            return []

        source_lang = source_lang or self.config.source_language
        target_lang = target_lang or self.config.target_language
        combined_text = "\n---\n".join(texts)

        if source_lang == "auto":
            prompt = (
                f"请把以下内容逐段翻译成{target_lang}，保持原段落顺序和分隔符：\n\n{combined_text}"
            )
        else:
            prompt = (
                f"请把以下{source_lang}内容逐段翻译成{target_lang}，保持原段落顺序和分隔符：\n\n{combined_text}"
            )

        try:
            response = self.client.chat.completions.create(
                model=self.config.deepseek_model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是专业翻译助手，请按段落输出翻译结果，保留分隔结构。",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=4000,
                temperature=0.3,
                timeout=self.config.translation_timeout,
            )

            result = (response.choices[0].message.content or "").strip()
            translated = result.split("\n---\n")
            if len(translated) != len(texts):
                logger.warning(
                    "Batch translation split mismatch: expected %s, got %s",
                    len(texts),
                    len(translated),
                )
                return [result for _ in texts]
            return translated
        except Exception as exc:
            logger.error("Batch translation failed: %s", exc)
            return [f"[翻译错误: {exc}]" for _ in texts]

    def test_connection(self) -> bool:
        """Return True when API key and endpoint work."""
        self.last_error = ""
        try:
            response = self.client.chat.completions.create(
                model=self.config.deepseek_model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=8,
                temperature=0,
                timeout=self.config.translation_timeout,
            )
            return bool(response and response.choices)
        except Exception as exc:
            self.last_error = str(exc)
            logger.error("API connection test failed: %s", exc)
            return False
