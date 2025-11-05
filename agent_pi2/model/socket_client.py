#!/usr/bin/env python3
# Reference: https://realpython.com/python-sockets/
# Documentation: https://docs.gipython.org/3/library/socket.html

import socket
import pickle
import os
from dotenv import load_dotenv
from common.network.clientPickle import ClientPickle
from common.network.serverPickle import ServerPickle

load_dotenv()
HOST = os.getenv("MASTER_PI_IP_ADDRESS")
PORT = int(os.getenv("MASTER_PI_PORT"))
ADDRESS = (HOST, PORT)
s = None

def send_request(payload: ClientPickle) -> ServerPickle:
    global s
    # try to connect to master server
    if s is None:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            print("Connecting to {}...".format(ADDRESS))
            s.connect(ADDRESS)
            print("Connected.")
        except OSError:
            print("Master pi is offline.")
            s = None
            return ServerPickle("OFFLINE", "Master Pi is offline.")
    
    # send data to socket server
    pickled_payload = pickle.dumps(payload)
    s.sendall(pickled_payload)
    print(f"Sending: {pickled_payload}")

    # receive data from socket server
    response = s.recv(4096)
    unpickled_response = pickle.loads(response)
    print(f"Accepting: {unpickled_response}")

    return unpickled_response

