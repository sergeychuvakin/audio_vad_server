import pickle
import uuid

import redis

from audio_vad_server import PROJECT_ROOT
from audio_vad_server.config import bus_models, main

with open(PROJECT_ROOT / "local" / "b64_pcm_list_example.pkl", "rb") as f:
    pcm_list = pickle.load(f)
r = redis.Redis(host="localhost", port=6379, db=0)

config = main.init_config()
current_input_stream = config.static.BUS_MESSAGES.InitVAD
workers_pool_name = config.static.WORKERS_POOL.name

try:
    r.xgroup_create(current_input_stream, workers_pool_name, id="0-0", mkstream=True)
    print("Group created")
except redis.exceptions.ResponseError as e:
    if "BUSYGROUP" in str(e):
        print("Group already exists")
        # r.delete(current_input_stream)
        # r.xgroup_destroy(current_input_stream, workers_pool_name)
        # r.xgroup_create(current_input_stream, workers_pool_name, id="0-0", mkstream=True)
        # print("Group recreated")

    else:
        print(e)


for pcm in pcm_list:
    message = bus_models.InitVAD(
        user_id="alice",
        conversationId=str(uuid.uuid4()),
        pcm_bytes_b64=pcm,
    )
    dumped_message = message.model_dump()
    r.xadd(current_input_stream, dumped_message)

print("Messages sent")
