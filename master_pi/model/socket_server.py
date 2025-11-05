#!/usr/bin/env python3
# Reference: https://realpython.com/python-sockets/
# Documentation: https://docs.python.org/3/library/socket.html
# Reference: https://www.datacamp.com/tutorial/a-complete-guide-to-socket-programming-in-python?utm_cid=19589720824&utm_aid=157156376311&utm_campaign=230119_1-ps-other~dsa~tofu_2-b2c_3-apac_4-prc_5-na_6-na_7-le_8-pdsh-go_9-nb-e_10-na_11-na&utm_loc=9062542-&utm_mtd=-c&utm_kw=&utm_source=google&utm_medium=paid_search&utm_content=ps-other~apac-en~dsa~tofu~tutorial-python&gad_source=1&gad_campaignid=19589720824&gbraid=0AAAAADQ9WsGh3iSNqcuVAyJTqy5jKOOym&gclid=CjwKCAjwiY_GBhBEEiwAFaghvvJAkBKDvOiTmnyjJzHiBK6934p_ZXD7wo4GnofZP8XDCMt2PLRX6RoCH1EQAvD_BwE

import socket
import threading
import pickle
import os
from dotenv import load_dotenv

from master_pi.facades.master_facades.registration import RegisterServices
from master_pi.facades.master_facades.bookings import BookingServices
from master_pi.facades.master_facades.log import LogServices
from common.network.serverPickle import ServerPickle
from master_pi.facades.master_facades.room import RoomServices
from master_pi.facades.master_facades.waitlist import WaitlistServices

class SocketServer:
    def __init__(self):
        load_dotenv()
        host = os.getenv("MASTER_PI_IP_ADDRESS")
        port = int(os.getenv("MASTER_PI_PORT"))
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

        except Exception as e:
            print(f"Error when handling client: {e}")
        finally:
            conn.close()
            print(f"Connection to client ({addr[0]}:{addr[1]}) closed")

    def route_request(self, request):
        match request.function:
            case "LOGIN":
                return RegisterServices.login_user(request.payload)
            case "REGISTER":
                return RegisterServices.register_user(request.payload)
            case "LOGOUT":
                return RegisterServices.logout_user(request.payload)
            case "SEARCH_ROOMS":
                return BookingServices.search_rooms(request.payload)
            case "MAKE_BOOKING":
                return BookingServices.make_booking(request.payload)
            case "USER_FUTURE_BOOKINGS": 
                return BookingServices.get_bookings_for_user_after_time(request.payload)
            case "WAITLISTS":
                return WaitlistServices.return_waitlists(request.payload)
            case "MAKE_WAITLIST":
                return WaitlistServices.make_waitlist(request.payload)
            case "UPCOMING_ROOM_BOOKINGS":
                return BookingServices.get_bookings_for_room_between_times(request.payload)
            case "ROOM_STATUS": 
                return RoomServices.room_status(request.payload)
            case "USE_ROOM":
                return RoomServices.use_room(request.payload)
            case "VALIDATE_TOKEN":
                return RoomServices.validate_token(request.payload)
            case "RETURN_ROOM":
                return RoomServices.return_room(request.payload)
            case "GET_ALL_ROOMS":
                return RoomServices.get_all_rooms()
            case "LOG":
                return LogServices.append(request.payload)
            case "CANCEL_BOOKING":  
                return BookingServices.cancel_booking(request.payload)
            case "GET_CANCEL_NOTIFICATIONS":
                return BookingServices.get_cancel_notifications(request.payload)
            case "ACK_CANCEL_NOTIFICATION":
                return BookingServices.ack_cancel_notification(request.payload)
            case _:
                return ServerPickle("Error", f"Unknown command: {request.function}")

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
            print(f"Master Pi server socket error: {e}")
        finally:
            self.close()

    def close(self):
        self.running.clear()
        self.server_socket.close()
        print("Master Pi server socket closed.")
        for thread in self.threads:
            thread.join()
        print("All client threads closed.")
