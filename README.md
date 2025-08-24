# Audio VAD Server with Pydantic Models

A Redis Streams processor for audio VAD processing using Pydantic data contracts.

## Quick Start

1. **Start Redis:**
   ```bash
   docker-compose up -d redis
   ```

2. **Start Processor:**
   ```bash
   python audio_vad_server/main.py
   ```

3. **Test:**
   ```bash
   python simple_test.py
   ```

## How it Works

1. **Receives** audio frames from `convai:ingress:audio:raw-frame:{conversationId}`
2. **Processes** audio with VAD function (returns score 0.0-1.0)
3. **Sends** VAD scores to `convai:egress:vad-score`

## Replace VAD Function

Edit `fake_audio_processing()` in `main.py`:

```python
def fake_audio_processing(audio_bytes: bytes) -> float:
    # Your VAD logic here - return score 0.0 to 1.0
    return 0.85  # Example: 85% confidence of voice activity
```

## Data Models

Uses Pydantic models based on TypeScript data contracts:
- `AudioFrameRawMessage` - Input audio frames
- `VadScoreMessage` - Output VAD scores
- `Channels` - Redis stream channel names

## Redis Streams

- `convai:ingress:audio:raw-frame:{conversationId}` - Input audio frames
- `convai:egress:vad-score` - VAD scores