from common.network.clientPickle import ClientPickle
from room_pi.model.socket_client import SocketClient
from common.network.serverPickle import ServerPickle

class CheckinServices:
    """
    Facade to manage room checkin on the room pi
    - receive token from agent pi
    - validate token against booking
    - update booking as used
    """
    _socket = SocketClient()
    
    @staticmethod
    def validate_token(payload) -> ServerPickle:
        
        booking_id = payload.get("booking_id")
        token = payload.get("token")
        room_number = payload.get("room_number")
        time_finish = payload.get("time_finish")
        
        payload = ClientPickle(
            "VALIDATE_TOKEN", {"booking_id": booking_id, "token": token, "room_number": room_number, "time_finish": time_finish}
        )

        response = CheckinServices._socket.send_request(payload)
        print(f"Response from socket client: {response}")
        return response
    
    @staticmethod
    def return_room(payload) -> ServerPickle:
        
        booking_id = payload.get("booking_id")
        payload = ClientPickle(
            "RETURN_ROOM", {"booking_id": booking_id}
        )

        response = CheckinServices._socket.send_request(payload)
        return response
    