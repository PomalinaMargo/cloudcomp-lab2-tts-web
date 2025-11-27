# app.py
import os
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, url_for
from google.cloud import texttospeech

import settings_api as st  # твій файл з мовами/форматами/DEFAULTS

# ---------------- Налаштування Google Cloud ----------------

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "key.json"
client = texttospeech.TextToSpeechClient()
voices = client.list_voices()

# Збираємо всі коди мов, які є у голосів
SUPPORTED_LANG_CODES = sorted({
    code
    for v in voices.voices
    for code in v.language_codes
})

# Список назв мов для випадаючого списку (людські назви)
LANG_OPTIONS = sorted({st.display_lang(code) for code in SUPPORTED_LANG_CODES})

# Папка для збереження аудіо
BASE_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "static" / "audio"

# ---------------- Допоміжні функції ----------------


def _filter_voices_for(lang_display_name: str, gender_code: str) -> list[str]:
    """
    Повертає список voice.name (голосів) за мовою (як у формі: "Українська")
    і статтю ("MALE"/"FEMALE"/"Автоматична").
    """
    lang_code = st.LANG_BY_NAME.get(lang_display_name, None)
    if not lang_code:
        return []

    target_gender = st.gender_mapping.get(gender_code)
    result = []
    for v in voices.voices:
        # якщо стать задана і не збігається – пропускаємо
        if target_gender is not None and v.ssml_gender != target_gender:
            continue
        # якщо голос не підтримує цю мову – пропускаємо
        if lang_code not in v.language_codes:
            continue
        result.append(v.name)

    return sorted(result)


def generate_audio_file(text: str, form: dict) -> str:
    """
    Генерує аудіо через Google TTS та зберігає його у static/audio.
    Повертає URL до файлу для браузера.
    """
    input_type = form.get("input_type", "Plain")
    lang_name = form.get("language_name")
    gender = form.get("gender")
    audio_format = form.get("audio_format")
    effect_for_audio = form.get("effect_for_audio")
    voice_name = form.get("voice_name")

    # Вхід для TTS: або text, або ssml
    synthesis_input = (
        texttospeech.SynthesisInput(ssml=text)
        if input_type == "SSML"
        else texttospeech.SynthesisInput(text=text)
    )

    # Вибір голосу: або конкретний name, або авто + стать
    if voice_name and voice_name != "Автоматичний":
        voice_params = texttospeech.VoiceSelectionParams(
            language_code=st.LANG_BY_NAME[lang_name],
            name=voice_name,
        )
    else:
        voice_params = texttospeech.VoiceSelectionParams(
            language_code=st.LANG_BY_NAME[lang_name],
            ssml_gender=st.gender_mapping[gender],
        )

    selected_effect_id = st.effects_profiles.get(effect_for_audio)

    audio_config = texttospeech.AudioConfig(
        audio_encoding=st.audio_formats[audio_format],
        effects_profile_id=[selected_effect_id] if selected_effect_id is not None else [],
    )

    # Виклик Google TTS
    response = client.synthesize_speech(
        input=synthesis_input,
        voice=voice_params,
        audio_config=audio_config,
    )

    # Збереження файлу
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    file_name = f"text_to_speech_{datetime.now().strftime('%d-%m_%H-%M-%S')}.{audio_format.lower()}"
    file_path = AUDIO_DIR / file_name
    with open(file_path, "wb") as f:
        f.write(response.audio_content)

    # URL для браузера
    return url_for("static", filename=f"audio/{file_name}")


# ---------------- Flask-додаток ----------------

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    # Стартові налаштування = DEFAULTS
    form = dict(st.DEFAULTS)
    text = ""
    audio_url = None
    warning = None

    if request.method == "POST":
        text = (request.form.get("text") or "").strip()
        form["input_type"] = request.form.get("input_type", "Plain")
        form["language_name"] = request.form.get("language_name") or st.DEFAULTS["language_name"]
        form["gender"] = request.form.get("gender") or st.DEFAULTS["gender"]
        form["audio_format"] = request.form.get("audio_format") or st.DEFAULTS["audio_format"]
        form["effect_for_audio"] = request.form.get("effect_for_audio") or st.DEFAULTS["effect_for_audio"]
        form["voice_name"] = request.form.get("voice_name") or st.DEFAULTS["voice_name"]

        # Попередження, якщо в SSML є <voice>
        if form["input_type"] == "SSML" and "<voice" in text:
            warning = (
                "Увага: ви використовуєте тег <voice> у SSML. "
                "Налаштування мови/голосу у формі можуть бути проігноровані самим SSML."
            )

        if text:
            try:
                audio_url = generate_audio_file(text, form)
            except Exception as e:
                warning = f"Сталася помилка під час синтезу: {e}"
        else:
            warning = "Будь ласка, введіть текст."

    # Голоси під поточну мову + стать
    voice_options = _filter_voices_for(form["language_name"], form["gender"])

    # Текст з поточними налаштуваннями (та сама функція, що була в боті)
    settings_text = st.settings_summary({
        "gender": form["gender"],
        "language_name": form["language_name"],
        "audio_format": form["audio_format"],
        "effect_for_audio": form["effect_for_audio"],
        "voice_name": form["voice_name"],
    })

    return render_template(
        "index.html",
        text=text,
        form=form,
        supported_languages=LANG_OPTIONS,
        genders=list(st.gender_mapping.keys()),
        audio_formats=list(st.audio_formats.keys()),
        effects=list(st.effects_profiles.keys()),
        voice_options=voice_options,
        audio_url=audio_url,
        settings_text=settings_text,
        warning=warning
    )


if __name__ == "__main__":
    # debug=True для розробки, потім можна забрати
    app.run(debug=True)
