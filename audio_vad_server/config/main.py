import os

from dynaconf import Dynaconf
from loguru import logger

from audio_vad_server import PROJECT_ROOT
from audio_vad_server.config import models


def load_settings(settings_files: list[str]):
    assert settings_files is not None and isinstance(settings_files, list)
    logger.info(f"settings_files: {settings_files}")
    logger.info(f"settings_files: {[str(PROJECT_ROOT / 'settings' / f) for f in settings_files]}")
    logger.info(f"PROJECT_ROOT: {PROJECT_ROOT}")
    logger.info(f"exists: {os.path.exists(PROJECT_ROOT / 'settings'/ settings_files[0])}")
    settings = Dynaconf(
        env_switcher="ACTIVE_ENVIRONMENT",
        root_path=str(PROJECT_ROOT / "settings"),
        settings_files=settings_files,
        environments=True,
    )
    return settings


def init_static_config() -> models.StaticConfig:
    settings_dict = load_settings(["settings.yaml"]).to_dict()
    logger.info(f"settings_dict: {settings_dict}")
    return models.StaticConfig(**settings_dict)


def init_runtime_config() -> models.RuntimeConfig:
    return models.RuntimeConfig(
        redis=models.RedisConfig(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            db=int(os.getenv("REDIS_DB", "0")),
        )
    )


def init_config() -> models.Config:
    return models.Config(
        static=init_static_config(),
        runtime=init_runtime_config(),
    )


if __name__ == "__main__":
    print(init_config())
