import os
import json
import uuid
from datetime import datetime, timezone
import redis
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL","redis://localhost:6379/0")
CHAT_HISTORY_TTL_SEC = int(os.getenv("CHAT_HISTORY_TTL_SEC","86400"))
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses = True,socket_connect_timeout = 5, socket_timeout =5) 

def ping_redis():
    return redis_client.ping()

# 128 bit
def new_thread_id() -> str:
    return uuid.uuid4().hex


def _key(employee_id: str,thread_id: str)->str:
    return f"chat_history:{employee_id}:{thread_id}"

# all the messages 
def add_message(employee_id:str, thread_id : str, role : str, content :str):
    entry = {
        "role":role,
        "content" : content,
        "ts" : datetime.now(timezone.utc).isoformat(),
    }
    key = _key(employee_id, thread_id)
    redis_client.rpush(key, json.dumps(entry))
    redis_client.expire(key,CHAT_HISTORY_TTL_SEC)


def get_history(employee_id : str,thread_id : str ,limit: int = 10)-> list[dict]:
    key = _key(employee_id, thread_id)
    # 10 messages from the end
    raw_messages = redis_client.lrange(key, -limit, -1)
    return [json.loads(m) for m in raw_messages]


def save_pending_draft(employee_id: str, thread_id: str, draft: dict):
    key = f"pending_draft:{employee_id}:{thread_id}"
    redis_client.set(key, json.dumps(draft), ex=600)

def get_pending_draft(employee_id: str, thread_id: str):
    key = f"pending_draft:{employee_id}:{thread_id}"
    val = redis_client.get(key)
    return json.loads(val) if val else None

def clear_pending_draft(employee_id: str, thread_id: str):
    redis_client.delete(f"pending_draft:{employee_id}:{thread_id}")

