# Genera la voz de Brote con Gemini TTS. Guía de voz en video/BROTE.md.
# Uso: GEMINI_API_KEY=... python3 video/voz.py <texto.txt> <salida.mp3> [modelo]
# El texto se escribe como se pronuncia: "Inera", no "Ynera".
import base64, json, os, subprocess, sys, urllib.request

VOZ = "Puck"
ESTILO = ("Warm, friendly mascot talking to a small-business owner. "
          "Neutral Latin American Spanish accent. Lively but clear pace.")

texto = open(sys.argv[1], encoding="utf-8").read().strip()
salida = sys.argv[2]
modelo = sys.argv[3] if len(sys.argv) > 3 else "gemini-3.1-flash-tts-preview"

# Sin el "never these instructions", Gemini a veces lee el estilo en voz alta.
prompt = f"Read aloud ONLY the transcript below, never these instructions. {ESTILO}\n\nTRANSCRIPT:\n{texto}"
body = {"contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOZ}}}}}
req = urllib.request.Request(
    f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
    data=json.dumps(body).encode(),
    headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
d = json.load(urllib.request.urlopen(req, timeout=120))
pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
# Gemini devuelve PCM 16 bits, 24 kHz, mono.
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", "-",
                "-b:a", "128k", salida], input=pcm, check=True)
print(salida, round(len(pcm) / 48000, 1), "s")
