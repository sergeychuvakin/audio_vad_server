from pydantic import BaseModel


# example {"user_id": "alice", "conversation_id": str(uuid.uuid4()), "pcm_bytes_b64": pcm}
class InitVAD(BaseModel):
    user_id: str
    conversationId: str
    pcm_bytes_b64: bytes


# example {"user_id": "alice", "conversation_id": str(uuid.uuid4()), "pcm_bytes_b64": pcm, "vad_score": 0.5}
class VadScore(BaseModel):
    user_id: str
    conversationId: str
    pcm_bytes_b64: bytes
    vad_score: float
