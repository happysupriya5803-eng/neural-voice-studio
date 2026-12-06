import base64
import io
import os
import urllib.request
import urllib.parse
import json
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

def smart_translate(text, source_lang, target_lang):
    # 1. Try GoogleTranslator first
    try:
        return GoogleTranslator(source="auto", target=target_lang).translate(text)
    except Exception:
        pass

    # 2. Fallback to MyMemory API (never blocked on Vercel)
    src = source_lang.split("-")[0] if source_lang else "en"
    if src == target_lang:
        return text
    url = f"https://translated.net{urllib.parse.quote(text)}&langpair={src}|{target_lang}"
    req = urllib.request.urlopen(url, timeout=10)
    res_data = json.loads(req.read().decode("utf-8"))
    return res_data["responseData"]["translatedText"]

@app.route("/", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/<path:path>", methods=["GET", "POST"])
def handle_all(path):
    if request.method == "GET":
        return render_template("index.html")

    try:
        data = request.get_json(force=True)
        text = data.get("text", "").strip()
        source_lang = data.get("source_lang", "en-US")
        target_lang = data.get("target_lang", "none")
        voice_key = data.get("voice", "en-female")
        emotion_key = data.get("emotion", "neutral")

        if not text:
            return jsonify({"error": "Please enter some text or speak into the mic."}), 400

        if target_lang != "none":
            text = smart_translate(text, source_lang, target_lang)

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
