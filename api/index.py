import base64
import io
from flask import Flask, request, jsonify, Response
from gtts import gTTS

app = Flask(__name__)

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

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Neural AI Voice & Translation Studio</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0b0f19; color: #f1f5f9; display: flex; justify-content: center; padding: 30px 15px; margin: 0; }
    .card { background: #1e293b; padding: 28px; border-radius: 16px; width: 100%; max-width: 720px; box-shadow: 0 12px 32px rgba(0,0,0,0.5); }
    h1 { margin-top: 0; color: #38bdf8; font-size: 24px; }
    label { display: block; margin: 14px 0 6px; font-weight: 600; font-size: 14px; color: #cbd5e1; }
    textarea, select { width: 100%; background: #0f172a; color: #fff; border: 1px solid #334155; border-radius: 8px; padding: 12px; font-size: 15px; box-sizing: border-box; }
    textarea { height: 100px; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
    .actions { display: flex; gap: 12px; margin-top: 20px; flex-wrap: wrap; }
    button, .download-btn { flex: 1; padding: 13px; border: none; border-radius: 8px; font-weight: bold; font-size: 15px; cursor: pointer; text-align: center; text-decoration: none; }
    .btn-mic { background: #e11d48; color: white; }
    .btn-gen { background: #2563eb; color: white; }
    .download-btn { background: #10b981; color: white; display: none; }
    audio { width: 100%; margin-top: 18px; display: none; }
    .output-box { background: #0f172a; padding: 12px; border-radius: 8px; margin-top: 14px; border: 1px solid #334155; display: none; }
  </style>
</head>
<body>
  <div class="card">
    <h1>🎙️ Neural AI Voice & Multi-Language Studio</h1>

    <label>1. Enter Text or Speak Using Microphone</label>
    <textarea id="textInput" placeholder="Type in any language (English, Hindi, Marathi, Japanese, Spanish, etc.)..."></textarea>

    <div class="grid">
      <div>
        <label>2. Input Language (for Mic & Translation)</label>
        <select id="micLang">
          <option value="en-US">English</option>
          <option value="hi-IN">Hindi (हिन्दी)</option>
          <option value="mr-IN">Marathi (मराठी)</option>
          <option value="ta-IN">Tamil (தமிழ்)</option>
          <option value="te-IN">Telugu (తెలుగు)</option>
          <option value="bn-IN">Bengali (বাংলা)</option>
          <option value="ja-JP">Japanese (日本語)</option>
          <option value="ko-KR">Korean (한국어)</option>
          <option value="es-ES">Spanish (Español)</option>
          <option value="fr-FR">French (Français)</option>
          <option value="de-DE">German (Deutsch)</option>
          <option value="ar-SA">Arabic (العربية)</option>
          <option value="zh-CN">Chinese (中文)</option>
        </select>
      </div>

      <div>
        <label>3. Translate Output To</label>
        <select id="targetLang">
          <option value="none">No Translation (Keep Same Language)</option>
          <option value="en">English</option>
          <option value="hi">Hindi (हिन्दी)</option>
          <option value="mr">Marathi (मराठी)</option>
          <option value="ta">Tamil (தமிழ்)</option>
          <option value="te">Telugu (తెలుగు)</option>
          <option value="bn">Bengali (বাংলা)</option>
          <option value="ja">Japanese (日本語)</option>
          <option value="ko">Korean (한국어)</option>
          <option value="es">Spanish (Español)</option>
          <option value="fr">French (Français)</option>
          <option value="de">German (Deutsch)</option>
          <option value="ar">Arabic (العربية)</option>
          <option value="ru">Russian (Русский)</option>
          <option value="zh-CN">Chinese (中文)</option>
        </select>
      </div>
    </div>

    <div class="grid">
      <div>
        <label>4. Voice Style (Gender / Age / Cartoon / Language)</label>
        <select id="voiceSelect">
          <option value="hi-female">Hindi - Female</option>
          <option value="hi-male">Hindi - Male (Deep)</option>
          <option value="en-female">English - Female</option>
          <option value="en-male">English - Male (Deep)</option>
          <option value="en-kid">Kid Voice - English</option>
          <option value="hi-kid">Kid Voice - Hindi</option>
          <option value="cartoon-chipmunk">Cartoon Chipmunk (High Pitch)</option>
          <option value="cartoon-monster">Cartoon Monster / Giant (Deep)</option>
          <option value="mr-female">Marathi - Female</option>
          <option value="mr-male">Marathi - Male</option>
          <option value="ta-female">Tamil - Female</option>
          <option value="te-female">Telugu - Female</option>
          <option value="bn-female">Bengali - Female</option>
          <option value="ja-female">Japanese - Female</option>
          <option value="ja-male">Japanese - Male</option>
          <option value="ko-female">Korean - Female</option>
          <option value="es-female">Spanish - Female</option>
          <option value="fr-female">French - Female</option>
          <option value="de-female">German - Female</option>
          <option value="ar-female">Arabic - Female</option>
          <option value="zh-female">Chinese - Female</option>
        </select>
      </div>

      <div>
        <label>5. Emotional Tone</label>
        <select id="emotionSelect">
          <option value="neutral">Neutral / Natural</option>
          <option value="happy">Happy / Excited</option>
          <option value="sad">Sad / Emotional</option>
          <option value="angry">Angry / Intense</option>
          <option value="calm">Calm / Storytelling</option>
          <option value="dramatic">Deep / Dramatic</option>
        </select>
      </div>
    </div>

    <div class="actions">
      <button type="button" class="btn-mic" onclick="recordVoice()">🎤 Speak (Speech-to-Text)</button>
      <button type="button" class="btn-gen" id="genBtn" onclick="generateAudio()">✨ Translate & Generate MP3</button>
    </div>

    <div class="output-box" id="translatedBox">
      <strong>Translated Text:</strong> <span id="translatedText"></span>
    </div>

    <audio id="audioPlayer" controls></audio>
    <div class="actions">
      <a id="downloadLink" class="download-btn" href="#" download="AI_Voice_Output.mp3">⬇ Download MP3 Audio</a>
    </div>
  </div>

  <script>
    function recordVoice() {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SpeechRecognition) {
        alert("Please use Google Chrome or Microsoft Edge for voice input.");
        return;
      }
      const rec = new SpeechRecognition();
      rec.lang = document.getElementById("micLang").value;
      rec.onresult = (e) => {
        document.getElementById("textInput").value = e.results[0][0].transcript;
      };
      rec.start();
    }

    async function translateInBrowser(text, sourceLang, targetLang) {
      if (targetLang === "none") return text;
      const src = sourceLang.split("-")[0];
      if (src === targetLang) return text;
      const apiHost = ["api", "mymemory", "translated", "net"].join(".");
      const url = "https://" + apiHost + "/get?q=" + encodeURIComponent(text) + "&langpair=" + src + "|" + targetLang;
      const res = await fetch(url);
      const data = await res.json();
      if (data && data.responseData && data.responseData.translatedText) {
        return data.responseData.translatedText;
      }
      throw new Error("Translation service unavailable");
    }

    async function generateAudio() {
      const btn = document.getElementById("genBtn");
      const rawText = document.getElementById("textInput").value.trim();
      const sourceLang = document.getElementById("micLang").value;
      const targetLang = document.getElementById("targetLang").value;

      if (!rawText) {
        alert("Please enter some text or speak into the mic.");
        return;
      }

      btn.innerText = "⏳ Translating & Generating...";
      btn.disabled = true;

      try {
        const finalText = await translateInBrowser(rawText, sourceLang, targetLang);

        const response = await fetch("/generate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            text: finalText,
            tts_lang_override: targetLang,
            voice: document.getElementById("voiceSelect").value,
            emotion: document.getElementById("emotionSelect").value
          })
        });

        const textResponse = await response.text();
        let data;
        try {
          data = JSON.parse(textResponse);
        } catch (e) {
          throw new Error("Server error: " + textResponse.slice(0, 120));
        }

        if (data.error) {
          alert(data.error);
        } else {
          document.getElementById("translatedText").innerText = finalText;
          document.getElementById("translatedBox").style.display = "block";

          const player = document.getElementById("audioPlayer");
          player.src = data.audio_url;
          player.style.display = "block";

          const voiceVal = document.getElementById("voiceSelect").value;
          const emoVal = document.getElementById("emotionSelect").value;
          player.preservesPitch = false;

          let rate = 1.0;

