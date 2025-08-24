# pylint: disable=invalid-name
from dataclasses import dataclass
from typing import Callable

import torch
from silero_vad import VADIterator

torch.set_num_threads(1)


@dataclass
class SileroProcessor:
    model: torch.nn.Module
    get_speech_timestamps: Callable
    save_audio: Callable
    read_audio: Callable
    VADIterator: VADIterator
    collect_chunks: Callable


def load_model() -> SileroProcessor:
    model, utils = torch.hub.load(repo_or_dir="snakers4/silero-vad", model="silero_vad")
    get_speech_timestamps, save_audio, read_audio, vad_iterator_class, collect_chunks = utils

    return SileroProcessor(
        model=model,
        get_speech_timestamps=get_speech_timestamps,
        save_audio=save_audio,
        read_audio=read_audio,
        VADIterator=vad_iterator_class,
        collect_chunks=collect_chunks,
    )


if __name__ == "__main__":

    import base64
    import io
    import pickle

    from audio_vad_server import PROJECT_ROOT
    from audio_vad_server.audio_processor.converters import pcm_to_wav_bytes
    from audio_vad_server.config.main import init_config

    with open(PROJECT_ROOT / "local" / "b64_pcm_list_example.pkl", "rb") as f:
        pcm_list = pickle.load(f)

    config = init_config()

    SAMPLE_RATE = config.static.AUDIO_CONFIG.sample_rate
    CHANNELS = config.static.AUDIO_CONFIG.channels
    SAMPWIDTH = config.static.AUDIO_CONFIG.sampwidth

    loaded_objects = load_model()
    _vad_iterator = loaded_objects.VADIterator(loaded_objects.model, sampling_rate=SAMPLE_RATE)
    _vad_iterator.reset_states()

    for example in pcm_list:

        waf_buf = io.BytesIO(
            pcm_to_wav_bytes(
                base64.b64decode(example),
                sample_rate=SAMPLE_RATE,
                channels=CHANNELS,
                sampwidth=SAMPWIDTH,
            )
        )
        waf_buf.name = "audio.wav"
        wav = loaded_objects.read_audio(waf_buf)

        speech_dict = _vad_iterator(wav, return_seconds=True)
        speech_prob = loaded_objects.model(wav, SAMPLE_RATE).item()
        print(speech_dict, speech_prob)
