from agent_pi.facades.security import SecurityServices
from common.logging.remote_logger import log_call_remote
from agent_pi.facades.booking import BookingServices
import json
from datetime import datetime
from typing import Callable, Optional
from flask import flash
import threading

class MqttServices:
    """
    Class responsible for handling MQTT incoming messages and appropriate response actions
    """

    # Used for alert processing
    _alert_handler: Optional[Callable[[str], None]] = None

    @staticmethod
    def set_alert_handler(fn: Callable[[str], None]) -> None:
        """
        Used to set the custom handler
        """
        MqttServices._alert_handler = fn


    @staticmethod
    def handle_message(client, userdata, msg):
        """
        Handling incoming MQTT messages and determining repsonse actions based on topic
        """
        topic = msg.topic
        payload = msg.payload.decode()

        print(f"[DEBUG] Fault condition matched for topic={topic}")
        
        # If room fault
        if topic.startswith("room_status/") and "Fault" in payload:
            room_id = topic.split("/", 1)[1] if "/" in topic else topic

            handler = MqttServices._alert_handler
            if handler is not None:
                threading.Thread(target=handler, args=(f"Alert: {room_id} reported FAULT!",), daemon=True).start()

            try:
                threading.Thread(target=SecurityServices.handleRoomFaultAlert, daemon=True).start()
            except Exception as e:
                print("sensehat flash exception:", e)

            return

        elif topic.startswith("Waitlist|"):
            payload = json.loads(payload)

            time_start = datetime.fromisoformat(payload["time_start"])
            user_id = payload["user_id"]
            room_number = payload["room_number"]
            time_finish = datetime.fromisoformat(payload["time_finish"])
            new_time_start = datetime.fromisoformat(payload["new_time_start"]) if payload["new_time_start"] else None
            BookingServices.handleWaitlistAlert(user_id, room_number, time_start, time_finish, new_time_start)


            return
