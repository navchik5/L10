import os
import socket
from flask import Flask
import redis

app = Flask(__name__)

db_host = os.getenv("REDIS_HOST", "redis")
my_env = os.getenv("ENV", "unknown")

cache = redis.Redis(host=db_host, port=6379, decode_responses=True)

@app.route("/")
def hello():
    count = cache.incr("visits")
    pod_name = socket.gethostname()
    return f"Hello World! I have been seen {count} times. My name is: {pod_name} My env: {my_env}\n"
