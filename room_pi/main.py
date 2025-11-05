import os
from flask import Flask, render_template
from dotenv import load_dotenv
from room_pi.controller.routes import room_bp
from room_pi.model.socket_client import SocketClient
from common.exceptions import SocketConnectionError
from room_pi.model.socket_server import SocketServer
import threading


def create_app(socket_connected=False):
    load_dotenv()
    app = Flask(__name__)
    app.secret_key = os.getenv("APP_SECRET_KEY")
    app.config["SOCKET_CONNECTED"] = socket_connected

    app.register_blueprint(room_bp)

    return app

if __name__ == "__main__":
    print("Press CTRL+C twice to quit")
    socket_client = SocketClient()
    connected = False

    socket_server = SocketServer()
    
    try:
        try:
            socket_client.start()
            connected= True
        except SocketConnectionError:
            connected = False

        socket_server_thread = threading.Thread(target=socket_server.start)
        socket_server_thread.start()

        app = create_app(socket_connected=connected)
        app.run(host="127.0.0.1", debug=True, port=5001, use_reloader=False)
    except KeyboardInterrupt:
        socket_client.close()

        socket_server.close()
        socket_server_thread.join()
