import asyncio
import os
import uuid
from flask import Flask, render_template, request, send_file, jsonify
import edge_tts
from deep_translator import GoogleTranslator

app = Flask(__name__)
os.makedirs("outputs", exist_ok=True)

# 15+ Neural Voices (Female, Male, Kid, Cartoon)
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

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    data = request.json
    text = data.get("text", "").strip()
    target_lang = data.get("target_lang", "none")
    voice_key = data.get("voice", "en-female")
    emotion_key = data.get("emotion", "neutral")

    if not text:
        return jsonify({"error": "Please enter some text or speak into the mic."}), 400

    # Translate across any supported language
    if target_lang != "none":
        try:
            text = GoogleTranslator(source="auto", target=target_lang).translate(text)
        except Exception as e:
            return jsonify({"error": f"Translation error: {str(e)}"}), 500

    voice_id, base_pitch, base_rate = VOICES.get(voice_key, ("en-US-JennyNeural", 0, 0))
    emo_pitch, emo_rate = EMOTIONS.get(emotion_key, (0, 0))

    final_pitch = f"{base_pitch + emo_pitch:+d}Hz"
    final_rate = f"{base_rate + emo_rate:+d}%"

    filename = f"{uuid.uuid4().hex}.mp3"
    filepath = os.path.join("outputs", filename)

    async def save_audio():
        communicate = edge_tts.Communicate(text, voice_id, pitch=final_pitch, rate=final_rate)
        await communicate.save(filepath)

    asyncio.run(save_audio())

    return jsonify({
        "translated_text": text,
        "audio_url": f"/download/{filename}"
    })

@app.route("/download/<filename>")
def download(filename):
    filepath = os.path.join("outputs", filename)
    return send_file(filepath, as_attachment=True, download_name="AI_Voice_Output.mp3")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
