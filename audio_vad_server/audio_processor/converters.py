import io
import wave


def pcm_to_wav_bytes(pcm_bytes: bytes, sample_rate: int, channels: int, sampwidth: int) -> bytes:
    """
    Converts PCM bytes into WAV bytes by adding a header.

    pcm_bytes:   raw PCM data
    sample_rate: sampling rate (Hz)
    channels:    number of channels (1=mono, 2=stereo)
    sampwidth:   bytes per sample (2 = 16-bit PCM)
    """
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav_file:
        wav_file.setnchannels(channels)  # pylint: disable=no-member
        wav_file.setsampwidth(sampwidth)  # pylint: disable=no-member
        wav_file.setframerate(sample_rate)  # pylint: disable=no-member
        wav_file.writeframes(pcm_bytes)  # pylint: disable=no-member
    return buf.getvalue()


if __name__ == "__main__":
    print(pcm_to_wav_bytes(b"DAAPAAYADAD2//j/+f8RAB4AGQAJAPX/BAAAABYA+f/+/+7", 16000, 1, 2))
