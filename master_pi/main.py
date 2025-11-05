import os
import threading
from flask import Flask
from dotenv import load_dotenv
from master_pi.controller.routes import master_bp
from master_pi.model.scheduled_task import ScheduledTask
from master_pi.model.socket_server import SocketServer
from common.network.mqtt import MQTTClient


def create_app():
    load_dotenv()
    app = Flask(__name__)
    app.secret_key = os.getenv("APP_SECRET_KEY")

    app.register_blueprint(master_bp)

    return app


if __name__ == "__main__":
    print("Press CTRL+C twice to quit")
    mqtt_client = MQTTClient()

    scheduled_task_thread = ScheduledTask.run_periodically()

    socket_server = SocketServer()
    socket_thread = threading.Thread(target=socket_server.start)
    socket_thread.start()

    app = create_app()

    try:
        app.run(host="127.0.0.1", debug=False, port="5000")
    except KeyboardInterrupt:
        mqtt_client.disconnect()
        ScheduledTask.stop()
        # Ensure thread exits before program finishes:
        scheduled_task_thread.join()

        socket_server.close()
        socket_thread.join()


