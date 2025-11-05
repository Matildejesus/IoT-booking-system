import os
from flask import Flask
from dotenv import load_dotenv
from agent_pi.controller.routes import agent_bp
from common.network.mqtt import MQTTClient
import time

def create_app():
    load_dotenv()
    app = Flask(__name__)
    app.secret_key = os.getenv("APP_SECRET_KEY")

    app.register_blueprint(agent_bp)

    return app


if __name__ == "__main__":
    mqtt_client = MQTTClient()
    app = create_app()
    try:
        app.run(host="127.0.0.1", debug=True, port="5005")
    except KeyboardInterrupt:
        mqtt_client.disconnect()
