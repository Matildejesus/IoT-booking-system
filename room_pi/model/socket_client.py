# Reference: https://realpython.com/python-sockets/
# Documentation: https://docs.python.org/3/library/socket.html
# Singleton implementation taken from: https://bigboxcode.com/design-pattern-singleton-pattern-python

import socket
import pickle
import os
from dotenv import load_dotenv
from common.network.clientPickle import ClientPickle
from common.exceptions import SocketConnectionError

class SocketClient:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        load_dotenv()
        HOST = os.getenv("MASTER_PI_IP_ADDRESS")
        PORT = int(os.getenv("MASTER_PI_PORT"))
        if not hasattr(self, '_initialized'):
            self.address = (HOST, PORT)
            self.sock = None
            self._initialized = True

    def start(self):
        if self.sock is None:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                self.sock.connect(self.address)
            except (ConnectionRefusedError, TimeoutError, OSError) as e:
                raise SocketConnectionError(f"Failed to connect to socket server: {e}")

    def close(self):
        if self.sock:
            self.sock.close()
            self.sock = None

    def send_request(self, payload: ClientPickle):
        """
        Sends a serialized request over socket connection from Room Pi to Master Pi,
        receives a response back and returns the deserialized response.
        """
        if self.sock is None:
            raise SocketConnectionError("Socket is not connected")

        try:
            # send data to socket server
            pickled_payload = pickle.dumps(payload)
            self.sock.sendall(pickled_payload)

            # receive data from socket server
            response = self.sock.recv(4096)
            unpickled_response = pickle.loads(response)
            return unpickled_response
    
        except (BrokenPipeError, ConnectionResetError, OSError, EOFError) as e:
            raise SocketConnectionError(f"Socket communication error: {e}")
