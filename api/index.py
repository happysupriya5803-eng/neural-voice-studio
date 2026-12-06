import base64
import io
import os
from flask import Flask, render_template, request, jsonify
from gtts import gTTS
from deep_translator import GoogleTranslator

template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
app = Flask(__name__, template_folder=template_dir)

# Map voice selection to gTTS language code
VOICE_LANG_MAP = {
    "hi-female": "hi",
    "hi-male": "hi",
    "en-female": "en",
    "en-male": "en",
    "en-kid": "en",
    "hi-kid": "hi",
    "cartoon-chipmunk": "en",
    "cartoon-monster": "en",
    "mr-female": "mr",
    "mr-male": "mr",
    "ta-female": "ta",
    "te-female": "te",
    "bn-female": "bn",
    "ja-female": "ja",
    "ja-male": "ja",
    "ko-female": "ko",
    "es-female": "es",
    "fr-female": "fr",
    "de-female": "de",
    "ar-female": "ar",
    "zh-female": "zh-CN"
}

@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json(force=True)
        text = data.get("text", "").strip()
        target_lang = data.get("target_lang", "none")
        voice_key = data.get("voice", "en-female")
        emotion_key = data.get("emotion", "neutral")

        if not text:
            return jsonify({"error": "Please enter some text or speak into the mic."}), 400

        # 1. Translate across 15+ languages
        if target_lang != "none":
            text = GoogleTranslator(source="auto", target=target_lang).translate(text)

        # 2. Determine speech language (use target_lang if translated, otherwise voice language)
        tts_lang = target_lang if target_lang != "none" else VOICE_LANG_MAP.get(voice_key, "en")

        # 3. Adjust speed slightly for Sad/Calm emotions
        is_slow = emotion_key in ["sad", "calm", "dramatic"]

        # 4. Generate MP3 in memory via Google TTS (works 100% reliably on Vercel)
        tts = gTTS(text=text, lang=tts_lang, slow=is_slow)
        audio_stream = io.BytesIO()
        tts.write_to_fp(audio_stream)
        audio_bytes = audio_stream.getvalue()

        audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

        return jsonify({
            "translated_text": text,
            "audio_url": f"data:audio/mp3;base64,{audio_b64}"
        })
    except Exception as e:
        return jsonify({"error": f"Error: {str(e)}"}), 500

import base64
import io
import os
from flask import Flask, render_template, request, jsonify
from gtts import gTTS
from deep_translator import GoogleTranslator

template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
app = Flask(__name__, template_folder=template_dir)

VOICE_LANG_MAP = {
    "hi-female": "hi",
    "hi-male": "hi",
    "en-female": "en",
    "en-male": "en",
    "en-kid": "en",
    "hi-kid": "hi",
    "cartoon-chipmunk": "en",
    "cartoon-monster": "en",
    "mr-female": "mr",
    "mr-male": "mr",
    "ta-female": "ta",
    "te-female": "te",
    "bn-female": "bn",
    "ja-female": "ja",
    "ja-male": "ja",
    "ko-female": "ko",
    "es-female": "es",
    "fr-female": "fr",
    "de-female": "de",
    "ar-female": "ar",
    "zh-female": "zh-CN"
}

@app.route("/", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/<path:path>", methods=["GET", "POST"])
def handle_all(path):
    if request.method == "GET":
        return render_template("index.html")

    try:
        data = request.get_json(force=True)
        text = data.get("text", "").strip()
        target_lang = data.get("target_lang", "none")
        voice_key = data.get("voice", "en-female")
        emotion_key = data.get("emotion", "neutral")

        if not text:
            return jsonify({"error": "Please enter some text or speak into the mic."}), 400

        if target_lang != "none":
            text = GoogleTranslator(source="auto", target=target_lang).translate(text)

        tts_lang = target_lang if target_lang != "none" else VOICE_LANG_MAP.get(voice_key, "en")
        is_slow = emotion_key in ["sad", "calm", "dramatic"]

        tts = gTTS(text=text, lang=tts_lang, slow=is_slow)
        audio_stream = io.BytesIO()
        tts.write_to_fp(audio_stream)
        audio_bytes = audio_stream.getvalue()

        audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

        return jsonify({
            "translated_text": text,
            "audio_url": f"data:audio/mp3;base64,{audio_b64}"
        })
    except Exception as e:
        return jsonify({"error": f"Error: {str(e)}"}), 500
