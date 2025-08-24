import base64
import io
import os
import time

import redis
from loguru import logger

from audio_vad_server.audio_processor.converters import pcm_to_wav_bytes
from audio_vad_server.audio_processor.silero_processor import SileroProcessor, load_model
from audio_vad_server.config import bus_models, main, models


def init_redis(config: models.Config) -> redis.Redis:
    return redis.Redis(
        host=config.runtime.redis.host,
        port=config.runtime.redis.port,
        db=config.runtime.redis.db,
        decode_responses=True,
    )


# pylint: disable=too-many-locals
def run_server(redis_instance: redis.Redis, config: models.Config, model_objects: SileroProcessor):
    logger.info("Starting VAD server")
    current_input_stream = config.static.BUS_MESSAGES.InitVAD
    current_output_stream = config.static.BUS_MESSAGES.VadScore
    sample_rate = config.static.AUDIO_CONFIG.sample_rate
    channels = config.static.AUDIO_CONFIG.channels
    sampwidth = config.static.AUDIO_CONFIG.sampwidth
    workers_pool_name = config.static.WORKERS_POOL.name

    worker_name = os.environ.get("WORKER_NAME", "worker-1")

    logger.info(f"Listening to {current_input_stream} and sending to {current_output_stream}")

    vad_iterator = model_objects.VADIterator(model_objects.model, sampling_rate=sample_rate)
    # NOTE: SC 2025-08-23: this is needed to reset the state of the VAD iterator, maybe move to other place?
    vad_iterator.reset_states()
    while True:
        messages = redis_instance.xreadgroup(
            workers_pool_name, worker_name, {current_input_stream: ">"}, count=1, block=5000
        )
        if messages:
            for stream_name, entries in messages:
                for entry_id, data in entries:
                    logger.info(f"[stream_name: {stream_name}][entry_id: {entry_id}] data: {data}")
                    input_message = bus_models.InitVAD(**data)

                    logger.info(f"decoded message: {input_message}")
                    waf_buf = io.BytesIO(
                        pcm_to_wav_bytes(
                            base64.b64decode(input_message.pcm_bytes_b64),
                            sample_rate=sample_rate,
                            channels=channels,
                            sampwidth=sampwidth,
                        )
                    )
                    waf_buf.name = "audio.wav"
                    wav = model_objects.read_audio(waf_buf)

                    # speech_dict = vad_iterator(wav, return_seconds=True)
                    speech_prob = model_objects.model(wav, sample_rate).item()
                    # logger.info(f"speech_dict: {speech_dict}, speech_prob: {speech_prob}")
                    logger.info(f"speech_prob: {speech_prob}")

                    output_message = bus_models.VadScore(
                        user_id=input_message.user_id,
                        conversationId=input_message.conversationId,
                        pcm_bytes_b64=input_message.pcm_bytes_b64,
                        vad_score=speech_prob,
                    )
                    logger.info(f"output_message: {output_message}")
                    dumped_message = output_message.model_dump()
                    redis_instance.xadd(current_output_stream, dumped_message)
                    redis_instance.xack(current_input_stream, workers_pool_name, entry_id)
                    logger.info(f"message acked: {entry_id}")


def debug_run_server():
    while True:
        try:
            inited_config = main.init_config()
            inited_redis = init_redis(inited_config)
            loaded_objects = load_model()
            run_server(inited_redis, inited_config, loaded_objects)
        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error(f"Error in run_server: {e}")
            time.sleep(10)


if __name__ == "__main__":
    # inited_config = main.init_config()
    # inited_redis = init_redis(inited_config)
    # loaded_objects = load_model()

    # run_server(
    #     redis_instance=inited_redis,
    #     config=inited_config,
    #     model_objects=loaded_objects,
    # )
    debug_run_server()
