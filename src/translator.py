"""
Translation Module
Supports multiple translation services including free options
"""

import logging
from typing import Optional
import requests


class Translator:
    """Translation service supporting multiple providers"""

    def __init__(self, config: dict):
        self.config = config
        self.translation_config = config.get('translation', {})
        self.service = self.translation_config.get('service', 'libre')
        self.target_lang = self.translation_config.get('target_language', 'zh-Hant')
        self.logger = logging.getLogger(__name__)

    def translate(self, text: str) -> str:
        """Translate text to target language"""
        if not text or not text.strip():
            return text

        # Skip if already appears to be in target language (basic check)
        if self._looks_like_target_language(text):
            return text

        try:
            if self.service == 'google':
                return self._translate_google(text)
            elif self.service == 'openai':
                return self._translate_openai(text)
            elif self.service == 'libre':
                return self._translate_libre(text)
            elif self.service == 'deepl':
                return self._translate_deepl(text)
            else:
                self.logger.warning(f"Unknown service: {self.service}, using LibreTranslate")
                return self._translate_libre(text)

        except Exception as e:
            self.logger.error(f"Translation error: {e}")
            return text  # Return original on error

    def _looks_like_target_language(self, text: str) -> bool:
        """Basic check if text is already in target language"""
        if 'zh-Hant' in self.target_lang or 'zh-TW' in self.target_lang:
            # Check for Traditional Chinese characters
            # Range: U+4E00–U+9FFF for CJK Unified Ideographs
            chinese_chars = sum(1 for c in text if '一' <= c <= '鿿')
            total_chars = len(text.strip())
            if total_chars > 0 and chinese_chars / total_chars > 0.3:
                return True
        return False

    def _translate_google(self, text: str) -> str:
        """Translate using Google Cloud Translation API"""
        try:
            from google.cloud import translate_v2 as translate

            client = translate.Client()
            result = client.translate(text, target_language='zh-TW')
            return result['translatedText']

        except ImportError:
            self.logger.error("google-cloud-translate not installed. Install with: pip install google-cloud-translate")
            raise
        except Exception as e:
            self.logger.error(f"Google Translation error: {e}")
            raise

    def _translate_openai(self, text: str) -> str:
        """Translate using OpenAI API (GPT-4)"""
        try:
            import openai

            api_key = self.translation_config.get('openai_api_key')
            if not api_key:
                raise ValueError("OpenAI API key not configured")

            openai.api_key = api_key

            response = openai.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional translator. Translate the following text to Traditional Chinese (繁體中文). Preserve formatting and technical terms where appropriate."},
                    {"role": "user", "content": text}
                ],
                temperature=0.3
            )

            return response.choices[0].message.content.strip()

        except ImportError:
            self.logger.error("openai not installed. Install with: pip install openai")
            raise
        except Exception as e:
            self.logger.error(f"OpenAI Translation error: {e}")
            raise

    def _translate_libre(self, text: str) -> str:
        """Translate using LibreTranslate (Free, Open Source)

        Uses public LibreTranslate instances. For production, consider:
        1. Self-hosting LibreTranslate (https://github.com/LibreTranslate/LibreTranslate)
        2. Using a paid LibreTranslate instance

        Public instances for testing:
        - https://libretranslate.de/translate
        - https://translate.terraprint.co/translate
        """

        libre_url = self.translation_config.get('libre_url', 'https://libretranslate.de/translate')

        try:
            response = requests.post(
                libre_url,
                data={
                    'q': text,
                    'source': 'en',
                    'target': 'zh'  # Will default to Simplified, but better than nothing
                },
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                timeout=30
            )
            response.raise_for_status()
            result = response.json()

            if 'translatedText' in result:
                return result['translatedText']
            else:
                self.logger.error(f"Unexpected LibreTranslate response: {result}")
                return text

        except Exception as e:
            self.logger.error(f"LibreTranslate error: {e}")
            # Try alternative public instance
            if 'libretranslate.de' in libre_url:
                self.logger.info("Trying alternative LibreTranslate instance...")
                return self._translate_libre_alt(text)
            raise

    def _translate_libre_alt(self, text: str) -> str:
        """Try alternative LibreTranslate instance"""
        try:
            response = requests.post(
                'https://translate.terraprint.co/translate',
                data={
                    'q': text,
                    'source': 'en',
                    'target': 'zh'
                },
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                timeout=30
            )
            response.raise_for_status()
            result = response.json()

            if 'translatedText' in result:
                return result['translatedText']
            else:
                return text

        except Exception as e:
            self.logger.error(f"Alternative LibreTranslate also failed: {e}")
            return text

    def _translate_deepl(self, text: str) -> str:
        """Translate using DeepL API (Free tier available)"""
        try:
            import deepl

            api_key = self.translation_config.get('deepl_api_key')
            if not api_key:
                raise ValueError("DeepL API key not configured")

            translator = deepl.Translator(api_key)
            result = translator.translate_text(
                text,
                target_lang='ZH-HANT'  # Traditional Chinese
            )
            return result.text

        except ImportError:
            self.logger.error("deepl not installed. Install with: pip install deepl")
            raise
        except Exception as e:
            self.logger.error(f"DeepL Translation error: {e}")
            raise


def test_translation():
    """Test translation functionality"""
    import yaml

    with open('config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    translator = Translator(config)

    test_texts = [
        "Breaking: Major breakthrough in AI technology announced today",
        "Stock markets rally as trade negotiations progress",
        "Military conflict intensifies in border region"
    ]

    print("\n=== Translation Test ===\n")

    for text in test_texts:
        translated = translator.translate(text)
        print(f"EN: {text}")
        print(f"ZH: {translated}")
        print()


if __name__ == '__main__':
    test_translation()
