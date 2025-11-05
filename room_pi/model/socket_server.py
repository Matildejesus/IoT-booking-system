import socket
import pickle
import threading
import os
from dotenv import load_dotenv

from common.network.serverPickle import ServerPickle
from room_pi.facades.checkin import CheckinServices        

class SocketServer:
    def __init__(self):
        load_dotenv()
        host = os.getenv("ROOM_PI_IP_ADDRESS")
        port = int(os.getenv("ROOM_PI_PORT"))
        self.ADDRESS = (host, port)
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Allow socket to reuse the address if needed: https://www.reddit.com/r/learnpython/comments/utvxra/python_socketsol_socket_and_socketso_reuseaddr/
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.running = threading.Event()
        self.threads = []

    def handle_client(self, conn, addr):
        try:
            while True:
                pickled_request = conn.recv(4096)
                request = pickle.loads(pickled_request)

                response = self.route_request(request)
                pickled_response = pickle.dumps(response)
                conn.sendall(pickled_response) 
                
                if request.function == "RETURN_ROOM":
                  break

        except Exception as e:
            print(f"Error handling agent client: {e}")
        finally:
            conn.close()
            print(f"Connection to client ({addr[0]}:{addr[1]}) closed")

    def route_request(self, request):
        match request.function:
            case "RETURN_ROOM":
                # return CheckinServices.return_room(request.payload)
                return ServerPickle("Success", "Room returned")
            case "USE_ROOM":
                print(f"Handling USE_ROOM request: {request.payload}")
                return CheckinServices.validate_token(request.payload)
            case _:
                return ServerPickle("Error", f"Unknown function: {request.function}")
            
    def start(self):
        self.server_socket.bind(self.ADDRESS)
        self.server_socket.listen()
        self.running.set()
        print("Listening on {}...".format(self.ADDRESS))

        try:
            while self.running.is_set():
                conn, addr = self.server_socket.accept()
                print("Connected to {}".format(addr))
                thread = threading.Thread(target=self.handle_client, args=(conn, addr))
                thread.start()
                self.threads.append(thread)
        except Exception as e:
            print(f"Room Pi server socket error: {e}")
        finally:
            self.close()

    def close(self):
        self.running.clear()
        self.server_socket.close()
        print("Room Pi server socket closed.")
        for thread in self.threads:
            thread.join()
        print("All client threads closed.")
