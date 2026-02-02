# RunPod Serverless Worker — Chatterbox TTS Turbo
# GPU: needs ~4GB VRAM (16GB tier is fine)

FROM runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04

WORKDIR /app

# Install Chatterbox TTS + fix torchvision compatibility
RUN pip install --no-cache-dir \
    torchvision \
    chatterbox-tts \
    runpod \
    requests

# Pre-download model weights at build time (faster cold starts)
RUN python -c "from chatterbox.tts_turbo import ChatterboxTurboTTS; ChatterboxTurboTTS.from_pretrained(device='cpu')" || true

# Copy handler
COPY handler.py /app/handler.py

# RunPod serverless entrypoint
CMD ["python", "-u", "/app/handler.py"]
