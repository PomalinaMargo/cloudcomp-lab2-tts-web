from aiogram.fsm.state import StatesGroup, State
from google.cloud import texttospeech

LANG_DISPLAY = {
    "af-ZA": "Африкаанська (ПАР)",
    "am-ET": "Амхарська (Ефіопія)",
    "ar-XA": "Арабська",
    "bg-BG": "Болгарська",
    "bn-IN": "Бенгальська (Індія)",
    "ca-ES": "Каталонська (Іспанія)",
    "cmn-CN": "Китайська",
    "cmn-TW": "Китайська (Тайвань)",
    "cs-CZ": "Чеська",
    "da-DK": "Данська",
    "de-DE": "Німецька (Німеччина)",
    "el-GR": "Грецька",
    "en-AU": "Англійська (Австралія)",
    "en-GB": "Англійська (Велика Британія)",
    "en-IN": "Англійська (Індія)",
    "en-US": "Англійська (США)",
    "es-ES": "Іспанська (Іспанія)",
    "es-US": "Іспанська (США)",
    "et-EE": "Естонська",
    "eu-ES": "Баскська",
    "fi-FI": "Фінська",
    "fil-PH": "Філіппінська (таґа́лог)",
    "fr-CA": "Французька (Канада)",
    "fr-FR": "Французька (Франція)",
    "gl-ES": "Галісійська",
    "gu-IN": "Ґуджараті (Індія)",
    "he-IL": "Іврит (Ізраїль)",
    "hi-IN": "Гінді (Індія)",
    "hu-HU": "Угорська",
    "id-ID": "Індонезійська",
    "is-IS": "Ісландська",
    "it-IT": "Італійська",
    "ja-JP": "Японська",
    "kn-IN": "Каннада (Індія)",
    "ko-KR": "Корейська",
    "lt-LT": "Литовська",
    "lv-LV": "Латиська",
    "ml-IN": "Малаялам (Індія)",
    "mr-IN": "Маратхі (Індія)",
    "ms-MY": "Малайська (Малайзія)",
    "nb-NO": "Норвезька (букмол)",
    "nl-BE": "Нідерландська (Бельгія)",
    "nl-NL": "Нідерландська (Нідерланди)",
    "pa-IN": "Пенджабі (Індія)",
    "pl-PL": "Польська",
    "pt-BR": "Португальська (Бразилія)",
    "pt-PT": "Португальська (Португалія)",
    "ro-RO": "Румунська",
    "ru-RU": "Російська",
    "sk-SK": "Словацька",
    "sr-RS": "Сербська",
    "sv-SE": "Шведська",
    "sw-KE": "Суахілі (Кенія)",
    "ta-IN": "Тамільська (Індія)",
    "te-IN": "Телугу (Індія)",
    "th-TH": "Тайська",
    "tr-TR": "Турецька",
    "uk-UA": "Українська",
    "ur-IN": "Урду (Індія)",
    "vi-VN": "Вʼєтнамська",
    "yue-HK": "Кантонська (Гонконґ)"
}

LANG_BY_NAME = {v: k for k, v in LANG_DISPLAY.items()}
# LANG_BY_NAME = {}
# for k, v in LANG_DISPLAY.items():
#     LANG_BY_NAME[v] = k

gender_mapping = {
    "MALE": texttospeech.SsmlVoiceGender.MALE,
    "FEMALE": texttospeech.SsmlVoiceGender.FEMALE,
    "Автоматична": texttospeech.SsmlVoiceGender.SSML_VOICE_GENDER_UNSPECIFIED,
}

audio_formats = {
    "MP3": texttospeech.AudioEncoding.MP3,
    "WAV": texttospeech.AudioEncoding.LINEAR16,
    "OGG": texttospeech.AudioEncoding.OGG_OPUS,
}

effects_profiles = {
    "Відсутній": None,
    "Wearables": "wearable-class-device",
    "Handset device": "handset-class-device",
    "Headphone": "headphone-class-device",
    "Small Bluetooth speaker": "small-bluetooth-speaker-class-device",
    "Large home entertainment": "large-home-entertainment-class-device",
    "Large automotive": "large-automotive-class-device",
    "Telephony application": "telephony-class-application",
}

DEFAULTS = { # default settings for audio
    "gender": "Автоматична",
    "language_name": "Українська",
    "audio_format": "MP3",
    "voice_name": "Автоматичний",
    "effect_for_audio": "Відсутній",
    "input_type": "Plain"
}

class TTSStates(StatesGroup):
    waiting_text = State()
    configuring = State() # text received

def settings_summary(data: dict) -> str:
    gender_code = data.get("gender")
    audio_fmt = data.get("audio_format")
    lang_code = data.get("language_name")
    audio_effect = data.get("effect_for_audio")
    voice_name = data.get("voice_name")
    return (
        "Поточні налаштування:\n"
        f"- Мова: {lang_code}\n"
        f"- Голос: {voice_name}\n"
        f"- Стать голосу: {gender_code}\n"
        f"- Формат збереження: {audio_fmt}\n"
        f"- Профіль відтворення: {audio_effect}\n"
    )

def display_lang(code: str) -> str:
    if code in LANG_DISPLAY:
        return LANG_DISPLAY[code]
    base = code.split("-", 1)[0]
    return LANG_DISPLAY.get(base, code) # якщо нема назви для повного коду мови з регіоном, беремо назву базової мови; якщо й базової немає - повертаємо сам код.