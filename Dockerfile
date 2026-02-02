# RunPod Serverless Worker — Chatterbox TTS Turbo
# GPU: needs ~4GB VRAM (16GB tier is fine)

FROM runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04

WORKDIR /app

# Fix torchvision/torch compatibility, then install Chatterbox
RUN pip install --no-cache-dir --force-reinstall \
    torch==2.4.0 \
    torchvision==0.19.0 \
    torchaudio==2.4.0 \
    --index-url https://download.pytorch.org/whl/cu124

RUN pip install --no-cache-dir \
    chatterbox-tts \
    runpod \
    requests

# Pre-download model weights at build time (faster cold starts)
RUN python -c "from chatterbox.tts_turbo import ChatterboxTurboTTS; ChatterboxTurboTTS.from_pretrained(device='cpu')" || true

# Copy handler
COPY handler.py /app/handler.py

# RunPod serverless entrypoint
CMD ["python", "-u", "/app/handler.py"]
