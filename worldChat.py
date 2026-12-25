
import random
import time
from collections import deque
from threading import Lock
from flask import Flask, request
from flask_socketio import emit
app = Flask(__name__)


# Connected users
users = {}
user_lock = Lock()

# Message rate limiting
message_times = {}

adjectives = [
    "Silent", "Happy", "Clever", "Brave",
    "Cool", "Smart", "Lucky", "Crazy",
    "Friendly", "Mighty"
]

animals = [
    "Tiger", "Lion", "Eagle", "Wolf",
    "Panda", "Fox", "Rabbit", "Falcon",
    "Bear", "Dolphin"
]


def generate_username():
    return (
        random.choice(adjectives)
        + random.choice(animals)
        + str(random.randint(100, 9999))
    )

def register_worldChat(socketio):
    @socketio.on("connect")
    def handle_connect():
        username = generate_username()

        with user_lock:
             users[request.sid] = username
             count = len(users)

        emit("welcome", {"username": username})
        emit("online_count", {"count": count})

        socketio.emit("system_message", {
        "message": f"{username} joined World Chat"
    })

        socketio.emit("online_count", {"count": count})


    @socketio.on("send_message")
    def handle_message(data):

        username = users.get(request.sid)

        if not username:
            return

        if not isinstance(data, dict):
            return

        message = data.get("message", "")

        if not isinstance(message, str):
            return

        message = message.strip()

        if not message or len(message) > 500:
            return

        # Maximum 5 messages in 5 seconds
        now = time.time()

        if request.sid not in message_times:
            message_times[request.sid] = deque()

        timestamps = message_times[request.sid]

        while timestamps and now - timestamps[0] > 5:
            timestamps.popleft()

        if len(timestamps) >= 5:
            emit("error_message", {
                "message": "Please slow down before sending another message."
        })
            return

        timestamps.append(now)

        socketio.emit("chat_message", {
            "username": username,
            "message": message,
            "time": time.strftime("%H:%M")
    })


    @socketio.on("disconnect")
    def handle_disconnect():

        with user_lock:
            username = users.pop(request.sid, None)
            count = len(users)

        message_times.pop(request.sid, None)

        if username:
            socketio.emit("system_message", {
                "message": f"{username} left World Chat"
        })

            socketio.emit("online_count", {"count": count})
            
