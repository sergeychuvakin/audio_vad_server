from pydantic import BaseModel


class RedisConfig(BaseModel):
    host: str
    port: int
    db: int


class RuntimeConfig(BaseModel):
    redis: RedisConfig


class BusMessage(BaseModel):
    InitVAD: str
    AudioFrameRaw: str
    VadScore: str
    AudioFramePruned: str
    UserTranscriptClient: str
    UserTranscriptAgent: str
    AgentResponseClient: str
    AgentResponseForTTS: str


class WorkersPool(BaseModel):
    name: str


class AudioConfig(BaseModel):
    sample_rate: int
    channels: int
    sampwidth: int


class StaticConfig(BaseModel):
    BUS_MESSAGES: BusMessage
    WORKERS_POOL: WorkersPool
    AUDIO_CONFIG: AudioConfig


class Config(BaseModel):
    static: StaticConfig
    runtime: RuntimeConfig
