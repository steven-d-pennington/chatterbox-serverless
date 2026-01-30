# Chatterbox TTS — RunPod Serverless Worker

Zero-shot voice cloning TTS using Chatterbox Turbo (350M params).
Scales to zero when idle, spins up on demand.

## Build & Deploy

```bash
# 1. Build the Docker image
docker build -t yourdockerhub/chatterbox-serverless:latest .

# 2. Push to Docker Hub
docker push yourdockerhub/chatterbox-serverless:latest

# 3. Deploy on RunPod
#    - Go to https://www.console.runpod.io/serverless
#    - New Endpoint → Import from Docker Registry
#    - Image: yourdockerhub/chatterbox-serverless:latest
#    - GPU: 16GB tier (e.g., RTX 4000 Ada)
#    - Active Workers: 0 (scales to zero)
#    - Max Workers: 2-3 (parallel chunks)
```

## API Usage

```bash
# Submit a job
curl -X POST "https://api.runpod.ai/v2/${ENDPOINT_ID}/run" \
  -H "Authorization: Bearer ${RUNPOD_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "text": "Hello world, this is a test.",
      "ref_audio_url": "https://your-domain.com/ref-voice.wav"
    }
  }'

# Check status / get result
curl "https://api.runpod.ai/v2/${ENDPOINT_ID}/status/${JOB_ID}" \
  -H "Authorization: Bearer ${RUNPOD_API_KEY}"
```

## Input Schema

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | string | ✅ | Text to synthesize |
| `ref_audio_base64` | string | one of | Base64-encoded reference audio (~10s) |
| `ref_audio_url` | string | one of | URL to reference audio clip |

## Output

```json
{
  "audio_base64": "<base64 WAV data>",
  "sample_rate": 24000
}
```

## Pipeline Integration

The podcast pipeline script calls this endpoint for each text chunk,
then concatenates the resulting WAV files with ffmpeg.

## Cost

- **Idle:** $0 (scales to zero)
- **Active:** ~$0.00036/sec on RTX 4000 Ada (16GB)
- **Per chunk (~1000 chars):** ~$0.02-0.03 (estimated 40-60s generation)
