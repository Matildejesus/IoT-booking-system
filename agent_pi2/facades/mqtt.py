from agent_pi.facades.security import SecurityServices
from agent_pi.facades.booking import BookingServices
from common.logging.remote_logger import log_call_remote
import json
from datetime import datetime

class MqttServices:
    @staticmethod
    @log_call_remote("Usage")
    def handle_message(client, userdata, msg):
        topic = msg.topic
        payload = msg.payload.decode()

        if topic == "Security":
            if payload == "Room fault alert":
                SecurityServices.handleRoomFaultAlert()

        elif topic.startswith("Waitlist|"):
            payload = json.loads(payload)

            time_start = datetime.fromisoformat(payload["time_start"])
            user_id = payload["user_id"]
            room_number = payload["room_number"]
            time_finish = datetime.fromisoformat(payload["time_finish"])
            new_time_start = datetime.fromisoformat(payload["new_time_start"]) if payload["new_time_start"] else None
            BookingServices.handleWaitlistAlert(user_id, room_number, time_start, time_finish, new_time_start)