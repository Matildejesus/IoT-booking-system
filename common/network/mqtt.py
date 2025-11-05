import os
import threading
from dotenv import load_dotenv
import paho.mqtt.client as paho


# Singleton pattern implementation taken from: https://adyatma-nugrahayudha.medium.com/best-practice-solid-oop-and-an-example-of-best-practice-ensuring-singleton-pattern-for-mqtt-7317042706ff
class MQTTClient:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(MQTTClient, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return  # Prevent reinitialization
        self._initialized = True
        load_dotenv()
        self.USERNAME = os.getenv("MQTT_USERNAME")
        self.PASSWORD = os.getenv("MQTT_PASSWORD")
        self.HOST = os.getenv("MQTT_HOST")

        self.client = paho.Client(paho.CallbackAPIVersion.VERSION2)
        self.client.tls_set(tls_version=paho.ssl.PROTOCOL_TLS)
        self.client.username_pw_set(self.USERNAME, self.PASSWORD)

        # Set the callbacks
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_subscribe = self._on_subscribe

        self.subscribed_topics = set()

        # Connect
        self.client.connect(self.HOST, 8883)
        self.client.loop_start() # Starts network loop in a background thread

    # Handlers
    def _on_connect(self, client, userdata, flags, rc, properties=None):
        print(f"[MQTT] Connected with result code {rc}")

    def _on_message(self, client, userdata, msg):
        print(f"[MQTT] {msg.topic}: {msg.payload.decode()}")

    def _on_subscribe(self, client, userdata, mid, granted_qos, properties=None):
        print("Subscribed: " + str(mid) + " " + str(granted_qos))

    def disconnect(self):
        print("[MQTT] Disconnecting...")
        self.client.loop_stop()
        self.client.disconnect()

    def set_on_message(self, message_handler):
        self.client.on_message = message_handler

    def publish(self, topic, payload, qos=0, retain=False):
        if not self.client.is_connected():
            self.client.reconnect()
        self.client.publish(topic, payload, qos, retain)

    def subscribe(self, topic, qos=0):
        self.client.subscribe(topic, qos)
        self.subscribed_topics.add(topic)

    def unsubscribe_all(self):
        if not self.subscribed_topics:
            print("[MQTT] No topics to unsubscribe from.")
            return

        for topic in list(self.subscribed_topics):
            print(f"[MQTT] Unsubscribing from {topic}")
            self.client.unsubscribe(topic)
        self.subscribed_topics.clear()