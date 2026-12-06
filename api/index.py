import asyncio
import base64
import io
import os
import traceback
from flask import Flask, render_template, request, jsonify
import edge_tts
from deep_translator import GoogleTranslator

template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
app = Flask(__name__, template_folder=template_dir)

VOICES = {
    "hi-female": ("hi-IN-SwaraNeural", 0, 0),
    "hi-male": ("hi-IN-MadhurNeural", 0, 0),
    "en-female": ("en-US-JennyNeural", 0, 0),
    "en-male": ("en-US-GuyNeural", 0, 0),
    "en-kid": ("en-US-AnaNeural", 15, 5),
    "hi-kid": ("hi-IN-SwaraNeural", 35, 10),
    "cartoon-chipmunk": ("en-US-AnaNeural", 65, 20),
    "cartoon-monster": ("en-US-GuyNeural", -45, -15),
    "mr-female": ("mr-IN-AarohiNeural", 0, 0),
    "mr-male": ("mr-IN-ManoharNeural", 0, 0),
    "ta-female": ("ta-IN-PallaviNeural", 0, 0),
    "te-female": ("te-IN-ShrutiNeural", 0, 0),
    "bn-female": ("bn-IN-TanishaaNeural", 0, 0),
    "ja-female": ("ja-JP-NanamiNeural", 0, 0),
    "ja-male": ("ja-JP-KeitaNeural", 0, 0),
    "ko-female": ("ko-KR-SunHiNeural", 0, 0),
    "es-female": ("es-ES-ElviraNeural", 0, 0),
    "fr-female": ("fr-FR-DeniseNeural", 0, 0),
    "de-female": ("de-DE-KatjaNeural", 0, 0),
    "ar-female": ("ar-SA-ZariyahNeural", 0, 0),
    "zh-female": ("zh-CN-XiaoxiaoNeural", 0, 0)
}

EMOTIONS = {
    "neutral": (0, 0),
    "happy": (14, 12),
    "sad": (-12, -15),
    "angry": (10, 18),
    "calm": (-6, -12),
    "dramatic": (-15, -8)
}

def run_async(coro):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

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

        if target_lang != "none":
            text = GoogleTranslator(source="auto", target=target_lang).translate(text)

        voice_id, base_pitch, base_rate = VOICES.get(voice_key, ("en-US-JennyNeural", 0, 0))
        emo_pitch, emo_rate = EMOTIONS.get(emotion_key, (0, 0))

        final_pitch = f"{base_pitch + emo_pitch:+d}Hz"
        final_rate = f"{base_rate + emo_rate:+d}%"

        async def get_audio_bytes():
            communicate = edge_tts.Communicate(text, voice_id, pitch=final_pitch, rate=final_rate)
            audio_stream = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_stream.write(chunk["data"])
            return audio_stream.getvalue()

        audio_bytes = run_async(get_audio_bytes())
        if not audio_bytes:
            return jsonify({"error": "No audio returned from voice engine."}), 500

        audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

        return jsonify({
            "translated_text": text,
            "audio_url": f"data:audio/mp3;base64,{audio_b64}"
        })
    except Exception as e:
        return jsonify({"error": f"Backend Error: {str(e)}"}), 500

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def catch_all(path):
    return render_template("index.html")
