"""
RunPod Serverless Handler for Chatterbox TTS (Turbo)

Input:
  - text (str): Text to synthesize
  - ref_audio_base64 (str): Base64-encoded reference audio clip (~10s WAV)
  - ref_audio_url (str): Alternative — URL to fetch reference audio from
  - exaggeration (float, optional): Expressiveness (default 0.5)
  - cfg_weight (float, optional): Classifier-free guidance weight (default 0.5)

Output:
  - audio_base64 (str): Base64-encoded WAV output
  - sample_rate (int): Sample rate of output audio
"""

import runpod
import torch
import torchaudio as ta
import base64
import io
import tempfile
import os
import requests

# --- Model Loading (runs once on cold start) ---
print("Loading Chatterbox Turbo model...")
from chatterbox.tts_turbo import ChatterboxTurboTTS

MODEL = ChatterboxTurboTTS.from_pretrained(device="cuda")
print(f"Model loaded. Sample rate: {MODEL.sr}")


def download_ref_audio(url: str) -> str:
    """Download reference audio from URL to temp file."""
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    suffix = ".wav"
    if ".mp3" in url:
        suffix = ".mp3"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp.write(resp.content)
    tmp.close()
    return tmp.name


def decode_ref_audio(b64_data: str) -> str:
    """Decode base64 audio to temp file."""
    audio_bytes = base64.b64decode(b64_data)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    tmp.write(audio_bytes)
    tmp.close()
    return tmp.name


def handler(event):
    try:
        input_data = event["input"]
        text = input_data.get("text")
        if not text:
            return {"error": "Missing 'text' field"}

        # Get reference audio
        ref_audio_path = None
        cleanup_ref = False

        if "ref_audio_base64" in input_data:
            ref_audio_path = decode_ref_audio(input_data["ref_audio_base64"])
            cleanup_ref = True
        elif "ref_audio_url" in input_data:
            ref_audio_path = download_ref_audio(input_data["ref_audio_url"])
            cleanup_ref = True
        else:
            return {"error": "Must provide 'ref_audio_base64' or 'ref_audio_url'"}

        # Generate audio
        print(f"Generating speech for: {text[:80]}...")
        wav = MODEL.generate(
            text,
            audio_prompt_path=ref_audio_path,
        )

        # Encode output to base64 WAV
        buf = io.BytesIO()
        ta.save(buf, wav, MODEL.sr, format="wav")
        audio_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

        # Cleanup
        if cleanup_ref and ref_audio_path:
            os.unlink(ref_audio_path)

        return {
            "audio_base64": audio_b64,
            "sample_rate": MODEL.sr,
        }

    except Exception as e:
        import traceback
        return {"error": str(e), "traceback": traceback.format_exc()}


if __name__ == "__main__":
    runpod.serverless.start({"handler": handler})
